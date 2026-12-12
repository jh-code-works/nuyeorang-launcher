# 보안 정책

## 취약점·의심 사례 신고

보안 문제를 발견했거나, **공식이 아닌 곳에서 배포되는 변조된 이미지·설정**을 발견했다면 공개 이슈로 올리기 전에 jh.code.works@gmail.com 으로 알려 주세요.

## 공식 배포 확인 방법

- 공식 사설 서버 이미지는 **`ghcr.io/jh-code-works/nuyeorang-private`** 하나예요. `docker-compose.yml`의 `image:` 줄이 이 주소인지 확인하고, 다른 곳에서 받은 이미지·compose로 바꾸지 마세요.
- 서버 코드는 공식 서명(ECDSA P-256)이 붙은 빌드예요. 서명이 어긋난 서버에는 누여랑 앱이 "연결한 서버를 확인해 주세요"라고 알려 줘요.

## Docker가 내려받는 것

| 대상 | 주소 | 확인 방법 |
|---|---|---|
| 사설 서버 Docker 이미지 | ghcr.io/jh-code-works/nuyeorang-private | 이미지 주소가 `docker-compose.yml`에 적힌 것과 같은지 확인 |
| cloudflared (터널 프로필) | cloudflare/cloudflared | Cloudflare 공식 이미지 |
| Caddy (https 프로필) | caddy | 공식 이미지(버전 고정) |
| 공지·보안 권고 | nuyeorang.com/api/private-feed | 공식 서명 확인 후에만 표시 |

서버는 읽기 전용 파일시스템·일반 사용자·권한 제한이 걸린 컨테이너에서 실행돼요(README의 *Docker 기본 보안*).
