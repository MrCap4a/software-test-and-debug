"""Воспроизводимый набор автоматических HTTP-тестов на unittest."""
import unittest
from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import urlopen

from app import Handler


class QuietHandler(Handler):
    def log_message(self, format, *args):
        """Не смешиваем служебный журнал сервера со строками unittest."""


class TestTrajectoryWeb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), QuietHandler)
        cls.addClassCleanup(cls.server.server_close)
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.addClassCleanup(cls.thread.join, 2)
        cls.addClassCleanup(cls.server.shutdown)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}/"

    def request(self, speed=None, time=None):
        data = None if speed is None else urlencode({"speed": speed, "time": time}).encode()
        try:
            with urlopen(self.url, data=data, timeout=5) as response:
                return response.status, response.read().decode("utf-8")
        except HTTPError as error:
            with error:
                return error.code, error.read().decode("utf-8")

    def test_form_has_two_inputs(self):
        status, body = self.request()
        self.assertEqual(status, 200)
        self.assertIn('name="speed"', body)
        self.assertIn('name="time"', body)

    def test_valid_calculation(self):
        status, body = self.request(20, 2)
        self.assertEqual(status, 200)
        self.assertIn('<output id="height">20.38</output>', body)
        self.assertIn('<output id="duration">4.08</output>', body)

    def test_height_is_zero_after_landing(self):
        status, body = self.request(20, 5)
        self.assertEqual(status, 200)
        self.assertIn('<output id="height">0.00</output>', body)

    def test_invalid_input_is_rejected(self):
        for speed, time in [(0, 0), (101, 2), (20, -1), ("abc", 2), (20, "nan")]:
            with self.subTest(speed=speed, time=time):
                self.assertEqual(self.request(speed, time)[0], 400)
