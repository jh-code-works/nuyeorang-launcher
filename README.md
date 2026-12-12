<div align="center">

<img src="docs/icon.png" width="96" alt="누여랑">

# 누여랑 사설 서버 런처

**내 컴퓨터·NAS에서 누여랑 서버를 Docker 한 줄로.**
가족·친구와 여행 일정을 함께 계획하고 기록하는 *개인 서버*를 가장 쉽게 만드는 방법이에요.

[![License: PolyForm Strict](https://img.shields.io/badge/license-PolyForm%20Strict%201.0.0-blue)](LICENSE)
![Platform](https://img.shields.io/badge/Windows%20%C2%B7%20Linux%20%C2%B7%20NAS-supported-success)
![Docker Compose](https://img.shields.io/badge/Docker%20Compose-standard-2496ED)

[⬇️ 최신 릴리스 받기](../../releases/latest) · [누여랑 공식 사이트](https://nuyeorang.com)

<img src="docs/launcher.png" width="420" alt="누여랑 사설 서버 런처 화면">

</div>

---

## ✨ 한눈에 보기

사설 서버의 **표준 설치 방법은 Docker Compose**예요. Windows·Linux·NAS가 같은 `docker-compose.yml`로 설치·업데이트·백업해요.

| | |
|---|---|
| 🐳 **Docker Compose (표준)** | 완성된 이미지를 받아 `docker compose up -d` 한 줄. **소스 빌드 필요 없어요.** |
| 🪟 **Windows** | Docker Desktop + Compose. 밖에서는 **Cloudflare Tunnel**을 쓰세요(공유기 포트를 열지 않아요). |
| 🐧 **Ubuntu 등 리눅스** | `install.sh` 한 번 — Docker가 없으면 설치부터 물어보고, 질문 몇 개에 답하면 끝. |
| 🗄️ **Synology·QNAP·Ugreen 등 NAS** | `docker/` 폴더를 올리고 Container Manager 등에서 프로젝트로 만들기. |
| 🔒 **격리해서 안전하게** | 서버는 컨테이너 안에서 **일반 사용자·읽기 전용 파일시스템·권한 상승 금지**로 돌아요. 내 PC의 다른 파일에는 닿지 않아요. |
| 🌐 **밖에서도** | 공유기 포트를 열지 않고 Cloudflare Tunnel로 HTTPS 접속(선택). |

> 🕰️ **Windows 런처(`NuyeorangHostLauncher.exe`, Node.js 직접 실행)는 구형(Deprecated)이에요.** 이미 쓰고 있다면 계속 쓸 수 있지만, 새로 시작한다면 Docker를 권해요. 아래 [구형 Windows 런처](#-구형-windows-런처-deprecated)를 보세요.

## 🧭 관리자 페이지 (따로 분리돼 있어요)

서버를 운영하는 사람만 쓰는 **별도의 관리자 페이지**가 있어요. 일반 앱 주소(`:3800`)와 다른 포트(`:3801`)에서 열려요.

<div align="center">
<img src="docs/admin.png" width="760" alt="누여랑 사설 서버 관리자 페이지">
</div>

- **기본은 집 내부망에서만** — 같은 와이파이·LAN, Tailscale에서만 열려요. 밖에서도 쓰고 싶으면 관리자 페이지의 *접속 설정*에서 직접 켜요.
- **호스트만 로그인** — 가장 먼저 가입한 계정만 들어올 수 있어요.
- **대시보드 · 회원(비밀번호 재설정 코드) · 백업 · 접속 설정 · 보안·소식 · 문의·피드백**
- **보안·소식** — 이 서버가 쓰는 구성 요소(Node.js·OpenSSL·SQLite·Express·Socket.IO·sharp 등)의 **버전을 한눈에** 보고, 누여랑이 알리는 **보안 권고**에 내 서버가 영향받으면 환경(Windows 런처 / Docker·NAS / Linux)에 맞는 **대응 방법**을 보여 줘요. 공지와 새 버전 소식도 여기서 봐요.
- **개발자에게 바로 보내기** — 오류·개선 요청·피드백을 관리자 페이지나 런처의 *문의·버그 보내기* 버튼으로 보낼 수 있어요. 진단 정보(버전·OS·최근 로그)는 이메일·IP·경로를 지워서 보내고, 서버 주소·회원 정보는 보내지 않아요.

## 🚀 시작하기 (Docker Compose)

### 공통 — 한 줄이면 돼요

1. **Docker 설치** — Windows·macOS는 [Docker Desktop](https://www.docker.com/products/docker-desktop/), Linux는 아래 `install.sh`가 대신 설치해 줘요.
2. 이 저장소의 `docker/` 폴더를 받아요(또는 [릴리스](../../releases/latest)·누여랑 호스트 키트).
3. `.env.example`을 복사해 `.env`로 만들어요. **집 안에서만 쓰면 그대로 둬도 돼요.**
4. 그 폴더에서 실행해요.

```bash
docker compose up -d
```

5. `http://서버주소:3800` 으로 접속해 계정을 만들어요. **처음 가입한 계정이 호스트(관리자)** 예요. 관리자 페이지는 **서버가 켜진 컴퓨터에서 `http://localhost:3801`** 로 열어요.

사설 서버 전용 이미지는 `ghcr.io/jh-code-works/nuyeorang-private` 예요(로그인 없이 받을 수 있어요). 여행 기록·사진·암호화 키는 모두 `data` 폴더에 있어요.

### Windows (Docker Desktop)

> ⚠️ **Windows에서는 공유기 포트를 열지 마세요.** Docker Desktop은 직접 들어온 접속을 모두 `172.x.0.1` 같은 내부 주소로 보여 줘서, 포트를 열어 두면 IP·나라 차단과 로그인 실패 잠금이 접속자를 구분하지 못해요. **Cloudflare Tunnel**은 진짜 접속자 IP를 서버에 전달하니 이 문제가 없어요. 집 안(같은 와이파이)에서만 쓰면 터널도 필요 없어요.

```bash
# 집 안에서만
docker compose up -d

# 밖에서도 (.env에 PUBLIC_URL, TUNNEL_TOKEN, TRUST_CF=true, APP_BIND=127.0.0.1)
docker compose --profile tunnel up -d
```

Docker Desktop의 *Start Docker Desktop when you sign in*을 켜 두고 PC 절전을 끄면, 컨테이너(`restart: unless-stopped`)가 PC를 켤 때마다 자동으로 올라와요.

### Ubuntu 등 리눅스

```bash
git clone https://github.com/jh-code-works/nuyeorang-launcher.git
cd nuyeorang-launcher
bash linux/install.sh
```

Docker 설치부터 `.env`·`docker-compose.yml` 만들기, 시작까지 질문 몇 개로 끝나요. 이후 관리: `~/nuyeorang/nuyeorang.sh start | stop | update | backup | logs | status`

### Synology · QNAP · Ugreen 등 NAS

1. `docker/` 폴더를 NAS에 올려요 (예: `/volume1/docker/nuyeorang`).
2. `.env.example`을 복사해 `.env`로 만들고 값을 채워요.
3. Synology는 **Container Manager → 프로젝트 → 생성**, 다른 NAS는 Docker/Portainer의 스택으로 같은 `docker-compose.yml`을 쓰거나 SSH에서 `docker compose up -d`.
4. NAS의 **역방향 프록시**(DSM 등)로 도메인 HTTPS를 쓴다면 `.env`에 `TRUST_PROXY=172.30.77.1`을 넣으세요. 프록시가 알려 주는 접속자 IP를 서버가 믿게 돼요. 설정 뒤 관리자 페이지에서 접속 IP가 진짜로 보이는지 확인하세요.
5. `http://NAS주소:3800` 으로 접속해 계정을 만들어요.

### 업데이트·백업

```bash
docker compose pull && docker compose up -d   # 업데이트 (data 폴더는 그대로예요)
```

백업은 **`data` 폴더와 `.env`** 만 복사하면 돼요. 터널을 쓰면 두 명령 모두에 `--profile tunnel`을 붙이세요.

### 🔐 Docker 기본 보안

- **격리**: 일반 사용자로 실행, 읽기 전용 파일시스템(쓰기는 `data`와 임시 폴더뿐), 모든 특수 권한(capability) 제거, `no-new-privileges`, 프로세스 수·메모리 상한.
- **마운트는 `./data` 하나뿐**이에요.
- **관리자 페이지(`:3801`)는 기본으로 이 컴퓨터에서만** 열려요(`ADMIN_BIND=127.0.0.1`). 같은 와이파이의 다른 기기에서도 열려면 `.env`에서 `ADMIN_BIND=0.0.0.0`.
- **자동 점검·재시작**: `/api/health`로 스스로 상태를 확인하고(healthcheck), 꺼지면 `restart: unless-stopped`로 다시 올라와요.
- **접속자 IP 보존**: 믿는 프록시를 터널·Caddy 컨테이너의 고정 IP로만 좁혀(`TRUST_PROXY`), 헤더를 위조해 내부망·허용 국가인 척할 수 없어요. 터널에서는 `TRUST_CF=true`.

| 접속 방법 | `.env` | IP 판별 |
|---|---|---|
| **Cloudflare Tunnel** (권장) | `TRUST_CF=true`, `--profile tunnel` | Cloudflare가 알려 주는 진짜 IP·나라 |
| NAS 역방향 프록시(DSM 등) | `TRUST_PROXY=172.30.77.1` | 프록시가 알려 주는 진짜 IP |
| 집 안(같은 와이파이)만 | 기본값 | 내부망으로 취급 (밖에서는 못 들어와요) |
| Windows에서 포트 직접 열기 | — | **구분 불가 · 비추천** |

### 🕰️ 구형 Windows 런처 (Deprecated)

Docker 없이 Node.js를 직접 실행하는 `NuyeorangHostLauncher.exe`예요. **새로 시작한다면 위의 Docker를 권해요.** 이미 쓰고 있는 분은 계속 쓸 수 있고, 포트를 직접 열어야 하는 경우의 대안으로도 남겨 뒀어요(Docker Desktop과 달리 접속자 IP가 그대로 보여요). 다만 이 방식은 서버가 내 계정 권한으로 직접 돌아 격리가 없어요.

1. [릴리스](../../releases/latest)에서 `NuyeorangHostLauncher.exe`를 받아 실행해요.
2. 이용 안내를 읽고 동의한 뒤, 접속 방식을 고르고 **▶ 서버 시작**.
3. 처음에는 Node.js와 누여랑 서버를 자동으로 내려받아요(1~2분). 끝나면 **내 서버 열기**, 관리는 **관리자 페이지** 버튼.

> 설치 프로그램이 아니라 **포터블**이에요. 서버와 데이터는 `%LOCALAPPDATA%\NuyeorangHost` 한 폴더에만 생기고, 그 폴더를 지우면 깨끗이 사라져요.

## 🌐 접속 방식

| 방식 | 언제 | 필요한 것 |
|---|---|---|
| **같은 와이파이에서만** | 집 안 가족끼리 쓸 때 (가장 간단) | 없음 |
| **밖에서도 — Cloudflare Tunnel** | 여행 중에도 접속하고 싶을 때 (Docker `--profile tunnel`, 가장 권장) | 내 도메인 + 터널 토큰, 공유기 포트 개방은 필요 없어요 |
| **Tailscale** (VPN) | 도메인 없이 가족끼리 안전하게 | 접속하는 기기에 Tailscale 앱 |
| **Tailscale Funnel · 포트포워딩+DDNS · ZeroTier · 공유기 VPN** | 상황에 따라 | [외부 접속 안내서](docs/external-access.md)에서 비교해 보세요 |

👉 **단계별 설명과 비교표: [밖에서도 접속하기 — 외부 접속 안내서](docs/external-access.md)**

## 🔐 안전성 — 어떻게 믿을 수 있나요?

직접 서버를 켜는 프로그램이라 "이게 안전한가?"가 가장 중요해요. 그래서 이렇게 만들었어요.

- **Docker로 격리**: 서버는 일반 사용자·읽기 전용 파일시스템·권한 제한이 걸린 컨테이너에서만 돌아요(위 [Docker 기본 보안](#-docker-기본-보안)).
- **공식 이미지만**: `docker-compose.yml`에 적힌 `ghcr.io/jh-code-works/nuyeorang-private` 에서만 받아요. 누가 보내 준 다른 이미지 주소로 바꾸지 마세요.

- **소스 전부 공개**: 이 저장소의 `docker/`, `linux/install.sh`, (구형) `windows/launcher.py`·`ui.py`·`sigverify.py`가 설치 도구의 전부예요. 몇백 줄이라 직접 읽어 볼 수 있어요.
- **(구형 Windows 런처) 무엇을, 어디서 받는지 분명해요**

  ```mermaid
  flowchart LR
    L[런처] -->|Node.js| N[nodejs.org<br/>SHA-256 확인]
    L -->|서버 번들 + 서명된 목록| O[nuyeorang.com<br/>공식 서명 + SHA-256 확인]
    L -.->|터널 모드일 때만| C[Cloudflare cloudflared]
  ```

- **(구형 Windows 런처) 서버 파일은 공식 서명을 확인해요**: 서버 번들의 목록(`manifest.json`)에는 공식 서명이 붙어 있고, 런처에 들어 있는 공개키로 확인한 **뒤에만** 설치해요. 서명이 없거나 어긋나면 설치를 멈춰요(`windows/sigverify.py`, 표준 라이브러리만 사용).
- **(구형 Windows 런처) 내가 받은 exe가 이 소스에서 나온 건지 확인할 수 있어요**: 릴리스의 exe는 이 저장소의 GitHub Actions가 소스에서 직접 빌드하고 **빌드 증명(attestation)** 을 붙여요.

  ```powershell
  # SHA-256 확인
  (Get-FileHash .\NuyeorangHostLauncher.exe -Algorithm SHA256).Hash.ToLower()   # 릴리스의 SHA256SUMS.txt와 비교

  # 이 저장소의 워크플로로 빌드된 파일인지 확인 (GitHub CLI 필요)
  gh attestation verify NuyeorangHostLauncher.exe -R jh-code-works/nuyeorang-launcher
  ```

- **정말 마음이 안 놓이면**: 소스를 읽고, 위처럼 해시·증명을 확인한 다음, 별도 PC나 가상 머신에서 먼저 써 보세요.

<details>
<summary><b>Windows가 "알 수 없는 게시자" 경고를 띄워요 (SmartScreen)</b></summary>

코드 서명 인증서가 없는 새 프로그램은 처음에 이런 경고가 떠요. 위의 SHA-256·빌드 증명으로 확인했다면 **추가 정보 → 실행**을 눌러 진행하세요. 확인되지 않은 곳에서 받은 파일은 실행하지 마세요.
</details>

## 💾 데이터와 백업

- 여행 기록·사진·암호화 키가 모두 **`data` 폴더**에 있어요. 이 폴더만 백업하면 돼요 (`data` 폴더 복사 / 리눅스 `nuyeorang.sh backup` / 구형 런처의 **백업(zip)** 버튼).
- `data/secret.key`는 암호화 키예요. 잃어버리면 암호화된 설정을 읽을 수 없으니 **다른 곳에도 보관**하세요. 백업 파일에는 멤버 개인정보가 들어 있어요.

## 📊 익명 설치 통계

몇 개의 사설 서버가 설치됐는지 세기 위해 서버가 하루 한 번 **무작위 설치 ID · 서버 버전 · OS 종류**만 누여랑에 보내요. 서버 주소, 접속자 IP, 회원, 여행 내용은 보내지 않아요. `.env`에 `TELEMETRY=off`로 끌 수 있어요(구형 Windows 런처는 설정의 체크).

## 🔔 공지·보안 알림 받기

관리자 페이지의 *보안·소식*을 위해 서버가 누여랑 공식 서버에서 **서명된 공지·보안 권고 목록**을 1시간마다 내려받아요. **서명이 맞는 것만** 표시하고, 서버 주소·회원 정보 같은 **식별 정보는 보내지 않아요**(목록을 받아 오기만 해요). 끄려면 `NOTICE_FEED=off`로 설정하세요.

## 🧱 이 서버는 무엇으로 돌아가나요?

- **Node.js 서버**예요 (Node.js 24 + Express·Socket.IO)를 **Docker 이미지**로 배포해요. **PHP·Apache·nginx는 쓰지 않아요.**
- 데이터는 Node.js에 내장된 **SQLite 파일 하나**(`data/app.db`)에 저장돼요. 별도 데이터베이스 서버를 설치하지 않아요.
- 그 밖에 사진 처리(sharp), 메일(nodemailer) 같은 라이브러리를 써요. 버전은 관리자 페이지 *보안·소식*에서 볼 수 있어요.
- Docker 이미지는 Node.js·서버를 함께 담고 있어서, **이미지를 받아 다시 올리면** 둘이 같이 최신이 돼요(`docker compose pull && docker compose up -d`). 구형 Windows 런처는 Node.js를 포터블로 받아 쓰고 **업데이트** 버튼이 둘을 함께 올려요.

## 🙏 사용한 오픈소스

이 프로젝트는 훌륭한 오픈소스 위에 만들어졌어요. 만든 분들께 감사드려요.

| | |
|---|---|
| 서버 런타임 | [Node.js](https://github.com/nodejs/node) (MIT) |
| 웹 서버·실시간 | [Express](https://github.com/expressjs/express) (MIT) · [Socket.IO](https://github.com/socketio/socket.io) (MIT) |
| 사진 처리 | [sharp](https://github.com/lovell/sharp) (Apache-2.0, libvips LGPL-3.0+) |
| 그 밖의 라이브러리 | [nodemailer](https://github.com/nodemailer/nodemailer) · [node-postgres](https://github.com/brianc/node-postgres) · [yaml](https://github.com/eemeli/yaml) · [proxy-addr](https://github.com/jshttp/proxy-addr) · [AWS SDK for JS](https://github.com/aws/aws-sdk-js-v3) |
| 터널(선택) | [cloudflared](https://github.com/cloudflare/cloudflared) (Apache-2.0) |
| 런처 빌드 | [PyInstaller](https://github.com/pyinstaller/pyinstaller) · Python · tkinter |
| 글꼴 | [Inter](https://github.com/rsms/inter) (관리자 페이지 숫자, SIL OFL) · [Pretendard](https://github.com/orioncactus/pretendard) (SIL OFL) |

간접 의존성까지의 **전체 목록과 라이선스는 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)** 에 있어요. 화면·지도·글꼴 자료(MapLibre, Leaflet, OpenStreetMap 등)의 표기는 누여랑 앱의 *설정 → 앱 정보 → 오픈소스 라이선스*에서 볼 수 있어요.

## 📜 이용 조건

**비상업적 용도로만** 쓸 수 있어요 — 가족·친구 모임 같은 개인 사용은 괜찮아요.

- ✅ 개인·비상업적 목적으로 이 런처를 쓰는 것
- ❌ 상업적 사용 (유료 서비스, 광고 수익, 호스팅 대행 등)
- ❌ 소스를 고쳐 쓰거나 파생물을 만들거나 다시 배포하는 것

> 라이선스: [PolyForm Strict License 1.0.0](LICENSE). 위 설명은 이해를 돕기 위한 요약이고, 법적 효력은 `LICENSE` 원문에 있어요. 이 저장소를 GitHub에서 보고 포크하는 것은 GitHub 이용약관이 허용하는 범위예요.
> **상업적 사용이 필요하면** jh.code.works@gmail.com 으로 문의해 주세요.

### 운영 책임은 운영자에게 있어요

사설 서버는 **내가 직접 운영하는 서버**예요. 멤버 개인정보의 보관·삭제 대응, 백업과 보안(비밀번호·`secret.key`·도메인·터널), 지도·검색·OCR·메일 같은 **외부 API 키의 관리·요금·약관 준수** 모두 운영자의 책임이에요. 누여랑 운영팀은 이 서버에 접근할 수 없고, 데이터를 복구해 드릴 수 없어요. 서버를 처음 켤 때와 멤버가 가입할 때 같은 내용을 안내하고 동의를 받아요.

운영자가 서버 이용의 대가로 **금전을 요구**한다면 jh.code.works@gmail.com 으로 알려 주세요.

## ❓ 자주 묻는 질문

<details>
<summary>포트가 이미 쓰이고 있다고 나와요</summary>
설정에서 포트를 바꾸세요 (예: 3810). 관리자 페이지는 서버 포트 + 1번을 쓰니, 두 포트가 모두 비어 있어야 해요.
</details>

<details>
<summary>왜 Docker가 표준이 됐나요?</summary>
사설 서버는 보통 내 PC에서 돌아가요. Node.js를 직접 실행하면 서버가 <b>내 계정 권한 그대로</b> 돌아서 만에 하나 취약점이 생기면 PC의 다른 파일에 닿을 수 있어요. Docker는 서버를 <b>격리된 컨테이너</b>(일반 사용자·읽기 전용 파일시스템·권한 제한)에 가두고, 설치·업데이트·백업을 모든 환경에서 같은 명령(<code>docker compose</code>)과 <code>data</code> 폴더 하나로 정리해 줘요.
</details>

<details>
<summary>Windows에서 Docker를 쓰면 IP 차단이 안 된다던데요?</summary>
Docker Desktop(WSL2)은 직접 들어온 접속을 모두 <code>172.x.0.1</code> 같은 내부 주소로 보여 줘요. 그래서 <b>공유기 포트를 직접 열면</b> IP·나라 차단, 로그인 실패 잠금, 관리자 페이지의 <i>내부망 전용</i> 검사가 접속자를 구분하지 못해요. 해결책은 <b>Cloudflare Tunnel</b>이에요. 터널은 진짜 접속자 IP를 서버에 전달하고(<code>TRUST_CF=true</code>), 서버는 터널 컨테이너가 보낸 헤더만 믿어서(<code>TRUST_PROXY</code> 고정) 위조도 막아요. 집 안에서만 쓰면 터널도 필요 없어요. Linux·NAS의 Docker는 접속자 IP가 유지돼요.
</details>

<details>
<summary>예전 Windows 런처는 어떻게 되나요?</summary>
구형(Deprecated)이에요. 이미 쓰고 있다면 계속 쓸 수 있어요. Docker로 옮기려면 <code>data</code> 폴더(<code>%LOCALAPPDATA%\NuyeorangHost\data</code>)를 <code>docker/data</code>로 복사하고 <code>docker compose up -d</code> 하면 돼요. 옮기기 전에 <code>data</code> 폴더를 꼭 백업하세요.
</details>

<details>
<summary>왜 Node.js를 쓰나요?</summary>
누여랑 서버가 처음부터 Node.js(Express + Socket.IO)로 만들어졌어요. 여러 사람이 동시에 일정을 고치는 <b>실시간 기능</b>에 잘 맞고, SQLite가 내장돼 있어 <b>별도 DB 설치가 필요 없고</b>, 가볍게(NAS 메모리 512MB에서도) 돌아가요. Node.js 자체의 보안 업데이트는 Docker 이미지 업데이트로 함께 받고, 관리자 페이지의 <i>보안·소식</i>에서 구성 요소 버전을 확인할 수 있어요.
</details>

<details>
<summary>폰에서 접속이 안 돼요</summary>
같은 와이파이인지, Windows 방화벽에서 "개인 네트워크" 허용을 눌렀는지, 서버 PC의 IP 주소와 포트(<code>http://PC주소:3800</code>)로 접속하는지 확인하세요.
</details>

<details>
<summary>서버가 바로 꺼져요</summary>
Docker는 <code>docker compose logs -f app</code>(리눅스는 <code>nuyeorang.sh logs</code>), 구형 Windows 런처는 <code>%LOCALAPPDATA%\NuyeorangHost\logs\node.log</code>를 확인하세요.
</details>

<details>
<summary>업데이트는 어떻게 하나요?</summary>
모두 <code>docker compose pull && docker compose up -d</code>예요(리눅스는 <code>nuyeorang.sh update</code>, 구형 Windows 런처는 <b>업데이트</b> 버튼). <code>data</code> 폴더는 그대로 유지돼요.
</details>

<details>
<summary>인터넷이 없는 곳에서 설치하고 싶어요</summary>
런처의 <b>서버 파일 직접 선택</b>으로 <code>nuyeorang-server-portable.zip</code>을 고르면 돼요. (직접 고른 파일은 서명 확인 없이 설치되니, 믿을 수 있는 곳에서 받은 파일만 쓰세요.)
</details>

## 🛠️ 소스에서 빌드하기 (구형 Windows 런처)

```powershell
pip install pyinstaller
cd windows
python -m PyInstaller --clean -y --onefile --windowed --name NuyeorangHostLauncher --icon icon.ico launcher.py
```

릴리스 exe는 `.github/workflows/release.yml` 이 같은 방식으로 빌드해요. (파이썬 표준 라이브러리만 쓰고, 외부 패키지는 필요 없어요.)

---

<div align="center">

누여랑 — *누리는 여행, 너랑 함께* · [nuyeorang.com](https://nuyeorang.com)

'누여랑' 이름과 로고는 이 라이선스의 대상이 아니며, 공식 서비스로 오해될 수 있는 방식으로 쓸 수 없어요.

</div>
