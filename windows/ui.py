"""누여랑 사설 서버 런처 — 화면 부품 (표준 tkinter 만 사용)

따뜻한 크림색 바탕, 둥근 흰 카드, 알약 버튼, 큼직한 글자. launcher.py 가 이 부품으로 화면을 짠다.
"""
import tkinter as tk
import tkinter.font as tkfont

C = {
    "bg": "#f6f1e3", "card": "#fffdf7", "ink": "#1f1e1a", "sub": "#6f6d63", "mute": "#a19f93",
    "line": "#e7e0c8", "field": "#faf6e8", "yellow": "#f7c948", "yellow_soft": "#fff0b8", "orange": "#f59e0b",
    "dark": "#272622", "green": "#3ba776", "red": "#e5484d", "log_bg": "#24231e", "log_fg": "#ebe7d6", "log_dim": "#8f8c7c",
}
FONT = "Malgun Gothic"


def font(size=10, weight="normal"):
    return (FONT, size, weight)


def _rrect(cv, x1, y1, x2, y2, r, **kw):
    r = max(0, min(r, (x2 - x1) / 2, (y2 - y1) / 2))
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return cv.create_polygon(pts, smooth=True, **kw)


class Card(tk.Canvas):
    """둥근 카드. 내용은 self.body 에 넣는다 (높이는 내용에 맞춰 늘어남)"""

    def __init__(self, master, bg=None, radius=22, pad=18, border=True, **kw):
        super().__init__(master, bg=master["bg"], highlightthickness=0, bd=0, **kw)
        self._fill = bg or C["card"]
        self._r, self._pad, self._border = radius, pad, border
        self.body = tk.Frame(self, bg=self._fill)
        self._win = self.create_window(pad, pad, window=self.body, anchor="nw")
        self.bind("<Configure>", self._redraw)
        self.body.bind("<Configure>", self._fit)

    def _fit(self, _e=None):
        self.configure(height=self.body.winfo_reqheight() + 2 * self._pad)

    def _redraw(self, e):
        self.delete("bg")
        _rrect(self, 1, 1, e.width - 1, e.height - 1, self._r, fill=self._fill, outline=C["line"] if self._border else self._fill, tags="bg")
        self.tag_lower("bg")
        self.itemconfigure(self._win, width=e.width - 2 * self._pad)


class Pill(tk.Canvas):
    """알약 버튼. kind: dark | yellow | outline | ghost"""
    KINDS = {
        "dark": (C["dark"], "#3a3934", "#ffffff", C["dark"]),
        "yellow": (C["yellow"], "#fbd56b", "#2b2410", C["yellow"]),
        "outline": (C["card"], C["yellow_soft"], C["ink"], C["line"]),
        "ghost": (C["bg"], "#efe8d2", C["sub"], C["bg"]),
    }

    def __init__(self, master, text, command=None, kind="outline", size=10, padx=18, pady=9, weight="bold", bg=None):
        self._kind, self._text, self._cmd, self._state = kind, text, command, "normal"
        self._f = tkfont.Font(family=FONT, size=size, weight=weight)
        w = self._f.measure(text) + 2 * padx
        h = self._f.metrics("linespace") + 2 * pady
        super().__init__(master, width=w, height=h, bg=bg or master["bg"], highlightthickness=0, bd=0, cursor="hand2")
        self._padx, self._pady, self._hover = padx, pady, False
        self.bind("<Enter>", lambda _e: self._set_hover(True))
        self.bind("<Leave>", lambda _e: self._set_hover(False))
        self.bind("<Button-1>", self._click)
        self._draw()

    def _set_hover(self, v):
        self._hover = v and self._state == "normal"
        self._draw()

    def _click(self, _e):
        if self._state == "normal" and self._cmd:
            self._cmd()

    def _draw(self):
        self.delete("all")
        fill, hov, fg, line = self.KINDS[self._kind]
        if self._state == "disabled":
            fill, fg = (C["line"], C["mute"]) if self._kind in ("dark", "yellow") else (C["bg"], C["mute"])
            line = C["line"]
        w, h = int(self["width"]), int(self["height"])
        _rrect(self, 1, 1, w - 1, h - 1, h / 2, fill=hov if self._hover else fill, outline=line)
        self.create_text(w / 2, h / 2, text=self._text, font=self._f, fill=fg)
        self.configure(cursor="hand2" if self._state == "normal" else "arrow")

    def configure(self, cnf=None, **kw):  # noqa: D102
        if cnf:
            kw.update(cnf)
        redraw = False
        if "state" in kw:
            self._state = kw.pop("state")
            redraw = True
        if "text" in kw:
            self._text = kw.pop("text")
            w = self._f.measure(self._text) + 2 * self._padx
            kw["width"] = w
            redraw = True
        if "command" in kw:
            self._cmd = kw.pop("command")
        if kw:
            super().configure(**kw)
        if redraw:
            self._draw()

    config = configure


