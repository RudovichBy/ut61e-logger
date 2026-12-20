# 🏗️ Сборка EXE-файла / Building EXE

Инструкция по упаковке программы в standalone EXE для Windows.

---

## 📋 Требования

- **Python 3.9 – 3.13** (рекомендуется 3.11 / 3.12)
- Виртуальное окружение с зависимостями
- **PyInstaller 6.x** (spec совместим и с 5.x)
- ~1 GB свободного места (кэш сборки + dist)

~~~cmd
venv\Scripts\activate
pip install -r requirements-dev.txt
~~~

---

## 🚀 Сборка (рекомендуемый способ)

~~~cmd
python build.py --clean
~~~

Результат: `dist\UT61E_Logger_v3.11.0.exe`

`build.py` проверяет наличие всех ресурсов (`icon.ico`, `CHANGELOG.md`,
`CHANGELOG_EN.md`, `LICENSE`, `README.md`) и вызывает PyInstaller со spec-файлом.

### Напрямую через spec

~~~cmd
pyinstaller --noconfirm --clean ut61e_logger.spec
~~~

### Одной командой (без spec)

~~~cmd
pyinstaller --noconfirm --clean --onefile --windowed ^
  --name "UT61E_Logger_v3.11.0" ^
  --icon "icon.ico" ^
  --collect-all numpy ^
  --add-data "icon.ico;." ^
  --add-data "CHANGELOG.md;." ^
  --add-data "CHANGELOG_EN.md;." ^
  --add-data "LICENSE;." ^
  --add-data "README.md;." ^
  --hidden-import=hid --hidden-import=openpyxl --hidden-import=pyqtgraph ^
  main.py
~~~

> ⚠️ Без `--collect-all numpy` возможен сбой «Importing the numpy C-extensions failed».
> Без `--add-data` для changelog вкладка «История версий» будет пустой.

---

## 🚫 UPX отключён — не включайте

В spec стоит `upx=False`. Сжатие UPX повреждает C-расширения numpy, и EXE
падает на других ПК с ошибкой импорта numpy. **Не добавляйте `--upx-dir`.**

---

## 📏 Размер файла

| Компонент | Размер |
|---|---|
| Python interpreter | ~15 MB |
| PyQt5 | ~50 MB |
| pyqtgraph | ~5 MB |
| numpy (полностью) | ~35 MB |
| hidapi + openpyxl | ~6 MB |
| **Итого** | **~110–140 MB** |

---

## 🔍 Отладочная сборка

~~~cmd
python build.py --debug --clean
dist\UT61E_Logger_v3.11.0_DEBUG.exe
~~~

Или запустите `run_debug.bat` — он найдёт свежий DEBUG-EXE и сохранит вывод
в `debug_log.txt`.

DEBUG-версия собирается с `--onefile`, `--console`, `--collect-all numpy`
и всеми ресурсами.

---

## 🐛 Возможные проблемы

| Ошибка | Причина и решение |
|---|---|
| `Unable to find … LICENSE` | Файл должен называться **LICENSE** (без `.txt`) и лежать в корне |
| `PYZ() got an unexpected keyword argument 'cipher'` / `Analysis has no attribute 'zipped_data'` | Spec от PyInstaller 5.x. Используйте актуальный `ut61e_logger.spec` из репозитория |
| `ModuleNotFoundError: No module named 'hid'` | `pip install hidapi`; в spec есть `hiddenimports=['hid', …]` |
| `Importing the numpy C-extensions failed` | Убедитесь, что `upx=False` и используется `collect_all('numpy')`; на целевом ПК установите VC++ Redistributable |
| `ImportError: DLL load failed` | [VC++ Redistributable x64](https://aka.ms/vs/17/release/vc_redist.x64.exe) |
| EXE открывается и сразу закрывается | Соберите DEBUG-версию и посмотрите текст ошибки |

---

## ✅ Тестирование EXE

1. Скопируйте EXE на ПК **без Python**
2. Проверьте:
   - подключение к мультиметру, график, статистику
   - автозапись и ручную запись
   - ручную правку показания (обычный шрифт, единица не меняется)
   - выпадающий список в колонке «Единица»
   - «⋯ Меню» → «Сравнить с эталоном…», статусы, подсветку, экспорт отчёта
   - восстановление таблицы после перезапуска (`last_session.json`)
   - экспорт CSV/XLSX, плавающее окно, темы, смену языка
   - «О программе» → «История версий» (RU и EN)

---

## 🧹 Очистка после сборки

~~~cmd
rmdir /s /q build
rmdir /s /q __pycache__
del *.spec.bak
~~~
