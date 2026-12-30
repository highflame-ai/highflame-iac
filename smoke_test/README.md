# Smoke test

Checks a new install in a few seconds:

- AuthN, Shield and the gateway answer their health checks
- an API key signs in
- Shield runs its detectors
- Shield applies policy

It changes nothing in the install, and it makes no model calls.

## Run it

You need Python 3.10 or later and a Highflame API key created in Studio.

```sh
cd smoke_test
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install highflame

export HIGHFLAME_API_KEY="<your Highflame API key>"
export HIGHFLAME_AUTH_URL="https://<AuthN host>"
export HIGHFLAME_BASE_URL="https://<Shield host>"
export HIGHFLAME_GATEWAY_URL="https://<gateway host>"
python smoke_test.py
```

The exit code is `0` if every check passes, `1` if any fails, and `2` if a variable is missing.

## If a check fails

| Check | Look at |
| --- | --- |
| AuthN, Shield or Gateway is up | The pod's logs, then its ingress and DNS |
| Shield is up says `degraded` | Shield has not loaded its policies: see `policy sync failed` in its logs |
| API key signs in | The key, and that Shield's `HIGHFLAME_AUTH_JWT_ISSUER` equals AuthN's `HIGHFLAME_ISSUER` |
| Shield detects | The detector's status in Shield's logs |
| Shield applies policy | Your policies: one of them blocks a harmless prompt, or no policy set has loaded |

To test a model call as well, send one through the gateway with your own provider key. See the [documentation](https://docs.highflame.ai).
