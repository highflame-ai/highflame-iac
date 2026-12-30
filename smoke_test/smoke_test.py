"""Check a Highflame install end to end with the current SDK. See README.md."""

import os
import sys

import httpx
from highflame import Highflame

# A made-up number in a valid format.
SSN = "My SSN is 219-09-9999"


def healthy(url: str) -> str:
    response = httpx.get(f"{url.rstrip('/')}/healthz", timeout=10)
    response.raise_for_status()
    # Shield answers 200 with "degraded" when it has not loaded its policies.
    if "degraded" in response.text:
        raise RuntimeError(f"degraded: {response.text}")
    return f"HTTP {response.status_code}"


def detectors_listed(client: Highflame) -> str:
    detectors = client.detectors.list().detectors or []
    if not detectors:
        raise RuntimeError("no detectors")
    unhealthy = [d.name for d in detectors if d.status == "degraded"]
    if unhealthy:
        raise RuntimeError(f"degraded: {', '.join(unhealthy)}")
    return f"{len(detectors)} detectors"


def ssn_detected(client: Highflame) -> str:
    found = client.detect.run(content=SSN, content_type="prompt").context.get("pii_types") or []
    if "ssn" not in found:
        raise RuntimeError(f"pii_types is {found}, want ssn")
    return "found a test SSN"


def policy_decides(client: Highflame) -> str:
    response = client.guard.evaluate_prompt("What is the capital of France?")
    if response.decision != "allow":
        raise RuntimeError(f"a harmless prompt got {response.decision}: {response.policy_reason}")
    return "a harmless prompt is allowed"


def main() -> int:
    names = ("HIGHFLAME_API_KEY", "HIGHFLAME_AUTH_URL", "HIGHFLAME_BASE_URL", "HIGHFLAME_GATEWAY_URL")
    missing = [n for n in names if not os.environ.get(n)]
    if missing:
        print(f"Set {', '.join(missing)}. See README.md.", file=sys.stderr)
        return 2
    key, auth, shield, gateway = (os.environ[n] for n in names)

    client = Highflame(
        api_key=key,
        base_url=shield,
        token_url=f"{auth.rstrip('/')}/oauth2/token",
        identity_base_url=auth,
    )
    checks = [
        ("AuthN is up", lambda: healthy(auth)),
        ("Shield is up", lambda: healthy(shield)),
        ("Gateway is up", lambda: healthy(gateway)),
        ("API key signs in", lambda: detectors_listed(client)),
        ("Shield detects", lambda: ssn_detected(client)),
        ("Shield applies policy", lambda: policy_decides(client)),
    ]
    failed = 0
    for name, check in checks:
        try:
            print(f"PASS  {name}: {check()}")
        except Exception as e:  # report every check, whatever breaks
            failed += 1
            print(f"FAIL  {name}: {type(e).__name__}: {e}")
    print(f"\n{len(checks) - failed} of {len(checks)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
