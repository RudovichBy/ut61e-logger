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
2. Запустите установщик / Run the installer
3. **ВАЖНО / IMPORTANT:** На первом экране отметьте:
   - ✅ **"Add Python.exe to PATH"**
   - ✅ **"Install pip"**
4. Нажмите **"Install Now"**
5. После установки проверьте в командной строке:

```cmd
python --version
pip --version
```

### Linux (Ubuntu/Debian)

```bash
sudo apt update
sudo apt install python3 python3-pip python3-venv
```

---

## 💻 Установка программы / Program Installation

### Шаг 1: Скачивание проекта / Step 1: Download project

**Вариант А: Через Git (рекомендуется) / Option A: Via Git (recommended)**

```cmd
git clone https://github.com/{USERNAME}/ut61e-logger.git
cd ut61e-logger
```

**Вариант Б: Скачать ZIP / Option B: Download ZIP**

1. Перейдите на страницу репозитория / Go to repository page
2. Нажмите зелёную кнопку **"Code"** / Click green **"Code"** button
3. Выберите **"Download ZIP"** / Select **"Download ZIP"**
4. Распакуйте архив в удобную папку / Extract archive to convenient folder

---

### Шаг 2: Создание виртуального окружения / Step 2: Create virtual environment

```cmd
python -m venv venv
```

---

### Шаг 3: Активация окружения / Step 3: Activate environment

**Windows:**
```cmd
venv\Scripts\activate
```

**Linux/Mac:**
```bash
source venv/bin/activate
```

После активации в начале строки появится `(venv)`.

---

### Шаг 4: Установка зависимостей / Step 4: Install dependencies

```cmd
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements.txt
```

---

### Шаг 5: Запуск / Step 5: Run

```cmd
python main.py
```

---

## 🔌 Подключение мультиметра / Multimeter Connection

1. **Включите мультиметр** (поверните переключатель из положения OFF)
2. **Вставьте USB-адаптер** в разъём на задней панели мультиметра
3. **Подключите USB-кабель** от адаптера к компьютеру
4. **Активируйте передачу данных:**
   - На экране мультиметра должен появиться значок **USB** или **SEND**
   - Если значка нет — нажмите и удерживайте кнопку **SELECT** 2-3 секунды

### Проверка подключения / Connection verification

1. Запустите программу / Run the program
2. В строке статуса должно появиться:
   - `Подключено (WCH HID)` — для адаптера WCH CH9329
   - `Подключено (CP2110)` — для адаптера Silicon Labs CP2110

---

## 🐛 Решение проблем / Troubleshooting

### Ошибка: `python не является внутренней или внешней командой`

**Решение:** Переустановите Python, отметив **"Add Python.exe to PATH"**

### Ошибка: `Unable to create process using ...`

**Решение:** Пересоздайте виртуальное окружение:

```cmd
deactivate
rmdir /s /q venv
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Ошибка: `Connection failed: open failed` (для CP2110)

**Решение:** Используйте Zadig для замены драйвера на WinUSB:
1. Скачайте Zadig: https://zadig.akeo.ie/
2. Запустите от имени администратора
3. **Options → List All Devices**
4. Выберите **CP2110** (VID 10C4, PID EA80)
5. Замените драйвер на **WinUSB**
6. Перезагрузите компьютер

Подробное решение проблем: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)