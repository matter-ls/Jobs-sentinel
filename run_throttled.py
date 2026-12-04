#!/usr/bin/env python3
"""Workday-throttled entry point for Jobs Sentinel."""

import os
import sys
import threading
import time

import fetch_jobs


def workday_delay_seconds():
    raw = (os.environ.get("WORKDAY_REQUEST_DELAY_SECONDS") or "2.5").strip()
    try:
        return max(0.0, float(raw))
    except (TypeError, ValueError):
        return 2.5


def paced_workday_http_json(base_http, delay_seconds=None, sleep=time.sleep,
                           clock=time.monotonic):
    """Require a buffer between Workday calls; leave every other ATS unchanged."""
    delay = workday_delay_seconds() if delay_seconds is None else float(delay_seconds)
    lock = threading.Lock()
    last_call = [None]

    def wrapped(url, payload=None, retries=2, headers=None, timeout=25):
        if "myworkdayjobs.com" in str(url or "").lower():
            with lock:
                now = clock()
                if last_call[0] is not None:
                    wait = delay - (now - last_call[0])
                    if wait > 0:
                        sleep(wait)
                last_call[0] = clock()
        return base_http(url, payload=payload, retries=retries,
                         headers=headers, timeout=timeout)

    return wrapped


def main(argv=None):
    fetch_jobs.http_json = paced_workday_http_json(fetch_jobs.http_json)
    return fetch_jobs.main(argv)


if __name__ == "__main__":
    sys.exit(main())
