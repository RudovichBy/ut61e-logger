# 🔌 UNI-T UT61E+ Data Logger

<div align="center">

**Профессиональный логгер данных для мультиметра UNI-T UT61E+**

**Professional data logger for UNI-T UT61E+ multimeter**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![PyQt5](https://img.shields.io/badge/PyQt-5-green.svg)](https://pypi.org/project/PyQt5/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Version](https://img.shields.io/badge/version-3.0.0-orange.svg)]()
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)]()

[🇷🇺 Русский](#русский) | [🇬🇧 English](#english)

</div>

---

<a id="русский"></a>
## 🇷🇺 Русский

### 📖 Описание

**UNI-T UT61E+ Data Logger** — бесплатное приложение с открытым исходным кодом для записи и визуализации данных с мультиметра UNI-T UT61E+ через USB-адаптер.

**Поддерживаемые USB-адаптеры:**
- **WCH CH9329** (VID: 0x1A86, PID: 0xE429)
- **Silicon Labs CP2110** (VID: 0x10C4, PID: 0xEA80)

### ✨ Основные возможности

- 📈 **График в реальном времени** — визуализация показаний с частотой ~3 Hz
- 📋 **Таблица записей** — автозапись при касании щупом с редактируемыми комментариями
- 🔊 **Детектор шума** — фильтрация шума при измерении напряжения (настраиваемый порог)
- 🔴 **Выделение КЗ** — красным цветом выделяется короткое замыкание в режимах прозвонки и диода
- 💡 **Всплывающие подсказки** — подробные описания всех элементов интерфейса
- 💾 **Сохранение настроек** — автоматическое сохранение всех параметров при закрытии
- 🌍 **Двуязычный интерфейс** — русский и английский языки
- 📤 **Экспорт данных** — CSV и XLSX (Excel)
- 🖼️ **Иконка приложения** — профессиональный вид в панели задач

### 🚀 Быстрый старт

#### Вариант 1: Готовый EXE-файл (рекомендуется)

1. Скачайте последний релиз со страницы [Releases](../../releases)
2. Запустите `UT61E_Logger_v3.0.0.exe`
3. Подключите мультиметр через USB-адаптер
4. Готово! Программа автоматически определит адаптер

#### Вариант 2: Запуск из исходного кода

```bash
git clone https://github.com/RudovichBy/ut61e-logger.git
cd ut61e-logger

python -m venv venv
venv\Scripts\activate  # Windows

pip install -r requirements.txt
python main.py
```

Подробная инструкция: [INSTALL.md](INSTALL.md)

### 📋 Системные требования

- **ОС:** Windows 10/11 (64-bit)
- **Python:** 3.8 или выше (для запуска из исходников)
- **USB-адаптер:** WCH CH9329 или Silicon Labs CP2110
- **Мультиметр:** UNI-T UT61E+

### 📚 Документация

- [📖 Полное руководство пользователя](docs/USAGE.md)
- [🔧 Инструкция по установке](INSTALL.md)
- [🏗️ Сборка EXE-файла](BUILD_EXE.md)
- [🐛 Решение проблем](TROUBLESHOOTING.md)
- [📝 История изменений](CHANGELOG.md)

### 🛠️ Технологии

- **Python 3.8+** — основной язык
- **PyQt5** — графический интерфейс
- **pyqtgraph** — построение графиков
- **hidapi** — работа с USB HID устройствами
- **openpyxl** — экспорт в Excel


### 📌 Правила версионирования

Проект использует **Semantic Versioning** (семантическое версионирование):

| Тип изменения | Пример | Когда применяется |
|---------------|--------|-------------------|
| 🐛 **Патч / исправление бага** | 3.0.0 → 3.0.1 → 3.0.2 | Исправления ошибок, мелкие правки |
| ✨ **Новые функции** | 3.0.0 → 3.1.0 → 3.2.0 | Добавление новых возможностей |
| 🎯 **Мажорный релиз** | 3.0.0 → 4.0.0 | Крупные изменения, breaking changes |

Текущая версия: **3.0.0**

### 📄 Лицензия

Этот проект распространяется под лицензией [MIT](LICENSE).

### 🤝 Участие в проекте

Приветствуется любое участие! См. [CONTRIBUTING.md](CONTRIBUTING.md)

---

<a id="english"></a>
## 🇬🇧 English

### 📖 Description

**UNI-T UT61E+ Data Logger** is a free, open-source application for recording and visualizing data from the UNI-T UT61E+ multimeter via USB adapter.

**Supported USB adapters:**
- **WCH CH9329** (VID: 0x1A86, PID: 0xE429)
- **Silicon Labs CP2110** (VID: 0x10C4, PID: 0xEA80)

### ✨ Key Features

- 📈 **Real-time graph** — data visualization at ~3 Hz
- 📋 **Records table** — auto-recording on probe contact with editable comments
- 🔊 **Noise detector** — filters noise during voltage measurements (adjustable threshold)
- 🔴 **Short circuit highlighting** — red highlighting in continuity and diode modes
- 💡 **Tooltips** — detailed descriptions for all interface elements
- 💾 **Settings persistence** — automatic saving of all parameters on exit
- 🌍 **Bilingual interface** — Russian and English
- 📤 **Data export** — CSV and XLSX (Excel)
- 🖼️ **Application icon** — professional look in taskbar

### 🚀 Quick Start

#### Option 1: Ready EXE file (recommended)

1. Download the latest release from [Releases](../../releases)
2. Run `UT61E_Logger_v3.0.0.exe`
3. Connect the multimeter via USB adapter
4. Done!

#### Option 2: Run from source

```bash
git clone https://github.com/RudovichBy/ut61e-logger.git
cd ut61e-logger

python -m venv venv
venv\Scripts\activate  # Windows

pip install -r requirements.txt
python main.py
```

Detailed instructions: [INSTALL.md](INSTALL.md)

### 📋 System Requirements

- **OS:** Windows 10/11 (64-bit)
- **Python:** 3.8+ (for running from source)
- **USB adapter:** WCH CH9329 or Silicon Labs CP2110
- **Multimeter:** UNI-T UT61E+

### 📚 Documentation

- [📖 Complete user guide](docs/USAGE.md)
- [🔧 Installation guide](INSTALL.md)
- [🏗️ Building EXE file](BUILD_EXE.md)
- [🐛 Troubleshooting](TROUBLESHOOTING.md)
- [📝 Changelog](CHANGELOG.md)

### 🛠️ Technologies

- **Python 3.8+** — main language
- **PyQt5** — GUI framework
- **pyqtgraph** — plotting
- **hidapi** — USB HID devices
- **openpyxl** — Excel export


### 📌 Versioning Rules

The project uses **Semantic Versioning**:

| Change type | Example | When applied |
|-------------|---------|--------------|
| 🐛 **Patch / bug fix** | 3.0.0 → 3.0.1 → 3.0.2 | Bug fixes, minor tweaks |
| ✨ **New features** | 3.0.0 → 3.1.0 → 3.2.0 | Adding new functionality |
| 🎯 **Major release** | 3.0.0 → 4.0.0 | Major changes, breaking changes |

Current version: **3.0.0**

### 📄 License

This project is licensed under the [MIT License](LICENSE).

### 🤝 Contributing

Contributions are welcome! See [CONTRIBUTING.md](CONTRIBUTING.md)