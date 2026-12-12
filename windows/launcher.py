"""누여랑 사설 서버 런처 (Windows)

Docker·WSL 없이 Node.js(포터블)로 누여랑 서버를 켜고 끄는 작은 프로그램.
표준 라이브러리만 사용합니다 (tkinter). 설정은 %LOCALAPPDATA%\\NuyeorangHost 에 저장됩니다.
"""
import hashlib
import json
import os
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import uuid
import time
import tkinter as tk
import urllib.error
import urllib.request
import webbrowser
import winreg
import zipfile
from datetime import datetime
from tkinter import filedialog, messagebox, ttk

import sigverify
import ui

APP_VERSION = "1.3.0"
# 서버 번들(nuyeorang-server-portable.zip + manifest.json)을 올려 둔 주소. 끝에 / 없이.
# 공식 서버가 DATA_DIR/private-bundle 에서 내려줌 (server/privateBundle.js). 번들은 `node scripts/build-portable.mjs` 로 만든다.
BUNDLE_BASE = os.environ.get("NUY_BUNDLE_BASE", "https://nuyeorang.com/api/private-bundle")
# ☕ 개발자 선택 후원 링크 (https:// 로 시작하는 것만 보임, 모두 비어 있으면 후원 줄 자체를 숨김)
DONATE = {"PayPal": "", "토스": "", "카카오페이": ""}
REPORT_URL = os.environ.get("NUY_REPORT_URL", "https://nuyeorang.com/api/operator-report")
NODE_SHASUMS = "https://nodejs.org/dist/latest-v24.x/SHASUMS256.txt"
NODE_DIST = "https://nodejs.org/dist/latest-v24.x/"
CLOUDFLARED_URL = "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-windows-amd64.exe"
UA = f"NuyeorangHostLauncher/{APP_VERSION}"
NO_WINDOW = 0x08000000
RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
RUN_NAME = "NuyeorangHostLauncher"

BASE = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "NuyeorangHost")
NODE_DIR = os.path.join(BASE, "node")
APP_DIR = os.path.join(BASE, "app")
DATA_DIR = os.path.join(BASE, "data")
LOG_DIR = os.path.join(BASE, "logs")
CFG_FILE = os.path.join(BASE, "config.json")
CLOUDFLARED = os.path.join(BASE, "cloudflared.exe")
NODE_EXE = os.path.join(NODE_DIR, "node.exe")

DEFAULT_CFG = {"port": 3800, "allow_signup": False, "mode": "local", "domain": "",
               "tunnel_token": "", "agreed": False, "autostart": False, "telemetry": True, "report_id": ""}

NOTICE = (
    "누여랑 사설 서버 이용 안내\n\n"
    "• 비상업적 용도(가족·친구 모임 등 개인 사용)로만 쓸 수 있어요 (PolyForm Noncommercial 1.0.0).\n"
    "  유료 서비스, 광고 수익, 호스팅 대행 같은 상업적 사용은 금지예요.\n"
    "  상업적 사용이 필요하면 jh.code.works@gmail.com 으로 문의해 주세요.\n"
    "• 서버 운영에 관한 모든 책임은 개인 운영자인 나에게 있어요.\n"
    "  - 멤버의 개인정보·사진·문서 보관과 삭제 요청 대응\n"
    "  - 데이터 손실·유출·장애, 백업과 보안(비밀번호·secret.key·도메인·터널 관리)\n"
    "  - 지도·검색·OCR·메일 등 외부 API 키의 발급·관리, 사용 요금, 각 서비스 약관 준수\n"
    "• 서버는 하루 한 번 익명 설치 통계(무작위 설치 ID·버전·OS 종류)만 누여랑에 보내요. 서버 주소·접속자·회원·여행 내용은 보내지 않고, 설정에서 끌 수 있어요.\n"
    "• '누여랑' 이름·로고를 공식 서비스처럼 쓰면 안 되고, 누여랑 운영팀은 이 서버에 접근하지 않아요.\n\n"
    "위 내용을 읽었고 동의합니다."
)


