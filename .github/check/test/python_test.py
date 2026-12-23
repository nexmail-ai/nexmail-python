import json, os, urllib.request
from nexmail import Nexmail
from nexmail.core.api_error import ApiError
base = os.environ["MOCK"]; nx = Nexmail(api_key="nxm_test", base_url=base, headers={"X-Run": "python"})
ids = [b.id for b in nx.brands.list(limit=50)]; assert (len(ids), len(set(ids))) == (120, 120), len(ids)
assert len(list(nx.brands.list())) == 120
msg = dict(to={"email": "a@example.com"}, email={"subject": "Hi", "text": "Hello"})
assert nx.messages.send("ok", idempotency_key="k1", **msg).data.id == "s1"
def status(f):
    try: f()
    except ApiError as e: return e.status_code
assert status(lambda: nx.messages.send("down", **msg)) == 503
assert nx.brands.get("flaky").data.id == "b0"
assert status(lambda: nx.brands.get("none")) == 404
log = json.load(urllib.request.urlopen(base + "/_log?run=python")); at = lambda p: [l for l in log if l["path"].endswith(p)]
assert len(at("/down/messages")) == 1 and len(at("/flaky")) == 2
assert at("/ok/messages")[0]["key"] == "k1" and json.loads(at("/ok/messages")[0]["body"]) == msg
assert status(lambda: nx.users.get("ok", "a/b ?c")) == 404
assert json.load(urllib.request.urlopen(base + "/_log?run=python"))[-1]["path"].endswith("/ok/users/a%2Fb%20%3Fc")
from nexmail.webhook import WebhookSignatureError, verify_webhook
w = json.load(urllib.request.urlopen(base + "/_webhook"))
assert verify_webhook(w["body"], w["good"], "whsec_test")["data"]["to"] == "Zoë ☕" and verify_webhook(w["body"].encode(), w["good"], "whsec_test")
for b, s, k in [(w["body"] + " ", w["good"], "whsec_test"), (w["body"], w["old"], "whsec_test"), (w["body"], w["good"], "whsec_no"), (w["body"], None, "whsec_test"), (w["body"], w["good"], "")]:
    try: verify_webhook(b, s, k); raise SystemExit("accepted a bad webhook")
    except WebhookSignatureError: pass
assert status(lambda: list(Nexmail(api_key="nxm_invalid").brands.list())) == 401  # the real API
print("python ok")
