from concurrent.futures import ThreadPoolExecutor
import http.client
from http.server import ThreadingHTTPServer
import math
from pathlib import Path
import platform
import statistics
import sys
import threading
from time import perf_counter
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import Handler

REQUESTS = 60
WORKERS = 4
P95_LIMIT_MS = 250
BODY = urlencode({"speed": "20", "time": "2"})


class QuietHandler(Handler):
    def log_message(self, format, *args):
        pass


def hit(address):
    started = perf_counter()
    connection = http.client.HTTPConnection(*address, timeout=5)
    try:
        connection.request("POST", "/", BODY, {
            "Content-Type": "application/x-www-form-urlencoded",
        })
        result = connection.getresponse()
        data = result.read()
        success = result.status == 200 and b'<output id="height">20.38</output>' in data
    except (OSError, http.client.HTTPException):
        success = False
    finally:
        connection.close()
    return (perf_counter() - started) * 1000, success


def measure(address, workers):
    started = perf_counter()
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(hit, [address] * REQUESTS))
    elapsed = perf_counter() - started
    times = sorted(item[0] for item in results)
    p95 = times[math.ceil(0.95 * len(times)) - 1]
    failures = sum(not item[1] for item in results)
    print(f"workers={workers} requests={len(times)} errors={failures}")
    print(f"median={statistics.median(times):.2f} ms  p95={p95:.2f} ms  max={max(times):.2f} ms")
    print(f"total={elapsed:.3f} s  rate={len(times)/elapsed:.1f} req/s")
    return failures == 0 and p95 <= P95_LIMIT_MS


def main():
    with ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler) as server:
        worker = threading.Thread(target=server.serve_forever)
        worker.start()
        try:
            address = server.server_address
            if not all(hit(address)[1] for _ in range(5)):
                raise SystemExit("Warm-up failed")
            print(f"Local loopback, Python {platform.python_version()}, {platform.system()}")
            print(f"Five warm-up requests excluded; per-series limit: p95 <= {P95_LIMIT_MS} ms")
            sequential = measure(address, workers=1)
            parallel = measure(address, workers=WORKERS)
            passed = sequential and parallel
            print("PASS" if passed else "FAIL")
            return 0 if passed else 1
        finally:
            server.shutdown()
            worker.join()


if __name__ == "__main__":
    sys.exit(main())
