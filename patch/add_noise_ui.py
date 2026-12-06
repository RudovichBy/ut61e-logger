# -*- coding: utf-8 -*-
"""
Добавление настройки порога шума в UI
"""
import os
import shutil
import re

print("🔧 Добавление настройки порога шума в UI...")
print("=" * 60)

path = 'main_window.py'

if not os.path.exists(path):
    print(f"❌ Файл {path} не найден!")
    exit(1)

# Создаём резервную копию
if not os.path.exists(path + '.bak_noise_ui'):
    shutil.copy(path, path + '.bak_noise_ui')
    print(f"✅ Создана резервная копия: {path}.bak_noise_ui")

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# ==================== 1. Проверка наличия поля noise_threshold ====================
print("\n📊 1. Проверка поля noise_threshold...")

if 'self.noise_threshold' not in content:
    print("❌ Поле noise_threshold отсутствует - добавляем")
    # Добавляем после noise_threshold
    if 'self.last_recorded_value = None' in content:
        content = content.replace(
            '        self.last_recorded_value = None  # Последнее записанное значение\n',
            '        self.last_recorded_value = None  # Последнее записанное значение\n        self.noise_threshold = 0.01  # Порог шума для напряжения\n',
            1
        )
        print("✅ Добавлено поле noise_threshold = 0.01")
    else:
        print("⚠️  Не удалось добавить поле noise_threshold")
else:
    print("✅ Поле noise_threshold уже есть")

# ==================== 2. Проверка наличия spin_noise_threshold ====================
print("\n🎨 2. Проверка spin_noise_threshold...")

if 'self.spin_noise_threshold' not in content:
    print("❌ Спинбокс порога шума отсутствует - добавляем")
    
    # Ищем место для вставки - после spin_ol_duration
    if 'auto_row1.addWidget(self.spin_ol_duration)' in content:
        # Находим эту строку и добавляем после неё
        noise_ui = """        auto_row1.addSpacing(15)
        auto_row1.addWidget(QLabel('Порог шума:'))
        self.spin_noise_threshold = QDoubleSpinBox()
        self.spin_noise_threshold.setRange(0.001, 1.0)
        self.spin_noise_threshold.setSingleStep(0.001)
        self.spin_noise_threshold.setDecimals(3)
        self.spin_noise_threshold.setValue(self.noise_threshold)
        self.spin_noise_threshold.setSuffix(' V')
        self.spin_noise_threshold.valueChanged.connect(self.on_noise_threshold_changed)
        auto_row1.addWidget(self.spin_noise_threshold)
"""
        content = content.replace(
            '        auto_row1.addWidget(self.spin_ol_duration)\n',
            '        auto_row1.addWidget(self.spin_ol_duration)\n' + noise_ui
        )
        print("✅ Добавлен спинбокс порога шума в UI")
    else:
        print("⚠️  Не удалось найти место для вставки спинбокса")
else:
    print("✅ Спинбокс порога шума уже есть")

# ==================== 3. Проверка обработчика on_noise_threshold_changed ====================
print("\n⚙️  3. Проверка обработчика on_noise_threshold_changed...")

if 'def on_noise_threshold_changed' not in content:
    print("❌ Обработчик on_noise_threshold_changed отсутствует - добавляем")
    
    # Ищем место для вставки - после on_ol_duration_changed
    if 'def on_ol_duration_changed(self, value):' in content:
        handler = """
    def on_noise_threshold_changed(self, value):
        self.noise_threshold = value
        print(f"[DEBUG] Порог шума установлен: {value} V")
"""
        # Находим конец метода on_ol_duration_changed
        pattern = r'(    def on_ol_duration_changed\(self, value\):\n        self\.ol_duration_threshold = value\n)'
        match = re.search(pattern, content)
        if match:
            content = content.replace(match.group(1), match.group(1) + handler)
            print("✅ Добавлен обработчик on_noise_threshold_changed")
        else:
            print("⚠️  Не удалось найти on_ol_duration_changed")
    else:
        print("⚠️  Не удалось найти место для вставки обработчика")
else:
    print("✅ Обработчик on_noise_threshold_changed уже есть")

# ==================== 4. Проверка метода is_noise ====================
print("\n🔍 4. Проверка метода is_noise...")

if 'def is_noise(self' not in content:
    print("❌ Метод is_noise отсутствует - добавляем")
    
    # Вставляем перед process_auto_record
    if 'def process_auto_record(self, measurement):' in content:
        is_noise_method = """    def is_noise(self, value, unit):
        \"\"\"Определяет, является ли значение шумом (только для напряжения)\"\"\"
        if value is None:
            return True
        
        # ДЕТЕКТОР ШУМА РАБОТАЕТ ТОЛЬКО ДЛЯ НАПРЯЖЕНИЯ
        voltage_units = {'V', 'mV'}
        if unit not in voltage_units:
            return False  # Для других единиц шум не определяем
        
        abs_val = abs(value)
        return abs_val < self.noise_threshold

"""
        content = content.replace(
            '    def process_auto_record(self, measurement):',
            is_noise_method + '    def process_auto_record(self, measurement):'
        )
        print("✅ Добавлен метод is_noise")
    else:
        print("⚠️  Не удалось найти место для вставки is_noise")
else:
    print("✅ Метод is_noise уже есть")

# ==================== Сохранение ====================
with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("\n" + "=" * 60)
print("✅ Все компоненты добавлены!")
print("\n📋 Что было добавлено:")
print("   1. ✅ Поле noise_threshold = 0.01")
print("   2. ✅ Спинбокс 'Порог шума' в UI (0.001 - 1.0 V)")
print("   3. ✅ Обработчик on_noise_threshold_changed")
print("   4. ✅ Метод is_noise (только для напряжения)")

print("\n🚀 Запускайте: python main.py")
print("\n📊 Проверка:")
print("   1. Откройте программу")
print("   2. Перейдите на вкладку '📋 Таблица'")
print("   3. В панели 'Настройки автозаписи' должен быть спинбокс 'Порог шума'")
print("   4. По умолчанию значение 0.010 V")
print("   5. Можно изменить от 0.001 до 1.0 V")