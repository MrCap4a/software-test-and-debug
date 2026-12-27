"""Проверка прежнего поведения до и после изменения."""
from importlib import import_module
from http.server import ThreadingHTTPServer
import re
import sys
from threading import Thread
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen
def request(url, speed, time):
    data = urlencode({"speed": speed, "time": time}).encode()
    try:
        with urlopen(url, data=data, timeout=3) as reply:
            return reply.status, reply.read().decode("utf-8")
    except HTTPError as reply:
        with reply:
            return reply.code, reply.read().decode("utf-8")
def value(body, key):
    match = re.search(f'<output id="{key}">([^<]+)</output>', body)
    return match.group(1) if match else None
def check(url, version):
    cases = [
        ("calculation", 20, 2, (200, "20.38", "4.08")),
        ("after landing", 20, 5, (200, "0.00", "4.08")),
        ("invalid input", "abc", 2, (400, None, None)),
    ]
    cm = None
    for name, speed, time, expected in cases:
        status, body = request(url, speed, time)
        actual = status, value(body, "height"), value(body, "duration")
        if actual != expected:
            raise AssertionError(f"{name}: got {actual}, expected {expected}")
        print(f"PASS {name}: HTTP {status}, m={actual[1]}, s={actual[2]}")
        if name == "calculation":
            cm = value(body, "height-cm")
    expected_cm = "2038" if version == "after" else None
    if cm != expected_cm:
        raise AssertionError(f"cm={cm}, expected {expected_cm}")
    print(f"Old behavior: 3/3; height-cm: {cm or 'absent'} (as expected)")
def main(version):
    module = import_module(version)
    class QuietHandler(module.Handler):
        def log_message(self, format, *args):
            pass
    with ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler) as server:
        worker = Thread(target=server.serve_forever)
        worker.start()
        try:
            check(f"http://127.0.0.1:{server.server_port}/", version)
        finally:
            server.shutdown()
            worker.join()
if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("before", "after"):
        raise SystemExit("Usage: python -B regression.py before|after")
    main(sys.argv[1])
