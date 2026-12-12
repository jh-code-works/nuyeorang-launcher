"""ECDSA P-256(SHA-256) 서명 확인 — 표준 라이브러리만 사용 (외부 패키지 없이 서버 번들 manifest 서명을 확인)

공식 서버가 내려주는 manifest.json 은 { "payload": "<JSON 문자열>", "sig": "<base64 DER 서명>" } 모양이고,
scripts/build-portable.mjs 가 비밀키로 `nuyeorang-bundle-v1\\n` + payload 에 서명한다.
여기서는 내장 공개키(SPKI DER, base64)로 그 서명이 맞는지만 확인한다 (속도보다 단순함·검증 가능성을 택함).
"""
import base64
import hashlib

# NIST P-256
_P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
_A = _P - 3
_B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
_N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551
_G = (0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296,
      0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5)

# 공식 빌드 서명 공개키 (scripts/sign-integrity.mjs 와 같은 키)
PUBLIC_KEY_B64 = ("MFkwEwYHKoZIzj0CAQYIKoZIzj0DAQcDQgAE4bl7TwtFCkN9cunUAOphEQrUOoxrXx6YpzK4UDc+Vygrnxjs"
                  "BIi0s4CMvb/+riZWGMJTJQtOYI3h/D/Fxoat3Q==")
BUNDLE_DOMAIN = b"nuyeorang-bundle-v1\n"


def _add(p1, p2):
    if p1 is None:
        return p2
    if p2 is None:
        return p1
    (x1, y1), (x2, y2) = p1, p2
    if x1 == x2:
        if (y1 + y2) % _P == 0:
            return None
        lam = (3 * x1 * x1 + _A) * pow(2 * y1, -1, _P) % _P
    else:
        lam = (y2 - y1) * pow(x2 - x1, -1, _P) % _P
    x3 = (lam * lam - x1 - x2) % _P
    return (x3, (lam * (x1 - x3) - y1) % _P)


def _mul(k, pt):
    r = None
    while k:
        if k & 1:
            r = _add(r, pt)
        pt = _add(pt, pt)
        k >>= 1
    return r


def _der_len(b, i):
    n = b[i]
    if n < 0x80:
        return n, i + 1
    k = n & 0x7F
    return int.from_bytes(b[i + 1:i + 1 + k], "big"), i + 1 + k


def _parse_sig(der):
    if der[0] != 0x30:
        raise ValueError("bad signature")
    _, i = _der_len(der, 1)
    ints = []
    for _ in range(2):
        if der[i] != 0x02:
            raise ValueError("bad signature")
        n, i = _der_len(der, i + 1)
        ints.append(int.from_bytes(der[i:i + n], "big"))
        i += n
    return ints[0], ints[1]


def _public_point(spki_b64):
    raw = base64.b64decode(spki_b64)
    if len(raw) < 65 or raw[-65] != 0x04:
        raise ValueError("bad public key")
    q = (int.from_bytes(raw[-64:-32], "big"), int.from_bytes(raw[-32:], "big"))
    if (q[1] * q[1] - (q[0] ** 3 + _A * q[0] + _B)) % _P != 0:
        raise ValueError("public key not on curve")
    return q


def verify(message: bytes, sig_b64: str, public_key_b64: str = PUBLIC_KEY_B64) -> bool:
    """message 에 대한 DER 서명(base64)이 공개키로 맞으면 True. 형식이 이상하면 False"""
    try:
        r, s = _parse_sig(base64.b64decode(sig_b64))
        q = _public_point(public_key_b64)
        if not (1 <= r < _N and 1 <= s < _N):
            return False
        e = int.from_bytes(hashlib.sha256(message).digest(), "big")
        w = pow(s, -1, _N)
        pt = _add(_mul(e * w % _N, _G), _mul(r * w % _N, q))
        return pt is not None and pt[0] % _N == r
    except Exception:  # noqa: BLE001
        return False


def verify_bundle_manifest(manifest: dict):
    """{payload, sig} manifest 를 확인하고 payload(dict)를 돌려줌. 서명이 없거나 틀리면 ValueError"""
    payload, sig = manifest.get("payload"), manifest.get("sig")
    if not isinstance(payload, str) or not isinstance(sig, str) or not verify(BUNDLE_DOMAIN + payload.encode("utf-8"), sig):
        raise ValueError("서버 파일 목록의 서명이 맞지 않아요 (변조 또는 공식 서명이 없는 파일)")
    import json
    return json.loads(payload)
