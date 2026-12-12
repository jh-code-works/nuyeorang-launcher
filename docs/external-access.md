# 밖에서도 접속하기 — 외부 접속 안내서

사설 서버는 기본적으로 **같은 와이파이(집 안)** 에서만 접속돼요. 여행 중이나 집 밖에서도 쓰려면 아래 방법 중 하나를 고르세요.

> 💡 **어떤 방법이든 서버 PC(또는 NAS)가 켜져 있어야 해요.** 그리고 서버를 인터넷에 열수록 보안 관리의 책임도 커져요 — 맨 아래 [안전 수칙](#-안전-수칙)을 꼭 읽어 주세요.

## 한눈에 고르기

| 방법 | 도메인 | 가족이 따로 설치할 것 | 포트 개방 | 난이도 | 이럴 때 |
|---|---|---|---|---|---|
| **같은 와이파이만** | 필요 없음 | 없음 | 필요 없음 | ★ | 집 안에서만 쓸 때 |
| **Cloudflare Tunnel** | **필요** (내 도메인) | 없음 (주소만 열면 됨) | 필요 없음 | ★★ | 가족·친구가 주소만 열면 되게 하고 싶을 때 (**가장 일반적**) |
| **Tailscale** (VPN) | 필요 없음 | **Tailscale 앱 설치** | 필요 없음 | ★★ | 도메인 없이 안전하게, 소규모 가족끼리 |
| **Tailscale Funnel** | 필요 없음 (`*.ts.net` 주소 제공) | 없음 | 필요 없음 | ★★★ | 도메인 없이 공개 HTTPS 주소가 필요할 때 (대역폭 제한 있음) |
| 포트포워딩 + DDNS | 선택 | 없음 | **필요** | ★★★★ | 공유기를 직접 다룰 줄 알 때 |
| 그 밖의 방법 | — | — | — | — | [아래](#-그-밖의-방법들) 참고 |

**고르는 법 한 줄 요약**
- 가족·친구에게 **"이 주소로 들어와" 한 줄이면 되게** 하고 싶다 → **Cloudflare Tunnel** (도메인 필요, 연 1~2만 원 정도)
- 도메인이 없고 **가족 몇 명**만 쓴다 → **Tailscale**
- 도메인 없이 **주소만 열면 되게** 하고 싶다 → **Tailscale Funnel**

---

## ☁️ Cloudflare Tunnel (Docker `--profile tunnel`, 가장 권장)

공유기 포트를 열지 않고, 내 서버에서 Cloudflare로 **바깥쪽으로 연결**을 만들어 `https://내도메인`으로 접속되게 해요. HTTPS 인증서도 Cloudflare가 처리해 줘요.

### 준비물
- **내 도메인** (예: `example.com`). 없으면 도메인 등록 업체(가비아, 후이즈, Namecheap, Cloudflare Registrar 등)에서 구입하세요. 연 1~2만 원대부터 있어요.
- Cloudflare 계정 (무료)

### 1단계 — 도메인을 Cloudflare에 추가
1. [Cloudflare](https://dash.cloudflare.com)에 가입·로그인 → **도메인 추가(Add a site)** → 무료(Free) 플랜 선택.
2. Cloudflare가 알려 주는 **네임서버 2개**를 도메인 등록 업체의 네임서버 설정에 입력해요. (반영까지 몇 분~몇 시간)
3. Cloudflare에 도메인 상태가 **Active**가 되면 완료.

### 2단계 — 터널 만들고 토큰 받기
1. Cloudflare 대시보드 → **Networking → Tunnels** → **Create a tunnel**.
2. 이름을 정하고(예: `nuyeorang`) **Create Tunnel**.
3. 운영체제를 고르면 **설치 명령**이 나와요. 그 명령 안의 `--token` 뒤에 있는 **아주 긴 문자열(`eyJ...`)이 토큰**이에요. 이 토큰만 복사하세요. (**비밀번호처럼 다뤄 주세요** — 남에게 보여 주지 마세요.)
   - 설치 명령은 직접 실행하지 않아도 돼요. 누여랑 런처가 같은 일을 해 줘요.

### 3단계 — 주소(경로) 연결
1. 같은 터널 화면의 **Routes** 탭 → **Add route → Published application**.
2. **Subdomain**에 `trip`처럼 원하는 이름, **Domain**에 내 도메인을 고르면 `trip.example.com`이 돼요.
3. **Service URL**:
   - Docker(Windows·Linux·NAS): `http://app:3000`
   - (구형) Windows 런처: `http://localhost:3800`
4. **Add route**.

### 4단계 — 누여랑에 넣기
- **Docker(Windows·Linux·NAS)**: `.env`에 `PUBLIC_URL=https://trip.example.com`, `TUNNEL_TOKEN=토큰`, `TRUST_CF=true`, `APP_BIND=127.0.0.1`을 넣고 프로필 `tunnel`로 올려요 (`docker compose --profile tunnel up -d`). `TRUST_CF=true`여야 Cloudflare가 알려 주는 진짜 접속자 IP·나라로 IP 차단이 정상 동작하고, `APP_BIND=127.0.0.1`은 앱 포트를 이 PC 안으로 닫아 터널로만 들어오게 해요(가장 안전).
- **Linux `install.sh`**: 질문에서 2번(밖에서도)을 고르고 도메인·토큰 입력.
- **(구형) Windows 런처**: 접속 방식을 **밖에서도 (Cloudflare)** 로 바꾸고, **내 도메인**과 **터널 토큰**을 넣은 뒤 **설정 저장 → 서버 시작**.

이제 `https://trip.example.com`으로 접속하면 돼요. 가족에게는 이 주소(또는 초대 링크)만 알려 주세요.

### 막혔을 때
| 증상 | 확인 |
|---|---|
| 접속하면 Cloudflare 오류(1033 등) | 서버와 터널이 **켜져 있는지**, 토큰이 맞는지 |
| 502 / 연결 오류 | **Service URL**이 `http://app:3000`(Docker) / `http://localhost:3800`(구형 Windows 런처)로 정확한지 |
| 사진 올리기가 안 돼요 | Cloudflare 무료 플랜은 한 번에 올리는 크기에 제한(약 100MB)이 있어요 |
| 주소가 안 열려요 | 도메인이 Cloudflare에서 **Active**인지, 방금 만들었다면 몇 분 기다리기 |

> ⚠️ **관리자 페이지(`:3801`)는 Cloudflare Tunnel에 연결하지 마세요.** 관리자 페이지는 집 안에서만 쓰는 게 안전해요.

> 참고: Cloudflare 화면 이름은 시간이 지나며 바뀔 수 있어요. 최신 설명은 [Cloudflare 공식 문서](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/get-started/create-remote-tunnel/)를 보세요.

---

## 🔒 Tailscale (도메인 없이, 가족끼리 안전하게)

Tailscale은 **내 기기들끼리만 연결되는 비공개 네트워크(VPN)** 를 만들어 줘요. 서버가 인터넷에 공개되지 않아서 가장 안전한 편이고, 도메인도 필요 없어요. 대신 **접속하는 기기마다 Tailscale 앱을 깔고 로그인**해야 해요.

### 1단계 — 서버에 설치
1. [tailscale.com/download](https://tailscale.com/download)에서 서버 PC용(Windows) 설치 후 구글·MS·GitHub 등으로 로그인.
   - Linux·NAS(호스트에 설치): `curl -fsSL https://tailscale.com/install.sh | sh` 후 `sudo tailscale up`
2. 서버의 Tailscale 주소를 확인해요. 작업표시줄의 Tailscale 아이콘에서 보이는 `100.x.y.z` 주소(또는 `tailscale ip -4` 명령), 또는 기기 이름(MagicDNS, 예: `my-pc`).
3. Tailscale 관리 콘솔에서 서버 기기의 **키 만료(Key expiry)를 끄세요** — 그래야 몇 달 뒤 갑자기 연결이 끊기지 않아요.

### 2단계 — 가족 기기 연결
가족 폰·PC에도 Tailscale 앱을 설치하고 **같은 네트워크(tailnet)** 에 들어와야 해요. 방법은 둘 중 하나예요.
- **초대**: 관리 콘솔 → Users → Invite users 로 가족을 초대 (가족이 자기 계정으로 로그인).
- **기기 공유**: 가족이 자기 Tailscale 계정을 쓰고, 내 서버 기기만 *Share* 로 공유.
  (무료 개인 플랜에는 사용자·기기 수 제한이 있으니 [요금표](https://tailscale.com/pricing)를 확인하세요.)

### 3단계 — 누여랑 앱에서 연결
- 누여랑 앱 → **서버 연결** → 주소에 `http://100.x.y.z:3800` (또는 `http://기기이름:3800`).
- 초대 링크의 주소 기준은 `PUBLIC_URL`이에요. 런처 설정에서 따로 안 바꿔도 접속 자체는 돼요.
- **관리자 페이지**도 Tailscale 주소로 열려요: `http://100.x.y.z:3801` (Tailscale 대역은 "내부망"으로 취급돼요).

### 팁
- 서버 PC가 **절전·최대 절전으로 들어가지 않게** 설정하세요.
- Tailscale이 꺼져 있으면 접속이 안 돼요. 폰에서 Tailscale 앱이 켜져 있는지 먼저 확인하세요.

---

## 🌐 Tailscale Funnel (도메인 없이 공개 주소)

Tailscale의 **Funnel** 기능은 내 서버를 `https://기기이름.tailnet이름.ts.net` 같은 **공개 HTTPS 주소**로 열어 줘요. 가족은 앱 설치 없이 주소만 열면 돼요.

```bash
tailscale funnel --bg 3800
```

- 처음 쓰려면 Tailscale 관리 콘솔에서 **HTTPS 인증서**와 **Funnel**을 허용해야 해요 (명령을 실행하면 안내가 나와요).
- 제한: `*.ts.net` 주소만 쓸 수 있고, **대역폭에 고정된 제한**이 있어요(사진이 많으면 느릴 수 있음).
- 명령 이름과 옵션은 버전에 따라 조금 다를 수 있으니 [Funnel 공식 문서](https://tailscale.com/kb/1223/funnel)를 확인하세요.
- Funnel은 **누구나 주소에 접근**할 수 있어요 → 회원가입은 **초대받은 사람만**(`ALLOW_SIGNUP=false`)으로 두세요.

---

## 🧰 그 밖의 방법들

| 방법 | 설명 | 참고 |
|---|---|---|
| **포트포워딩 + DDNS + HTTPS** | ⚠️ **Windows Docker Desktop에서는 비추천** — 접속자 IP가 모두 내부 주소로 보여 IP 차단이 무력해져요(Linux·NAS는 괜찮아요). 공유기에서 80·443 포트를 서버로 연결하고, DuckDNS·공유기 DDNS 같은 무료 주소로 접속. Caddy 같은 프록시가 HTTPS 처리 | 공유기 설정과 보안 지식이 필요해요. 자세한 순서는 누여랑 공식 카페의 *호스트 서버 구축방법* 게시판(무료 도메인·HTTPS 설명 포함)을 참고하세요 |
| **ZeroTier** | Tailscale과 비슷한 가상 사설망. 접속하는 기기마다 앱 설치 | 구성이 조금 더 수동적이에요 |
| **WireGuard / 공유기 내장 VPN** | 공유기(ipTIME·ASUS 등)나 직접 만든 VPN 서버로 집 네트워크에 접속 | 한 번 설정해 두면 집 안과 똑같이 쓸 수 있어요 |
| **임시 터널 (ngrok · localtunnel · Cloudflare 임시 터널)** | 설정 없이 잠깐 공개 주소를 받는 방법 | 주소가 자주 바뀌어서 **상시 운영에는 비추천**이에요 |
| **Synology·QNAP의 자체 외부 접속** | NAS 제조사가 주는 DDNS·역방향 프록시 | NAS를 쓴다면 가장 익숙한 방법일 수 있어요 |

---

## 🛡️ 안전 수칙

- **관리자 페이지(`:3801`)는 집 안(또는 Tailscale)에서만** 쓰세요. 외부 접속을 켜야 한다면 호스트 비밀번호를 길고 고유하게.
- 외부에 열 땐 **회원가입을 초대받은 사람만**으로 두세요 (기본값).
- 서버를 **자주 업데이트**하세요 (`docker compose pull && docker compose up -d`).
- **포트를 직접 열지 마세요.** 열어야 한다면 80·443만 열고 3800·3801은 절대 열지 마세요. NAS 역방향 프록시를 쓰면 `.env`에 `TRUST_PROXY=172.30.77.1`을 넣고, 관리자 페이지에서 접속 IP가 진짜로 보이는지 확인하세요.
- 데이터 **백업**을 정기적으로, 서버 밖에도 보관하세요.
- 외부에 연 서버의 책임(개인정보 보관·삭제, 보안, 요금·약관)은 **운영자 본인**에게 있어요.

도움이 필요하면 관리자 페이지의 **문의·피드백**으로 알려 주세요.
