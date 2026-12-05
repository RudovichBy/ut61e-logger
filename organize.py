# -*- coding: utf-8 -*-
"""
Организация проекта: перемещение патчей и бэкапов в отдельные папки.
"""
import os
import shutil
import glob

print("🗂️  Организация проекта...")
print("=" * 60)

# Создаём папки
for folder in ['patch', 'bak']:
    if not os.path.exists(folder):
        os.makedirs(folder)
        print(f"[OK]   Создана папка: {folder}/")
    else:
        print(f"[SKIP] Папка {folder}/ уже существует")

# Перемещаем файлы патчей
patch_patterns = ['patch_v*.py', 'patch_*.py', 'fix_*.py', 'diagnose_*.py',
                  'create_docs.py', 'check_docs.py', 'organize.py']
patch_count = 0

for pattern in patch_patterns:
    for file in glob.glob(pattern):
        if file == 'organize.py':
            continue  # Этот скрипт не перемещаем
        target = os.path.join('patch', file)
        if not os.path.exists(target):
            shutil.move(file, target)
            print(f"[MOVE] {file} -> patch/{file}")
            patch_count += 1
        else:
            print(f"[SKIP] patch/{file} уже существует")

# Перемещаем файлы бэкапов
bak_patterns = ['*.bak_*', '*.backup', '*.old']
bak_count = 0

for pattern in bak_patterns:
    for file in glob.glob(pattern):
        target = os.path.join('bak', file)
        if not os.path.exists(target):
            shutil.move(file, target)
            print(f"[MOVE] {file} -> bak/{file}")
            bak_count += 1
        else:
            print(f"[SKIP] bak/{file} уже существует")

print("\n" + "=" * 60)
print(f"✅ Перемещено патчей: {patch_count}")
print(f"✅ Перемещено бэкапов: {bak_count}")
print("=" * 60)
print("\n📁 Структура проекта теперь чище!")
print("   Папки patch/ и bak/ игнорируются Git.")