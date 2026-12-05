import os
import csv
import time
from datetime import datetime
from typing import List, Optional
import decimal

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QGroupBox, QFileDialog, QMessageBox, QCheckBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget, QDoubleSpinBox,
    QAbstractItemView)
from PyQt5.QtCore import Qt, QTimer, QSettings
from PyQt5.QtGui import QFont, QColor
import pyqtgraph as pg
import numpy as np

from ut61e_driver import detect_and_create_driver, Measurement
from i18n import I18N


class MainWindow(QMainWindow):
    # Колонки таблицы
    COL_NUM = 0
    COL_VALUE = 1
    COL_UNIT = 2
    COL_MIN = 3
    COL_MAX = 4
    COL_COMMENT = 5

    def __init__(self):
        super().__init__()
        self.i18n = I18N('ru')
        self.current_language = 'ru'  # Текущий язык интерфейса
        self.VERSION = '2.3.14'
        self.driver = None
        self.protocol = None
        self.measurements: List[Measurement] = []
        self.is_recording = False
        self.log_file = None
        self.csv_writer = None
        self.start_time = None
        self.max_points = 1000

        # Автозапись
        self.auto_record_enabled = False
        self.stabilization_delay = 0.5
        self.last_was_ol = True
        self.stabilization_start = None
        self.stabilization_value = None
        self.stabilization_unit = None
        self.auto_record_state = 'idle'
        self.last_mode_str = None  # Для детекта смены режима

        # Данные таблицы
        self.table_records = []
        self.pending_measurements = []
        self.segment_values = []
        self.recorded_for_segment = False
        self.last_recorded_value = None  # Последнее записанное значение
        self.noise_threshold = 0.01
        self.tooltips_enabled = False  # По умолчанию подсказки ОТКЛЮЧЕНЫ  # Включены ли подсказки  # Порог шума для напряжения
        self.short_circuit_threshold_cont = 1.0  # Порог КЗ для прозвонки (Ом)
        self.short_circuit_threshold_diode = 0.1  # Порог КЗ для проверки диода (В)
        self.active_record_index = None

        # OL-запись
        self.auto_record_ol_enabled = False
        self.ol_duration_threshold = 1.0
        self.ol_start_time = None

        self.setWindowTitle(f'{self.i18n.tr("app_title")} v{self.VERSION}')
        
        # Установка иконки окна
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon.ico')
        if os.path.exists(icon_path):
            from PyQt5.QtGui import QIcon
            self.setWindowIcon(QIcon(icon_path))
            print(f"[DEBUG] Иконка загружена: {icon_path}")
        else:
            print(f"[DEBUG] Иконка не найдена: {icon_path}")
        self.setMinimumSize(1100, 800)

        self.init_ui()
        self.load_settings()  # Загрузка настроек после init_ui
        self.retranslate_ui()  # Обновление интерфейса с учётом загруженного языка

        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_ui)
        self.update_timer.start(100)

    def setup_tooltips(self):
        """Устанавливает всплывающие подсказки для всех элементов"""
        if not self.tooltips_enabled:
            return
        from PyQt5.QtCore import Qt
        
        tooltips_map = {
            'chk_auto_record': 'tip_auto_record',
            'spin_delay': 'tip_stabilization_delay',
            'chk_auto_ol': 'tip_auto_record_ol',
            'spin_ol_duration': 'tip_ol_duration',
            'spin_noise_threshold': 'tip_noise_threshold',
            'spin_sc_threshold_cont': 'tip_sc_threshold_cont',
            'spin_sc_threshold_diode': 'tip_sc_threshold_diode',
            'auto_state_label': 'tip_state_indicator',
            'btn_add_record': 'tip_add_record',
            'btn_add_ol': 'tip_add_ol',
            'btn_delete_record': 'tip_delete_record',
            'btn_clear_table': 'tip_clear_table',
            'btn_export_csv': 'tip_export_csv',
            'btn_export_xlsx': 'tip_export_xlsx',
        }
        
        success_count = 0
        fail_count = 0
        
        for attr_name, tip_key in tooltips_map.items():
            try:
                widget = getattr(self, attr_name, None)
                if widget is None:
                    print(f"[DEBUG] ⚠️  {attr_name} = None")
                    fail_count += 1
                    continue
                
                tip_text = self.i18n.tr(tip_key)
                widget.setToolTip(tip_text)
                
                # Активируем hover для показа tooltip
                widget.setAttribute(Qt.WA_Hover, True)
                
                success_count += 1
                
                if success_count <= 3:
                    print(f"[DEBUG] ✅ {attr_name}: '{tip_text[:50]}...'")
                    
            except Exception as e:
                print(f"[DEBUG] ❌ Ошибка для {attr_name}: {e}")
                fail_count += 1
        
        print(f"[DEBUG] setup_tooltips() завершён: успешно={success_count}, ошибок={fail_count}")


    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # ===== Верхняя панель =====
        control_layout = QHBoxLayout()
        self.status_label = QLabel(self.i18n.tr('disconnected'))
        self.status_label.setStyleSheet('font-weight: bold; padding: 5px; color: gray;')
        control_layout.addWidget(self.status_label)
        control_layout.addStretch()
        self.btn_lang = QPushButton('RU / EN')
        self.chk_tooltips = QCheckBox(self.i18n.tr('tooltips'))
        self.chk_tooltips.setChecked(False)  # По умолчанию выключен
        self.chk_tooltips.stateChanged.connect(self.on_tooltips_toggled)
        self.chk_tooltips.setToolTip(self.i18n.tr('tip_toggle_tooltips'))
        self.btn_lang.setStyleSheet('padding: 5px 10px;')
        self.btn_lang.clicked.connect(self.toggle_language)
        control_layout.addWidget(self.btn_lang)
        control_layout.addWidget(self.chk_tooltips)
        self.btn_connect = QPushButton(self.i18n.tr('connect'))
        self.btn_connect.clicked.connect(self.toggle_connection)
        control_layout.addWidget(self.btn_connect)
        self.btn_record = QPushButton(self.i18n.tr('record'))
        self.btn_record.clicked.connect(self.toggle_recording)
        self.btn_record.setEnabled(False)
        self.btn_record.setStyleSheet('background-color: #ff4444; color: white; font-weight: bold;')
        control_layout.addWidget(self.btn_record)
        self.btn_clear = QPushButton(self.i18n.tr('clear'))
        self.btn_clear.clicked.connect(self.clear_data)
        control_layout.addWidget(self.btn_clear)
        layout.addLayout(control_layout)

        # ===== Большой дисплей =====
        self.display_group = QGroupBox(self.i18n.tr('current_value'))
        display_layout = QVBoxLayout()
        self.value_label = QLabel('---')
        self.value_label.setAlignment(Qt.AlignCenter)
        self.value_label.setFont(QFont('Consolas', 72, QFont.Bold))
        self.value_label.setStyleSheet('color: #00aa00;')
        display_layout.addWidget(self.value_label)
        self.mode_label = QLabel(f'{self.i18n.tr("mode")}: --- | {self.i18n.tr("unit")}: ---')
        self.mode_label.setAlignment(Qt.AlignCenter)
        self.mode_label.setFont(QFont('Arial', 14))
        display_layout.addWidget(self.mode_label)
        self.status_flags_label = QLabel('')
        self.status_flags_label.setAlignment(Qt.AlignCenter)
        self.status_flags_label.setFont(QFont('Arial', 12))
        self.status_flags_label.setStyleSheet('color: #ff8800;')
        display_layout.addWidget(self.status_flags_label)
        self.display_group.setLayout(display_layout)
        layout.addWidget(self.display_group)

        # ===== Статистика =====
        self.stats_group = QGroupBox(self.i18n.tr('statistics'))
        stats_layout = QHBoxLayout()
        self.stat_labels = {}
        for key in ['min', 'max', 'points', 'time']:
            label = QLabel(f'{self.i18n.tr(key)}: ---')
            label.setFont(QFont('Arial', 11))
            label.setStyleSheet('padding: 5px;')
            stats_layout.addWidget(label)
            self.stat_labels[key] = label
        self.stats_group.setLayout(stats_layout)
        layout.addWidget(self.stats_group)

        # ===== Вкладки (График / Таблица) =====
        self.tab_widget = QTabWidget()
        self.tab_widget.setStyleSheet('''
            QTabBar::tab {
                padding: 6px 12px;
                font-size: 11px;
                font-weight: bold;
                min-width: 80px;
            }
            QTabBar::tab:selected {
                background-color: #3498db;
                color: white;
            }
        ''')

        # Вкладка 1: График
        self.graph_tab = QWidget()
        graph_layout = QVBoxLayout(self.graph_tab)
        self.plot_widget = pg.PlotWidget()
        self.plot_widget.setBackground('#1e1e1e')
        self.plot_widget.showGrid(x=True, y=True, alpha=0.3)
        self.plot_widget.setLabel('left', self.i18n.tr('value'))
        self.plot_widget.setLabel('bottom', self.i18n.tr('time_s'))
        self.plot_curve = self.plot_widget.plot(pen=pg.mkPen('#00ff00', width=2))
        graph_layout.addWidget(self.plot_widget)
        self.tab_widget.addTab(self.graph_tab, self.i18n.tr('tab_graph_short'))

        # Вкладка 2: Таблица
        self.table_tab = QWidget()
        table_main_layout = QVBoxLayout(self.table_tab)

        # Настройки автозаписи
        auto_group = QGroupBox(self.i18n.tr('table_settings'))
        auto_layout = QVBoxLayout()

        auto_row1 = QHBoxLayout()
        self.chk_auto_record = QCheckBox(self.i18n.tr('auto_record'))
        self.chk_auto_record.setChecked(self.auto_record_enabled)
        self.chk_auto_record.stateChanged.connect(self.on_auto_record_changed)
        self.chk_auto_record.setToolTip(self.i18n.tr('tip_auto_record'))
        auto_row1.addWidget(self.chk_auto_record)
        auto_row1.addSpacing(20)
        self.label_stabilization_delay = QLabel(self.i18n.tr('stabilization_delay'))
        self.label_stabilization_delay.setToolTip(self.i18n.tr('tip_stabilization_delay'))
        auto_row1.addWidget(self.label_stabilization_delay)
        self.spin_delay = QDoubleSpinBox()
        self.spin_delay.setRange(0.1, 5.0)
        self.spin_delay.setSingleStep(0.1)
        self.spin_delay.setValue(self.stabilization_delay)
        self.spin_delay.setSuffix(' ' + self.i18n.tr('sec'))
        self.spin_delay.setToolTip(self.i18n.tr('tip_stabilization_delay'))
        self.spin_delay.valueChanged.connect(self.on_delay_changed)
        self.spin_delay.setToolTip(self.i18n.tr('tip_stabilization_delay'))
        auto_row1.addWidget(self.spin_delay)
        auto_row1.addSpacing(15)
        self.chk_auto_ol = QCheckBox(self.i18n.tr('auto_record_ol'))
        self.chk_auto_ol.setChecked(self.auto_record_ol_enabled)
        self.chk_auto_ol.stateChanged.connect(self.on_auto_ol_changed)
        self.chk_auto_ol.setToolTip(self.i18n.tr('tip_auto_record_ol'))
        auto_row1.addWidget(self.chk_auto_ol)
        auto_row1.addSpacing(10)
        self.label_ol_duration = QLabel(self.i18n.tr('ol_duration'))
        self.label_ol_duration.setToolTip(self.i18n.tr('tip_ol_duration'))
        auto_row1.addWidget(self.label_ol_duration)
        self.spin_ol_duration = QDoubleSpinBox()
        self.spin_ol_duration.setRange(0.5, 10.0)
        self.spin_ol_duration.setSingleStep(0.5)
        self.spin_ol_duration.setValue(self.ol_duration_threshold)
        self.spin_ol_duration.setSuffix(' ' + self.i18n.tr('sec'))
        self.spin_ol_duration.setToolTip(self.i18n.tr('tip_ol_duration'))
        self.spin_ol_duration.valueChanged.connect(self.on_ol_duration_changed)
        self.spin_ol_duration.setToolTip(self.i18n.tr('tip_ol_duration'))
        auto_row1.addWidget(self.spin_ol_duration)
        auto_row1.addSpacing(15)
        self.label_noise_threshold = QLabel(self.i18n.tr('label_noise_threshold'))
        self.label_noise_threshold.setToolTip(self.i18n.tr('tip_noise_threshold'))
        auto_row1.addWidget(self.label_noise_threshold)
        self.spin_noise_threshold = QDoubleSpinBox()
        self.spin_noise_threshold.setRange(0.001, 1.0)
        self.spin_noise_threshold.setSingleStep(0.001)
        self.spin_noise_threshold.setDecimals(3)
        self.spin_noise_threshold.setValue(self.noise_threshold)
        self.spin_noise_threshold.setSuffix(' V')
        self.spin_noise_threshold.valueChanged.connect(self.on_noise_threshold_changed)
        self.spin_noise_threshold.setToolTip(self.i18n.tr('tip_noise_threshold'))
        auto_row1.addWidget(self.spin_noise_threshold)
        auto_row1.addSpacing(15)
        self.label_sc_threshold_cont = QLabel(self.i18n.tr('label_sc_threshold_cont'))
        self.label_sc_threshold_cont.setToolTip(self.i18n.tr('tip_sc_threshold_cont'))
        auto_row1.addWidget(self.label_sc_threshold_cont)
        self.spin_sc_threshold_cont = QDoubleSpinBox()
        self.spin_sc_threshold_cont.setRange(0.1, 100.0)
        self.spin_sc_threshold_cont.setSingleStep(0.1)
        self.spin_sc_threshold_cont.setDecimals(1)
        self.spin_sc_threshold_cont.setValue(self.short_circuit_threshold_cont)
        self.spin_sc_threshold_cont.setSuffix(' Ohm')
        self.spin_sc_threshold_cont.valueChanged.connect(self.on_sc_threshold_cont_changed)
        self.spin_sc_threshold_cont.setToolTip(self.i18n.tr('tip_sc_threshold_cont'))
        auto_row1.addWidget(self.spin_sc_threshold_cont)
        auto_row1.addSpacing(10)
        self.label_sc_threshold_diode = QLabel(self.i18n.tr('label_sc_threshold_diode'))
        self.label_sc_threshold_diode.setToolTip(self.i18n.tr('tip_sc_threshold_diode'))
        auto_row1.addWidget(self.label_sc_threshold_diode)
        self.spin_sc_threshold_diode = QDoubleSpinBox()
        self.spin_sc_threshold_diode.setRange(0.01, 1.0)
        self.spin_sc_threshold_diode.setSingleStep(0.01)
        self.spin_sc_threshold_diode.setDecimals(2)
        self.spin_sc_threshold_diode.setValue(self.short_circuit_threshold_diode)
        self.spin_sc_threshold_diode.setSuffix(' V')
        self.spin_sc_threshold_diode.valueChanged.connect(self.on_sc_threshold_diode_changed)
        self.spin_sc_threshold_diode.setToolTip(self.i18n.tr('tip_sc_threshold_diode'))
        auto_row1.addWidget(self.spin_sc_threshold_diode)
        auto_row1.addStretch()

        self.auto_state_label = QLabel(self.i18n.tr('state_idle'))
        self.auto_state_label.setFont(QFont('Arial', 11, QFont.Bold))
        self.auto_state_label.setToolTip(self.i18n.tr('tip_state_indicator'))
        self.auto_state_label.setStyleSheet('padding: 5px;')
        auto_row1.addWidget(self.auto_state_label)
        auto_layout.addLayout(auto_row1)
        auto_group.setLayout(auto_layout)
        table_main_layout.addWidget(auto_group)

        # Управление таблицей
        btn_layout = QHBoxLayout()
        self.btn_add_record = QPushButton(self.i18n.tr('add_record'))
        self.btn_add_record.setToolTip(self.i18n.tr('tip_add_record'))
        self.btn_add_record.clicked.connect(self.add_current_to_table)
        self.btn_add_record.setStyleSheet('background-color: #27ae60; color: white; font-weight: bold; padding: 5px;')
        btn_layout.addWidget(self.btn_add_record)
        self.btn_add_ol = QPushButton(self.i18n.tr('record_ol'))
        self.btn_add_ol.setToolTip(self.i18n.tr('tip_add_ol'))
        self.btn_add_ol.clicked.connect(self.add_ol_record)
        self.btn_add_ol.setStyleSheet('background-color: #e74c3c; color: white; font-weight: bold; padding: 5px;')
        btn_layout.addWidget(self.btn_add_ol)
        self.btn_delete_record = QPushButton(self.i18n.tr('delete_selected'))
        self.btn_delete_record.setToolTip(self.i18n.tr('tip_delete_record'))
        self.btn_delete_record.clicked.connect(self.delete_selected_records)
        btn_layout.addWidget(self.btn_delete_record)
        self.btn_clear_table = QPushButton(self.i18n.tr('clear_table'))
        self.btn_clear_table.setToolTip(self.i18n.tr('tip_clear_table'))
        self.btn_clear_table.clicked.connect(self.clear_table)
        btn_layout.addWidget(self.btn_clear_table)
        btn_layout.addStretch()
        table_main_layout.addLayout(btn_layout)

        # Чекбоксы видимости колонок
        cols_layout = QHBoxLayout()
        cols_layout.addWidget(QLabel(self.i18n.tr('show_columns') + ':'))
        self.chk_col_min = QCheckBox(self.i18n.tr('col_min'))
        self.chk_col_min.setChecked(False)
        self.chk_col_min.stateChanged.connect(self.update_column_visibility)
        cols_layout.addWidget(self.chk_col_min)
        self.chk_col_max = QCheckBox(self.i18n.tr('col_max'))
        self.chk_col_max.setChecked(False)
        self.chk_col_max.stateChanged.connect(self.update_column_visibility)
        cols_layout.addWidget(self.chk_col_max)
        self.chk_col_comment = QCheckBox(self.i18n.tr('col_comment'))
        self.chk_col_comment.setChecked(False)
        self.chk_col_comment.stateChanged.connect(self.update_column_visibility)
        cols_layout.addWidget(self.chk_col_comment)
        cols_layout.addStretch()
        table_main_layout.addLayout(cols_layout)

        # Таблица
        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels([
            self.i18n.tr('col_number'),
            self.i18n.tr('col_value'),
            self.i18n.tr('col_unit'),
            self.i18n.tr('col_min'),
            self.i18n.tr('col_max'),
            self.i18n.tr('col_comment')
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.setColumnWidth(self.COL_NUM, 50)
        self.table.setColumnWidth(self.COL_VALUE, 120)
        self.table.setColumnWidth(self.COL_UNIT, 80)
        self.table.setColumnWidth(self.COL_MIN, 100)
        self.table.setColumnWidth(self.COL_MAX, 100)
        self.table.setColumnWidth(self.COL_COMMENT, 300)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setAlternatingRowColors(True)
        table_main_layout.addWidget(self.table)

        # Экспорт
        export_group = QGroupBox(self.i18n.tr('export_section'))
        export_layout = QHBoxLayout()
        self.btn_export_csv = QPushButton(self.i18n.tr('save_csv'))
        self.btn_export_csv.setToolTip(self.i18n.tr('tip_export_csv'))
        self.btn_export_csv.clicked.connect(self.export_table_csv)
        self.btn_export_csv.setStyleSheet('background-color: #3498db; color: white; font-weight: bold; padding: 5px;')
        export_layout.addWidget(self.btn_export_csv)
        self.btn_export_xlsx = QPushButton(self.i18n.tr('save_xlsx'))
        self.btn_export_xlsx.setToolTip(self.i18n.tr('tip_export_xlsx'))
        self.btn_export_xlsx.clicked.connect(self.export_table_xlsx)
        self.btn_export_xlsx.setStyleSheet('background-color: #27ae60; color: white; font-weight: bold; padding: 5px;')
        export_layout.addWidget(self.btn_export_xlsx)
        export_layout.addStretch()
        export_group.setLayout(export_layout)
        table_main_layout.addWidget(export_group)

        self.tab_widget.addTab(self.table_tab, self.i18n.tr('tab_table_short'))

        layout.addWidget(self.tab_widget)

        # Инициализация видимости колонок
        self.update_column_visibility()

        self.statusBar().showMessage(self.i18n.tr('ready'))
        QTimer.singleShot(100, self.setup_tooltips)  # Отложенный вызов

    # ===== Автозапись =====
    def on_auto_record_changed(self, state):
        self.auto_record_enabled = (state == Qt.Checked)
        if not self.auto_record_enabled:
            self.reset_auto_record_state()
        self.update_auto_state_label()
        self.setup_tooltips()

    def on_delay_changed(self, value):
        self.stabilization_delay = value

    def on_auto_ol_changed(self, state):
        self.auto_record_ol_enabled = (state == Qt.Checked)
        if not self.auto_record_ol_enabled:
            self.ol_start_time = None

    def on_ol_duration_changed(self, value):
        self.ol_duration_threshold = value

    def on_noise_threshold_changed(self, value):
        # Округляем до 3 знаков после запятой для избежания ошибок float
        self.noise_threshold = round(value, 3)
        print(f"[DEBUG] Порог шума установлен: {self.noise_threshold} V")

    def on_sc_threshold_cont_changed(self, value):
        self.short_circuit_threshold_cont = round(value, 1)
        print(f"[DEBUG] Порог КЗ прозвонки установлен: {self.short_circuit_threshold_cont} Ohm")

    def on_sc_threshold_diode_changed(self, value):
        self.short_circuit_threshold_diode = round(value, 2)
        print(f"[DEBUG] Порог КЗ диода установлен: {self.short_circuit_threshold_diode} V")

    def reset_auto_record_state(self):
        self.stabilization_start = None
        self.stabilization_value = None
        self.stabilization_unit = None
        self.auto_record_state = 'idle'
        self.last_mode_str = None  # Для детекта смены режима

    def update_auto_state_label(self):
        if not self.driver:
            self.auto_state_label.setText(self.i18n.tr('state_idle'))
            self.auto_state_label.setStyleSheet('padding: 5px; color: gray;')
            return

        if not self.auto_record_enabled:
            self.auto_state_label.setText(self.i18n.tr('state_idle'))
            self.auto_state_label.setStyleSheet('padding: 5px; color: gray;')
        elif self.auto_record_state == 'waiting':
            self.auto_state_label.setText(self.i18n.tr('state_waiting'))
            self.auto_state_label.setStyleSheet('padding: 5px; color: orange; font-weight: bold;')
        elif self.auto_record_state == 'stabilizing':
            self.auto_state_label.setText(self.i18n.tr('state_stabilizing'))
            self.auto_state_label.setStyleSheet('padding: 5px; color: #ff8800; font-weight: bold;')
        elif self.auto_record_state == 'recorded':
            self.auto_state_label.setText(self.i18n.tr('state_recorded'))
            self.auto_state_label.setStyleSheet('padding: 5px; color: green; font-weight: bold;')
        else:
            self.auto_state_label.setText(self.i18n.tr('state_idle'))
            self.auto_state_label.setStyleSheet('padding: 5px; color: gray;')

    def is_short_circuit(self, value, mode):
        """Определяет, является ли значение коротким замыканием"""
        if value is None:
            return False
        
        try:
            v = float(value)
        except (ValueError, TypeError):
            return False
        
        # Режим прозвонки (CONT) - КЗ если сопротивление мало
        if mode == 'CONT':
            return abs(v) < self.short_circuit_threshold_cont
        
        # Режим проверки диода (DIDOE) - КЗ если падение напряжения мало
        if mode == 'DIDOE':
            return abs(v) < self.short_circuit_threshold_diode
        
        return False

    def is_noise(self, value, unit):
        """Определяет, является ли значение шумом (только для напряжения, исключая DIDOE и CONT)"""
        if value is None:
            return True
        
        # Отладка
        if not hasattr(self, '_noise_debug_counter'):
            self._noise_debug_counter = 0
        self._noise_debug_counter += 1
        
        # ИСКЛЮЧАЕМ РЕЖИМЫ DIDOE И CONT из детектора шума
        # В этих режимах малые значения являются нормальными показаниями
        excluded_modes = {'DIDOE', 'CONT'}
        if hasattr(self, 'last_mode_str') and self.last_mode_str in excluded_modes:
            if self._noise_debug_counter % 100 == 0:
                print(f"[DEBUG is_noise] Режим {self.last_mode_str} исключён из детектора шума")
            return False
        
        # ДЕТЕКТОР ШУМА РАБОТАЕТ ТОЛЬКО ДЛЯ НАПРЯЖЕНИЯ
        voltage_units = {'V', 'mV'}
        
        if self._noise_debug_counter % 50 == 0:
            print(f"[DEBUG is_noise] Проверка #{self._noise_debug_counter}: value={value:.6f}, unit='{unit}', threshold={self.noise_threshold}")
        
        if unit not in voltage_units:
            if self._noise_debug_counter % 100 == 0:
                print(f"[DEBUG is_noise] Единица '{unit}' не является напряжением - шум не определяем")
            return False
        
        abs_val = abs(value)
        is_noise = abs_val < self.noise_threshold
        
        if is_noise and self._noise_debug_counter % 20 == 0:
            print(f"[DEBUG is_noise] Обнаружен шум: {value:.6f} < {self.noise_threshold}")
        
        return is_noise

    def process_auto_record(self, measurement):
        if not self.driver:
            return
        
        # === Обработка OL (обрыв цепи) ===
        if measurement.is_overload:
            # Автозапись OL при длительном обрыве
            if self.auto_record_enabled and self.auto_record_ol_enabled and not self.recorded_for_segment:
                if self.ol_start_time is None:
                    self.ol_start_time = time.time()
                elif time.time() - self.ol_start_time >= self.ol_duration_threshold:
                    self.add_ol_record()
                    self.ol_start_time = None
                    self.recorded_for_segment = True
                    self.last_recorded_value = None
            
            # Сбрасываем сегмент при OL
            self.segment_values = []
            self.recorded_for_segment = False
            self.active_record_index = None
            self.stabilization_start = None
            self.last_was_ol = True
            self.last_recorded_value = None
            if self.auto_record_enabled:
                self.auto_record_state = 'waiting'
                self.update_auto_state_label()
            return
        
        # === Обработка валидного значения ===
        try:
            v = float(measurement.value)
            if v != v or v == float('inf') or v == float('-inf'):
                return
        except Exception:
            return
        
        # === ДЕТЕКТОР ШУМА ===
        is_current_noise = self.is_noise(v, measurement.display_unit)
        
        if is_current_noise:
            # Текущее значение — шум
            if self.last_recorded_value is not None and not self.is_noise(self.last_recorded_value, measurement.display_unit):
                # Предыдущее было реальным, текущее — шум → это фактически "убирание щупов"
                print(f"[DEBUG] Обнаружен шум после реального измерения: {v:.6f} {measurement.display_unit}")
                self.segment_values = []
                self.recorded_for_segment = False
                self.active_record_index = None
                self.stabilization_start = None
                self.last_was_ol = True
                self.last_recorded_value = None
                if self.auto_record_enabled:
                    self.auto_record_state = 'waiting'
                    self.update_auto_state_label()
            return
        
        # === Переход OL -> значение: начинаем НОВЫЙ сегмент ===
        if self.last_was_ol:
            # ПРОВЕРКА ШУМА ПРИ НАЧАЛЕ СЕГМЕНТА
            if is_current_noise:
                print(f"[DEBUG] Начало сегмента с шумом: {v:.6f} {measurement.display_unit} - игнорируем")
                return
            
            self.ol_start_time = None
            self.segment_values = [v]
            self.stabilization_start = time.time()
            self.recorded_for_segment = False
            self.active_record_index = None
            self.last_was_ol = False
            self.last_recorded_value = None
            if self.auto_record_enabled:
                self.auto_record_state = 'stabilizing'
                self.update_auto_state_label()
            print(f"[DEBUG] Начало нового сегмента: {v:.6f} {measurement.display_unit}")
            return
        
        # === Продолжение измерения: добавляем в сегмент ===
        # ПРОВЕРКА ШУМА ПРИ ДОБАВЛЕНИИ В СЕГМЕНТ
        if is_current_noise:
            print(f"[DEBUG] Шум в сегменте: {v:.6f} {measurement.display_unit} - игнорируем")
            return
        
        self.segment_values.append(v)
        
        # === ДЕТЕКТОР ЗНАЧИТЕЛЬНОГО ИЗМЕНЕНИЯ ЗНАЧЕНИЯ ===
        if self.recorded_for_segment and self.last_recorded_value is not None:
            last_val = abs(self.last_recorded_value)
            current_val = abs(v)
            
            # Порог изменения: 10% или минимум 0.01 для малых значений
            threshold = max(last_val * 0.10, 0.01)
            
            if abs(current_val - last_val) > threshold:
                print(f"[DEBUG] Значительное изменение: {self.last_recorded_value:.4f} -> {v:.4f}")
                self.recorded_for_segment = False
                self.segment_values = [v]
                self.stabilization_start = time.time()
                if self.auto_record_enabled:
                    self.auto_record_state = 'stabilizing'
                    self.update_auto_state_label()
                return
        
        # === Если запись уже сделана — обновляем только Мин/Макс ===
        if self.recorded_for_segment:
            self.update_active_record_minmax(min(self.segment_values), max(self.segment_values))
            return
        
        # === Логика автозаписи ===
        if self.auto_record_enabled and self.auto_record_state == 'stabilizing' and self.stabilization_start:
            elapsed = time.time() - self.stabilization_start
            if elapsed >= self.stabilization_delay:
                recent = self.segment_values[-5:]
                mean = sum(recent) / len(recent)
                spread = max(recent) - min(recent)
                tol = max(abs(mean) * 0.01, 1e-9)
                if spread <= tol or elapsed >= self.stabilization_delay * 3:
                    self.add_record_auto(
                        measurement.display,
                        measurement.display_unit,
                        min(self.segment_values),
                        max(self.segment_values)
                    )
                    self.recorded_for_segment = True
                    self.last_recorded_value = v
                    self.active_record_index = len(self.table_records) - 1
                    self.auto_record_state = 'recorded'
                    self.update_auto_state_label()
                    print(f"[DEBUG] Записано значение: {v:.4f} {measurement.display_unit}")

    def update_active_record_minmax(self, min_v, max_v):
        idx = self.active_record_index
        if idx is None or idx >= len(self.table_records):
            return
        rec = self.table_records[idx]
        if rec['min'] == min_v and rec['max'] == max_v:
            return
        rec['min'] = min_v
        rec['max'] = max_v
        item_min = self.table.item(idx, self.COL_MIN)
        item_max = self.table.item(idx, self.COL_MAX)
        if item_min:
            item_min.setText(f'{min_v:.4f}')
        if item_max:
            item_max.setText(f'{max_v:.4f}')

    def reset_to_waiting(self):
        if self.auto_record_enabled and self.driver:
            self.auto_record_state = 'waiting'
            self.update_auto_state_label()

    def get_current_min(self):
        return min(self.segment_values) if self.segment_values else None

    def get_current_max(self):
        return max(self.segment_values) if self.segment_values else None

    # ===== Таблица =====
    def add_current_to_table(self):
        if not self.measurements:
            return
        latest = self.measurements[-1]

        # Детектор смены режима мультиметра
        current_mode = latest.mode_str
        if self.last_mode_str is not None and current_mode != self.last_mode_str:
            # Режим изменился — сбрасываем ВСЁ для нового измерения
            self.measurements.clear()  # Очищаем буфер измерений
            self.segment_values = []
            self.recorded_for_segment = False
            self.active_record_index = None
            self.last_was_ol = True
            self.reset_auto_record_state()
            self.auto_record_state = 'waiting'
            self.update_auto_state_label()
        self.last_mode_str = current_mode
        if latest.is_overload:
            QMessageBox.warning(self, self.i18n.tr('error'), 'OL')
            return
        self.add_record_auto(
            latest.display,
            latest.display_unit,
            self.get_current_min(),
            self.get_current_max()
        )

    def add_ol_record(self):
        '''Добавляет запись OL в таблицу'''
        record = {
            'num': len(self.table_records) + 1,
            'value': 'OL',
            'unit': self.measurements[-1].display_unit if self.measurements else '?',
            'min': None,
            'max': None,
            'comment': ''
        }
        self.sync_comments_from_table()
        self.table_records.append(record)
        self.refresh_table()
        self.auto_record_state = 'recorded'
        self.update_auto_state_label()
        self.statusBar().showMessage(self.i18n.tr('ol_recorded'))
        QTimer.singleShot(1000, lambda: self.statusBar().showMessage(
            self.i18n.tr('receiving') if self.driver else self.i18n.tr('ready')))

    def add_record_auto(self, value: str, unit: str, min_v: Optional[float], max_v: Optional[float]):
        '''Добавляет запись в таблицу'''
        self.sync_comments_from_table()
        # Получаем текущий режим из последнего измерения
        current_mode = ''
        if self.measurements:
            current_mode = self.measurements[-1].mode_str
        
        record = {
            'num': len(self.table_records) + 1,
            'value': value,
            'unit': unit,
            'mode': current_mode,
            'min': min_v,
            'max': max_v,
            'comment': ''
        }
        self.table_records.append(record)
        self.active_record_index = len(self.table_records) - 1
        self.recorded_for_segment = True
        # last_recorded_value устанавливается в process_auto_record
        self.refresh_table()

    def refresh_table(self):
        '''Обновляет отображение таблицы'''
        self.sync_comments_from_table()
        self.table.setRowCount(len(self.table_records))
        for i, rec in enumerate(self.table_records):
            self.table.setItem(i, self.COL_NUM, QTableWidgetItem(str(rec['num'])))
            self.table.setItem(i, self.COL_VALUE, QTableWidgetItem(rec['value']))
            self.table.setItem(i, self.COL_UNIT, QTableWidgetItem(rec['unit']))
            self.table.setItem(i, self.COL_MIN, QTableWidgetItem(f"{rec['min']:.4f}" if rec['min'] is not None else ''))
            self.table.setItem(i, self.COL_MAX, QTableWidgetItem(f"{rec['max']:.4f}" if rec['max'] is not None else ''))

            # Комментарий — редактируемый
            comment_item = QTableWidgetItem(rec['comment'])
            self.table.setItem(i, self.COL_COMMENT, comment_item)

            # Блокируем редактирование всех колонок кроме комментария
            for col in [self.COL_NUM, self.COL_VALUE, self.COL_UNIT, self.COL_MIN, self.COL_MAX]:
                item = self.table.item(i, col)
                if item:
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)

        # Прокручиваем к последней строке
        if self.table_records:
            self.table.scrollToBottom()

    def delete_selected_records(self):
        '''Удаляет выбранные строки'''
        self.active_record_index = None
        self.recorded_for_segment = False
        rows = sorted(set(idx.row() for idx in self.table.selectedIndexes()), reverse=True)
        for row in rows:
            if row < len(self.table_records):
                self.table_records.pop(row)
        # Перенумерация
        for i, rec in enumerate(self.table_records):
            rec['num'] = i + 1
        self.refresh_table()

    def clear_table(self):
        '''Очищает всю таблицу'''
        reply = QMessageBox.question(self, self.i18n.tr('confirm'),
            self.i18n.tr('clear_table_confirm'), QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.table_records.clear()
            self.active_record_index = None
            self.recorded_for_segment = False
            self.refresh_table()

    def update_column_visibility(self):
        '''Обновляет видимость колонок на основе чекбоксов'''
        self.table.setColumnHidden(self.COL_MIN, not self.chk_col_min.isChecked())
        self.table.setColumnHidden(self.COL_MAX, not self.chk_col_max.isChecked())
        self.table.setColumnHidden(self.COL_COMMENT, not self.chk_col_comment.isChecked())

    # ===== Экспорт =====
    def export_table_csv(self):
        if not self.table_records:
            QMessageBox.warning(self, self.i18n.tr('error'), self.i18n.tr('no_records'))
            return
        filepath, _ = QFileDialog.getSaveFileName(self, self.i18n.tr('save_csv'),
            f'Table_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv',
            f'{self.i18n.tr("csv_files")} (*.csv)')
        if not filepath:
            return
        try:
            self.sync_comments_from_table()
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f, delimiter=';')
                writer.writerow(['#', 'Value', 'Unit', 'Min', 'Max', 'Comment'])
                for rec in self.table_records:
                    writer.writerow([
                        rec['num'],
                        rec['value'],
                        rec['unit'],
                        f"{rec['min']:.4f}" if rec['min'] is not None else '',
                        f"{rec['max']:.4f}" if rec['max'] is not None else '',
                        rec['comment']
                    ])
            QMessageBox.information(self, self.i18n.tr('success'), self.i18n.tr('exported', len(self.table_records)))
        except Exception as e:
            QMessageBox.critical(self, self.i18n.tr('error'), str(e))

    def export_table_xlsx(self):
        if not self.table_records:
            QMessageBox.warning(self, self.i18n.tr('error'), self.i18n.tr('no_records'))
            return
        filepath, _ = QFileDialog.getSaveFileName(self, self.i18n.tr('save_xlsx'),
            f'Table_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx',
            f'{self.i18n.tr("xlsx_files")} (*.xlsx)')
        if not filepath:
            return
        try:
            from openpyxl import Workbook
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

            self.sync_comments_from_table()
            wb = Workbook()
            ws = wb.active
            ws.title = 'Measurements'

            # Заголовки
            headers = ['#', 'Value', 'Unit', 'Min', 'Max', 'Comment']
            header_fill = PatternFill(start_color='3498db', end_color='3498db', fill_type='solid')
            header_font = Font(bold=True, color='FFFFFF', size=11)
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )

            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=1, column=col, value=header)
                cell.fill = header_fill
                cell.font = header_font
                cell.alignment = Alignment(horizontal='center')
                cell.border = thin_border

            # Данные
            for row_idx, rec in enumerate(self.table_records, 2):
                ws.cell(row=row_idx, column=1, value=rec['num']).border = thin_border
                ws.cell(row=row_idx, column=2, value=rec['value']).border = thin_border
                ws.cell(row=row_idx, column=3, value=rec['unit']).border = thin_border
                if rec['min'] is not None:
                    ws.cell(row=row_idx, column=4, value=rec['min']).border = thin_border
                    ws.cell(row=row_idx, column=4).number_format = '0.0000'
                else:
                    ws.cell(row=row_idx, column=4, value='').border = thin_border
                if rec['max'] is not None:
                    ws.cell(row=row_idx, column=5, value=rec['max']).border = thin_border
                    ws.cell(row=row_idx, column=5).number_format = '0.0000'
                else:
                    ws.cell(row=row_idx, column=5, value='').border = thin_border
                ws.cell(row=row_idx, column=6, value=rec['comment']).border = thin_border

            # Ширина колонок
            ws.column_dimensions['A'].width = 8
            ws.column_dimensions['B'].width = 15
            ws.column_dimensions['C'].width = 12
            ws.column_dimensions['D'].width = 15
            ws.column_dimensions['E'].width = 15
            ws.column_dimensions['F'].width = 30

            wb.save(filepath)
            QMessageBox.information(self, self.i18n.tr('success'), self.i18n.tr('exported', len(self.table_records)))
        except ImportError:
            QMessageBox.critical(self, self.i18n.tr('error'), 'openpyxl not installed. Run: pip install openpyxl')
        except Exception as e:
            QMessageBox.critical(self, self.i18n.tr('error'), str(e))

    def sync_comments_from_table(self):
        '''Синхронизирует комментарии из таблицы в self.table_records'''
        for i in range(min(len(self.table_records), self.table.rowCount())):
            item = self.table.item(i, self.COL_COMMENT)
            if item:
                self.table_records[i]['comment'] = item.text()

    # ===== Подключение =====
    def toggle_connection(self):
        if self.driver is not None:
            self.driver.disconnect()
            self.driver = None
            self.protocol = None
            self.status_label.setText(self.i18n.tr('disconnected'))
            self.status_label.setStyleSheet('font-weight: bold; padding: 5px; color: gray;')
            self.btn_connect.setText(self.i18n.tr('connect'))
            self.btn_record.setEnabled(False)
            if self.is_recording:
                self.toggle_recording()
            self.reset_auto_record_state()
            self.update_auto_state_label()
            self.statusBar().showMessage(self.i18n.tr('ready'))
        else:
            self.status_label.setText(self.i18n.tr('detecting'))
            self.status_label.setStyleSheet('font-weight: bold; padding: 5px; color: orange;')
            driver, protocol = detect_and_create_driver()
            if driver is None:
                self.status_label.setText(self.i18n.tr('disconnected'))
                self.status_label.setStyleSheet('font-weight: bold; padding: 5px; color: red;')
                self.statusBar().showMessage(self.i18n.tr('no_device'))
                QMessageBox.critical(self, self.i18n.tr('error'),
                    self.i18n.tr('connect_failed') + '\n\n' + self.i18n.tr('connect_failed_hint'))
                return
            if driver.connect():
                self.driver = driver
                self.protocol = protocol
                if protocol == 'WCH':
                    self.status_label.setText(self.i18n.tr('connected_wch'))
                else:
                    self.status_label.setText(self.i18n.tr('connected_cp2110'))
                self.status_label.setStyleSheet('font-weight: bold; padding: 5px; color: green;')
                self.btn_connect.setText(self.i18n.tr('disconnect'))
                self.btn_record.setEnabled(True)
                self.driver.start_reading(self.on_data_received)
                self.statusBar().showMessage(self.i18n.tr('receiving'))
                self.last_was_ol = True
                self.reset_auto_record_state()
                self.auto_record_state = 'waiting'
                self.update_auto_state_label()
            else:
                self.status_label.setText(self.i18n.tr('disconnected'))
                self.status_label.setStyleSheet('font-weight: bold; padding: 5px; color: red;')
                QMessageBox.critical(self, self.i18n.tr('error'),
                    self.i18n.tr('connect_failed') + '\n\n' + self.i18n.tr('connect_failed_hint'))

    def on_data_received(self, measurement: Measurement):
        self.measurements.append(measurement)
        if len(self.measurements) > 100000:
            self.measurements = self.measurements[-50000:]

        # Автозапись — складываем в очередь для обработки в GUI-потоке
        self.pending_measurements.append(measurement)

        if self.is_recording and self.csv_writer:
            val_str = str(measurement.value) if not measurement.is_overload else 'OL'
            self.csv_writer.writerow([
                datetime.now().isoformat(), val_str, measurement.display_unit,
                measurement.mode_str, measurement.is_hold, measurement.is_rel,
                measurement.has_battery_warning, measurement.has_hv_warning
            ])

    def update_ui(self):
        # Обрабатываем очередь автозаписи в GUI-потоке
        if self.pending_measurements:
            pending = self.pending_measurements
            self.pending_measurements = []
            for m in pending:
                self.process_auto_record(m)

        if not self.measurements:
            return
        latest = self.measurements[-1]
        
        # === ДЕТЕКТОР СМЕНЫ РЕЖИМА МУЛЬТИМЕТРА ===
        current_mode = latest.mode_str
        if self.last_mode_str is not None and current_mode != self.last_mode_str:
            print(f"[DEBUG] Смена режима: {self.last_mode_str} -> {current_mode}")
            # Режим изменился — СБРАСЫВАЕМ ВСЁ для нового измерения
            self.measurements.clear()
            self.segment_values = []
            self.recorded_for_segment = False
            self.active_record_index = None
            self.last_was_ol = True
            self.reset_auto_record_state()
            self.auto_record_state = 'waiting'
            self.update_auto_state_label()
            # Сбрасываем метки статистики
            self.stat_labels['min'].setText(f'{self.i18n.tr("min")}: --')
            self.stat_labels['max'].setText(f'{self.i18n.tr("max")}: --')
            self.stat_labels['points'].setText(f'{self.i18n.tr("points")}: 0')
            self.last_mode_str = current_mode
            # Очищаем график
            self.plot_curve.clear()
            return  # Выходим, т.к. measurements очищен
        self.last_mode_str = current_mode
        # === КОНЕЦ ДЕТЕКТОРА ===
        
        # Обновление дисплея
        if latest.is_overload:
            self.value_label.setText('OL')
            self.value_label.setStyleSheet('color: #ff0000;')
        else:
            self.value_label.setText(latest.display)
            # Проверка короткого замыкания для CONT и DIDOE
            if self.is_short_circuit(latest.display, latest.mode_str):
                self.value_label.setStyleSheet('color: #ff0000; font-weight: bold;')
            else:
                self.value_label.setStyleSheet('color: #00aa00;')
        
        self.mode_label.setText(f'{self.i18n.tr("mode")}: {latest.mode_str}  |  {self.i18n.tr("unit")}: {latest.display_unit}')
        
        # Флаги
        flags = []
        if latest.is_hold: flags.append(self.i18n.tr('hold'))
        if latest.is_rel: flags.append(self.i18n.tr('rel'))
        if latest.has_battery_warning: flags.append(self.i18n.tr('low_bat'))
        if latest.has_hv_warning: flags.append(self.i18n.tr('hv_warn'))
        self.status_flags_label.setText('  '.join(flags))
        
        # Статистика и график
        self.update_statistics()
        from PyQt5.QtWidgets import QApplication
        QApplication.processEvents()  # Принудительное обновление UI
        self.update_graph()


    def update_statistics(self):
        # === Отладка ===
        if not hasattr(self, '_stats_debug_counter'):
            self._stats_debug_counter = 0
        self._stats_debug_counter += 1
        
        # === Мин/Макс по segment_values ===
        if 'min' in self.stat_labels and 'max' in self.stat_labels and len(self.segment_values) > 0:
            try:
                min_v = min(self.segment_values)
                max_v = max(self.segment_values)
                
                min_str = f'{self.i18n.tr("min")}: {min_v:.4f}'
                max_str = f'{self.i18n.tr("max")}: {max_v:.4f}'
                
                # Отладка каждые 100 вызовов
                if self._stats_debug_counter % 100 == 0:
                    print(f"[DEBUG] Установка меток #{self._stats_debug_counter}:")
                    print(f"  - min: {min_str}")
                    print(f"  - max: {max_str}")
                    print(f"  - виджет min существует: {self.stat_labels['min'] is not None}")
                    print(f"  - виджет max существует: {self.stat_labels['max'] is not None}")
                
                # Устанавливаем текст
                self.stat_labels['min'].setText(min_str)
                self.stat_labels['max'].setText(max_str)
                
                # === ПРИНУДИТЕЛЬНОЕ ОБНОВЛЕНИЕ ВИДЖЕТОВ ===
                self.stat_labels['min'].update()
                self.stat_labels['max'].update()
                self.stat_labels['min'].repaint()
                self.stat_labels['max'].repaint()
                
            except Exception as e:
                print(f"[DEBUG] ❌ Ошибка расчёта Мин/Макс: {e}")
                import traceback
                traceback.print_exc()
                if 'min' in self.stat_labels:
                    self.stat_labels['min'].setText(f'{self.i18n.tr("min")}: --')
                if 'max' in self.stat_labels:
                    self.stat_labels['max'].setText(f'{self.i18n.tr("max")}: --')
        else:
            if 'min' in self.stat_labels:
                self.stat_labels['min'].setText(f'{self.i18n.tr("min")}: --')
                self.stat_labels['min'].update()
            if 'max' in self.stat_labels:
                self.stat_labels['max'].setText(f'{self.i18n.tr("max")}: --')
                self.stat_labels['max'].update()
        
        # === Количество точек ===
        if 'points' in self.stat_labels:
            valid_count = sum(1 for m in self.measurements if not m.is_overload)
            self.stat_labels['points'].setText(f'{self.i18n.tr("points")}: {valid_count}')
            self.stat_labels['points'].update()
        
        # === Время ===
        if 'time' in self.stat_labels:
            if self.start_time:
                elapsed = time.time() - self.start_time
                mins, secs = divmod(int(elapsed), 60)
                self.stat_labels['time'].setText(f'{self.i18n.tr("time")}: {mins:02d}:{secs:02d}')
            else:
                self.stat_labels['time'].setText(f'{self.i18n.tr("time")}: --:--')
            self.stat_labels['time'].update()

    def update_graph(self):
        if len(self.measurements) < 2:
            return
        recent = self.measurements[-self.max_points:]
        x, y = [], []
        for i, m in enumerate(recent):
            x.append(i * 0.33)
            if not m.is_overload:
                try:
                    y.append(float(m.value))
                except:
                    y.append(np.nan)
            else:
                y.append(np.nan)
        self.plot_curve.setData(x, y)
        if len(x) > 1:
            self.plot_widget.setXRange(x[0], x[-1], padding=0.05)

    def toggle_recording(self):
        if not self.is_recording:
            filename = f'UT61E_Log_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv'
            filepath, _ = QFileDialog.getSaveFileName(self, self.i18n.tr('save_log'), filename,
                f'{self.i18n.tr("csv_files")} (*.csv)')
            if not filepath:
                return
            self.log_file = open(filepath, 'w', newline='', encoding='utf-8')
            self.csv_writer = csv.writer(self.log_file)
            self.csv_writer.writerow(['Timestamp', 'Value', 'Unit', 'Mode', 'Hold', 'Rel', 'LowBat', 'HVWarn'])
            self.is_recording = True
            self.start_time = time.time()
            self.btn_record.setText(self.i18n.tr('stop'))
            self.btn_record.setStyleSheet('background-color: #44aa44; color: white; font-weight: bold;')
            self.statusBar().showMessage(f'{self.i18n.tr("recording")}: {filepath}')
        else:
            self.is_recording = False
            if self.log_file:
                self.log_file.close()
                self.log_file = None
            self.btn_record.setText(self.i18n.tr('record'))
            self.btn_record.setStyleSheet('background-color: #ff4444; color: white; font-weight: bold;')
            self.statusBar().showMessage(self.i18n.tr('rec_stopped'))
            self.start_time = None  # Сброс времени статистики

    def clear_data(self):
        reply = QMessageBox.question(self, self.i18n.tr('confirm'),
            self.i18n.tr('clear_confirm'), QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.measurements.clear()
            self.segment_values = []
            self.pending_measurements = []
            self.recorded_for_segment = False
            self.active_record_index = None
            self.last_was_ol = True
            self.start_time = time.time() if self.is_recording else None
            self.plot_curve.clear()
            self.value_label.setText('---')
            self.status_flags_label.setText('')
            self.start_time = None  # Сброс времени
            self.statusBar().showMessage(self.i18n.tr('data_cleared'))

    # ===== Язык =====
    def toggle_language(self):
        self.i18n.toggle()
        self.retranslate_ui()

    def retranslate_ui(self):
        self.setWindowTitle(f'{self.i18n.tr("app_title")} v{self.VERSION}')
        if self.driver is None:
            self.status_label.setText(self.i18n.tr('disconnected'))
        elif self.protocol == 'WCH':
            self.status_label.setText(self.i18n.tr('connected_wch'))
        elif self.protocol == 'CP2110':
            self.status_label.setText(self.i18n.tr('connected_cp2110'))
        if self.driver is None:
            self.btn_connect.setText(self.i18n.tr('connect'))
        else:
            self.btn_connect.setText(self.i18n.tr('disconnect'))
        if self.is_recording:
            self.btn_record.setText(self.i18n.tr('stop'))
        else:
            self.btn_record.setText(self.i18n.tr('record'))
        self.btn_clear.setText(self.i18n.tr('clear'))
        self.display_group.setTitle(self.i18n.tr('current_value'))
        self.stats_group.setTitle(self.i18n.tr('statistics'))
        self.plot_widget.setLabel('left', self.i18n.tr('value'))
        self.plot_widget.setLabel('bottom', self.i18n.tr('time_s'))
        for key, label in self.stat_labels.items():
            current_text = label.text()
            if ': ' in current_text:
                value_part = current_text.split(': ', 1)[1]
                label.setText(f'{self.i18n.tr(key)}: {value_part}')
        if self.measurements:
            latest = self.measurements[-1]
            self.mode_label.setText(f'{self.i18n.tr("mode")}: {latest.mode_str}  |  {self.i18n.tr("unit")}: {latest.display_unit}')
            self.update_flags_retranslate()

        # Вкладки
        self.tab_widget.setTabText(0, self.i18n.tr('tab_graph_short'))
        self.tab_widget.setTabText(1, self.i18n.tr('tab_table_short'))

        # Таблица
        self.chk_auto_record.setText(self.i18n.tr('auto_record'))
        self.chk_auto_record.setToolTip(self.i18n.tr('tip_auto_record'))
        self.spin_delay.setSuffix(' ' + self.i18n.tr('sec'))
        self.spin_delay.setToolTip(self.i18n.tr('tip_stabilization_delay'))
        self.btn_add_record.setText(self.i18n.tr('add_record'))
        self.spin_noise_threshold.setToolTip(self.i18n.tr('tip_noise_threshold'))
        self.spin_sc_threshold_cont.setToolTip(self.i18n.tr('tip_sc_threshold_cont'))
        self.spin_sc_threshold_diode.setToolTip(self.i18n.tr('tip_sc_threshold_diode'))
        self.auto_state_label.setToolTip(self.i18n.tr('tip_state_indicator'))
        self.btn_add_ol.setText(self.i18n.tr('record_ol'))
        self.chk_auto_ol.setText(self.i18n.tr('auto_record_ol'))
        self.chk_auto_ol.setToolTip(self.i18n.tr('tip_auto_record_ol'))
        self.spin_ol_duration.setSuffix(' ' + self.i18n.tr('sec'))
        self.spin_ol_duration.setToolTip(self.i18n.tr('tip_ol_duration'))
        self.btn_delete_record.setText(self.i18n.tr('delete_selected'))
        self.btn_clear_table.setText(self.i18n.tr('clear_table'))
        self.chk_col_min.setText(self.i18n.tr('col_min'))
        self.chk_col_max.setText(self.i18n.tr('col_max'))
        self.chk_col_comment.setText(self.i18n.tr('col_comment'))
        self.btn_export_csv.setText(self.i18n.tr('save_csv'))
        self.btn_export_xlsx.setText(self.i18n.tr('save_xlsx'))

        # Заголовки таблицы
        self.table.setHorizontalHeaderLabels([
            self.i18n.tr('col_number'), self.i18n.tr('col_value'), self.i18n.tr('col_unit'),
            self.i18n.tr('col_min'), self.i18n.tr('col_max'), self.i18n.tr('col_comment')
        ])

        self.update_auto_state_label()
        QTimer.singleShot(100, self.setup_tooltips)  # Обновить подсказки

        # Обновление labels для настроек
        if hasattr(self, 'label_stabilization_delay'):
            self.label_stabilization_delay.setText(self.i18n.tr('stabilization_delay') + ':')
            self.label_stabilization_delay.setToolTip(self.i18n.tr('tip_stabilization_delay'))
        if hasattr(self, 'label_ol_duration'):
            self.label_ol_duration.setText(self.i18n.tr('ol_duration') + ':')
            self.label_ol_duration.setToolTip(self.i18n.tr('tip_ol_duration'))
        if hasattr(self, 'label_noise_threshold'):
            self.label_noise_threshold.setText(self.i18n.tr('label_noise_threshold'))
            self.label_noise_threshold.setToolTip(self.i18n.tr('tip_noise_threshold'))
        if hasattr(self, 'label_sc_threshold_cont'):
            self.label_sc_threshold_cont.setText(self.i18n.tr('label_sc_threshold_cont'))
            self.label_sc_threshold_cont.setToolTip(self.i18n.tr('tip_sc_threshold_cont'))
        if hasattr(self, 'label_sc_threshold_diode'):
            self.label_sc_threshold_diode.setText(self.i18n.tr('label_sc_threshold_diode'))
            self.label_sc_threshold_diode.setToolTip(self.i18n.tr('tip_sc_threshold_diode'))

        # Обновление переключателя подсказок
        if hasattr(self, 'chk_tooltips'):
            self.chk_tooltips.setText(self.i18n.tr('tooltips'))
            self.chk_tooltips.setToolTip(self.i18n.tr('tip_toggle_tooltips'))

    def update_flags_retranslate(self):
        if not self.measurements:
            return
        latest = self.measurements[-1]
        flags = []
        if latest.is_hold:
            flags.append(self.i18n.tr('hold'))
        if latest.is_rel:
            flags.append(self.i18n.tr('rel'))
        if latest.has_battery_warning:
            flags.append(self.i18n.tr('low_bat'))
        if latest.has_hv_warning:
            flags.append(self.i18n.tr('hv_warn'))
        self.status_flags_label.setText('  '.join(flags))

    def showEvent(self, event):
        """Вызывается при первом показе окна - устанавливаем tooltips"""
        super().showEvent(event)
        # Устанавливаем tooltips после показа окна
        QTimer.singleShot(200, self.setup_tooltips)


    def on_tooltips_toggled(self, state):
        """Включает или отключает все подсказки"""
        self.tooltips_enabled = bool(state)
        
        if self.tooltips_enabled:
            # Включаем - восстанавливаем подсказки
            self.setup_tooltips()
            print(f"[DEBUG] Подсказки включены")
        else:
            # Отключаем - очищаем все tooltips
            tooltips_widgets = [
                'chk_auto_record', 'spin_delay', 'chk_auto_ol', 'spin_ol_duration',
                'spin_noise_threshold', 'spin_sc_threshold_cont', 'spin_sc_threshold_diode',
                'auto_state_label', 'btn_add_record', 'btn_add_ol',
                'btn_delete_record', 'btn_clear_table', 'btn_export_csv', 'btn_export_xlsx',
                'label_stabilization_delay', 'label_ol_duration', 'label_noise_threshold',
                'label_sc_threshold_cont', 'label_sc_threshold_diode',
            ]
            
            cleared_count = 0
            for attr_name in tooltips_widgets:
                widget = getattr(self, attr_name, None)
                if widget is not None:
                    widget.setToolTip('')
                    cleared_count += 1
            
            print(f"[DEBUG] Подсказки отключены (очищено {cleared_count} виджетов)")


    def load_settings(self):
        """Загружает настройки из QSettings"""
        settings = QSettings('UT61E', 'UT61E_Logger')
        
        # Язык
        lang = settings.value('language', 'ru')
        if hasattr(self, 'i18n') and lang in ('ru', 'en'):
            self.i18n.set_language(lang)
            self.current_language = lang  # Синхронизируем с полем
        
        # Подсказки
        self.tooltips_enabled = settings.value('tooltips_enabled', False, type=bool)
        if hasattr(self, 'chk_tooltips'):
            self.chk_tooltips.setChecked(self.tooltips_enabled)
        
        # Автозапись
        self.auto_record_enabled = settings.value('auto_record_enabled', False, type=bool)
        if hasattr(self, 'chk_auto_record'):
            self.chk_auto_record.setChecked(self.auto_record_enabled)
        
        # Автозапись OL
        self.auto_record_ol_enabled = settings.value('auto_record_ol_enabled', False, type=bool)
        if hasattr(self, 'chk_auto_ol'):
            self.chk_auto_ol.setChecked(self.auto_record_ol_enabled)
        
        # Задержка стабилизации
        delay = settings.value('stabilization_delay', 0.5, type=float)
        if hasattr(self, 'spin_delay'):
            self.spin_delay.setValue(delay)
        
        # Длительность OL
        ol_duration = settings.value('ol_duration', 1.0, type=float)
        if hasattr(self, 'spin_ol_duration'):
            self.spin_ol_duration.setValue(ol_duration)
        
        # Порог шума
        noise = settings.value('noise_threshold', 0.01, type=float)
        if hasattr(self, 'spin_noise_threshold'):
            self.spin_noise_threshold.setValue(noise)
        
        # Порог КЗ прозвонки
        sc_cont = settings.value('sc_threshold_cont', 1.0, type=float)
        if hasattr(self, 'spin_sc_threshold_cont'):
            self.spin_sc_threshold_cont.setValue(sc_cont)
        
        # Порог КЗ диода
        sc_diode = settings.value('sc_threshold_diode', 0.1, type=float)
        if hasattr(self, 'spin_sc_threshold_diode'):
            self.spin_sc_threshold_diode.setValue(sc_diode)
        
        # Видимость колонок таблицы
        show_min = settings.value('show_min', True, type=bool)
        show_max = settings.value('show_max', True, type=bool)
        show_comment = settings.value('show_comment', True, type=bool)
        if hasattr(self, 'chk_col_min'):
            self.chk_col_min.setChecked(show_min)
        if hasattr(self, 'chk_col_max'):
            self.chk_col_max.setChecked(show_max)
        if hasattr(self, 'chk_col_comment'):
            self.chk_col_comment.setChecked(show_comment)
        
        # Последняя директория для экспорта
        self.last_export_dir = settings.value('last_export_dir', '')
        
        # Размер и позиция окна
        geometry = settings.value('window_geometry')
        if geometry is not None:
            self.restoreGeometry(geometry)
        
        print(f"[DEBUG] Настройки загружены")

    def save_settings(self):
        """Сохраняет настройки в QSettings"""
        settings = QSettings('UT61E', 'UT61E_Logger')
        
        # Язык
        if hasattr(self, 'i18n'):
            settings.setValue('language', self.current_language)
        
        # Подсказки
        settings.setValue('tooltips_enabled', self.tooltips_enabled)
        
        # Автозапись
        settings.setValue('auto_record_enabled', self.auto_record_enabled)
        settings.setValue('auto_record_ol_enabled', self.auto_record_ol_enabled)
        
        # Задержки и пороги
        if hasattr(self, 'spin_delay'):
            settings.setValue('stabilization_delay', self.spin_delay.value())
        if hasattr(self, 'spin_ol_duration'):
            settings.setValue('ol_duration', self.spin_ol_duration.value())
        if hasattr(self, 'spin_noise_threshold'):
            settings.setValue('noise_threshold', self.spin_noise_threshold.value())
        if hasattr(self, 'spin_sc_threshold_cont'):
            settings.setValue('sc_threshold_cont', self.spin_sc_threshold_cont.value())
        if hasattr(self, 'spin_sc_threshold_diode'):
            settings.setValue('sc_threshold_diode', self.spin_sc_threshold_diode.value())
        
        # Видимость колонок
        if hasattr(self, 'chk_col_min'):
            settings.setValue('show_min', self.chk_col_min.isChecked())
        if hasattr(self, 'chk_col_max'):
            settings.setValue('show_max', self.chk_col_max.isChecked())
        if hasattr(self, 'chk_col_comment'):
            settings.setValue('show_comment', self.chk_col_comment.isChecked())
        
        # Последняя директория
        if hasattr(self, 'last_export_dir'):
            settings.setValue('last_export_dir', self.last_export_dir)
        
        # Размер и позиция окна
        settings.setValue('window_geometry', self.saveGeometry())
        
        settings.sync()  # Принудительная запись на диск
        print(f"[DEBUG] Настройки сохранены")

    def closeEvent(self, event):
        self.save_settings()  # Сохраняем настройки перед закрытием
        if self.driver:
            self.driver.disconnect()
        if self.log_file:
            self.log_file.close()
        event.accept()