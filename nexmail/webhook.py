import hashlib
import hmac
import json
import re
import time
import typing


class WebhookSignatureError(Exception):
    """The delivery was not signed by nexmail with this secret, or is too old."""


def verify_webhook(
    raw_body: typing.Union[bytes, str],
    signature: typing.Optional[str],
    secret: str,
    tolerance_seconds: int = 300,
) -> typing.Dict[str, typing.Any]:
    """
    Checks a webhook's signature and returns the event.

    raw_body is the body exactly as it arrived, before any JSON parsing; signature is the
    NexMail-Signature header; secret is the endpoint's signing secret (whsec_...).
    """
    if not secret:
        raise WebhookSignatureError("The signing secret is empty")
    match = re.fullmatch(r"t=([0-9]{1,12}),v1=([0-9a-f]{64})", signature or "")
    if match is None:
        raise WebhookSignatureError("The NexMail-Signature header is missing or malformed")
    body = raw_body.encode() if isinstance(raw_body, str) else raw_body
    expected = hmac.new(secret.encode(), match[1].encode() + b"." + body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, match[2]):
        raise WebhookSignatureError("The signature does not match")
    if abs(time.time() - int(match[1])) > tolerance_seconds:
        raise WebhookSignatureError("The delivery is too old")
    return json.loads(body)
