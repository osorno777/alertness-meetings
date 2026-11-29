# -*- coding: utf-8 -*-
"""_client_ip must not let a caller choose its own rate-limit bucket.
Direct (no proxy): forwarding headers are ignored. Behind a declared proxy (MEETINGS_TRUST_PROXY=1, e.g. a Cloudflare
Tunnel where every request arrives from 127.0.0.1): CF-Connecting-IP wins, else the LAST X-Forwarded-For element."""
import os as _os, sys as _sys
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import _guard  # noqa: E402,F401  (refuses to run against live data)
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("MEETINGS_ADMIN_PASSWORD", "ci-client-ip-secret-password-2026")
os.environ.setdefault("MEETINGS_HOST", "127.0.0.1")

from aiohttp.test_utils import make_mocked_request  # noqa: E402

import server  # noqa: E402


class _T:
    def get_extra_info(self, name, default=None):
        return ("127.0.0.1", 50000) if name == "peername" else default


def req(headers):
    return make_mocked_request("GET", "/", headers=headers, transport=_T())


def main():
    orig = server.TRUST_PROXY
    try:
        server.TRUST_PROXY = False
        assert server._client_ip(req({"X-Forwarded-For": "1.2.3.4", "CF-Connecting-IP": "5.6.7.8"})) == "127.0.0.1"
        server.TRUST_PROXY = True
        assert server._client_ip(req({"CF-Connecting-IP": "203.0.113.9", "X-Forwarded-For": "1.2.3.4"})) == "203.0.113.9"
        # a client-supplied first element must not win: the proxy appends the real address last
        assert server._client_ip(req({"X-Forwarded-For": "1.2.3.4, 198.51.100.7"})) == "198.51.100.7"
        assert server._client_ip(req({})) == "127.0.0.1"
    finally:
        server.TRUST_PROXY = orig
    print("test_client_ip: 4 cases PASS")


if __name__ == "__main__":
    main()
