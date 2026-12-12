# 제3자 오픈소스 출처 (Third-party notices)

누여랑 사설 서버와 런처는 아래의 오픈소스 소프트웨어·글꼴·자료를 사용해요. 만든 분들께 감사드려요. 각 항목은 **각자의 라이선스**를 따르고, 이 저장소의 [LICENSE](LICENSE)(PolyForm Strict)는 아래 항목에 적용되지 않아요.
화면 쪽 라이브러리·지도 자료·글꼴의 전문은 누여랑 앱의 *설정 → 앱 정보 → 오픈소스 라이선스*(`public/licenses.html`)에 있어요.

> 이 파일은 `scripts/gen-third-party-notices.mjs`가 서버 `package-lock.json`에서 만들어요 (누여랑 서버 v3.12.0 기준).

## 1. 런처 (이 저장소)

| 구성 요소 | 라이선스 | 어떻게 쓰나 | 출처 |
|---|---|---|---|
| Python · tkinter (Tcl/Tk) | PSF-2.0 · Tcl/Tk(BSD 계열) | 런처 화면과 로직 (exe 안에 포함) | https://www.python.org · https://www.tcl.tk |
| PyInstaller | GPL-2.0-or-later (부트로더 예외 조항) | Windows exe 만들기 — 예외 조항으로 만든 exe는 다른 라이선스로 배포 가능 | https://github.com/pyinstaller/pyinstaller |
| Node.js | MIT (+ OpenSSL Apache-2.0, V8 BSD-3-Clause 등 내장 구성 요소) | **서버를 실행하는 런타임** — 런처가 nodejs.org에서 내려받아 씀 (포함하지 않음) | https://github.com/nodejs/node · https://nodejs.org |
| cloudflared | Apache-2.0 | 터널 모드에서만 — Cloudflare 릴리스에서 내려받아 씀 (포함하지 않음) | https://github.com/cloudflare/cloudflared |
| Inter (숫자 글꼴) | SIL OFL 1.1 | 사설 서버 관리자 페이지의 숫자 (서버 번들에 포함) | https://github.com/rsms/inter · https://github.com/fontsource/font-files |
| Pretendard (글꼴) | SIL OFL 1.1 | 공식 서버 운영자 대시보드 (CDN) | https://github.com/orioncactus/pretendard |
| Tailscale · Cloudflare Tunnel | (각 서비스 약관) | 외부 접속 안내서에서 설명만 함 — 코드는 포함하지 않음 | https://tailscale.com · https://developers.cloudflare.com |

## 2. 서버 번들에 들어 있는 라이브러리 (직접 사용)

