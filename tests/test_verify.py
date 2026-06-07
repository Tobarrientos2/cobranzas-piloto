import hashlib
import hmac

from cobranzas.verify import verify_signature

SECRET = "whsec_test_demo"


def _sign(body: bytes) -> str:
    return "sha256=" + hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()


def test_firma_valida():
    body = b'{"evento":"cobrado","conversation_id":"abc123"}'
    assert verify_signature(body, _sign(body), SECRET)


def test_firma_invalida():
    body = b'{"evento":"cobrado","conversation_id":"abc123"}'
    assert not verify_signature(body, "sha256=deadbeef" * 8, SECRET)


def test_falta_prefijo_sha256():
    body = b'{"evento":"cobrado"}'
    sin_prefijo = hmac.new(SECRET.encode(), body, hashlib.sha256).hexdigest()
    assert not verify_signature(body, sin_prefijo, SECRET)


def test_body_alterado():
    body = b'{"evento":"cobrado","conversation_id":"abc123","monto":89500}'
    sig = _sign(body)
    body_alterado = body.replace(b"89500", b"99999")
    assert not verify_signature(body_alterado, sig, SECRET)


def test_secret_distinto():
    body = b'{"evento":"cobrado"}'
    sig = _sign(body)
    assert not verify_signature(body, sig, "otro_secret_distinto")
