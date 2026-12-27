"""Локальная учебная страница: вертикальный бросок спортивного мяча."""
import argparse
import html
import math
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

G = 9.81


class Trajectory:
    """Расчёт без сопротивления воздуха. Старт с уровня земли."""

    def __init__(self, speed: float):
        if not math.isfinite(speed) or not 0 < speed <= 100:
            raise ValueError("Скорость должна быть больше 0 и не больше 100 м/с.")
        self.speed = speed

    def duration(self) -> float:
        """Время до возврата на землю в секундах."""
        return 2 * self.speed / G

    def height(self, time: float) -> float:
        """Высота в метрах; после приземления она равна нулю."""
        if not math.isfinite(time) or not 0 <= time <= 100:
            raise ValueError("Время должно быть от 0 до 100 с.")
        if time >= self.duration():
            return 0.0
        return self.speed * time - G * time ** 2 / 2


def page(speed="20", time="2", result="", error=""):
    """Страница формы; введённые значения безопасно выводятся как текст."""
    message = f'<p role="alert">{html.escape(error)}</p>' if error else ""
    return f"""<!doctype html>
<html lang="ru"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Траектория мяча</title>
<style>
  body {{font: 16px Arial, sans-serif; background: white; color: #222; margin: 0}}
  main {{max-width: 520px; margin: 34px auto; padding: 18px}}
  h1 {{font-size: 24px; margin: 0 0 12px}}
  .intro {{margin: 0 0 23px; line-height: 1.4}}
  .field {{margin: 14px 0}}
  label {{display: block; margin-bottom: 6px}}
  input, button {{font: inherit; padding: 7px; box-sizing: border-box; border-radius: 0}}
  input {{width: 240px; border: 1px solid #777}}
  button {{padding: 7px 14px; cursor: pointer}}
  output {{font-weight: bold}}
  [role="alert"] {{color: #a00024}}
</style></head>
<body><main><h1>Вертикальный бросок мяча</h1>
<p class="intro">Расчёт высоты и времени полёта без сопротивления воздуха.</p>
<form action="/" method="post">
<div class="field"><label for="speed">Начальная скорость, м/с (больше 0, до 100)</label>
<input id="speed" name="speed" inputmode="decimal" value="{html.escape(speed, quote=True)}" required></div>
<div class="field"><label for="time">Время, с (от 0 до 100)</label>
<input id="time" name="time" inputmode="decimal" value="{html.escape(time, quote=True)}" required></div>
<button type="submit">Рассчитать</button>
</form>
{message}{result}
</main></body></html>"""


class Handler(BaseHTTPRequestHandler):
    """Связывает HTTP-форму и модель Trajectory."""

    def send_page(self, markup: str, status: int = 200):
        body = markup.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/":
            self.send_error(404)
            return
        self.send_page(page())

    def do_POST(self):
        if self.path != "/":
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        if not 0 < length <= 2048:
            self.send_page(page(error="Нужна заполненная форма."), 400)
            return
        values = parse_qs(self.rfile.read(length).decode("utf-8", errors="replace"),
                          keep_blank_values=True)
        speed = values.get("speed", [""])[0]
        time = values.get("time", [""])[0]
        try:
            speed_value = float(speed.replace(",", "."))
            time_value = float(time.replace(",", "."))
        except ValueError:
            self.send_page(page(speed, time, error="Введи скорость и время числами."), 400)
            return
        try:
            motion = Trajectory(speed_value)
            height = motion.height(time_value)
        except ValueError as exc:
            self.send_page(page(speed, time, error=str(exc)), 400)
            return
        result = (f'<p>Высота: <output id="height">{height:.2f}</output> м</p>'
                  f'<p>Время полёта: <output id="duration">{motion.duration():.2f}</output> с</p>')
        result += f'<p>Высота: <output id="height-cm">{height * 100:.0f}</output> см</p>'
        self.send_page(page(speed, time, result=result))


def main():
    parser = argparse.ArgumentParser(description="Траектория спортивного мяча")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
