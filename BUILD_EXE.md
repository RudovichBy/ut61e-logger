# 🏗️ Сборка EXE-файла / Building EXE File

Инструкция по упаковке программы в standalone EXE-файл для Windows.

---

## 📋 Требования / Requirements

- **Python:** 3.8 - 3.12
- **Виртуальное окружение** с установленными зависимостями
- **~500 MB** свободного места на диске
- **PyInstaller** последней версии

---

## 🚀 Быстрая сборка (рекомендуется)

### Шаг 1: Установка PyInstaller

```cmd
venv\Scripts\activate
pip install pyinstaller
```

### Шаг 2: Сборка EXE

```cmd
python build.py
```

Результат: `dist\UT61E_Logger_v3.3.13.exe`

### Шаг 3: Очистка (опционально)

```cmd
python build.py --clean
```

---

## 🔍 Отладочная сборка (с консолью)

Если EXE сразу закрывается, соберите версию с консолью для просмотра ошибок:

```cmd
python build.py --debug
```

Результат: `dist\UT61E_Logger_v3.3.13_DEBUG.exe`

Запустите из командной строки и посмотрите ошибки:

```cmd
dist\UT61E_Logger_v3.3.13_DEBUG.exe
```

---

## 📦 Сборка через spec-файл (вручную)

```cmd
pyinstaller --noconfirm --clean ut61e_logger.spec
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

## 🐛 Возможные проблемы / Possible Issues

### Ошибка: `ModuleNotFoundError: No module named 'hid'`

**Решение:** Убедитесь, что `hid` указан в `hiddenimports` в spec-файле.

### Ошибка: `ImportError: DLL load failed`

**Решение:** Установите Visual C++ Redistributable:

https://aka.ms/vs/17/release/vc_redist.x64.exe

### Программа запускается и сразу закрывается

**Решение:** Соберите DEBUG-версию:

```cmd
python build.py --debug
dist\UT61E_Logger_v3.3.13_DEBUG.exe
```

---

## ✅ Тестирование EXE / Testing EXE

1. Скопируйте EXE на другой компьютер (без Python)
2. Запустите двойным кликом
3. Подключите мультиметр через USB-адаптер
4. Проверьте все функции:
   - ✅ Подключение к мультиметру
   - ✅ График в реальном времени
   - ✅ Таблица записей
   - ✅ Экспорт CSV и XLSX
   - ✅ Сохранение настроек
   - ✅ Переключение языка RU/EN
   - ✅ Плавающее окно
   - ✅ Переключение темы
   - ✅ Окно "О программе"

---

## 🧹 Очистка после сборки / Cleanup after Build

```cmd
rmdir /s /q build
rmdir /s /q dist
del *.spec.bak
```

---

## 📁 Структура проекта после сборки

```
ut61e-logger/
├── main.py
├── main_window.py
├── ut61e_driver.py
├── i18n.py
├── icon.ico
├── build.py              ← Скрипт сборки
├── ut61e_logger.spec     ← Spec-файл для PyInstaller
├── requirements.txt
├── README.md
├── LICENSE
├── CHANGELOG.md
├── CHANGELOG_EN.md
├── dist/
│   └── UT61E_Logger_v3.3.13.exe  ← Готовый EXE
└── ...
```

---

## 🎯 Итоговые команды

```cmd
# Установка зависимостей
pip install -r requirements.txt
pip install pyinstaller

# Сборка
python build.py

# Отладочная сборка
python build.py --debug

# Очистка
python build.py --clean
```