#!/usr/bin/env python3
"""
Submits a job application payload to B12, signed with HMAC-SHA256.

Required environment variables:
  NAME, EMAIL, RESUME_LINK, REPOSITORY_LINK, ACTION_RUN_LINK, SIGNING_SECRET
"""

import hashlib
import hmac
import json
import os
import sys
from datetime import datetime, timezone

import requests

URL = "https://b12.io/apply/submission"


def build_payload() -> dict:
    timestamp = (
        datetime.now(timezone.utc)
        .isoformat(timespec="milliseconds")
        .replace("+00:00", "Z")
    )
    return {
        "timestamp": timestamp,
        "name": os.environ["NAME"],
        "email": os.environ["EMAIL"],
        "resume_link": os.environ["RESUME_LINK"],
        "repository_link": os.environ["REPOSITORY_LINK"],
        "action_run_link": os.environ["ACTION_RUN_LINK"],
    }


def canonicalize(payload: dict) -> bytes:
    """Sorted keys, compact separators, UTF-8 -- required by B12's signing scheme."""
    return json.dumps(
        payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def sign(body: bytes, secret: str) -> str:
    digest = hmac.new(secret.encode("utf-8"), body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def main() -> None:
    secret = os.environ["SIGNING_SECRET"]
    payload = build_payload()
    body = canonicalize(payload)
    signature = sign(body, secret)

    print("Payload:", body.decode("utf-8"))

    response = requests.post(
        URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "X-Signature-256": signature,
        },
        timeout=30,
    )

    print(f"Status: {response.status_code}")
    print(f"Response body: {response.text}")

    if response.status_code != 200:
        print("Submission failed.", file=sys.stderr)
        sys.exit(1)

    receipt = response.json()["receipt"]
    print(f"RECEIPT: {receipt}")


if __name__ == "__main__":
    main()
