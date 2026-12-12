#!/usr/bin/env bash
# 누여랑 사설 서버 설치 (Ubuntu/Debian 등 Docker가 되는 리눅스)
#   실행:  bash install.sh          (처음 설치)
#   이후:  ~/nuyeorang/nuyeorang.sh start|stop|update|backup|logs|status
set -euo pipefail

DIR="${NUYEORANG_DIR:-$HOME/nuyeorang}"
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMPOSE_SRC="$SRC/../docker/docker-compose.yml"
say() { printf '\n\033[1m%s\033[0m\n' "$*"; }
# 입력: 터미널(curl | bash 로 실행해도 동작). 자동 시험은 NUY_STDIN=1 로 표준입력 사용
IN=/dev/tty; [ -n "${NUY_STDIN:-}" ] && IN=/dev/stdin
ask() { local p="$1" d="${2:-}" a=""; printf '%s' "$p${d:+ [$d]}: " >&2; read -r a <"$IN" || true; echo "${a:-$d}"; }

cat <<'NOTICE'
누여랑 사설 서버 이용 안내
 • 비상업적 용도(가족·친구 모임 등 개인 사용)로만 쓸 수 있어요 (PolyForm Noncommercial 1.0.0).
   유료 서비스, 광고 수익, 호스팅 대행 같은 상업적 사용은 금지예요.
   상업적 사용이 필요하면 jh.code.works@gmail.com 으로 문의해 주세요.
 • 서버 운영에 관한 모든 책임은 개인 운영자인 나에게 있어요.
   - 멤버의 개인정보·사진·문서 보관과 삭제 요청 대응
   - 데이터 손실·유출·장애, 백업과 보안(비밀번호·secret.key·도메인·터널 관리)
   - 지도·검색·OCR·메일 등 외부 API 키의 발급·관리, 사용 요금, 각 서비스 약관 준수
 • 서버는 하루 한 번 익명 설치 통계(무작위 설치 ID·버전·OS 종류)만 누여랑에 보내요.
   서버 주소·접속자·회원·여행 내용은 보내지 않아요. 끄려면 ~/nuyeorang/.env 에서 TELEMETRY=off
 • '누여랑' 이름·로고를 공식 서비스처럼 쓰면 안 되고, 누여랑 운영팀은 이 서버에 접근하지 않아요.
NOTICE
[ "$(ask '위 내용에 동의하면 yes 를 입력하세요' no)" = "yes" ] || { echo "중단했어요."; exit 1; }

# 1) Docker 확인 (없으면 공식 설치 스크립트)
if ! command -v docker >/dev/null 2>&1; then
  say "Docker가 없어요. 공식 설치 스크립트(get.docker.com)로 설치할까요?"
  [ "$(ask 'yes 입력 시 설치' no)" = "yes" ] || { echo "Docker가 필요해요. https://docs.docker.com/engine/install/"; exit 1; }
  curl -fsSL https://get.docker.com | sudo sh
  sudo usermod -aG docker "$USER" || true
fi
DOCKER="docker"; docker info >/dev/null 2>&1 || DOCKER="sudo docker"
$DOCKER compose version >/dev/null 2>&1 || { echo "docker compose 플러그인이 필요해요."; exit 1; }

