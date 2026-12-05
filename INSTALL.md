# 🔧 Инструкция по установке / Installation Guide

Подробное руководство по установке и запуску UNI-T UT61E+ Data Logger.

Detailed guide for installing and running UNI-T UT61E+ Data Logger.

---

## 📋 Системные требования / System Requirements

### Минимальные / Minimum

| Параметр / Parameter | Требование / Requirement |
|---|---|
| **ОС / OS** | Windows 10/11 (64-bit), Linux, macOS |
| **Python** | 3.8 или выше / 3.8 or higher |
| **ОЗУ / RAM** | 2 GB |
| **Диск / Disk** | 500 MB (с виртуальным окружением / with virtual environment) |
| **USB** | Свободный порт / Free port |

### Рекомендуемые / Recommended

| Параметр / Parameter | Требование / Requirement |
|---|---|
| **Python** | 3.11 (наиболее стабильная версия / most stable version) |
| **ОЗУ / RAM** | 4 GB и более / 4 GB or more |

> ⚠️ **Важно / Important:** Для Python 3.12+ требуется numpy 2.0+. Если возникают проблемы с установкой, используйте Python 3.11.
> 
> For Python 3.12+ numpy 2.0+ is required. If you have installation issues, use Python 3.11.

---

## 🐍 Установка Python / Python Installation

### Windows

1. Скачайте Python 3.11 с [python.org](https://www.python.org/downloads/release/python-3119/)
   Download Python 3.11 from [python.org](https://www.python.org/downloads/release/python-3119/)

2. Запустите установщик / Run the installer

3. **ВАЖНО / IMPORTANT:** На первом экране отметьте:
   - ✅ **"Add Python.exe to PATH"**
   - ✅ **"Install pip"**

4. Нажмите **"Install Now"** / Click **"Install Now"**

5. После установки проверьте в командной строке:
   After installation, verify in command prompt:

```cmd
python --version
pip --version