import hashlib
import hmac


def verify_signature(body: bytes, signature_header: str, signing_secret: str) -> bool:
    # Kobra manda el header con prefijo "sha256=" (ej "sha256=a62ae64...")
    if not signature_header.startswith("sha256="):
        return False

    expected = hmac.new(signing_secret.encode(), body, hashlib.sha256).hexdigest()
    received = signature_header.removeprefix("sha256=")
    return hmac.compare_digest(expected, received)
