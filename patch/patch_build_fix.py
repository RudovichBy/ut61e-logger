# -*- coding: utf-8 -*-
"""
Патч для build.py:
Исправление ошибки "the following arguments are required: scriptname"
Добавляет main.py в команду сборки в режиме --debug
"""
import os
import sys

print("🔧 Исправление build.py...")
print("=" * 60)

path = 'build.py'
if not os.path.exists(path):
    print(f"❌ Файл {path} не найден!")
    sys.exit(1)

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# ===========================================================================
# 1. Исправление команды сборки в режиме debug
# ===========================================================================
print("\n1. Исправление команды сборки в режиме --debug...")

# Старый код (проблемный)
old_debug_code = """    if debug:
        cmd.extend(['--console', '--name', EXE_NAME + '_DEBUG'])
        print("🔧 Сборка DEBUG-версии (с консолью)...")"""

# Новый код (с main.py)
new_debug_code = """    if debug:
        cmd.extend(['--console', '--name', EXE_NAME + '_DEBUG', 'main.py'])
        print("🔧 Сборка DEBUG-версии (с консолью)...")"""

if old_debug_code in content:
    content = content.replace(old_debug_code, new_debug_code, 1)
    print("✅ Исправлена команда сборки в режиме --debug")
else:
    print("⚠️  Не удалось найти точный код для замены")
    print("   Пробуем альтернативный поиск...")
    
    # Альтернативный поиск
    if "cmd.extend(['--console', '--name', EXE_NAME + '_DEBUG'])" in content:
        content = content.replace(
            "cmd.extend(['--console', '--name', EXE_NAME + '_DEBUG'])",
            "cmd.extend(['--console', '--name', EXE_NAME + '_DEBUG', 'main.py'])"
        )
        print("✅ Исправлена команда сборки (альтернативный способ)")
    else:
        print("❌ Не удалось найти команду для исправления")
        sys.exit(1)

# ===========================================================================
# 2. Проверка синтаксиса
# ===========================================================================
print("\n2. Проверка синтаксиса...")
try:
    compile(content, path, 'exec')
    print("✅ Синтаксис корректен")
except SyntaxError as e:
    print(f"❌ Синтаксическая ошибка: {e}")
    sys.exit(1)

# ===========================================================================
# 3. Сохранение файла
# ===========================================================================
with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("\n" + "=" * 60)
print("✅ Исправление применено!")
print("=" * 60)
print("\n📋 ТЕПЕРЬ ЗАПУСТИТЕ:")
print("python build.py --debug")
print("\nКоманда будет:")
print("pyinstaller --noconfirm --console --name UT61E_Logger_v3.3.13_DEBUG main.py")