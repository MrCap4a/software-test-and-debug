# Software testing and debugging — лабораторные работы №1–6

Вариант 12. Общий объект тестирования — локальное веб-приложение «Вертикальный бросок мяча», Python 3 (стандартная библиотека). В каждом каталоге `labN` — финальный PDF-отчёт и относящиеся к работе материалы.

Запуск приложения из корня: `python app.py`. Открыть http://127.0.0.1:8765/; завершение Ctrl+C.

| ЛР | Тема | Запуск из корня | Отчёт |
|---|---|---|---|
| 1 | Чёрный ящик | [Ручная проверка](lab1/README.md) | [PDF](lab1/report.pdf) |
| 2 | Автоматизированное тестирование | `python -B -m unittest discover -s lab2 -p "test_*.py" -v` | [PDF](lab2/report.pdf) |
| 3 | Регрессионное тестирование | `python -B lab3/regression.py before` и `python -B lab3/regression.py after` | [PDF](lab3/report.pdf) |
| 4 | Производительность | `python -B lab4/measure.py` | [PDF](lab4/report.pdf) |
| 5 | Unit-тестирование | `python -B -m unittest discover -s lab5 -p "test_*.py" -v` | [PDF](lab5/report.pdf) |
| 6 | Веб-приложение | `python -B -m unittest discover -s lab6 -p "test_*.py" -v` | [PDF](lab6/report.pdf) |

Для браузерной проверки ЛР 6 нужны Microsoft Edge и Node.js с WebSocket (22+). Запустить приложение на порту 18766, создать отдельный временный каталог для результатов и выполнить `node lab6/browser_ui_check.mjs <каталог> http://127.0.0.1:18766/`.

ЛР 1–3: PDF взяты из финальной папки отчётов; старые Typst-черновики не включены. В ЛР 3 источники восстановлены по финальному отчёту, см. [пояснение](lab3/README.md). ЛР 4–6 содержат также актуальные Typst-файлы и необходимые иллюстрации; пример пересборки: `typst compile --root . lab4/report.typ lab4/report.pdf`.
