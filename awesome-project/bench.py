"""bench.py - fetch many URLs concurrently and report latency percentiles.

Examples:
    uv run python bench.py --local -c 10          # against slow_server.py
    uv run python bench.py --urls urls.txt -c 10  # against real websites
"""

import argparse
import asyncio
import time
from dataclasses import dataclass

import httpx

LOCAL_URL = "http://127.0.0.1:8001/delay?id={i}"


# ---------------------------------------------------------------- 1. inputs
def load_urls(path: str, limit: int) -> list[str]:
    """Read one URL per line, skipping blank lines and # comments."""
    with open(path) as f:
        urls = [line.strip() for line in f]
    urls = [u for u in urls if u and not u.startswith("#")]
    return urls[:limit]


def local_urls(count: int) -> list[str]:
    return [LOCAL_URL.format(i=i) for i in range(1, count + 1)]


# ---------------------------------------------------------------- 2. result
@dataclass
class Result:
    url: str
    status: int | None  # HTTP status code, or None if the request never finished
    latency_ms: float
    error: str | None = None

    @property
    def ok(self) -> bool:
        return self.error is None and self.status is not None and self.status < 400


# ---------------------------------------------------------------- 3. one request
async def fetch(client: httpx.AsyncClient, sem: asyncio.Semaphore, url: str) -> Result:
    async with sem:  # wait here until one of the N "slots" is free
        start = time.perf_counter()  # stopwatch starts only once we hold a slot
        try:
            response = await client.get(url)
            elapsed_ms = (time.perf_counter() - start) * 1000
            return Result(url, response.status_code, elapsed_ms)
        except httpx.HTTPError as exc:  # timeouts, DNS errors, refused connections...
            elapsed_ms = (time.perf_counter() - start) * 1000
            return Result(url, None, elapsed_ms, error=type(exc).__name__)


# ---------------------------------------------------------------- 4. all requests
async def run(urls: list[str], concurrency: int, timeout: float) -> tuple[list[Result], float]:
    sem = asyncio.Semaphore(concurrency)
    limits = httpx.Limits(max_connections=concurrency)
    async with httpx.AsyncClient(timeout=timeout, follow_redirects=True, limits=limits) as client:
        start = time.perf_counter()
        results = await asyncio.gather(*(fetch(client, sem, url) for url in urls))
        wall_s = time.perf_counter() - start
    return results, wall_s


# ---------------------------------------------------------------- 5. percentiles
def percentile(values: list[float], p: float) -> float:
    """p-th percentile (0-100) using linear interpolation between neighbours."""
    if not values:
        raise ValueError("percentile() of empty list")
    ordered = sorted(values)
    position = (len(ordered) - 1) * p / 100  # e.g. p50 of 10 items -> position 4.5
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] + (ordered[upper] - ordered[lower]) * fraction


# ---------------------------------------------------------------- 6. report
def histogram(values: list[float], bins: int = 10, width: int = 40) -> list[str]:
    low, high = min(values), max(values)
    size = (high - low) / bins or 1  # avoid zero-width bins if all values are equal
    counts = [0] * bins
    for v in values:
        counts[min(int((v - low) / size), bins - 1)] += 1
    peak = max(counts)
    lines = []
    for i, count in enumerate(counts):
        start = low + i * size
        bar = "█" * round(count / peak * width)
        lines.append(f"  {start:8.0f} - {start + size:<8.0f} ms │{bar} {count}")
    return lines


def print_report(results: list[Result], wall_s: float, concurrency: int) -> None:
    ok = [r for r in results if r.ok]
    failed = [r for r in results if not r.ok]

    print(f"\nFetched {len(results)} URLs with concurrency={concurrency} "
          f"in {wall_s:.2f} s (wall clock)")
    print(f"  ok: {len(ok)}   failed: {len(failed)}")

    for r in failed:
        reason = r.error or f"HTTP {r.status}"
        print(f"  ✗ {reason:<18} {r.url}")

    if not ok:
        print("\nNo successful requests - nothing to measure.")
        return

    lat = [r.latency_ms for r in ok]
    print("\nLatency of successful requests:")
    print(f"  min {min(lat):8.1f} ms")
    print(f"  p50 {percentile(lat, 50):8.1f} ms   <- half the requests were faster than this")
    print(f"  p95 {percentile(lat, 95):8.1f} ms   <- 95% were faster; the slow tail starts here")
    print(f"  max {max(lat):8.1f} ms")

    print("\nHistogram:")
    print("\n".join(histogram(lat)))

    print("\nSlowest 5:")
    for r in sorted(ok, key=lambda r: r.latency_ms, reverse=True)[:5]:
        print(f"  {r.latency_ms:8.1f} ms  {r.status}  {r.url}")


# ---------------------------------------------------------------- 7. CLI
def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch URLs concurrently and report p50/p95 latency.")
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--urls", default="urls.txt", help="file with one URL per line (default: urls.txt)")
    source.add_argument("--local", action="store_true", help="use slow_server.py on 127.0.0.1:8001")
    parser.add_argument("-n", "--count", type=int, default=50, help="how many URLs to fetch (default: 50)")
    parser.add_argument("-c", "--concurrency", type=int, default=10, help="max requests in flight (default: 10)")
    parser.add_argument("--timeout", type=float, default=10.0, help="per-request timeout in seconds (default: 10)")
    args = parser.parse_args()

    if args.concurrency < 1:
        parser.error("--concurrency must be at least 1")

    urls = local_urls(args.count) if args.local else load_urls(args.urls, args.count)
    if not urls:
        parser.error("no URLs to fetch")

    results, wall_s = asyncio.run(run(urls, args.concurrency, args.timeout))
    print_report(results, wall_s, args.concurrency)


if __name__ == "__main__":
    main()
