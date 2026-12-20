# 🤝 Руководство по участию / Contributing Guide

Спасибо за интерес к проекту UNI-T UT61E+ Data Logger!

---

## 🐛 Сообщения об ошибках

1. Проверьте [Issues](../../issues) — возможно, о проблеме уже сообщили
2. Создайте новый Issue по шаблону «Bug Report» и укажите:
   - версию программы, версию Python и ОС
   - шаги воспроизведения, ожидаемое и фактическое поведение
   - текст ошибки и скриншоты

---

## 💡 Предложения по улучшению

Создайте Issue с меткой `enhancement`, опишите идею и обсудите её до Pull Request.

---

## 🔧 Внесение изменений

~~~bash
git clone https://github.com/RudovichBy/ut61e-logger.git
cd ut61e-logger
python -m venv venv
venv\Scripts\activate
pip install -r requirements-dev.txt
git checkout -b feature/amazing-feature
python main.py
git commit -m "Add amazing feature"
git push origin feature/amazing-feature
~~~

Затем откройте Pull Request.

### Стиль кода

- Следуйте **PEP 8**
- Используйте type hints; проект поддерживает Python 3.9+, поэтому в аннотациях
  предпочтительны `List[float]`, `Optional[float]` из `typing`
- Пишите docstrings для функций и классов
- Комментируйте сложную логику

~~~python
from typing import List


def calculate_average(values: List[float]) -> float:
    """Вычисляет среднее значение списка чисел.

    Args:
        values: список чисел

    Returns:
        Среднее значение

    Raises:
        ValueError: если список пустой
    """
    if not values:
        raise ValueError("Список не может быть пустым")
    return sum(values) / len(values)
~~~

### Чеклист перед PR

- [ ] Программа запускается без ошибок
- [ ] Существующие функции работают (график, таблица, экспорт, сравнение с эталоном)
- [ ] Новые функции протестированы
- [ ] В коде нет отладочных `print()`
- [ ] Обновлена документация и `CHANGELOG_DEV.md`

---

## 🌍 Переводы

Строки интерфейса живут в двух местах:
1. **`i18n.py`** — основной словарь `TRANSLATIONS` (`ru` / `en`)
2. **`main_window.py`** — встроенные словари отдельных подсистем:
   `COMMENT_UI_STRINGS`, `VALUE_UI_STRINGS` и строки блока сравнения с эталоном

Добавляя новый язык, обновите оба места. Технические имена точек
(VCC_CORE, GND…) одинаковы во всех языках.

---

## 📦 Структура проекта

~~~text
ut61e-logger/
├── main.py                  # Точка входа
├── main_window.py           # Главное окно, таблица, сравнение с эталоном
├── ut61e_driver.py          # Драйвер мультиметра (WCH / CP2110)
├── i18n.py                  # Локализация
├── icon.ico                 # Иконка приложения
├── requirements.txt         # Зависимости
├── requirements-dev.txt     # Зависимости для сборки (PyInstaller)
├── ut61e_logger.spec        # Spec для PyInstaller (UPX отключён)
├── LICENSE                  # MIT
├── CHANGELOG.md             # История изменений (RU)
├── CHANGELOG_EN.md          # История изменений (EN)
├── README.md
├── INSTALL.md
├── BUILD_EXE.md
├── TROUBLESHOOTING.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
└── docs/
    ├── USAGE.md
    └── screenshots/
~~~

Папки `patch/`, `bak/`, файл `CHANGELOG_DEV.md` и служебные скрипты
не публикуются (см. `.gitignore`).

---

## 📄 Лицензия

Внося изменения, вы соглашаетесь на распространение вашего кода под лицензией MIT.
