# -*- coding: utf-8 -*-
"""
Добавление детектора смены режима мультиметра в main_window.py
"""
import os
import shutil

print("🔧 Добавление детектора смены режима...")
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
    "\n",
]

# Находим метод update_ui и вставляем код
new_lines = []
in_update_ui = False
detector_inserted = False
found_target_line = False

for i, line in enumerate(lines):
    # Проверяем, вошли ли в метод update_ui
    if 'def update_ui(self):' in line:
        in_update_ui = True
        print(f"✅ Найден метод update_ui на строке {i+1}")
    
    # Если мы в методе update_ui и нашли нужную строку
    if in_update_ui and 'if not self.measurements: return' in line and not detector_inserted:
        # Вставляем код детектора ПЕРЕД этой строкой
        new_lines.extend(detector_code)
        detector_inserted = True
        found_target_line = True
        print(f"✅ Вставлен детектор смены режима перед строкой {i+1}")
    
    new_lines.append(line)
    
    # Если вышли из метода (следующий def на том же уровне отступа)
    if in_update_ui and line.strip().startswith('def ') and 'def update_ui' not in line:
        in_update_ui = False

# Проверяем результат
if detector_inserted:
    print(f"\n✅ Детектор смены режима успешно добавлен!")
    
    # Проверяем наличие поля last_mode_str
    content = ''.join(lines)
    if 'self.last_mode_str = None' in content:
        print("✅ Поле last_mode_str уже определено")
    else:
        print("⚠️  Поле last_mode_str не найдено - нужно добавить в __init__")
    
    # Сохраняем изменения
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    
    print("\n" + "=" * 60)
    print("✅ Готово!")
    print("\n🚀 Запускайте: python main.py")
    
else:
    print("\n❌ Не удалось найти место для вставки детектора")
    print("\n💡 Ручное решение:")
    print("   1. Откройте файл main_window.py")
    print("   2. Найдите метод update_ui")
    print("   3. Найдите строку: if not self.measurements: return")
    print("   4. Вставьте код детектора ПЕРЕД этой строкой:")
    print()
    print("   # Детектор смены режима мультиметра")
    print("   current_mode = latest.mode_str")
    print("   if self.last_mode_str is not None and current_mode != self.last_mode_str:")
    print("       self.measurements.clear()")
    print("       self.segment_values = []")
    print("       self.recorded_for_segment = False")
    print("       self.active_record_index = None")
    print("       self.last_was_ol = True")
    print("       self.reset_auto_record_state()")
    print("       self.auto_record_state = 'waiting'")
    print("       self.update_auto_state_label()")
    print("   self.last_mode_str = current_mode")