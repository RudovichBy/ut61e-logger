# -*- coding: utf-8 -*-
"""
Восстановление класса MainWindow из последнего рабочего бэкапа.
"""
import os
import sys
import re
import shutil
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Пути
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BAK_DIR = os.path.join(ROOT_DIR, 'bak')
MAIN_WINDOW = os.path.join(ROOT_DIR, 'main_window.py')

print("=" * 60)
print("🔧 ВОССТАНОВЛЕНИЕ КЛАССА MainWindow")
print("=" * 60)

# 1. Проверяем текущий файл
print("\n1. Проверка текущего main_window.py...")
with open(MAIN_WINDOW, 'r', encoding='utf-8') as f:
    current_content = f.read()

if 'class MainWindow(QMainWindow):' in current_content:
    print("   ✅ Класс MainWindow найден в текущем файле")
    print("   Проблема может быть в другом месте.")
else:
    print("   ❌ Класс MainWindow ОТСУТСТВУЕТ в текущем файле!")

# 2. Ищем бэкапы
print("\n2. Поиск бэкапов в папке bak/...")
if not os.path.exists(BAK_DIR):
    print(f"   ❌ Папка bak/ не найдена: {BAK_DIR}")
    sys.exit(1)

bak_files = sorted(Path(BAK_DIR).glob('main_window.py.bak_*'), reverse=True)
print(f"   Найдено бэкапов: {len(bak_files)}")

# 3. Ищем бэкап с классом MainWindow
print("\n3. Поиск рабочего бэкапа...")
working_backup = None

for bak_file in bak_files:
    with open(bak_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    if 'class MainWindow(QMainWindow):' in content:
        working_backup = bak_file
        print(f"   ✅ Найден рабочий бэкап: {bak_file.name}")
        break
    else:
        print(f"   ⚠️  {bak_file.name} — класс MainWindow отсутствует")

if not working_backup:
    print("\n   ❌ Не удалось найти рабочий бэкап с классом MainWindow!")
    print("   Попробуйте:")
    print("   1. Проверить папку bak/ вручную")
    print("   2. Или восстановить из системы контроля версий (Git)")
    sys.exit(1)

# 4. Восстанавливаем файл
print(f"\n4. Восстановление из {working_backup.name}...")
shutil.copy2(working_backup, MAIN_WINDOW)
print(f"   ✅ Файл восстановлен из {working_backup.name}")

# 5. Проверяем восстановление
with open(MAIN_WINDOW, 'r', encoding='utf-8') as f:
    restored_content = f.read()

if 'class MainWindow(QMainWindow):' in restored_content:
    print("   ✅ Класс MainWindow успешно восстановлен!")
else:
    print("   ❌ Ошибка: класс MainWindow не найден после восстановления!")
    sys.exit(1)

# 6. Проверяем наличие AboutDialog
print("\n5. Проверка наличия AboutDialog...")
if 'class AboutDialog(QDialog):' in restored_content:
    print("   ✅ Класс AboutDialog присутствует")
else:
    print("   ⚠️  Класс AboutDialog отсутствует (будет добавлен позже)")

# 7. Проверяем синтаксис
print("\n6. Проверка синтаксиса...")
try:
    compile(restored_content, 'main_window.py', 'exec')
    print("   ✅ Синтаксис корректен")
except SyntaxError as e:
    print(f"   ❌ Синтаксическая ошибка: строка {e.lineno}: {e.text}")

print("\n" + "=" * 60)
print("✅ ВОССТАНОВЛЕНИЕ ЗАВЕРШЕНО")
print("=" * 60)
print("\n📋 СЛЕДУЮЩИЕ ШАГИ:")
print("1. Запустите программу: python main.py")
print("2. Если программа работает — отлично!")
print("3. Если нужны дополнительные изменения — сообщите")