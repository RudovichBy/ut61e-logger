# -*- coding: utf-8 -*-
"""
Универсальное добавление детектора смены режима
Ищет строку 'latest = self.measurements[-1]' и вставляет детектор ПОСЛЕ неё
"""
import os
import shutil

print("🔧 Добавление детектора смены режима (v2)...")
print("=" * 60)

path = 'main_window.py'

if not os.path.exists(path):
    print(f"❌ Файл {path} не найден!")
    exit(1)

# Создаём резервную копию
if not os.path.exists(path + '.bak_v220'):
    shutil.copy(path, path + '.bak_v220')
    print(f"✅ Создана резервная копия: {path}.bak_v220")

with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Код детектора для вставки
detector_code = [
    "\n",
    "        # Детектор смены режима мультиметра\n",
    "        current_mode = latest.mode_str\n",
    "        if self.last_mode_str is not None and current_mode != self.last_mode_str:\n",
    "            # Режим изменился — сбрасываем статистику и сегмент\n",
    "            self.measurements.clear()\n",
    "            self.segment_values = []\n",
    "            self.recorded_for_segment = False\n",
    "            self.active_record_index = None\n",
    "            self.last_was_ol = True\n",
    "            self.reset_auto_record_state()\n",
    "            self.auto_record_state = 'waiting'\n",
    "            self.update_auto_state_label()\n",
    "        self.last_mode_str = current_mode\n",
]

# === ДИАГНОСТИКА: показываем метод update_ui ===
print("\n🔍 Диагностика метода update_ui:")
print("-" * 60)

in_update_ui = False
update_ui_lines = []
update_ui_start = -1

for i, line in enumerate(lines):
    if 'def update_ui(self):' in line:
        in_update_ui = True
        update_ui_start = i
    
    if in_update_ui:
        update_ui_lines.append((i+1, line.rstrip()))
        # Метод заканчивается, когда начинается новый метод на том же уровне
        if len(update_ui_lines) > 1 and line.startswith('    def ') and 'def update_ui' not in line:
            break

# Показываем первые 30 строк метода
print(f"Метод update_ui начинается со строки {update_ui_start + 1}")
print(f"Всего строк в методе: {len(update_ui_lines)}")
print("\nПервые 30 строк метода:")
for line_num, line_text in update_ui_lines[:30]:
    marker = " >>>" if 'latest = self.measurements[-1]' in line_text else "    "
    print(f"{marker} {line_num:4d}: {line_text}")

print("-" * 60)

# === ПОИСК ТОЧКИ ВСТАВКИ ===
# Ищем строку 'latest = self.measurements[-1]' внутри update_ui
insert_after_line = -1
for i, line in enumerate(lines):
    if 'latest = self.measurements[-1]' in line:
        insert_after_line = i
        print(f"\n✅ Найдена точка вставки: строка {i+1}")
        print(f"   Текст: {line.rstrip()}")
        break

if insert_after_line == -1:
    print("\n❌ Не удалось найти строку 'latest = self.measurements[-1]'")
    print("\n💡 Ручное решение:")
    print("   1. Откройте файл main_window.py")
    print("   2. Найдите метод update_ui")
    print("   3. Найдите строку с 'latest = self.measurements[-1]'")
    print("   4. Вставьте код детектора ПОСЛЕ неё")
    exit(1)

# Проверяем, не вставлен ли уже детектор
next_line_idx = insert_after_line + 1
if next_line_idx < len(lines) and 'current_mode = latest.mode_str' in lines[next_line_idx]:
    print("\n⚠️  Детектор уже вставлен в этом месте!")
    exit(0)

# === ВСТАВКА КОДА ===
new_lines = lines[:insert_after_line + 1] + detector_code + lines[insert_after_line + 1:]

# Сохраняем
with open(path, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("\n✅ Детектор смены режима успешно добавлен!")

# === ПРОВЕРКА ПОСЛЕ ВСТАВКИ ===
print("\n📋 Проверка вставки (строки вокруг точки вставки):")
print("-" * 60)
with open(path, 'r', encoding='utf-8') as f:
    new_lines_check = f.readlines()

start = max(0, insert_after_line - 2)
end = min(len(new_lines_check), insert_after_line + len(detector_code) + 3)
for i in range(start, end):
    marker = " >>>" if 'current_mode = latest.mode_str' in new_lines_check[i] or 'self.last_mode_str = current_mode' in new_lines_check[i] else "    "
    print(f"{marker} {i+1:4d}: {new_lines_check[i].rstrip()}")

print("-" * 60)

# Проверяем наличие поля last_mode_str в __init__
content = ''.join(lines)
if 'self.last_mode_str = None' in content or 'self.last_mode_str = ' in content:
    print("\n✅ Поле last_mode_str определено в __init__")
else:
    print("\n⚠️  Поле last_mode_str НЕ определено в __init__")
    print("   Нужно добавить в метод __init__:")
    print("   self.last_mode_str = None")

print("\n" + "=" * 60)
print("✅ Готово!")
print("\n🚀 Запускайте: python main.py")