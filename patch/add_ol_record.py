import re
import shutil

DRIVER = 'ut61e_driver.py'
UI = 'main_window.py'
I18N = 'i18n.py'

report = []

def load(path):
    with open(path, 'r', encoding='utf-8') as f:
        return f.read()

def save(path, text):
    shutil.copy(path, path + '.bak2')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

def sub(text, pattern, repl, label, flags=0):
    new, n = re.subn(pattern, repl, text, flags=flags)
    report.append(('OK  ' if n else 'FAIL') + ' | ' + label + ' (' + str(n) + ')')
    return new

# ===================== I18N =====================
i = load(I18N)

# Добавляем новые ключи в русский словарь
i = sub(i,
        r"(        'no_records': 'Нет записей для экспорта',\n)",
        lambda m: m.group(1) +
            "        'record_ol': '⚡ Записать OL',\n" +
            "        'auto_record_ol': 'Автозапись OL (при длительном обрыве)',\n" +
            "        'ol_duration': 'Длительность OL для автозаписи',\n" +
            "        'ol_recorded': '🔴 OL записан',\n",
        'i18n: русские строки для OL')

# Добавляем новые ключи в английский словарь
i = sub(i,
        r"(        'no_records': 'No records to export',\n)",
        lambda m: m.group(1) +
            "        'record_ol': '⚡ Record OL',\n" +
            "        'auto_record_ol': 'Auto-record OL (on long open circuit)',\n" +
            "        'ol_duration': 'OL duration for auto-record',\n" +
            "        'ol_recorded': '🔴 OL recorded',\n",
        'i18n: английские строки для OL')

save(I18N, i)

# ===================== UI =====================
u = load(UI)

# 1) Новые поля состояния для OL
u = sub(u,
        r"(        self\.active_record_index = None\n)",
        lambda m: m.group(1) +
            "        self.auto_record_ol_enabled = False\n" +
            "        self.ol_duration_threshold = 1.0\n" +
            "        self.ol_start_time = None\n",
        'ui: поля для OL-автозаписи')

# 2) Кнопка "Записать OL" — добавляем после "Записать текущее"
u = sub(u,
        r"(        self\.btn_add_record\.setStyleSheet\('background-color: #27ae60; color: white; font-weight: bold; padding: 5px;'\)\n        btn_layout\.addWidget\(self\.btn_add_record\)\n)",
        lambda m: m.group(1) +
            "        self.btn_add_ol = QPushButton(self.i18n.tr('record_ol'))\n" +
            "        self.btn_add_ol.clicked.connect(self.add_ol_record)\n" +
            "        self.btn_add_ol.setStyleSheet('background-color: #e74c3c; color: white; font-weight: bold; padding: 5px;')\n" +
            "        btn_layout.addWidget(self.btn_add_ol)\n",
        'ui: кнопка "Записать OL"')

# 3) Чекбокс "Автозапись OL" и спинбокс длительности — добавляем после чекбокса автозаписи
u = sub(u,
        r"(        self\.spin_delay\.valueChanged\.connect\(self\.on_delay_changed\)\n        auto_row1\.addWidget\(self\.spin_delay\)\n)",
        lambda m: m.group(1) +
            "        auto_row1.addSpacing(15)\n" +
            "        self.chk_auto_ol = QCheckBox(self.i18n.tr('auto_record_ol'))\n" +
            "        self.chk_auto_ol.setChecked(self.auto_record_ol_enabled)\n" +
            "        self.chk_auto_ol.stateChanged.connect(self.on_auto_ol_changed)\n" +
            "        auto_row1.addWidget(self.chk_auto_ol)\n" +
            "        auto_row1.addSpacing(10)\n" +
            "        auto_row1.addWidget(QLabel(self.i18n.tr('ol_duration') + ':'))\n" +
            "        self.spin_ol_duration = QDoubleSpinBox()\n" +
            "        self.spin_ol_duration.setRange(0.5, 10.0)\n" +
            "        self.spin_ol_duration.setSingleStep(0.5)\n" +
            "        self.spin_ol_duration.setValue(self.ol_duration_threshold)\n" +
            "        self.spin_ol_duration.setSuffix(' ' + self.i18n.tr('sec'))\n" +
            "        self.spin_ol_duration.valueChanged.connect(self.on_ol_duration_changed)\n" +
            "        auto_row1.addWidget(self.spin_ol_duration)\n",
        'ui: чекбокс и спинбокс для OL')

