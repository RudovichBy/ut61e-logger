# -*- coding: utf-8 -*-
"""
Патч для create_docs.py:
Заменяет все вхождения YOUR_USERNAME на значение переменной USERNAME
во всех создаваемых файлах.
"""
import os
import re

print("🔧 Исправление create_docs.py...")
print("=" * 60)

path = 'create_docs.py'
if not os.path.exists(path):
    print(f"❌ Файл {path} не найден!")
    exit(1)

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# ===========================================================================
# 1. Находим функцию write_file и оборачиваем её
# ===========================================================================
print("\n1. Модификация функции write_file...")

# Находим определение функции write_file
old_func = """def write_file(path, content, description):
    \"\"\"Создаёт файл с проверкой существования\"\"\"
    if os.path.exists(path):
        # Создаём бэкап
        backup = path + '.bak_before_create_docs'
        shutil.copy(path, backup)
        report.append(f"[UPDATE] {path} (бэкап: {backup})")
    else:
        report.append(f"[CREATE] {path}")

    dir_path = os.path.dirname(path)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path)

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)"""

new_func = """def write_file(path, content, description):
    \"\"\"Создаёт файл с проверкой существования и заменой USERNAME\"\"\"
    # v3.3.13: Заменяем YOUR_USERNAME на актуальное значение USERNAME
    content = content.replace('YOUR_USERNAME', USERNAME)
    
    if os.path.exists(path):
        # Создаём бэкап
        backup = path + '.bak_before_create_docs'
        shutil.copy(path, backup)
        report.append(f"[UPDATE] {path} (бэкап: {backup})")
    else:
        report.append(f"[CREATE] {path}")

    dir_path = os.path.dirname(path)
    if dir_path and not os.path.exists(dir_path):
        os.makedirs(dir_path)

    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)"""

if old_func in content:
    content = content.replace(old_func, new_func, 1)
    print("✅ Функция write_file обновлена")
else:
    print("⚠️  Не удалось найти точное определение write_file")
    print("   Пробуем альтернативный поиск...")
    
    # Альтернативный поиск через regex
    pattern = r'(def write_file\(path, content, description\):.*?)(    with open\(path, \'w\', encoding=\'utf-8\'\) as f:\n        f\.write\(content\))'
    match = re.search(pattern, content, re.DOTALL)
    
    if match:
        func_start = match.group(1)
        func_end = match.group(2)
        
        # Добавляем replace перед записью
        new_func = func_start + "    # v3.3.13: Заменяем YOUR_USERNAME на USERNAME\n    content = content.replace('YOUR_USERNAME', USERNAME)\n\n    " + func_end
        
        content = content.replace(match.group(0), new_func, 1)
        print("✅ Функция write_file обновлена (альтернативный способ)")
    else:
        print("❌ Не удалось найти функцию write_file")

# ===========================================================================
# 2. Проверка синтаксиса
# ===========================================================================
print("\n2. Проверка синтаксиса...")
try:
    compile(content, path, 'exec')
    print("✅ Синтаксис корректен")
except SyntaxError as e:
    print(f"❌ Синтаксическая ошибка: {e}")
    exit(1)

# ===========================================================================
# 3. Сохраняем файл
# ===========================================================================
with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("\n" + "=" * 60)
print("✅ Патч применён!")
print("=" * 60)
print("\n📋 ТЕПЕРЬ:")
print("1. Запустите: python create_docs.py")
print("2. Проверьте созданные файлы — YOUR_USERNAME должен быть заменён на RudovichBy")
print("\n🔍 Проверьте файлы:")
print("   - README.md")
print("   - INSTALL.md")
print("   - CONTRIBUTING.md")
print("   - .github/ISSUE_TEMPLATE/bug_report.md")