def http_get(url, timeout=20):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def download(url, dest, progress=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r, open(dest, "wb") as f:
        total = int(r.headers.get("Content-Length") or 0)
        got = 0
        while True:
            chunk = r.read(256 * 1024)
            if not chunk:
                break
            f.write(chunk)
            got += len(chunk)
            if progress and total:
                progress(got * 100 // total)


def fetch_manifest():
    """공식 서버의 manifest.json 을 받아 내장 공개키로 서명을 확인한 내용(dict)을 돌려줌. 틀리면 설치를 중단"""
    try:
        return sigverify.verify_bundle_manifest(json.loads(http_get(f"{BUNDLE_BASE}/manifest.json")))
    except ValueError as e:
        raise RuntimeError(f"{e}. 설치를 중단했어요.") from e


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def safe_extract(zip_path, target):
    root = os.path.realpath(target)
    with zipfile.ZipFile(zip_path) as z:
        for m in z.namelist():
            if not os.path.realpath(os.path.join(root, m)).startswith(root):
                raise RuntimeError("zip 안에 위험한 경로가 있어요")
        z.extractall(root)


def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except OSError:
        return "127.0.0.1"


def port_free(port):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", int(port))) != 0


class Launcher(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"누여랑 사설 서버 v{APP_VERSION}")
        self.geometry("780x820")
        self.minsize(720, 740)
        os.makedirs(BASE, exist_ok=True)
        os.makedirs(LOG_DIR, exist_ok=True)
        self.cfg = dict(DEFAULT_CFG)
        try:
            with open(CFG_FILE, encoding="utf-8") as f:
                self.cfg.update(json.load(f))
        except (OSError, ValueError):
            pass
        self.procs = {}
        self.q = queue.Queue()
        self.busy = False
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.after(200, self.pump)
        self.tick()
        if not self.cfg["agreed"]:
            self.after(300, self.ask_agree)
        elif self.cfg["autostart"] and self.installed():
            self.after(800, lambda: self.run_bg(self.do_start))

    # ── UI ──
    def _build_ui(self):
        self.configure(bg=ui.C["bg"])
        root = tk.Frame(self, bg=ui.C["bg"])
        root.pack(fill="both", expand=True, padx=22, pady=(16, 14))

        # 머리글: 로고 + 제목 + 상태
        head = tk.Frame(root, bg=ui.C["bg"])
        head.pack(fill="x")
        logo = tk.Canvas(head, width=44, height=44, bg=ui.C["bg"], highlightthickness=0)
        ui._rrect(logo, 1, 1, 43, 43, 14, fill=ui.C["yellow"], outline="")
        logo.create_text(22, 22, text="누", font=ui.font(16, "bold"), fill="#2b2410")
        logo.pack(side="left")
        titles = tk.Frame(head, bg=ui.C["bg"])
        titles.pack(side="left", padx=12)
        ui.label(titles, "누여랑 사설 서버", 17, "bold").pack(anchor="w")
        ui.label(titles, f"런처 v{APP_VERSION}", 9, fg=ui.C["sub"]).pack(anchor="w")
        self.chip = ui.Chip(head)
        self.chip.pack(side="right")

        # 안내: 이 런처(Node.js 직접 실행)는 구형 — 새 설치는 Docker Compose 권장
        dep = tk.Frame(root, bg=ui.C["yellow_soft"], padx=12, pady=7)
        dep.pack(fill="x", pady=(10, 0))
        lb = ui.label(dep, "이 런처는 구형(Deprecated)이에요. 새로 시작한다면 Docker Compose를 권해요 — 격리돼 더 안전해요.  자세히 보기 ›", 9,
                      fg=ui.C["ink"], bg=ui.C["yellow_soft"], cursor="hand2", justify="left", anchor="w")
        lb.pack(fill="x")
        for w in (dep, lb):
            w.bind("<Button-1>", lambda _e: webbrowser.open("https://github.com/jh-code-works/nuyeorang-launcher#-시작하기-docker-compose"))

        # 상태 카드: 주소 + 주요 버튼
        card = ui.Card(root, pad=18)
        card.pack(fill="x", pady=(14, 10))
        b = card.body
        self.v_status = tk.StringVar(value="확인 중…")
        self.v_url = tk.StringVar()
        self.lbl_state = ui.label(b, "", 11, "bold", bg=ui.C["card"], textvariable=self.v_status)
        self.lbl_state.pack(anchor="w")
        self.lbl_url = ui.label(b, "", 15, "bold", bg=ui.C["card"], textvariable=self.v_url, fg=ui.C["ink"])
        self.lbl_url.pack(anchor="w", pady=(2, 12))
        btns = tk.Frame(b, bg=ui.C["card"])
        btns.pack(fill="x")
        self.b_start = ui.Pill(btns, "▶  서버 시작", self.click_start, "dark", size=11, padx=24, pady=10)
        self.b_stop = ui.Pill(btns, "■  중지", lambda: self.run_bg(self.do_stop), "outline", size=11, padx=20, pady=10)
        self.b_admin = ui.Pill(btns, "관리자 페이지", self.open_admin, "yellow", size=11, padx=20, pady=10)
        self.b_open = ui.Pill(btns, "내 서버 열기", self.open_url, "outline", size=10)
        self.b_copy = ui.Pill(btns, "초대용 주소 복사", self.copy_url, "outline", size=10)
        for w in (self.b_start, self.b_stop, self.b_admin):
            w.pack(side="left", padx=(0, 8))
        self.b_copy.pack(side="right")
        self.b_open.pack(side="right", padx=(0, 8))

        # 설정 카드
        cfg = ui.Card(root, pad=18)
        cfg.pack(fill="x", pady=(0, 10))
        c = cfg.body
        self.v_mode = tk.StringVar(value=self.cfg["mode"])
        self.v_port = tk.StringVar(value=str(self.cfg["port"]))
        self.v_domain = tk.StringVar(value=self.cfg["domain"])
        self.v_token = tk.StringVar(value=self.cfg["tunnel_token"])
        self.v_signup = tk.BooleanVar(value=self.cfg["allow_signup"])
        self.v_auto = tk.BooleanVar(value=self.cfg["autostart"])
        self.v_tele = tk.BooleanVar(value=self.cfg["telemetry"])
        top = tk.Frame(c, bg=ui.C["card"])
        top.pack(fill="x")
        ui.label(top, "접속 방식", 11, "bold", bg=ui.C["card"]).pack(side="left")
        ui.Segmented(top, [("local", "같은 와이파이만"), ("tunnel", "밖에서도 (Cloudflare)")], self.v_mode, self.toggle, bg=ui.C["card"]).pack(side="right")
        grid = tk.Frame(c, bg=ui.C["card"])
        grid.pack(fill="x", pady=(12, 0))
        grid.columnconfigure(1, weight=1)
        self.e_domain, self.e_token = ui.entry(grid, self.v_domain, 34), ui.entry(grid, self.v_token, 34, show="•")
        ui.label(grid, "내 도메인", 10, fg=ui.C["sub"], bg=ui.C["card"]).grid(row=0, column=0, sticky="w", pady=3)
        self.e_domain.grid(row=0, column=1, sticky="ew", padx=(12, 0), pady=3, ipady=4)
        ui.label(grid, "터널 토큰", 10, fg=ui.C["sub"], bg=ui.C["card"]).grid(row=1, column=0, sticky="w", pady=3)
        self.e_token.grid(row=1, column=1, sticky="ew", padx=(12, 0), pady=3, ipady=4)
        ui.label(grid, "포트", 10, fg=ui.C["sub"], bg=ui.C["card"]).grid(row=2, column=0, sticky="w", pady=3)
        ui.entry(grid, self.v_port, 8).grid(row=2, column=1, sticky="w", padx=(12, 0), pady=3, ipady=4)
        checks = tk.Frame(c, bg=ui.C["card"])
        checks.pack(fill="x", pady=(8, 0))
        ui.check(checks, "누구나 회원가입 허용 (끄면 초대받은 사람만)", self.v_signup, ui.C["card"]).pack(anchor="w")
        ui.check(checks, "Windows 시작 시 자동 실행", self.v_auto, ui.C["card"]).pack(anchor="w")
        ui.check(checks, "익명 설치 통계 보내기 (설치 ID·버전만, 주소·개인정보 없음)", self.v_tele, ui.C["card"]).pack(anchor="w")
        ui.Pill(c, "설정 저장", self.save_cfg, "outline", size=10).pack(anchor="w", pady=(10, 0))
        self.toggle()

        # 도구 줄
        tools = tk.Frame(root, bg=ui.C["bg"])
        tools.pack(fill="x", pady=(0, 10))
        for text, cmd in (("백업(zip)", lambda: self.run_bg(self.do_backup)), ("업데이트", lambda: self.run_bg(self.do_update)),
                          ("서버 파일 직접 선택", self.pick_bundle),
                          ("데이터 폴더", lambda: os.startfile(DATA_DIR if os.path.isdir(DATA_DIR) else BASE))):
            ui.Pill(tools, text, cmd, "ghost", size=10, padx=14, pady=7).pack(side="left", padx=(0, 4))
        ui.Pill(tools, "✉  문의·버그 보내기", self.open_report, "yellow", size=10, padx=16, pady=7).pack(side="right")

        self.bar = ui.Bar(root)
        self.bar.pack(fill="x", pady=(0, 8))

        # 로그 카드 (어두운 둥근 카드)
        logc = ui.Card(root, bg=ui.C["log_bg"], pad=12, border=False)
        logc.pack(fill="both", expand=True)
        self.logbox = tk.Text(logc.body, height=7, state="disabled", font=("Consolas", 9), bg=ui.C["log_bg"], fg=ui.C["log_fg"],
                              relief="flat", highlightthickness=0, wrap="word", insertbackground=ui.C["log_fg"])
        self.logbox.pack(fill="both", expand=True)
        self.logbox.tag_configure("dim", foreground=ui.C["log_dim"])

        # ☕ 선택 후원 — 링크가 있을 때만 맨 아래에 작고 조용하게 한 줄
        links = [(n, u) for n, u in DONATE.items() if u.startswith("https://")]
        if links:
            row = tk.Frame(root, bg=ui.C["bg"])
            row.pack(fill="x", pady=(8, 0))
            ui.label(row, "☕ 누여랑이 도움이 되었다면 개발자에게 커피 한 잔 선물해 보세요 (안 하셔도 괜찮아요)", 9, fg=ui.C["mute"]).pack(side="left")
            for name, url in links:
                lb = ui.label(row, name, 9, fg=ui.C["sub"], cursor="hand2")
                lb.configure(font=("Malgun Gothic", 9, "underline"))
                lb.pack(side="left", padx=(10, 0))
                lb.bind("<Button-1>", lambda _e, u=url: webbrowser.open(u))

    def click_start(self):
        if self.save_cfg(True):
            self.run_bg(self.do_start)

    def toggle(self):
        st = "normal" if self.v_mode.get() == "tunnel" else "disabled"
        self.e_domain.config(state=st)
        self.e_token.config(state=st)

    def open_admin(self):
        webbrowser.open(f"http://localhost:{int(self.cfg['port']) + 1}/")

    # ── 문의·버그 보내기 ──
    def open_report(self):
        ui.open_report_dialog(self, self.send_report, APP_VERSION)

    def send_report(self, kind, message, contact, include_diag, done):
        def work():
            try:
                if not self.cfg.get("report_id"):
                    self.cfg["report_id"] = str(uuid.uuid4())
                    self.write_cfg()
                body = {"id": self.cfg["report_id"], "type": kind, "message": message, "contact": contact,
                        "v": self.app_version() or APP_VERSION, "os": "win32", "node": "launcher " + APP_VERSION}
                if include_diag:
                    body["diagnostics"] = self.diagnostics()
                req = urllib.request.Request(REPORT_URL, data=json.dumps(body).encode(), method="POST",
                                             headers={"Content-Type": "application/json", "User-Agent": UA})
                try:
                    with urllib.request.urlopen(req, timeout=15) as r:
                        ok = r.status in (201, 204)
                    done(ok, "보냈어요. 고맙습니다!" if ok else "지금은 보낼 수 없어요.")
                except urllib.error.HTTPError as e:
                    done(False, "오늘 보낼 수 있는 횟수를 넘었어요. 내일 다시 보내 주세요." if e.code == 429 else "지금은 보낼 수 없어요. 잠시 후 다시 해 주세요.")
            except Exception:  # noqa: BLE001
                done(False, "인터넷에 연결되어 있지 않거나 공식 서버에 닿지 않아요.")
        threading.Thread(target=work, daemon=True).start()

    def diagnostics(self):
        """문의에 붙일 진단 정보: 런처·서버 버전, 최근 서버 로그 (이메일·IP·경로·긴 토큰은 지움)"""
        lines = [f"launcher {APP_VERSION} / server {self.app_version() or '-'} / mode {self.cfg['mode']}"]
        try:
            with open(os.path.join(LOG_DIR, "node.log"), "rb") as f:
                f.seek(0, os.SEEK_END)
                f.seek(max(0, f.tell() - 3000))
                lines += f.read().decode("utf-8", "replace").splitlines()[-25:]
        except OSError:
            pass
        text = "\n".join(lines)
        text = re.sub(r"[\w.+-]+@[\w-]+\.[\w.-]+", "<email>", text)
        text = re.sub(r"\b[A-Za-z0-9_\-]{32,}\b", "<token>", text)
        text = re.sub(r"\b\d{1,3}(?:\.\d{1,3}){3}\b", "<ip>", text)
        text = re.sub(r"[A-Za-z]:[\\/][^\s\"')]+", "<path>", text)
        return text[-5000:]

    # ── 공통 ──
    def log(self, msg):
        self.q.put(("log", f"[{datetime.now():%H:%M:%S}] {msg}"))

    def progress(self, pct):
        self.q.put(("bar", pct))

    def pump(self):
        try:
            while True:
                kind, val = self.q.get_nowait()
                if kind == "log":
                    self.logbox.config(state="normal")
                    self.logbox.insert("end", val + "\n")
                    self.logbox.see("end")
                    self.logbox.config(state="disabled")
                elif kind == "bar":
                    self.bar["value"] = val
                elif kind == "call":
                    val()
        except queue.Empty:
            pass
        self.after(200, self.pump)

    def run_bg(self, fn):
        if self.busy:
            return
        self.busy = True

        def work():
            try:
                fn()
            except Exception as e:  # noqa: BLE001
                self.log(f"오류: {e}")
            finally:
                self.busy = False
                self.progress(0)
                self.q.put(("call", self.refresh))
        threading.Thread(target=work, daemon=True).start()

    def save_cfg(self, quiet=False):
        try:
            port = int(self.v_port.get())
            assert 1024 <= port <= 65535
        except (ValueError, AssertionError):
            messagebox.showerror("포트", "포트는 1024~65535 숫자로 넣어 주세요.")
            return False
        dom = re.sub(r"^https?://|/.*$", "", self.v_domain.get().strip())
        if self.v_mode.get() == "tunnel" and (not dom or not self.v_token.get().strip()):
            messagebox.showerror("Cloudflare Tunnel", "도메인과 터널 토큰을 모두 넣어 주세요. (안내서 참고)")
            return False
        self.cfg.update(port=port, mode=self.v_mode.get(), domain=dom, tunnel_token=self.v_token.get().strip(),
                        allow_signup=self.v_signup.get(), autostart=self.v_auto.get(), telemetry=self.v_tele.get())
        self.v_domain.set(dom)
        self.write_cfg()
        self.set_autostart(self.cfg["autostart"])
        if not quiet:
            self.log("설정을 저장했어요. 서버가 켜져 있으면 중지 후 다시 시작해야 적용돼요.")
        return True

    def write_cfg(self):
        with open(CFG_FILE, "w", encoding="utf-8") as f:
            json.dump(self.cfg, f, ensure_ascii=False, indent=2)

    def ask_agree(self):
        if messagebox.askyesno("이용 안내", NOTICE):
            self.cfg["agreed"] = True
            self.write_cfg()
        else:
            self.destroy()

    def set_autostart(self, on):
        try:
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as k:
                if on:
                    exe = sys.executable if getattr(sys, "frozen", False) else f'"{sys.executable}" "{os.path.abspath(__file__)}"'
                    winreg.SetValueEx(k, RUN_NAME, 0, winreg.REG_SZ, exe)
                else:
                    try:
                        winreg.DeleteValue(k, RUN_NAME)
                    except FileNotFoundError:
                        pass
        except OSError as e:
            self.log(f"자동 실행 설정 실패: {e}")

    # ── 상태 ──
    def installed(self):
        return os.path.isfile(NODE_EXE) and os.path.isfile(os.path.join(APP_DIR, "server", "index.js"))

    def app_version(self):
        try:
            with open(os.path.join(APP_DIR, "package.json"), encoding="utf-8") as f:
                return json.load(f).get("version", "?")
        except (OSError, ValueError):
            return ""

    def running(self):
        p = self.procs.get("node")
        return bool(p and p.poll() is None)

    def public_url(self):
        if self.cfg["mode"] == "tunnel" and self.cfg["domain"]:
            return f"https://{self.cfg['domain']}"
        return f"http://{lan_ip()}:{self.cfg['port']}"

    def refresh(self):
        run = self.running()
        if run:
            self.chip.set(f"실행 중 · 서버 v{self.app_version()}", ui.C["green"])
            self.v_status.set("내 서버 주소")
            self.v_url.set(self.public_url())
        else:
            self.chip.set("꺼져 있음" if self.installed() else "설치 전", ui.C["mute"])
            self.v_status.set("서버가 꺼져 있어요" if self.installed() else "처음이라면 '서버 시작'을 누르세요 — 필요한 것을 자동으로 설치해요")
            self.v_url.set("")
        for btn, on in ((self.b_start, not run), (self.b_stop, run), (self.b_admin, run), (self.b_open, run), (self.b_copy, run)):
            btn.config(state="normal" if on else "disabled")

    def tick(self):
        self.refresh()
        self.after(3000, self.tick)

    def open_url(self):
        webbrowser.open(f"http://localhost:{self.cfg['port']}")

    def copy_url(self):
        self.clipboard_clear()
        self.clipboard_append(self.public_url())
        self.log(f"주소를 복사했어요: {self.public_url()}")

    # ── 설치 ──
    def install_node(self):
        self.log("Node.js 최신 24 LTS 확인 중…")
        sums = http_get(NODE_SHASUMS).decode()
        m = re.search(r"^([0-9a-f]{64})\s+(node-v[\d.]+-win-x64\.zip)$", sums, re.M)
        if not m:
            raise RuntimeError("Node.js 정보를 찾지 못했어요")
        want, name = m.group(1), m.group(2)
        tmp = os.path.join(BASE, name)
        self.log(f"{name} 내려받는 중…")
        download(NODE_DIST + name, tmp, self.progress)
        if sha256(tmp) != want:
            os.remove(tmp)
            raise RuntimeError("Node.js 무결성 검증 실패(SHA-256)")
        stage = os.path.join(BASE, "node.new")
        shutil.rmtree(stage, ignore_errors=True)
        safe_extract(tmp, stage)
        inner = os.path.join(stage, name[:-4])
        shutil.rmtree(NODE_DIR, ignore_errors=True)
        shutil.move(inner, NODE_DIR)
        shutil.rmtree(stage, ignore_errors=True)
        os.remove(tmp)
        self.log("Node.js 설치 완료 (SHA-256 검증 통과)")

    def install_bundle(self, zip_path=None, want_sha=""):
        if not zip_path:
            self.log("누여랑 서버 내려받는 중…")
            manifest = fetch_manifest()  # 공식 서명을 확인한 내용
            zip_path = os.path.join(BASE, "bundle.zip")
            download(f"{BUNDLE_BASE}/{manifest['bundle_file']}", zip_path, self.progress)
            want_sha = manifest["bundle_sha256"]
            self.log("서버 파일 목록의 공식 서명 확인 완료")
        if want_sha and sha256(zip_path) != want_sha.lower():
            if os.path.basename(zip_path) == "bundle.zip":
                os.remove(zip_path)
            raise RuntimeError("서버 파일 무결성 검증 실패(SHA-256)")
        stage, old = APP_DIR + ".new", APP_DIR + ".old"
        shutil.rmtree(stage, ignore_errors=True)
        safe_extract(zip_path, stage)
        if not os.path.isfile(os.path.join(stage, "server", "index.js")):
            shutil.rmtree(stage, ignore_errors=True)
            raise RuntimeError("올바른 누여랑 서버 파일이 아니에요 (server/index.js 없음)")
        shutil.rmtree(old, ignore_errors=True)
        if os.path.isdir(APP_DIR):
            os.rename(APP_DIR, old)
        os.rename(stage, APP_DIR)
        shutil.rmtree(old, ignore_errors=True)
        if want_sha and os.path.basename(zip_path) == "bundle.zip":
            os.remove(zip_path)
        self.log(f"서버 v{self.app_version()} 설치 완료 (data 폴더는 그대로예요)")

    def ensure_installed(self):
        if not os.path.isfile(NODE_EXE):
            self.install_node()
        if not os.path.isfile(os.path.join(APP_DIR, "server", "index.js")):
            self.install_bundle()

    def pick_bundle(self):
        p = filedialog.askopenfilename(title="nuyeorang-server-portable.zip 선택", filetypes=[("zip", "*.zip")])
        if p:
            def job():
                was = self.running()
                self.do_stop()
                self.install_bundle(p)
                if was:
                    self.do_start()
            self.run_bg(job)

    # ── 실행 ──
    def spawn(self, name, cmd, cwd, env):
        logf = open(os.path.join(LOG_DIR, f"{name}.log"), "ab")
        self.procs[name] = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=logf, stderr=subprocess.STDOUT,
                                            creationflags=NO_WINDOW)

    def do_start(self):
        if self.running():
            return
        self.ensure_installed()
        port = self.cfg["port"]
        if not port_free(port):
            raise RuntimeError(f"포트 {port}를 다른 프로그램이 쓰고 있어요. 설정에서 포트를 바꿔 주세요.")
        os.makedirs(DATA_DIR, exist_ok=True)
        tunnel = self.cfg["mode"] == "tunnel"
        env = os.environ.copy()
        env.update(NODE_ENV="production", PORT=str(port), DATA_DIR=DATA_DIR, TZ="Asia/Seoul",
                   PUBLIC_URL=self.public_url() if tunnel else f"http://{lan_ip()}:{port}",
                   ALLOW_SIGNUP="true" if self.cfg["allow_signup"] else "false",
                   TRUST_CF="true" if tunnel else "false",
                   TELEMETRY="on" if self.cfg.get("telemetry", True) else "off",
                   ADMIN_PORT=str(port + 1), NUY_RUNTIME="windows-launcher")
        self.log(f"서버를 시작해요 (포트 {port})…")
        self.spawn("node", [NODE_EXE, "--disable-warning=ExperimentalWarning", "server/index.js"], APP_DIR, env)
        for _ in range(40):
            time.sleep(0.5)
            if self.procs["node"].poll() is not None:
                raise RuntimeError("서버가 바로 꺼졌어요. 로그 폴더의 node.log를 확인해 주세요.")
            try:
                if b"ok" in http_get(f"http://127.0.0.1:{port}/api/health", 2):
                    break
            except OSError:
                continue
        else:
            self.do_stop()
            raise RuntimeError("서버가 20초 안에 응답하지 않았어요 (logs\\node.log 확인)")
        if tunnel:
            if not os.path.isfile(CLOUDFLARED):
                self.log("cloudflared 내려받는 중…")
                download(CLOUDFLARED_URL, CLOUDFLARED, self.progress)
            self.spawn("cloudflared", [CLOUDFLARED, "tunnel", "--no-autoupdate", "run", "--token", self.cfg["tunnel_token"]],
                       BASE, os.environ.copy())
            self.log("Cloudflare Tunnel 연결을 시작했어요.")
        self.log(f"✅ 시작 완료 — 내 PC: http://localhost:{port}  /  접속 주소: {self.public_url()}")
        self.log("처음 가입한 계정이 호스트(관리자)가 돼요.")

    def do_stop(self):
        for name in ("cloudflared", "node"):
            p = self.procs.pop(name, None)
            if p and p.poll() is None:
                p.terminate()
                try:
                    p.wait(8)
                except subprocess.TimeoutExpired:
                    p.kill()
        self.log("서버를 중지했어요.")

    def do_backup(self):
        if not os.path.isdir(DATA_DIR):
            self.log("백업할 data 폴더가 아직 없어요.")
            return
        was = self.running()
        if was:
            self.log("안전한 백업을 위해 잠깐 서버를 멈춰요…")
            self.do_stop()
        out_dir = os.path.join(os.path.expanduser("~"), "Documents")
        out = os.path.join(out_dir, f"누여랑-백업-{datetime.now():%Y%m%d-%H%M%S}.zip")
        with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
            for root, _, files in os.walk(DATA_DIR):
                for fn in files:
                    full = os.path.join(root, fn)
                    z.write(full, os.path.relpath(full, DATA_DIR))
        self.log(f"백업 완료: {out}  (암호화 키 secret.key 포함 — 안전한 곳에 보관하세요)")
        if was:
            self.do_start()

    def node_version(self):
        """설치된 Node.js 버전 (예: 24.11.1). 없으면 ''"""
        try:
            out = subprocess.run([NODE_EXE, "--version"], capture_output=True, text=True, timeout=10, creationflags=NO_WINDOW).stdout
            return out.strip().lstrip("v")
        except (OSError, subprocess.SubprocessError):
            return ""

    def latest_node(self):
        """nodejs.org 의 최신 24 LTS 버전 (예: 24.12.0). 확인 못 하면 ''"""
        try:
            m = re.search(r"node-v([\d.]+)-win-x64\.zip", http_get(NODE_SHASUMS).decode())
            return m.group(1) if m else ""
        except Exception:  # noqa: BLE001
            return ""

    def do_update(self):
        """서버 파일과 Node.js 를 함께 최신으로 (보안 업데이트가 Node.js 쪽에 있을 때도 이 버튼 하나로)"""
        manifest = fetch_manifest()
        cur = self.app_version()
        server_new = manifest.get("app_version") != cur
        have_node, last_node = self.node_version(), self.latest_node()
        node_new = bool(have_node and last_node and tuple(map(int, last_node.split("."))) > tuple(map(int, have_node.split("."))))
        if not server_new and not node_new:
            self.log(f"이미 최신이에요 (서버 v{cur}, Node.js v{have_node}).")
            return
        if server_new:
            self.log(f"새 서버 v{manifest.get('app_version')} 발견 (현재 v{cur or '없음'}).")
        if node_new:
            self.log(f"새 Node.js v{last_node} 발견 (현재 v{have_node}) — 보안 업데이트가 포함될 수 있어요.")
        was = self.running()
        self.do_stop()
        if node_new:
            self.install_node()
        if server_new:
            self.install_bundle()
        if was:
            self.do_start()

    def on_close(self):
        if self.running():
            if not messagebox.askyesno("종료", "서버가 실행 중이에요. 종료하면 서버도 꺼져요.\n종료할까요?"):
                return
            self.do_stop()
        self.destroy()


def enable_dpi():
    """고해상도 화면에서 글자가 흐리지 않게"""
    try:
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:  # noqa: BLE001
        pass


if __name__ == "__main__":
    enable_dpi()
    Launcher().mainloop()
