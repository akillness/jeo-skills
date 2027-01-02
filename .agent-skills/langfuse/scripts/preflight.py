#!/usr/bin/env python3
"""Offline Langfuse prerequisite diagnostics (no outbound requests, no secret values printed)."""
from __future__ import annotations

import json
import os
import shutil


def check_env() -> int:
    has_pk = bool(os.getenv("LANGFUSE_PUBLIC_KEY"))
    has_sk = bool(os.getenv("LANGFUSE_SECRET_KEY"))
    host_set = bool(os.getenv("LANGFUSE_HOST"))
    docker_ok = shutil.which("docker") is not None
    report = {
        "skill": "langfuse",
        "scope": "offline-preflight",
        "status": "ok",
        "public_key_configured": has_pk,
        "secret_key_configured": has_sk,
        "host_configured": host_set,
        "docker_available": docker_ok,
        "runtime_verified": False,
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(check_env())
