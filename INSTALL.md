# 🔧 Инструкция по установке / Installation Guide

Руководство по установке и запуску UNI-T UT61E+ Data Logger.

---

## 📋 Системные требования

| Параметр | Требование |
|---|---|
| ОС | Windows 10/11 (64-bit) |
| Python | **3.9 или выше** (рекомендуется 3.11 / 3.12) |
| ОЗУ | 2 GB (рекомендуется 4 GB) |
| Диск | 500 MB с виртуальным окружением |
| USB | свободный порт |

> ⚠️ `numpy>=1.26` не поддерживает Python 3.8 — минимальная версия **3.9**.
> Для Python 3.13 используется numpy 2.1+.
>
> Linux и macOS: код содержит платформенные проверки и запускается из исходников,
> но официально тестируется только Windows (готовый EXE — только Windows).

---

## 📦 Вариант 1: готовый EXE (рекомендуется)

1. Скачайте `UT61E_Logger_v3.11.0.exe` со страницы [Releases](../../releases)
2. Положите файл в папку **с правом записи** (рядом создаётся `last_session.json`)
3. Запустите двойным кликом — Python не требуется

Если программа не запускается, установите
[Visual C++ Redistributable x64](https://aka.ms/vs/17/release/vc_redist.x64.exe).

---

## 🐍 Вариант 2: установка из исходников

### Шаг 1. Установка Python

Скачайте с [python.org](https://www.python.org/downloads/) и отметьте
✅ **Add Python.exe to PATH** и ✅ **Install pip**.

~~~cmd
python --version
pip --version
~~~

Linux (Ubuntu/Debian):
~~~bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
~~~

### Шаг 2. Скачивание проекта

~~~cmd
git clone https://github.com/RudovichBy/ut61e-logger.git
cd ut61e-logger
~~~

Или **Code → Download ZIP** и распакуйте архив.

### Шаг 3. Виртуальное окружение

~~~cmd
python -m venv venv
venv\Scripts\activate
~~~

Linux / macOS: `source venv/bin/activate`

### Шаг 4. Установка зависимостей

~~~cmd
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
~~~

Для сборки EXE дополнительно: `pip install -r requirements-dev.txt`

### Шаг 5. Запуск программы

~~~cmd
python main.py
~~~

---

## 🔌 Подключение мультиметра

1. Включите мультиметр (переключатель из положения OFF)
2. Вставьте USB-адаптер в разъём на задней панели
3. Подключите USB-кабель к компьютеру
4. На экране мультиметра должен появиться значок **USB** или **SEND**;
   если значка нет — удерживайте **SELECT** 2–3 секунды
5. В программе нажмите **«Подключить»** — статус станет
   `Подключено (WCH HID)` или `Подключено (CP2110)`

---

## 🐛 Решение проблем

| Ошибка | Решение |
|---|---|
| `python не является внутренней или внешней командой` | Переустановите Python с галочкой «Add Python.exe to PATH» |
| `Unable to create process using …` | Пересоздайте окружение: `rmdir /s /q venv` → `python -m venv venv` → activate → `pip install -r requirements.txt` |
| `Connection failed: open failed` (CP2110) | Замените драйвер на WinUSB через [Zadig](https://zadig.akeo.ie/) |
| `ImportError: DLL load failed` | Установите [VC++ Redistributable x64](https://aka.ms/vs/17/release/vc_redist.x64.exe) |

Подробнее: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