# 2) 질문 3개
say "접속 방식을 고르세요"
echo "  1) 같은 와이파이에서만 (가장 간단)"
echo "  2) 밖에서도 — Cloudflare Tunnel (포트 개방 불필요, 도메인 필요)"
MODE="$(ask '번호' 1)"
PORT="$(ask '접속 포트' 3800)"
SIGNUP="$(ask '누구나 가입 허용? (초대받은 사람만이면 false)' false)"
IP="$(hostname -I 2>/dev/null | awk '{print $1}')"; IP="${IP:-localhost}"
TOKEN=""; TRUST=false; PUBLIC="http://$IP:$PORT"
APP_BIND=0.0.0.0     # 같은 와이파이의 폰·PC 가 접속할 수 있게
ADMIN_BIND=127.0.0.1 # 관리자 페이지는 기본으로 이 서버 컴퓨터에서만
if [ "$(ask '관리자 페이지를 같은 와이파이의 다른 기기에서도 열까요? (보안상 기본은 이 컴퓨터만: no)' no)" = "yes" ]; then ADMIN_BIND=0.0.0.0; fi
if [ "$MODE" = "2" ]; then
  DOMAIN="$(ask '내 도메인 (예: trip.example.com)')"
  TOKEN="$(ask 'Cloudflare 터널 토큰')"
  [ -n "$DOMAIN" ] && [ -n "$TOKEN" ] || { echo "도메인과 토큰이 필요해요."; exit 1; }
  PUBLIC="https://$DOMAIN"; TRUST=true
  APP_BIND=127.0.0.1   # 터널로만 들어오게: 앱 포트를 이 컴퓨터 안으로 닫아 접속자 IP 를 터널이 알려 주는 값으로만 판단 (해외·IP 차단 정상 동작)
fi

# 3) 파일 만들기 (docker/ 의 표준 구성: 일반 사용자 실행·권한 최소화·읽기 전용·신뢰 프록시 고정)
mkdir -p "$DIR/data"
cp "$COMPOSE_SRC" "$DIR/docker-compose.yml"
[ -f "$SRC/../docker/Caddyfile" ] && cp "$SRC/../docker/Caddyfile" "$DIR/Caddyfile"
umask 077
cat > "$DIR/.env" <<ENV
APP_PORT=$PORT
APP_BIND=$APP_BIND
ADMIN_PORT=3801
ADMIN_BIND=$ADMIN_BIND
PUBLIC_URL=$PUBLIC
ALLOW_SIGNUP=$SIGNUP
TRUST_CF=$TRUST
TELEMETRY=on
NOTICE_FEED=on
TUNNEL_TOKEN=$TOKEN
ENV
PROFILE=""; [ "$MODE" = "2" ] && PROFILE="--profile tunnel"
cat > "$DIR/nuyeorang.sh" <<CTL
#!/usr/bin/env bash
cd "\$(dirname "\$0")"
D="$DOCKER"; P="$PROFILE"
case "\${1:-status}" in
  start)   \$D compose \$P up -d ;;
  stop)    \$D compose \$P down ;;
  update)  \$D compose \$P pull && \$D compose \$P up -d && \$D image prune -f ;;
  backup)  \$D compose \$P stop app; f="\$HOME/nuyeorang-backup-\$(date +%Y%m%d-%H%M%S).tar.gz"; tar czf "\$f" data; chmod 600 "\$f"; \$D compose \$P start app; echo "백업: \$f (secret.key 포함, 안전하게 보관)" ;;
  logs)    \$D compose logs -f --tail 100 ;;
  status)  \$D compose ps ;;
  *) echo "사용법: \$0 start|stop|update|backup|logs|status" ;;
esac
CTL
chmod +x "$DIR/nuyeorang.sh"

# 4) 시작
say "서버를 내려받아 시작해요…"
(cd "$DIR" && $DOCKER compose $PROFILE pull && $DOCKER compose $PROFILE up -d)
for _ in $(seq 1 30); do
  curl -fsS "http://127.0.0.1:$PORT/api/health" >/dev/null 2>&1 && break; sleep 1
done
say "✅ 완료"
if [ "$ADMIN_BIND" = "0.0.0.0" ]; then echo "관리자 페이지(집 내부망): http://$IP:3801"; else echo "관리자 페이지(이 컴퓨터에서만): http://localhost:3801"; fi
echo "접속 주소: $PUBLIC   (이 컴퓨터에서는 http://localhost:$PORT)"
echo "처음 가입한 계정이 호스트(관리자)가 돼요."
echo "관리: $DIR/nuyeorang.sh start|stop|update|backup|logs|status"