# 4) Обработчики новых настроек
u = sub(u,
        r"(    def on_delay_changed\(self, value\):\n        self\.stabilization_delay = value\n)",
        lambda m: m.group(1) +
            "\n    def on_auto_ol_changed(self, state):\n" +
            "        self.auto_record_ol_enabled = (state == Qt.Checked)\n" +
            "        if not self.auto_record_ol_enabled:\n" +
            "            self.ol_start_time = None\n" +
            "\n    def on_ol_duration_changed(self, value):\n" +
            "        self.ol_duration_threshold = value\n",
        'ui: обработчики OL-настроек')

# 5) Функция add_ol_record — добавляем после add_current_to_table
u = sub(u,
        r"(    def add_current_to_table\(self\):.*?return\n)",
        lambda m: m.group(1) +
            "\n    def add_ol_record(self):\n" +
            "        '''Добавляет запись OL в таблицу'''\n" +
            "        record = {\n" +
            "            'num': len(self.table_records) + 1,\n" +
            "            'value': 'OL',\n" +
            "            'unit': self.measurements[-1].display_unit if self.measurements else '?',\n" +
            "            'min': None,\n" +
            "            'max': None,\n" +
            "            'comment': ''\n" +
            "        }\n" +
            "        self.sync_comments_from_table()\n" +
            "        self.table_records.append(record)\n" +
            "        self.refresh_table()\n" +
            "        self.auto_record_state = 'recorded'\n" +
            "        self.update_auto_state_label()\n" +
            "        self.statusBar().showMessage(self.i18n.tr('ol_recorded'))\n" +
            "        QTimer.singleShot(1000, lambda: self.statusBar().showMessage(self.i18n.tr('receiving') if self.driver else self.i18n.tr('ready')))\n",
        'ui: функция add_ol_record',
        flags=re.DOTALL)

# 6) Автозапись OL в process_auto_record
u = sub(u,
        r"(    def process_auto_record\(self, measurement\):\n        if not self\.auto_record_enabled or not self\.driver:\n            return\n        # Щуп убран: обнуляем сегмент, ждём новое касание\n        if measurement\.is_overload:\n)",
        lambda m: m.group(0).replace(
            "        if measurement.is_overload:\n" +
            "            self.segment_values = []\n" +
            "            self.recorded_for_segment = False\n" +
            "            self.active_record_index = None\n" +
            "            self.stabilization_start = None\n" +
            "            self.last_was_ol = True\n" +
            "            self.auto_record_state = 'waiting'\n" +
            "            self.update_auto_state_label()\n" +
            "            return\n",
            "        if measurement.is_overload:\n" +
            "            # Автозапись OL при длительном обрыве\n" +
            "            if self.auto_record_ol_enabled and not self.recorded_for_segment:\n" +
            "                if self.ol_start_time is None:\n" +
            "                    self.ol_start_time = time.time()\n" +
            "                elif time.time() - self.ol_start_time >= self.ol_duration_threshold:\n" +
            "                    self.add_ol_record()\n" +
            "                    self.ol_start_time = None\n" +
            "                    self.recorded_for_segment = True\n" +
            "            self.segment_values = []\n" +
            "            self.recorded_for_segment = False\n" +
            "            self.active_record_index = None\n" +
            "            self.stabilization_start = None\n" +
            "            self.last_was_ol = True\n" +
            "            self.auto_record_state = 'waiting'\n" +
            "            self.update_auto_state_label()\n" +
            "            return\n"
        ),
        'ui: автозапись OL в логике',
        flags=re.DOTALL)

# 7) Сброс ol_start_time при переходе OL -> значение
u = sub(u,
        r"(        # Переход OL -> значение: начинается НОВЫЙ сегмент\n        if self\.last_was_ol:\n)",
        lambda m: m.group(1) +
            "            self.ol_start_time = None\n",
        'ui: сброс OL-таймера при касании')

# 8) Перевод новых элементов в retranslate_ui
u = sub(u,
        r"(        self\.btn_add_record\.setText\(self\.i18n\.tr\('add_record'\)\)\n)",
        lambda m: m.group(1) +
            "        self.btn_add_ol.setText(self.i18n.tr('record_ol'))\n" +
            "        self.chk_auto_ol.setText(self.i18n.tr('auto_record_ol'))\n" +
            "        self.spin_ol_duration.setSuffix(' ' + self.i18n.tr('sec'))\n",
        'ui: перевод новых элементов')

save(UI, u)

print('=' * 60)
for r in report:
    print(r)
print('=' * 60)
fails = [r for r in report if r.startswith('FAIL')]
if fails:
    print('ВНИМАНИЕ: часть замен не применена.')
    print('Резервные копии: *.py.bak2')
else:
    print('Готово. Запускайте: python main.py')