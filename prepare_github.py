# -*- coding: utf-8 -*-
"""
Подготовка проекта UNI-T UT61E+ Data Logger для публикации на GitHub
"""
import os

print("🚀 Подготовка проекта для GitHub...")
print("=" * 60)

report = []

def create_file(path, content, description):
    """Создаёт файл с проверкой существования"""
    if os.path.exists(path):
        report.append(f"[SKIP] {path} уже существует")
        return False
    
    dir_path = os.path.dirname(path)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path)
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    report.append(f"[OK]   Создан {path}")
    return True


# ==================== 1. .gitignore ====================
create_file('.gitignore', '''# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environment
venv/
ENV/
env/
.venv

# PyInstaller
*.manifest
*.spec.bak
build/
dist/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db
desktop.ini

# Backups
*.bak_*
*.backup
*.old

# Logs
*.log

# Temp files
*.tmp
*.temp
~*

# User data
*.csv
*.xlsx
*.xls
settings.ini

# Debug scripts
patch_v*.py
fix_*.py
diagnose_*.py
''', "Gitignore")


# ==================== 2. LICENSE ====================
create_file('LICENSE', '''MIT License

Copyright (c) 2026 UT61E+ Data Logger

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
''', "LICENSE")


# ==================== 3. README.md ====================
readme_content = '''# 🔌 UNI-T UT61E+ Data Logger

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
git clone <repository-url>
cd ut61e-logger

python -m venv venv
venv\\Scripts\\activate  # Windows

pip install -r requirements.txt
python main.py