| 패키지 | 버전 | 라이선스 | 출처 |
|---|---|---|---|
| [@aws-sdk/client-s3](https://github.com/aws/aws-sdk-js-v3) | 3.1187.0 | Apache-2.0 | https://github.com/aws/aws-sdk-js-v3 |
| [@aws-sdk/s3-request-presigner](https://github.com/aws/aws-sdk-js-v3) | 3.1187.0 | Apache-2.0 | https://github.com/aws/aws-sdk-js-v3 |
| [express](https://github.com/expressjs/express) | 5.3.0 | MIT | https://github.com/expressjs/express |
| [leaflet](https://github.com/Leaflet/Leaflet) | 1.9.4 | BSD-2-Clause | https://github.com/Leaflet/Leaflet |
| [nodemailer](https://github.com/nodemailer/nodemailer) | 10.6.4 | MIT-0 | https://github.com/nodemailer/nodemailer |
| [pg](https://github.com/brianc/node-postgres) | 8.23.1 | MIT | https://github.com/brianc/node-postgres |
| [proxy-addr](https://github.com/jshttp/proxy-addr) | 2.0.8 | MIT | https://github.com/jshttp/proxy-addr |
| [sharp](https://github.com/lovell/sharp) | 0.34.5 | Apache-2.0 | https://github.com/lovell/sharp |
| [socket.io](https://github.com/socketio/socket.io) | 4.8.4 | MIT | https://github.com/socketio/socket.io |
| [sortablejs](https://github.com/SortableJS/Sortable) | 1.15.7 | MIT | https://github.com/SortableJS/Sortable |
| [yaml](https://github.com/eemeli/yaml) | 2.9.1 | ISC | https://github.com/eemeli/yaml |

- **sharp**의 미리 빌드된 바이너리에는 **libvips**(LGPL-3.0-or-later)가 들어 있어요. 이 구성 요소는 LGPL 조건을 따라요 (https://github.com/lovell/sharp-libvips).
- 서버에는 이 밖에 **Node.js 내장 SQLite**(공개 도메인)를 데이터 저장에 써요.

## 3. 간접 의존성까지 전부 (136개)

라이선스별 개수: MIT 96 · Apache-2.0 27 · ISC 8 · Apache-2.0 AND LGPL-3.0-or-later 1 · BSD-2-Clause 1 · MIT-0 1 · BSD-3-Clause 1 · 0BSD 1

<details>
<summary>전체 목록 펼치기</summary>

| 패키지 | 버전 | 라이선스 |
|---|---|---|
| [@aws-sdk/checksums](https://github.com/aws/aws-sdk-js-v3) | 3.1002.8 | Apache-2.0 |
| [@aws-sdk/client-s3](https://github.com/aws/aws-sdk-js-v3) | 3.1187.0 | Apache-2.0 |
| [@aws-sdk/core](https://github.com/aws/aws-sdk-js-v3) | 3.981.3 | Apache-2.0 |
| [@aws-sdk/credential-provider-env](https://github.com/aws/aws-sdk-js-v3) | 3.972.87 | Apache-2.0 |
| [@aws-sdk/credential-provider-http](https://github.com/aws/aws-sdk-js-v3) | 3.972.90 | Apache-2.0 |
| [@aws-sdk/credential-provider-ini](https://github.com/aws/aws-sdk-js-v3) | 3.973.34 | Apache-2.0 |
| [@aws-sdk/credential-provider-login](https://github.com/aws/aws-sdk-js-v3) | 3.972.95 | Apache-2.0 |
| [@aws-sdk/credential-provider-node](https://github.com/aws/aws-sdk-js-v3) | 3.972.101 | Apache-2.0 |
| [@aws-sdk/credential-provider-process](https://github.com/aws/aws-sdk-js-v3) | 3.972.87 | Apache-2.0 |
| [@aws-sdk/credential-provider-sso](https://github.com/aws/aws-sdk-js-v3) | 3.973.31 | Apache-2.0 |
| [@aws-sdk/credential-provider-web-identity](https://github.com/aws/aws-sdk-js-v3) | 3.972.93 | Apache-2.0 |
| [@aws-sdk/middleware-sdk-s3](https://github.com/aws/aws-sdk-js-v3) | 3.972.93 | Apache-2.0 |
| [@aws-sdk/nested-clients](https://github.com/aws/aws-sdk-js-v3) | 3.998.6 | Apache-2.0 |
| [@aws-sdk/s3-request-presigner](https://github.com/aws/aws-sdk-js-v3) | 3.1187.0 | Apache-2.0 |
| [@aws-sdk/signature-v4-multi-region](https://github.com/aws/aws-sdk-js-v3) | 3.996.53 | Apache-2.0 |
| [@aws-sdk/token-providers](https://github.com/aws/aws-sdk-js-v3) | 3.1185.0 | Apache-2.0 |
| [@aws-sdk/types](https://github.com/aws/aws-sdk-js-v3) | 3.975.2 | Apache-2.0 |
| [@aws-sdk/xml-builder](https://github.com/aws/aws-sdk-js-v3) | 3.972.44 | Apache-2.0 |
| [@aws/lambda-invoke-store](https://github.com/awslabs/aws-lambda-invoke-store) | 0.3.0 | Apache-2.0 |
| [@img/colour](https://github.com/lovell/colour) | 1.1.0 | MIT |
| [@img/sharp-win32-x64](https://github.com/lovell/sharp) | 0.34.5 | Apache-2.0 AND LGPL-3.0-or-later |
| [@smithy/core](https://github.com/smithy-lang/smithy-typescript) | 3.42.0 | Apache-2.0 |
| [@smithy/credential-provider-imds](https://github.com/smithy-lang/smithy-typescript) | 4.6.0 | Apache-2.0 |
| [@smithy/fetch-http-handler](https://github.com/smithy-lang/smithy-typescript) | 5.8.1 | Apache-2.0 |
| [@smithy/node-http-handler](https://github.com/smithy-lang/smithy-typescript) | 4.14.2 | Apache-2.0 |
| [@smithy/signature-v4](https://github.com/smithy-lang/smithy-typescript) | 5.7.6 | Apache-2.0 |
| [@smithy/types](https://github.com/smithy-lang/smithy-typescript) | 4.21.0 | Apache-2.0 |
| [@socket.io/component-emitter](https://github.com/socketio/emitter) | 3.1.2 | MIT |
| [@types/cors](https://github.com/DefinitelyTyped/DefinitelyTyped) | 2.8.19 | MIT |
| [@types/node](https://github.com/DefinitelyTyped/DefinitelyTyped) | 26.6.5 | MIT |
| [@types/ws](https://github.com/DefinitelyTyped/DefinitelyTyped) | 8.18.2 | MIT |
| [accepts](https://github.com/jshttp/accepts) | 2.0.0 | MIT |
| [accepts](https://github.com/jshttp/accepts) | 1.3.8 | MIT |
| [accepts](https://github.com/jshttp/accepts) | 1.3.8 | MIT |
| [body-parser](https://github.com/expressjs/body-parser) | 2.4.0 | MIT |
| [bowser](https://github.com/bowser-js/bowser) | 2.15.1 | MIT |
| [bytes](https://github.com/visionmedia/bytes.js) | 3.1.2 | MIT |
| [call-bind-apply-helpers](https://github.com/ljharb/call-bind-apply-helpers) | 1.0.2 | MIT |
| [call-bound](https://github.com/ljharb/call-bound) | 1.0.4 | MIT |
| [content-disposition](https://github.com/jshttp/content-disposition) | 2.0.1 | MIT |
| [content-type](https://github.com/jshttp/content-type) | 2.1.0 | MIT |
| [cookie](https://github.com/jshttp/cookie) | 0.7.2 | MIT |
| [cookie-signature](https://github.com/visionmedia/node-cookie-signature) | 1.2.2 | MIT |
| [cors](https://github.com/expressjs/cors) | 2.8.6 | MIT |
| [debug](https://github.com/debug-js/debug) | 4.4.3 | MIT |
| [depd](https://github.com/dougwilson/nodejs-depd) | 2.0.0 | MIT |
| [detect-libc](https://github.com/lovell/detect-libc) | 2.1.2 | Apache-2.0 |
| [dunder-proto](https://github.com/es-shims/dunder-proto) | 1.0.1 | MIT |
| [ee-first](https://github.com/jonathanong/ee-first) | 1.1.1 | MIT |
| [encodeurl](https://github.com/pillarjs/encodeurl) | 2.0.0 | MIT |
| [engine.io](https://github.com/socketio/socket.io) | 6.6.13 | MIT |
| [engine.io-parser](https://github.com/socketio/socket.io) | 5.2.3 | MIT |
| [es-define-property](https://github.com/ljharb/es-define-property) | 1.0.1 | MIT |
| [es-errors](https://github.com/ljharb/es-errors) | 1.3.0 | MIT |
| [es-object-atoms](https://github.com/ljharb/es-object-atoms) | 1.1.2 | MIT |
| [escape-html](https://github.com/component/escape-html) | 1.0.3 | MIT |
| [etag](https://github.com/jshttp/etag) | 1.8.1 | MIT |
| [express](https://github.com/expressjs/express) | 5.3.0 | MIT |
| [finalhandler](https://github.com/pillarjs/finalhandler) | 2.1.1 | MIT |
| [forwarded](https://github.com/jshttp/forwarded) | 0.2.0 | MIT |
| [fresh](https://github.com/jshttp/fresh) | 2.0.0 | MIT |
| [function-bind](https://github.com/Raynos/function-bind) | 1.1.2 | MIT |
| [get-intrinsic](https://github.com/ljharb/get-intrinsic) | 1.3.0 | MIT |
| [get-proto](https://github.com/ljharb/get-proto) | 1.0.1 | MIT |
| [gopd](https://github.com/ljharb/gopd) | 1.2.0 | MIT |
| [has-symbols](https://github.com/inspect-js/has-symbols) | 1.1.0 | MIT |
| [hasown](https://github.com/inspect-js/hasOwn) | 2.0.4 | MIT |
| [http-errors](https://github.com/jshttp/http-errors) | 2.0.1 | MIT |
| [iconv-lite](https://github.com/pillarjs/iconv-lite) | 0.7.3 | MIT |
| [inherits](https://github.com/isaacs/inherits) | 2.0.4 | ISC |
| [ipaddr.js](https://github.com/whitequark/ipaddr.js) | 1.9.1 | MIT |
| [is-promise](https://github.com/then/is-promise) | 4.0.0 | MIT |
| [leaflet](https://github.com/Leaflet/Leaflet) | 1.9.4 | BSD-2-Clause |
| [math-intrinsics](https://github.com/es-shims/math-intrinsics) | 1.1.0 | MIT |
| [media-typer](https://github.com/jshttp/media-typer) | 1.1.1 | MIT |
| [merge-descriptors](https://github.com/sindresorhus/merge-descriptors) | 2.0.0 | MIT |
| [mime-db](https://github.com/jshttp/mime-db) | 1.52.0 | MIT |
| [mime-db](https://github.com/jshttp/mime-db) | 1.54.0 | MIT |
| [mime-db](https://github.com/jshttp/mime-db) | 1.52.0 | MIT |
| [mime-types](https://github.com/jshttp/mime-types) | 2.1.35 | MIT |
| [mime-types](https://github.com/jshttp/mime-types) | 3.0.2 | MIT |
| [mime-types](https://github.com/jshttp/mime-types) | 2.1.35 | MIT |
| [ms](https://github.com/vercel/ms) | 2.1.3 | MIT |
| [negotiator](https://github.com/jshttp/negotiator) | 0.6.3 | MIT |
| [negotiator](https://github.com/jshttp/negotiator) | 1.1.0 | MIT |
| [negotiator](https://github.com/jshttp/negotiator) | 0.6.3 | MIT |
| [nodemailer](https://github.com/nodemailer/nodemailer) | 10.6.4 | MIT-0 |
| [object-assign](https://github.com/sindresorhus/object-assign) | 4.1.1 | MIT |
| [object-inspect](https://github.com/inspect-js/object-inspect) | 1.13.4 | MIT |
| [on-finished](https://github.com/jshttp/on-finished) | 2.4.1 | MIT |
| [once](https://github.com/isaacs/once) | 1.4.0 | ISC |
| [parseurl](https://github.com/pillarjs/parseurl) | 1.3.3 | MIT |
| [path-to-regexp](https://github.com/pillarjs/path-to-regexp) | 8.4.2 | MIT |
| [pg](https://github.com/brianc/node-postgres) | 8.23.1 | MIT |
| [pg-cloudflare](https://github.com/brianc/node-postgres) | 1.4.1 | MIT |
| [pg-connection-string](https://github.com/brianc/node-postgres) | 2.14.1 | MIT |
| [pg-int8](https://github.com/charmander/pg-int8) | 1.0.1 | ISC |
| [pg-pool](https://github.com/brianc/node-postgres) | 3.14.0 | MIT |
| [pg-protocol](https://github.com/brianc/node-postgres) | 1.16.1 | MIT |
| [pg-types](https://github.com/brianc/node-pg-types) | 2.2.0 | MIT |
| [pgpass](https://github.com/hoegaarden/pgpass) | 1.0.5 | MIT |
| [postgres-array](https://github.com/bendrucker/postgres-array) | 2.0.0 | MIT |
| [postgres-bytea](https://github.com/bendrucker/postgres-bytea) | 1.0.1 | MIT |
| [postgres-date](https://github.com/bendrucker/postgres-date) | 1.0.7 | MIT |
| [postgres-interval](https://github.com/bendrucker/postgres-interval) | 1.2.0 | MIT |
| [proxy-addr](https://github.com/jshttp/proxy-addr) | 2.0.8 | MIT |
| [qs](https://github.com/ljharb/qs) | 6.16.1 | BSD-3-Clause |
| [range-parser](https://github.com/jshttp/range-parser) | 1.3.0 | MIT |
| [raw-body](https://github.com/stream-utils/raw-body) | 3.0.2 | MIT |
| [router](https://github.com/pillarjs/router) | 2.2.0 | MIT |
| [safer-buffer](https://github.com/ChALkeR/safer-buffer) | 2.1.2 | MIT |
| [semver](https://github.com/npm/node-semver) | 7.8.6 | ISC |
| [send](https://github.com/pillarjs/send) | 1.2.1 | MIT |
| [serve-static](https://github.com/expressjs/serve-static) | 2.2.1 | MIT |
| [setprototypeof](https://github.com/wesleytodd/setprototypeof) | 1.2.0 | ISC |
| [sharp](https://github.com/lovell/sharp) | 0.34.5 | Apache-2.0 |
| [side-channel](https://github.com/ljharb/side-channel) | 1.1.1 | MIT |
| [side-channel-list](https://github.com/ljharb/side-channel-list) | 1.0.1 | MIT |
| [side-channel-map](https://github.com/ljharb/side-channel-map) | 1.0.1 | MIT |
| [side-channel-weakmap](https://github.com/ljharb/side-channel-weakmap) | 1.0.2 | MIT |
| [socket.io](https://github.com/socketio/socket.io) | 4.8.4 | MIT |
| [socket.io-adapter](https://github.com/socketio/socket.io) | 2.5.9 | MIT |
| [socket.io-parser](https://github.com/socketio/socket.io) | 4.2.7 | MIT |
| [sortablejs](https://github.com/SortableJS/Sortable) | 1.15.7 | MIT |
| [split2](https://github.com/mcollina/split2) | 4.2.0 | ISC |
| [statuses](https://github.com/jshttp/statuses) | 2.0.2 | MIT |
| [toidentifier](https://github.com/component/toidentifier) | 1.0.1 | MIT |
| [tslib](https://github.com/Microsoft/tslib) | 2.9.1 | 0BSD |
| [type-is](https://github.com/jshttp/type-is) | 2.1.0 | MIT |
| [undici-types](https://github.com/nodejs/undici) | 8.9.0 | MIT |
| [unpipe](https://github.com/stream-utils/unpipe) | 1.0.0 | MIT |
| [vary](https://github.com/jshttp/vary) | 1.1.2 | MIT |
| [wrappy](https://github.com/npm/wrappy) | 1.0.2 | ISC |
| [ws](https://github.com/websockets/ws) | 8.23.1 | MIT |
| [xtend](https://github.com/Raynos/xtend) | 4.0.2 | MIT |
| [yaml](https://github.com/eemeli/yaml) | 2.9.1 | ISC |

</details>

## 4. 화면·지도·글꼴 (서버가 앱에 내려주는 것)

MapLibre GL JS, PMTiles, Socket.IO client, SortableJS, Leaflet, PDF.js, 글꼴(Jua, Noto Sans), 지도·주소 자료(OpenStreetMap ODbL, OpenMapTiles, Natural Earth, 행정안전부 주소정보누리집) — 저작권 표기와 전문은 앱의 *오픈소스 라이선스* 화면(`public/licenses.html`)을 보세요.

---

*누여랑 (Nuyeorang) — https://nuyeorang.com · 빠진 출처나 잘못된 표기를 발견하면 jh.code.works@gmail.com 으로 알려 주세요.*
