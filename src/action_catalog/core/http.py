"""Shared HTTP client factory.

IPv4 is forced by default: on some networks large responses over IPv6 stall
(path MTU blackhole) while small ones succeed. Set HTTP_ALLOW_IPV6=1 to opt out.
"""

from __future__ import annotations

import os

import httpx


def make_client(**kwargs) -> httpx.Client:
    if os.environ.get("HTTP_ALLOW_IPV6") != "1":
        kwargs.setdefault("transport", httpx.HTTPTransport(local_address="0.0.0.0", retries=2))
    kwargs.setdefault("timeout", 30)
    return httpx.Client(**kwargs)
