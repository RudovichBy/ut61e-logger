# 🔌 UNI-T UT61E+ Data Logger

<div align="center">

**Профессиональный логгер данных для мультиметра UNI-T UT61E+**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![PyQt5](https://img.shields.io/badge/PyQt-5-green.svg)](https://pypi.org/project/PyQt5/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Version](https://img.shields.io/badge/version-2.3.14-orange.svg)]()
[![Platform](https://img.shields.io/badge/platform-Windows-lightgrey.svg)]()

[🇷🇺 Русский](#русский) | [🇬🇧 English](#english)

</div>

---

<a id="русский"></a>
## 🇷🇺 Русский

### 📖 Описание

**UNI-T UT61E+ Data Logger** — бесплатное приложение с открытым исходным кодом для записи и визуализации данных с мультиметра UNI-T UT61E+ через USB-адаптер.

Поддерживаемые USB-адаптеры:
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
2. Запустите `UT61E_Logger_v2.3.14.exe`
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