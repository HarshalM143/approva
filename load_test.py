import argparse
import concurrent.futures as cf
import time
import urllib.request

def hit(url):
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(url + "/health", timeout=10) as res:
            res.read()
            return time.perf_counter() - start, res.status
    except Exception:
        return time.perf_counter() - start, 0

def pct(vals, p):
    vals = sorted(vals)
    return vals[min(len(vals) - 1, int((len(vals) - 1) * p))]

def main():
    ap = argparse.ArgumentParser(description="Concurrent Approva health-endpoint smoke test")
    ap.add_argument("--url", default="http://127.0.0.1:8000")
    ap.add_argument("--users", type=int, default=10)
    ap.add_argument("--requests", type=int, default=100)
    args = ap.parse_args()
    if args.users < 1 or args.requests < 1:
        ap.error("users and requests must be positive")
    start = time.perf_counter()
    with cf.ThreadPoolExecutor(max_workers=args.users) as pool:
        out = list(pool.map(lambda _: hit(args.url.rstrip("/")), range(args.requests)))
    took = time.perf_counter() - start
    lat = [x[0] for x in out]
    ok = sum(x[1] == 200 for x in out)
    print(f"Requests: {len(out)} | Success: {ok} | Errors: {len(out) - ok}")
    print(f"Throughput: {len(out) / took:.2f} req/s")
    print(f"Latency ms: p50={pct(lat, .50)*1000:.2f}, p95={pct(lat, .95)*1000:.2f}, max={max(lat)*1000:.2f}")
    if ok != len(out):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
