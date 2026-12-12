#!/usr/bin/env python3
"""loadgen.py - send concurrent HTTP requests to TaskFlow and summarise the results.

Uses only the Python standard library, so it runs anywhere Python 3 does.

Examples:
    python3 loadgen.py --url http://localhost:8000 --requests 200
    python3 loadgen.py --url http://taskflow.local:8080 --concurrency 20 --duration 120
    python3 loadgen.py --url http://localhost:8000 --duration 60 --write-every 10

Exit status is 0 when every request succeeded and 1 when any request failed
(connection error or HTTP 5xx).
"""

import argparse
import json
import statistics
import sys
import threading
import time
import urllib.error
import urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor


def send(base_url, write, timeout):
    """Send one request; return (HTTP status or 0 for no response, latency in ms)."""
    if write:
        body = json.dumps({"title": "loadgen task"}).encode()
        req = urllib.request.Request(
            f"{base_url}/api/tasks",
            data=body,
            method="POST",
            headers={"Content-Type": "application/json"},
        )
    else:
        req = urllib.request.Request(f"{base_url}/api/tasks")

    start = time.perf_counter()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:  # nosec B310 - URL comes from the operator
            response.read()
            status = response.status
    except urllib.error.HTTPError as err:
        status = err.code
    except (urllib.error.URLError, TimeoutError, ConnectionError):
        status = 0
    return status, (time.perf_counter() - start) * 1000


class Budget:
    """Hands out request numbers until the request count or the deadline is reached."""

    def __init__(self, total, deadline):
        self.total, self.deadline, self.issued = total, deadline, 0
        self.lock = threading.Lock()

    def next(self):
        with self.lock:
            if self.total is not None and self.issued >= self.total:
                return None
            if self.deadline is not None and time.monotonic() >= self.deadline:
                return None
            self.issued += 1
            return self.issued


def worker(args, budget, results):
    while (number := budget.next()) is not None:
        write = args.write_every > 0 and number % args.write_every == 0
        results.append(send(args.url, write, args.timeout))


def percentile(values, pct):
    ordered = sorted(values)
    index = min(len(ordered) - 1, round(pct / 100 * (len(ordered) - 1)))
    return ordered[index]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate HTTP load against TaskFlow.")
    parser.add_argument("--url", default="http://localhost:8000", help="TaskFlow base URL")
    parser.add_argument("--concurrency", type=int, default=10, help="parallel clients")
    limit = parser.add_mutually_exclusive_group()
    limit.add_argument("--requests", type=int, help="total number of requests to send")
    limit.add_argument("--duration", type=float, help="seconds to keep sending requests")
    parser.add_argument(
        "--write-every", type=int, default=0, metavar="N",
        help="make every Nth request a POST that creates a task (0 = read only)",
    )
    parser.add_argument("--timeout", type=float, default=5.0, help="per-request timeout in seconds")
    args = parser.parse_args(argv)
    args.url = args.url.rstrip("/")
    if args.requests is None and args.duration is None:
        args.requests = 100

    deadline = time.monotonic() + args.duration if args.duration else None
    budget = Budget(args.requests, deadline)
    results = []  # list.append is thread-safe in CPython

    print(f"Sending load to {args.url} with {args.concurrency} clients ...")
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=args.concurrency) as pool:
        for _ in range(args.concurrency):
            pool.submit(worker, args, budget, results)
    elapsed = time.perf_counter() - started

    if not results:
        print("No requests were sent.")
        return 1

    statuses = Counter(status for status, _ in results)
    latencies = [latency for _, latency in results]
    failed = sum(count for status, count in statuses.items() if status == 0 or status >= 500)
    codes = " ".join(f"{'no-response' if s == 0 else s}={n}" for s, n in sorted(statuses.items()))

    print(f"Requests:     {len(results)} in {elapsed:.1f}s ({len(results) / elapsed:.1f} req/s)")
    print(f"Status codes: {codes}")
    print(f"Failed:       {failed} ({failed / len(results):.1%})")
    print(
        f"Latency ms:   p50={statistics.median(latencies):.1f} "
        f"p95={percentile(latencies, 95):.1f} max={max(latencies):.1f}"
    )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
