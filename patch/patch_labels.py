# -*- coding: utf-8 -*-
"""
Патч: добавление tooltips для labels (заголовков)
"""
import os
import shutil
import re

print("🔧 Патч: добавление tooltips для labels...")
print("=" * 60)

report = []

path = 'main_window.py'
if not os.path.exists(path):
    print(f"❌ Файл {path} не найден!")
    exit(1)

backup = path + '.bak_labels'
if not os.path.exists(backup):
    shutil.copy(path, backup)
    print(f"✅ Создана резервная копия: {backup}")

with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Словарь: label → tooltip ключ
label_tooltips = {
    'label_delay': 'tip_stabilization_delay',
    'lbl_delay': 'tip_stabilization_delay',
    'label_ol_duration': 'tip_ol_duration',
    'lbl_ol_duration': 'tip_ol_duration',
    'label_noise_threshold': 'tip_noise_threshold',
    'lbl_noise_threshold': 'tip_noise_threshold',
    'label_sc_threshold_cont': 'tip_sc_threshold_cont',
    'lbl_sc_threshold_cont': 'tip_sc_threshold_cont',
    'label_sc_threshold_diode': 'tip_sc_threshold_diode',
    'lbl_sc_threshold_diode': 'tip_sc_threshold_diode',
}

# Функция для поиска конца выражения
def find_end_of_statement(text, start_pos):
    """Находит конец выражения, учитывая вложенные скобки"""
    paren_depth = 0
    bracket_depth = 0
    brace_depth = 0
    in_string = False
    string_char = None
    i = start_pos
    
    while i < len(text):
        char = text[i]
        
        if char in ('"', "'") and (i == 0 or text[i-1] != '\\'):
            if not in_string:
                in_string = True
                string_char = char
            elif char == string_char:
                in_string = False
                string_char = None
        elif not in_string:
            if char == '(':
                paren_depth += 1
            elif char == ')':
                paren_depth -= 1
                if paren_depth < 0:
                    return i
            elif char == '[':
                bracket_depth += 1
            elif char == ']':
                bracket_depth -= 1
            elif char == '{':
                brace_depth += 1
            elif char == '}':
                brace_depth -= 1
            
            if paren_depth == 0 and bracket_depth == 0 and brace_depth == 0:
                if char == '\n':
                    return i
        
        i += 1
    
    return len(text)

# Для каждого label ищем создание и добавляем setToolTip
added_count = 0
for label_var, tip_key in label_tooltips.items():
    # Проверяем, существует ли этот label в коде
    if f'self.{label_var}' not in content:
        continue
    
    # Проверяем, есть ли уже setToolTip
    if f'self.{label_var}.setToolTip' in content:
        report.append(f"[SKIP] Tooltip для {label_var} уже есть")
        continue
    
    # Ищем строку создания label
    pattern = rf'(self\.{re.escape(label_var)}\s*=\s*QLabel\()'
    match = re.search(pattern, content)
    
    if match:
        start_pos = match.end() - 1
        end_pos = find_end_of_statement(content, start_pos)
        
        if end_pos < len(content):
            next_newline = content.find('\n', end_pos)
            if next_newline != -1:
                line_start = next_newline + 1
                indent_match = re.match(r'(\s*)', content[line_start:])
                indent = indent_match.group(1) if indent_match else '        '
                
                insert_text = f"\n{indent}self.{label_var}.setToolTip(self.i18n.tr('{tip_key}'))"
                content = content[:end_pos] + insert_text + content[end_pos:]
                report.append(f"[OK]   Добавлен tooltip для {label_var}")
                added_count += 1
            else:
                report.append(f"[FAIL] Не удалось найти отступ для {label_var}")
        else:
            report.append(f"[FAIL] Не удалось найти конец выражения для {label_var}")
    else:
        # Если label не создаётся через QLabel(), возможно он создаётся иначе
        # Попробуем найти через setText
        pattern2 = rf'(self\.{re.escape(label_var)}\s*=\s*\w+\()'
        match2 = re.search(pattern2, content)
        if match2:
            report.append(f"[INFO] {label_var} создаётся другим способом, пропускаем")
        else:
            report.append(f"[WARN] Не найдено создание {label_var}")

# Сохраняем
with open(path, 'w', encoding='utf-8') as f:
    f.write(content)

print("\n" + "=" * 60)
print("ОТЧЁТ ПАТЧА")
print("=" * 60)
for r in report:
    print(r)
print("=" * 60)

if added_count > 0:
    print(f"\n✅ Добавлено {added_count} подсказок для labels!")
    print("\n🚀 Запускайте: python main.py")
else:
    print("\n⚠️  Не удалось добавить подсказки. Возможно, labels имеют другие имена.")
    print("\n💡 Попробуйте найти в коде имена labels вручную:")
    print("   Ищите: QLabel() или setText()")