# nexmail for Python

Generated from the [nexmail API](https://api.nexmail.ai/public/docs). Every method is in [reference.md](reference.md).

```sh
pip install nexmail
```

```python
from nexmail import Nexmail

nexmail = Nexmail()  # reads NEXMAIL_API_KEY; AsyncNexmail is the async one

nexmail.messages.send(
    "your-brand-id",
    idempotency_key="receipt-1042",
    to={"email": "ana@example.com"},
    email={"subject": "Your receipt", "html": "<p>Thank you!</p>"},
)

for brand in nexmail.brands.list():
    print(brand.name)
```

## Webhooks

A delivery is refused when it is more than five minutes old. The same one can arrive twice, so skip an `id` you have seen.

```python
from nexmail.webhook import verify_webhook

# Raises WebhookSignatureError if nexmail did not send it. Pass the body as it arrived, not parsed.
event = verify_webhook(raw_body, request.headers["NexMail-Signature"], os.environ["NEXMAIL_WEBHOOK_SECRET"])
```

## Retries

Reads are retried twice on a timeout, 408, 429 or 5xx. **POSTs are never retried for you**, so a
message cannot go out twice. To repeat one safely, send the same idempotency key again.
