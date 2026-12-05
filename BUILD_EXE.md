# 🏗️ Сборка EXE-файла / Building EXE File

Инструкция по упаковке программы в standalone EXE-файл для Windows.

Instructions for packaging the program into a standalone EXE file for Windows.

---

## 📋 Требования / Requirements

- **Python:** 3.8 - 3.12 (для сборки / for building)
- **Виртуальное окружение** с установленными зависимостями
- **~500 MB** свободного места на диске
- **PyInstaller** последней версии

---

## 🔧 Шаг 1: Установка PyInstaller / Step 1: Install PyInstaller

```cmd
# Активируйте виртуальное окружение / Activate virtual environment
venv\Scripts\activate

# Установите PyInstaller / Install PyInstaller
pip install pyinstaller