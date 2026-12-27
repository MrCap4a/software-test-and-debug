import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from app import Handler


class TestWeb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/"
        cls.thread = threading.Thread(target=cls.server.serve_forever)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def request(self, data=None):
        body = urlencode(data).encode() if data is not None else None
        try:
            response = urlopen(Request(self.url, body), timeout=5)
        except HTTPError as err:
            response = err
        with response:
            return response.status, response.headers, response.read().decode("utf-8")

    def test_get_form(self):
        status, headers, page = self.request()
        self.assertEqual(status, 200)
        self.assertIn("charset=utf-8", headers["Content-Type"].lower())
        self.assertIn('name="speed"', page)
        self.assertIn('name="time"', page)
        print("GET / -> 200; UTF-8 form (speed, time)", flush=True)

    def test_post_valid(self):
        status, _, page = self.request({"speed": "20", "time": "2"})
        self.assertEqual(status, 200)
        self.assertIn('<output id="height">20.38</output>', page)
        self.assertIn('<output id="duration">4.08</output>', page)
        print("POST / speed=20 time=2 -> 200; height=20.38 duration=4.08", flush=True)

    def test_post_invalid(self):
        for speed, time in (("0", "2"), ("20", "-1"), ("abc", "2"), ("", "2")):
            with self.subTest(speed=speed, time=time):
                status, _, page = self.request({"speed": speed, "time": time})
                self.assertEqual(status, 400)
                self.assertNotIn('<output id="height">', page)
                print(f"POST / speed={speed!r} time={time!r} -> 400; no result", flush=True)


if __name__ == "__main__":
    unittest.main(verbosity=2)
