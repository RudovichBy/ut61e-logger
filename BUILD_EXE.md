# 🏗️ Сборка EXE-файла / Building EXE File

Инструкция по упаковке программы в standalone EXE-файл для Windows.

---

## 📋 Требования / Requirements

- **Python:** 3.8 - 3.12 (для сборки)
- **Виртуальное окружение** с установленными зависимостями
- **~500 MB** свободного места на диске
- **PyInstaller** последней версии

---

## 🔧 Шаг 1: Установка PyInstaller / Step 1: Install PyInstaller

```cmd
venv\Scripts\activate
pip install pyinstaller
```

---

## 🚀 Шаг 2: Сборка EXE / Step 2: Build EXE

### Вариант А: Через spec-файл (рекомендуется)

```cmd
pyinstaller --noconfirm --clean ut61e_logger.spec
```

### Вариант Б: Одной командой

```cmd
pyinstaller ^
  --noconfirm ^
  --clean ^
  --onefile ^
  --windowed ^
  --name "UT61E_Logger_v2.3.14" ^
  --icon "icon.ico" ^
  --add-data "icon.ico;." ^
  --hidden-import=hid ^
  --hidden-import=openpyxl ^
  --hidden-import=pyqtgraph ^
  main.py
```

**Важные параметры:**

| Параметр | Описание |
|---|---|
| `--onefile` | Один EXE-файл (всё внутри) |
| `--windowed` | Без консольного окна |
| `--name` | Имя выходного файла |
| `--icon` | Иконка приложения |
| `--add-data` | Включить файлы в сборку |
| `--hidden-import` | Явно добавить модули |
| `--clean` | Очистить временные файлы |

---

## 📦 Шаг 3: Поиск EXE / Step 3: Find the EXE

После завершения сборки (2-5 минут) файл будет здесь:

```
dist\UT61E_Logger_v2.3.14.exe
```

---

## 📏 Размер файла / File Size

| Компонент | Размер |
|---|---|
| Python interpreter | ~15 MB |
| PyQt5 | ~50 MB |
| pyqtgraph | ~5 MB |
| numpy | ~30 MB |
| hidapi | ~1 MB |
| openpyxl | ~5 MB |
| **ИТОГО** | **~100-120 MB** |
| **С UPX-сжатием** | **~60-80 MB** |

---

## 🖼️ Добавление иконки / Adding Icon

Иконка `icon.ico` должна находиться в корне проекта.

### В spec-файле:

```python
datas = [('icon.ico', '.')]

exe = EXE(
    ...
    icon='icon.ico',
    ...
)
```

### Через команду:

```cmd
pyinstaller --onefile --windowed --name "UT61E_Logger_v2.3.14" --icon=icon.ico --add-data "icon.ico;." main.py
```

---

## 🔍 Отладочная сборка (с консолью) / Debug build

Если EXE сразу закрывается, соберите версию с консолью для просмотра ошибок:

```cmd
pyinstaller ^
  --noconfirm ^
  --clean ^
  --onefile ^
  --console ^
  --name "UT61E_Logger_DEBUG" ^
  --icon "icon.ico" ^
  --add-data "icon.ico;." ^
  --hidden-import=hid ^
  --hidden-import=openpyxl ^
  main.py
```

Запустите и посмотрите ошибки в консоли:

```cmd
dist\UT61E_Logger_DEBUG.exe
```

---

## 🐛 Возможные проблемы / Possible Issues

### Ошибка: `ModuleNotFoundError: No module named 'hid'`

**Решение:** Добавьте в `hiddenimports` в spec-файле:

```python
hiddenimports = ['hid', 'openpyxl', 'pyqtgraph']
```

### Ошибка: `ImportError: DLL load failed`

**Решение:** Установите Visual C++ Redistributable:

https://aka.ms/vs/17/release/vc_redist.x64.exe

### Программа запускается и сразу закрывается

**Решение:** Временно включите консоль в spec-файле:

```python
exe = EXE(
    ...
    console=True,  # Временно
    ...
)
```

---

## ✅ Тестирование EXE / Testing EXE

1. Скопируйте EXE на другой компьютер (без Python)
2. Запустите двойным кликом
3. Подключите мультиметр
4. Проверьте все функции:
   - ✅ Подключение к мультиметру
   - ✅ График в реальном времени
   - ✅ Таблица записей
   - ✅ Экспорт CSV и XLSX
   - ✅ Сохранение настроек
   - ✅ Иконка в окне и панели задач

---

## 🧹 Очистка после сборки / Cleanup after Build

```cmd
rmdir /s /q build
rmdir /s /q dist
rmdir /s /q __pycache__
del *.spec.bak
```

---

## 🎯 Итоговая команда для финальной сборки

```cmd
pyinstaller --noconfirm --clean --onefile --windowed --name "UT61E_Logger_v2.3.14" --icon "icon.ico" --add-data "icon.ico;." --hidden-import=hid --hidden-import=openpyxl --hidden-import=pyqtgraph main.py
```

Результат: `dist\UT61E_Logger_v2.3.14.exe`