class Segmented(tk.Canvas):
    """알약 모양 선택 (옵션 여러 개 중 하나)"""

    def __init__(self, master, options, variable, command=None, size=10, bg=None):
        self._opts, self._var, self._cmd = options, variable, command
        self._f = tkfont.Font(family=FONT, size=size, weight="bold")
        self._ws = [self._f.measure(t) + 36 for _, t in options]
        h = self._f.metrics("linespace") + 18
        super().__init__(master, width=sum(self._ws) + 8, height=h + 8, bg=bg or master["bg"], highlightthickness=0, bd=0, cursor="hand2")
        self._h = h
        self.bind("<Button-1>", self._click)
        variable.trace_add("write", lambda *_: self._draw())
        self._draw()

    def _click(self, e):
        x = 4
        for (val, _), w in zip(self._opts, self._ws):
            if x <= e.x <= x + w:
                self._var.set(val)
                if self._cmd:
                    self._cmd()
                return
            x += w

    def _draw(self):
        self.delete("all")
        W, H = int(self["width"]), int(self["height"])
        _rrect(self, 1, 1, W - 1, H - 1, H / 2, fill=C["line"], outline=C["line"])
        x = 4
        for (val, text), w in zip(self._opts, self._ws):
            on = self._var.get() == val
            if on:
                _rrect(self, x, 4, x + w, 4 + self._h, self._h / 2, fill=C["dark"], outline=C["dark"])
            self.create_text(x + w / 2, H / 2, text=text, font=self._f, fill="#ffffff" if on else C["sub"])
            x += w


class Chip(tk.Canvas):
    """상태 알약: 색 점 + 글자"""

    def __init__(self, master, bg=None):
        self._f = tkfont.Font(family=FONT, size=10, weight="bold")
        super().__init__(master, width=170, height=34, bg=bg or master["bg"], highlightthickness=0, bd=0)
        self.set("확인 중…", C["mute"])

    def set(self, text, color):
        self.delete("all")
        w = self._f.measure(text) + 50
        self.configure(width=w)
        _rrect(self, 1, 1, w - 1, 33, 17, fill=C["card"], outline=C["line"])
        self.create_oval(14, 12, 22, 20, fill=color, outline="")
        self.create_text(32, 17, text=text, font=self._f, fill=C["ink"], anchor="w")


class Bar(tk.Canvas):
    """얇은 진행 막대: bar['value'] = 0..100"""

    def __init__(self, master, bg=None):
        super().__init__(master, height=6, bg=bg or master["bg"], highlightthickness=0, bd=0)
        self._v = 0
        self.bind("<Configure>", lambda _e: self._draw())

    def __setitem__(self, k, v):
        if k == "value":
            self._v = max(0, min(100, v))
            self._draw()
        else:
            super().__setitem__(k, v)

    def _draw(self):
        self.delete("all")
        w = self.winfo_width()
        if self._v > 0:  # 진행 중일 때만 보임 (평소엔 비어 있음)
            _rrect(self, 0, 0, w, 6, 3, fill=C["line"], outline="")
            _rrect(self, 0, 0, max(6, w * self._v / 100), 6, 3, fill=C["yellow"], outline="")


