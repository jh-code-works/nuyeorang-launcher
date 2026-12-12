# 보안 정책

## 취약점·의심 사례 신고

이 런처에서 보안 문제를 발견했거나, **공식이 아닌 곳에서 배포되는 변조된 exe**를 발견했다면 공개 이슈로 올리기 전에 jh.code.works@gmail.com 으로 알려 주세요.

## 공식 배포 확인 방법

- 공식 exe는 이 저장소의 **Releases**에만 올라가요.
- 릴리스의 `SHA256SUMS.txt`와 받은 파일의 해시를 비교하세요.
- GitHub 빌드 증명으로 소스에서 빌드됐는지 확인할 수 있어요:
  `gh attestation verify NuyeorangHostLauncher.exe -R jh-code-works/nuyeorang-launcher`

## 런처·Docker가 내려받는 것

| 대상 | 주소 | 확인 방법 |
|---|---|---|
| Node.js | nodejs.org | 공식 SHASUMS256.txt의 SHA-256 |
| 서버 번들 | nuyeorang.com/api/private-bundle | manifest의 **공식 서명**(ECDSA P-256, 내장 공개키) + zip SHA-256 |
| cloudflared (터널 모드) | github.com/cloudflare/cloudflared | HTTPS |
| 사설 서버 Docker 이미지 (표준) | ghcr.io/jh-code-works/nuyeorang-private | 이미지 주소가 `docker-compose.yml`에 적힌 것과 같은지 확인. 다른 곳에서 받은 이미지·compose로 바꾸지 마세요 |
