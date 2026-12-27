#import "../template.typ": report, cover, uml
#show: report
#set text(lang: "ru")
#cover(5, "Unit-тестирование")

= Метод и стратегия
Unit-тест проверяет небольшую часть программы отдельно. Здесь тестируется класс `Trajectory` из `app.py`: без запуска HTTP-сервера, сети и браузера. Каждый тест создаёт свой объект, выполняет одну операцию и сравнивает результат с ожидаемым. Для вещественных чисел используется сравнение с допуском.

#uml()

= Что проверено
#table(columns: (2.1fr, 1fr, 1.65fr), inset: 5pt,
  table.header([Сценарий], [Ввод], [Ожидание]),
  [Старт], [20 м/с; 0 с], [0 м],
  [Численная проверка], [20 м/с; 2 с], [20,38 м],
  [Длительность], [20 м/с], [40 / 9,81 с],
  [После приземления], [20 м/с; 5 с], [0 м],
  [Верхняя граница скорости], [100 м/с], [Допускается],
  [Ошибочная скорость и время], [0 для скорости, отрицательные, выше границы, inf, nan], [ValueError],
)

#pagebreak()
= Исходный код
Высота для случая 20 м/с и 2 с рассчитана вручную: $20 dot 2 - 9.81 dot 2^2 / 2 = 20.38$ м. Ожидаемые результаты не вычисляются проверяемым методом.

```python
import math
import unittest

from app import Trajectory


class TestTrajectory(unittest.TestCase):
    def test_initial_height_is_zero(self):
        self.assertEqual(Trajectory(20).height(0), 0)

    def test_height_after_two_seconds(self):
        self.assertAlmostEqual(Trajectory(20).height(2), 20.38, places=2)

    def test_duration(self):
        self.assertAlmostEqual(Trajectory(20).duration(), 40 / 9.81, places=7)

    def test_height_after_landing_is_zero(self):
        self.assertEqual(Trajectory(20).height(5), 0)

    def test_maximum_speed_is_accepted(self):
        self.assertAlmostEqual(Trajectory(100).duration(), 200 / 9.81)

    def test_bad_speed(self):
        for speed in (0, -1, 100.01, math.inf, math.nan):
            with self.subTest(speed=speed), self.assertRaises(ValueError):
                Trajectory(speed)

    def test_bad_time(self):
        for time in (-0.01, 100.01, math.inf, math.nan):
            with self.subTest(time=time), self.assertRaises(ValueError):
                Trajectory(20).height(time)


if __name__ == "__main__":
    unittest.main(verbosity=2)
```
#align(center)[#text(size: 14pt)[Листинг 1 — Полный код `lab5/test_unit.py`]]

#pagebreak()
= Результаты тестирования
#figure(image("unit-log.png", width: 100%), caption: [Фрагмент фактического вывода `lab5/test.log`.])

= Вывод
Все семь модульных тестов прошли. На выбранных сценариях подтверждены расчёт высоты и времени полёта, а также отклонение недопустимых значений. HTTP-обработчик и веб-форма в этих тестах не проверялись.