def label(master, text="", size=10, weight="normal", fg=None, bg=None, **kw):
    return tk.Label(master, text=text, font=font(size, weight), fg=fg or C["ink"], bg=bg or master["bg"], **kw)


def entry(master, var, width=28, show=None):
    return tk.Entry(master, textvariable=var, width=width, show=show, font=font(10), relief="flat", bg=C["field"], fg=C["ink"],
                    insertbackground=C["ink"], highlightthickness=1, highlightbackground=C["line"], highlightcolor=C["orange"],
                    disabledbackground=C["bg"], disabledforeground=C["mute"])


def check(master, text, var, bg=None):
    return tk.Checkbutton(master, text=text, variable=var, font=font(10), fg=C["ink"], bg=bg or master["bg"], activebackground=bg or master["bg"],
                          selectcolor=C["card"], anchor="w", bd=0, highlightthickness=0, cursor="hand2")


def open_report_dialog(parent, send, version):
    """문의·버그·개선 요청 창. send(type, message, contact, include_diag, done) 가 백그라운드에서 보내고 done(ok, msg)를 부른다"""
    win = tk.Toplevel(parent)
    win.title("개발자에게 문의·버그 보내기")
    win.configure(bg=C["bg"])
    win.geometry("560x560")
    win.transient(parent)
    types = [("bug", "오류·버그"), ("idea", "개선 요청"), ("feedback", "피드백"), ("question", "문의")]
    tvar, dvar, cvar = tk.StringVar(value="bug"), tk.BooleanVar(value=True), tk.StringVar()
    pad = {"padx": 20}
    label(win, "개발자에게 보내기", 16, "bold").pack(anchor="w", pady=(18, 2), **pad)
    label(win, "오류나 불편한 점, 바라는 점을 편하게 적어 주세요.", 10, fg=C["sub"]).pack(anchor="w", **pad)
    seg = Segmented(win, types, tvar)
    seg.pack(anchor="w", pady=(12, 8), **pad)
    card = Card(win, radius=18, pad=10)
    card.pack(fill="x", **pad)
    msg = tk.Text(card.body, height=9, font=font(10), relief="flat", bg=C["card"], fg=C["ink"], wrap="word", insertbackground=C["ink"], highlightthickness=0)
    msg.pack(fill="x")
    label(win, "답장 받을 연락처 (선택)", 10, "bold").pack(anchor="w", pady=(12, 4), **pad)
    entry(win, cvar, width=50).pack(fill="x", **pad)
    check(win, "진단 정보도 함께 보내기 (버전·OS·최근 로그, 이메일·IP·경로는 지워서)", dvar).pack(anchor="w", pady=(12, 0), **pad)
    status = label(win, "서버 주소·회원 정보는 보내지 않아요.", 9, fg=C["sub"])
    status.pack(anchor="w", pady=(6, 0), **pad)
    row = tk.Frame(win, bg=C["bg"])
    row.pack(fill="x", pady=14, **pad)

    def done(ok, text):
        def apply():
            status.config(text=text, fg=C["green"] if ok else C["red"])
            send_btn.config(state="normal")
            if ok:
                msg.delete("1.0", "end")
        win.after(0, apply)

    def go():
        body = msg.get("1.0", "end").strip()
        if len(body) < 5:
            status.config(text="내용을 5자 이상 적어 주세요.", fg=C["red"])
            return
        send_btn.config(state="disabled")
        status.config(text="보내는 중…", fg=C["sub"])
        send(tvar.get(), body, cvar.get().strip(), dvar.get(), done)

    send_btn = Pill(row, "보내기", go, "dark")
    send_btn.pack(side="left")
    Pill(row, "닫기", win.destroy, "ghost").pack(side="left", padx=8)
    label(row, f"런처 v{version}", 9, fg=C["mute"]).pack(side="right")
    return win
