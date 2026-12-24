# 🔌 UNI-T UT61E+ Data Logger

<div align="center">

**Профессиональный логгер данных для мультиметра UNI-T UT61E+**

Professional data logger for UNI-T UT61E+ multimeter

![Python](https://img.shields.io/badge/python-3.9+-blue.svg)
![PyQt](https://img.shields.io/badge/PyQt-5-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)
![Version](https://img.shields.io/badge/version-3.13.0-orange.svg)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)

[🇷🇺 Русский](#русский) | [🇬🇧 English](#english)

</div>

---

<a id="русский"></a>
## 🇷🇺 Русский

### 📖 Описание

**UNI-T UT61E+ Data Logger** — бесплатное приложение с открытым исходным кодом для записи,
визуализации и сравнения измерений с мультиметра UNI-T UT61E+ через USB-адаптер.

Поддерживаемые USB-адаптеры:
- **WCH CH9329** (VID: 0x1A86, PID: 0xE429)
- **Silicon Labs CP2110** (VID: 0x10C4, PID: 0xEA80)

### ✨ Основные возможности

- 📈 **График в реальном времени** — визуализация показаний ~3 Hz
- ⏸ **Пауза и ручной масштаб графика** — зум не сбрасывается, меню pyqtgraph работает
- ⏸ **Пауза и ручной масштаб графика** — заморозка отрисовки, зум не сбрасывается, меню pyqtgraph работает
- ⏸ **Пауза и ручной масштаб графика** — заморозка отрисовки, зум не сбрасывается
- 📋 **Таблица записей** — автозапись при касании щупом, детектор шума
- 🔬 **Индикаторы прибора** — имя модели, AUTO/MANUAL, DC/AC, MIN/MAX/PEAK, аналоговая шкала
- 🔬 **Индикаторы прибора** — имя модели, AUTO/MANUAL, DC/AC, MIN/MAX/PEAK, шкала
- 📐 **Сравнение с эталоном** — импорт эталонной таблицы CSV/XLSX, допуски, статусы и отчёт об отклонениях
- ✏️ **Ручное редактирование показаний** — число или `OL` с валидацией
- 🔧 **Выпадающий список единиц измерения** — Ω, kΩ, MΩ, V, mV, A, mA, uA/μA, Hz, F, mF, uF/μF, nF, pF, °C, °F, %, dB, H, B, NCV
- 🔗 **Привязка измерений к строке** — обновление выделенной строки в реальном времени
- 💾 **JSON-сессия таблицы** — автосохранение рядом с EXE и восстановление при старте
- 🌈 **Цветовая индикация диода** — КЗ / Шоттки / кремний / LED
- 🔴 **Выделение КЗ** в режимах прозвонки и диода с настраиваемыми порогами
- 🎛 **Управление мультиметром** (экспериментально) — HOLD, REL, подсветка, RANGE
- 🎛 **Управление мультиметром** (экспериментально) — HOLD, REL, подсветка, фиксация диапазона
- 💬 **Пресеты комментариев** (RU/EN) с управлением списком
- 🔤 **Настройка шрифта таблицы** — размер 6–28 и жирность
- 📌 **Плавающее окно** — поверх всех окон, прозрачность, сворачивание, темы
- 🪟 **Интерфейс в стиле Windows 11** — тёмная и светлая темы
- 💡 **Всплывающие подсказки**, 🌍 **RU/EN интерфейс**
- 📤 **Экспорт данных** — CSV и XLSX (Excel) с учётом видимости колонок

### 📸 Скриншоты

![Главное окно](docs/screenshots/main_window.png)
![Таблица записей](docs/screenshots/table_view.png)
![Настройки автозаписи](docs/screenshots/settings.png)
![Выделение КЗ](docs/screenshots/short_circuit.png)
![Экспорт данных](docs/screenshots/export.png)

### 🚀 Быстрый старт

#### Вариант 1: готовый EXE (рекомендуется)

1. Скачайте последний релиз со страницы [Releases](../../releases)
2. Запустите `UT61E_Logger_v3.13.0.exe`
3. Подключите мультиметр через USB-адаптер и нажмите «Подключить»

> Файл сессии `last_session.json` создаётся рядом с EXE — папка должна быть доступна для записи.

#### Вариант 2: запуск из исходников

~~~bash
git clone https://github.com/RudovichBy/ut61e-logger.git
cd ut61e-logger
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
~~~

Подробная инструкция: [INSTALL.md](INSTALL.md)

### 📋 Системные требования

- **ОС:** Windows 10/11 (64-bit)
- **Python:** 3.9 или выше (для запуска из исходников)
- **USB-адаптер:** WCH CH9329 или Silicon Labs CP2110
- **Мультиметр:** UNI-T UT61E+

### 📚 Документация

- [📖 Руководство пользователя](docs/USAGE.md)
- [🔧 Установка](INSTALL.md)
- [🏗️ Сборка EXE](BUILD_EXE.md)
- [🐛 Решение проблем](TROUBLESHOOTING.md)
- [📝 История изменений](CHANGELOG.md)
- [🤝 Участие в проекте](CONTRIBUTING.md)

### 🛠️ Технологии

Python 3.9+ • PyQt5 • pyqtgraph • hidapi • NumPy • openpyxl

### 📄 Лицензия

Проект распространяется под лицензией [MIT](LICENSE).

### 🤝 Участие в проекте

Приветствуется любое участие! См. [CONTRIBUTING.md](CONTRIBUTING.md)

---

<a id="english"></a>
## 🇬🇧 English

### 📖 Description

**UNI-T UT61E+ Data Logger** is a free, open-source application for recording, visualizing
and comparing measurements from the UNI-T UT61E+ multimeter via a USB adapter.

Supported USB adapters:
- **WCH CH9329** (VID: 0x1A86, PID: 0xE429)
- **Silicon Labs CP2110** (VID: 0x10C4, PID: 0xEA80)

### ✨ Key Features

- 📈 **Real-time graph** — readings visualization at ~3 Hz
- ⏸ **Graph pause and manual zoom** — zoom is preserved, pyqtgraph menu works
- ⏸ **Graph pause and manual zoom** — freeze rendering, zoom is preserved, pyqtgraph menu works
- ⏸ **Graph pause and manual zoom** — freeze rendering, zoom is preserved
- 📋 **Records table** — auto-record on probe contact, noise detector
- 🔬 **Device indicators** — model name, AUTO/MANUAL, DC/AC, MIN/MAX/PEAK, analog bargraph
- 🔬 **Device indicators** — model name, AUTO/MANUAL, DC/AC, MIN/MAX/PEAK, bargraph
- 📐 **Reference comparison** — import a reference CSV/XLSX table, tolerances, statuses and a deviation report
- ✏️ **Manual reading editing** — a number or `OL`, with validation
- 🔧 **Unit dropdown** — Ω, kΩ, MΩ, V, mV, A, mA, uA/μA, Hz, F, mF, uF/μF, nF, pF, °C, °F, %, dB, H, B, NCV
- 🔗 **Live link to a row** — the selected row updates in real time
- 💾 **JSON table session** — autosave next to the EXE and restore on startup
- 🌈 **Diode color indication** — short / Schottky / silicon / LED
- 🔴 **Short-circuit highlighting** with adjustable thresholds
- 🎛 **Multimeter control** (experimental) — HOLD, REL, backlight, RANGE
- 🎛 **Multimeter control** (experimental) — HOLD, REL, backlight, range lock
- 💬 **Comment presets** (RU/EN) with list management
- 🔤 **Table font settings** — size 6–28 and bold
- 📌 **Floating window** — always on top, opacity, collapse, themes
- 🪟 **Windows 11 style interface** — dark and light themes
- 💡 **Tooltips**, 🌍 **RU/EN interface**
- 📤 **Data export** — CSV and XLSX (Excel) respecting column visibility

### 🚀 Quick Start

#### Option 1: ready EXE (recommended)

1. Download the latest release from [Releases](../../releases)
2. Run `UT61E_Logger_v3.13.0.exe`
3. Connect the multimeter via the USB adapter and press Connect

> The session file `last_session.json` is created next to the EXE — the folder must be writable.

#### Option 2: run from source

~~~bash
git clone https://github.com/RudovichBy/ut61e-logger.git
cd ut61e-logger
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python main.py
~~~

Detailed instructions: [INSTALL.md](INSTALL.md)

### 📋 System Requirements

- **OS:** Windows 10/11 (64-bit)
- **Python:** 3.9+ (for running from source)
- **USB adapter:** WCH CH9329 or Silicon Labs CP2110
- **Multimeter:** UNI-T UT61E+

### 📚 Documentation

- [📖 User guide](docs/USAGE.md)
- [🔧 Installation](INSTALL.md)
- [🏗️ Building EXE](BUILD_EXE.md)
- [🐛 Troubleshooting](TROUBLESHOOTING.md)
- [📝 Changelog](CHANGELOG_EN.md)
- [🤝 Contributing](CONTRIBUTING.md)

### 🛠️ Technologies

Python 3.9+ • PyQt5 • pyqtgraph • hidapi • NumPy • openpyxl

### 📄 License

This project is licensed under the [MIT License](LICENSE).

### 🤝 Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md)
