import re
import platform
import subprocess
import webbrowser
import os
import csv
import time
from datetime import datetime
from typing import List, Optional
import decimal

from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QGroupBox, QFileDialog, QMessageBox, QCheckBox,
    QTableWidget, QTableWidgetItem, QHeaderView, QTabWidget, QDoubleSpinBox,
    QAbstractItemView,
    QDialog,
    QTextBrowser,
    QFrame,
)
from PyQt5.QtCore import Qt, QTimer, QSettings
from PyQt5.QtGui import QFont, QColor, QIcon
import pyqtgraph as pg
import numpy as np

from ut61e_driver import detect_and_create_driver, Measurement
from i18n import I18N




# === ТЁМНАЯ ТЕМА (v3.3.0) ===
DARK_THEME_QSS = """
# v3.3.19: Только специфичные элементы. Базовые цвета — через QPalette.
# НЕ кастомизируем QWidget, QCheckBox::indicator, QSpinBox::up/down-button,
# QLineEdit, QRadioButton::indicator — иначе галочки и стрелки исчезнут.

QGroupBox { border: 1px solid #555555; border-radius: 6px; margin-top: 12px; padding-top: 14px; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; font-weight: bold; }
QPushButton { border-radius: 4px; padding: 5px 12px; }
QPushButton:hover { border: 1px solid #6a6a6a; }
QTabWidget::pane { border: 1px solid #555555; border-radius: 4px; }
QTabBar::tab { border: 1px solid #555555; border-bottom: none; border-top-left-radius: 4px; border-top-right-radius: 4px; padding: 6px 12px; margin-right: 2px; }
QTabBar::tab:selected { border-bottom: 2px solid #0078d4; }
QTableWidget { gridline-color: #444444; border: 1px solid #555555; }
QTableWidget::item { padding: 4px; }
QHeaderView::section { padding: 6px; border: 1px solid #555555; font-weight: bold; }
QScrollBar:vertical { width: 12px; border: none; }
QScrollBar::handle:vertical { background-color: #555555; min-height: 20px; border-radius: 6px; }
QScrollBar::handle:vertical:hover { background-color: #666666; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QScrollBar:horizontal { height: 12px; border: none; }
QScrollBar::handle:horizontal { background-color: #555555; min-width: 20px; border-radius: 6px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0px; }
QStatusBar { border-top: 1px solid #555555; }
QMenu { border: 1px solid #555555; }
QToolTip { border: 1px solid #555555; padding: 4px; }
"""

# === СВЕТЛАЯ ТЕМА (v3.3.0) ===
LIGHT_THEME_QSS = """
# v3.3.19: Только специфичные элементы. Базовые цвета — через QPalette.

QGroupBox { border: 1px solid #cccccc; border-radius: 6px; margin-top: 12px; padding-top: 14px; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; font-weight: bold; }
QPushButton { border-radius: 4px; padding: 5px 12px; }
QPushButton:hover { border: 1px solid #aaaaaa; }
QTabWidget::pane { border: 1px solid #cccccc; border-radius: 4px; }
QTabBar::tab { border: 1px solid #cccccc; border-bottom: none; border-top-left-radius: 4px; border-top-right-radius: 4px; padding: 6px 12px; margin-right: 2px; }
QTabBar::tab:selected { border-bottom: 2px solid #0078d4; }
QTableWidget { gridline-color: #dddddd; border: 1px solid #cccccc; }
QTableWidget::item { padding: 4px; }
QHeaderView::section { padding: 6px; border: 1px solid #cccccc; font-weight: bold; }
QScrollBar:vertical { width: 12px; border: none; }
QScrollBar::handle:vertical { background-color: #cccccc; min-height: 20px; border-radius: 6px; }
QScrollBar::handle:vertical:hover { background-color: #aaaaaa; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QScrollBar:horizontal { height: 12px; border: none; }
QScrollBar::handle:horizontal { background-color: #cccccc; min-width: 20px; border-radius: 6px; }
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal { width: 0px; }
QStatusBar { border-top: 1px solid #cccccc; }
QMenu { border: 1px solid #cccccc; }
QToolTip { border: 1px solid #cccccc; padding: 4px; }
"""


class AboutDialog(QDialog):
    """Компактное диалоговое окно 'О программе' с табами (v3.1.0)"""
    def __init__(self, parent=None, version="3.1.0"):
        super().__init__(parent)
        self.main_window = parent  # v3.3.12: гарантированная инициализация в начале
        self.setWindowTitle(self.tr("about_title"))
        self.resize(550, 450)
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        tabs = QTabWidget()
        layout.addWidget(tabs)
        
        # --- ТАБ 1: Общее ---
        tab_general = QWidget()
        g_layout = QVBoxLayout(tab_general)
        
        top_layout = QHBoxLayout()
        icon_label = QLabel()
        icon_label.setFixedSize(64, 64)
        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon.ico')
        if os.path.exists(icon_path):
            icon_label.setPixmap(QIcon(icon_path).pixmap(64, 64))
        else:
            icon_label.setText("🔌")
            icon_label.setStyleSheet("font-size: 48px;")
            icon_label.setAlignment(Qt.AlignCenter)
        top_layout.addWidget(icon_label)
        
        info_layout = QVBoxLayout()
        lbl_title = QLabel(f"<b>UNI-T UT61E+ Data Logger</b><br>v{version}")
        lbl_title.setStyleSheet("font-size: 16px;")
        info_layout.addWidget(lbl_title)
        
        lbl_author = QLabel(self.tr("about_author"))
        info_layout.addWidget(lbl_author)
        
        lbl_copyright = QLabel(self.tr("about_copyright"))
        lbl_copyright.setStyleSheet("color: gray; font-size: 11px;")
        info_layout.addWidget(lbl_copyright)
        
        lbl_license = QLabel(self.tr("about_license"))
        lbl_license.setStyleSheet("color: gray; font-size: 11px;")
        info_layout.addWidget(lbl_license)
        
        top_layout.addLayout(info_layout)
        top_layout.addStretch()
        g_layout.addLayout(top_layout)
        
        lbl_purpose = QLabel(self.tr("about_purpose"))
        lbl_purpose.setWordWrap(True)
        lbl_purpose.setStyleSheet("padding: 10px; background-color: #f0f0f0; border-radius: 5px;")
        g_layout.addWidget(lbl_purpose)
        
        lbl_github = QLabel(f"GitHub: <a href='https://github.com/RudovichBy/ut61e-logger'>https://github.com/RudovichBy/ut61e-logger</a>")
        lbl_github.setOpenExternalLinks(True)
        lbl_github.setStyleSheet("padding: 5px;")
        g_layout.addWidget(lbl_github)
        
        tabs.addTab(tab_general, self.tr("about_tab_general"))
        
        # --- ТАБ 2: История версий ---
        tab_changelog = QWidget()
        c_layout = QVBoxLayout(tab_changelog)
        
        changelog_text = QTextBrowser()
        changelog_text.setOpenExternalLinks(True)
        changelog_text.setHtml(self._build_changelog_html())
        c_layout.addWidget(changelog_text)
        tabs.addTab(tab_changelog, self.tr("about_tab_changelog"))
        
        # --- ТАБ 3: Технологии и ссылки ---
        tab_tech = QWidget()
        t_layout = QVBoxLayout(tab_tech)
        
        lbl_tech_title = QLabel("<b>🛠️ Технологии:</b>")
        t_layout.addWidget(lbl_tech_title)
        lbl_tech = QLabel(self.tr("about_tech_list"))
        lbl_tech.setStyleSheet("padding-left: 10px; color: #555;")
        t_layout.addWidget(lbl_tech)
        
        lbl_hw_title = QLabel("<b>🔌 Поддерживаемое оборудование:</b>")
        t_layout.addWidget(lbl_hw_title)
        lbl_hw = QLabel(self.tr("about_hw_list"))
        lbl_hw.setStyleSheet("padding-left: 10px; color: #555;")
        t_layout.addWidget(lbl_hw)
        
        t_layout.addSpacing(15)
        
        btn_updates = QPushButton(self.tr("btn_check_updates"))
        btn_updates.clicked.connect(lambda: webbrowser.open("https://github.com/RudovichBy/ut61e-logger/releases"))
        t_layout.addWidget(btn_updates)
        
        btn_support = QPushButton(self.tr("btn_support"))
        btn_support.clicked.connect(lambda: webbrowser.open("https://github.com/RudovichBy/ut61e-logger"))
        t_layout.addWidget(btn_support)
        
        btn_settings = QPushButton(self.tr("btn_open_settings"))
        btn_settings.clicked.connect(self._open_settings_folder)
        t_layout.addWidget(btn_settings)
        
        t_layout.addStretch()
        tabs.addTab(tab_tech, self.tr("about_tab_tech"))
        
        btn_ok = QPushButton("OK")
        btn_ok.clicked.connect(self.accept)
        btn_ok.setMinimumWidth(100)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_ok)
        layout.addLayout(btn_layout)

    def _open_settings_folder(self):
        """Открывает папку/реестр, где хранятся настройки QSettings"""
        try:
            if platform.system() == "Windows":
                import winreg
                key_path = r"Software\UT61E\UT61E_Logger"
                try:
                    winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path)
                    try:
                        _rk = winreg.CreateKey(
                            winreg.HKEY_CURRENT_USER,
                            r'Software\Microsoft\Windows\CurrentVersion\Applets\Regedit')
                        winreg.SetValueEx(_rk, 'LastKey', 0, winreg.REG_SZ,
                                          r'HKEY_CURRENT_USER\Software\UT61E\UT61E_Logger')
                        winreg.CloseKey(_rk)
                    except Exception:
                        pass
                    subprocess.Popen(['regedit'])
                except FileNotFoundError:
                    QMessageBox.information(self, "Настройки", "Настройки хранятся в реестре Windows (HKEY_CURRENT_USER\\Software\\UT61E\\UT61E_Logger). Отдельной папки нет.")
            else:
                config_dir = os.path.expanduser("~/.config/UT61E")
                if os.path.exists(config_dir):
                    if platform.system() == "Darwin":
                        subprocess.run(["open", config_dir])
                    else:
                        subprocess.run(["xdg-open", config_dir])
                else:
                    QMessageBox.information(self, "Настройки", f"Папка настроек ещё не создана. Она появится по адресу: {config_dir}")
        except Exception as e:
            QMessageBox.warning(self, "Ошибка", f"Не удалось открыть настройки: {e}")


    def _build_changelog_html(self):
        """Строит HTML-содержимое вкладки истории версий из CHANGELOG.md (v3.3.6)"""
        import re  # v3.3.7: локальный импорт для надёжности
        style = """
        <style>
            h3 { color: #2980b9; margin-bottom: 5px; }
            .ver { font-weight: bold; color: #27ae60; }
            .date { color: #7f8c8d; font-size: 0.9em; }
            ul { margin-top: 5px; margin-bottom: 15px; }
            hr { border: 0; border-top: 1px solid #eee; margin: 10px 0; }
            .desc { font-style: italic; color: #666; margin-bottom: 10px; }
        </style>
        """
        
        # Загружаем описание программы
        description = self.tr('about_purpose')
        
        # Загружаем CHANGELOG.md
        # v3.3.11: Выбор файла истории версий в зависимости от языка
        lang = 'ru'
        if getattr(self, 'main_window', None) is not None:
            if hasattr(self.main_window, 'i18n') and hasattr(self.main_window.i18n, 'current_lang'):
                lang = self.main_window.i18n.current_lang
            elif hasattr(self.main_window, 'current_language'):
                lang = getattr(self.main_window, 'current_language', 'ru')
        
        changelog_filename = 'CHANGELOG_EN.md' if lang == 'en' else 'CHANGELOG.md'
        changelog_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), changelog_filename)
        if not os.path.exists(changelog_path):
            changelog_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'CHANGELOG.md')
        changelog_content = ""
        if os.path.exists(changelog_path):
            with open(changelog_path, 'r', encoding='utf-8') as f:
                changelog_content = f.read()
        
        html_parts = [style]
        
        # Добавляем описание
        html_parts.append('<div class="desc">' + description + '</div>')
        html_parts.append('<hr>')
        
        # Парсим CHANGELOG.md
        if changelog_content:
            # Разбиваем по версиям
            version_pattern = r'## \[(\d+\.\d+\.\d+)\] - (\d{4}-\d{2}-\d{2})\n\n(.*?)(?=## \[|\Z)'
            versions = re.findall(version_pattern, changelog_content, re.DOTALL)
            
            for ver, date, content_text in versions:
                # v3.3.8: только мажорные и минорные версии (X.Y.0)
                parts = ver.split('.')
                if len(parts) == 3 and parts[2] != '0':
                    continue
                # Форматируем содержимое версии
                lines = content_text.strip().split('\n')
                items_html = ""
                for line in lines:
                    line = line.strip()
                    if line.startswith('- '):
                        line = line[2:]
                    if line:
                        items_html += '<li>' + line + '</li>'
                
                if items_html:
                    html_parts.append('<h3><span class="ver">[' + ver + ']</span> <span class="date">- ' + date + '</span></h3>')
                    html_parts.append('<ul>' + items_html + '</ul>')
                    html_parts.append('<hr>')
        
        return '\n'.join(html_parts)

    def tr(self, text):
        """Локализация для диалога"""
        if hasattr(self.parent(), 'i18n'):
            return self.parent().i18n.tr(text)
        return text




class FloatingWindow(QWidget):
    """Плавающее окно с показаниями мультиметра (v3.2.2)"""

    def __init__(self, parent=None):
        super().__init__(None)
        self.main_window = parent
        self._drag_pos = None
        self._collapsed = False
        self._always_on_top = True
        self._opacity = 0.95
        self._dark_theme = True
        self._base_color = "#ffffff"

        self.setWindowTitle("UT61E+")
        self.setWindowFlags(Qt.Window | Qt.CustomizeWindowHint | Qt.WindowStaysOnTopHint)
        self.setFixedSize(280, 180)

        icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon.ico')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self._init_ui()
        self._load_settings()
        self._apply_theme()

        # Таймер обновления - не зависит от вызовов из MainWindow
        self._timer = QTimer(self)
        self._timer.timeout.connect(self.refresh)
        self._timer.start(200)

    # ---------------- UI ----------------
    def _init_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(8, 6, 8, 8)
        root.setSpacing(4)

        header = QHBoxLayout()
        header.setSpacing(4)

        self.lbl_status = QLabel("🔴")
        self.lbl_status.setStyleSheet("font-size: 13px; border: none;")
        header.addWidget(self.lbl_status)

        # Компактное значение для свёрнутого режима
        self.lbl_compact = QLabel("---")
        self.lbl_compact.setStyleSheet("font-size: 18px; font-weight: bold; border: none;")
        self.lbl_compact.hide()
        header.addWidget(self.lbl_compact)

        header.addStretch()

        self.btn_pin = QPushButton("📌")
        self.btn_collapse = QPushButton("─")
        self.btn_close = QPushButton("✕")
        for btn, tip, slot in (
            (self.btn_pin, "floating_unpin", self._toggle_pin),
            (self.btn_collapse, "floating_collapse", self._toggle_collapse),
            (self.btn_close, "floating_close", self.close),
        ):
            btn.setFixedSize(24, 24)
            btn.setToolTip(self.tr(tip))
            btn.clicked.connect(slot)
            btn.setStyleSheet("QPushButton { border: none; font-size: 14px; }")
            header.addWidget(btn)

        root.addLayout(header)

        self.content_widget = QWidget()
        self.content_widget.setStyleSheet("border: none;")
        body = QVBoxLayout(self.content_widget)
        body.setContentsMargins(0, 4, 0, 0)
        body.setSpacing(2)

        self.lbl_value = QLabel("---")
        self.lbl_value.setAlignment(Qt.AlignCenter)
        self.lbl_value.setStyleSheet("font-size: 34px; font-weight: bold; border: none;")
        body.addWidget(self.lbl_value)

        self.lbl_mode = QLabel("---")
        self.lbl_mode.setAlignment(Qt.AlignCenter)
        self.lbl_mode.setStyleSheet("font-size: 13px; border: none;")
        body.addWidget(self.lbl_mode)

        stats = QHBoxLayout()
        self.lbl_min = QLabel("Min: ---")
        self.lbl_max = QLabel("Max: ---")
        for w in (self.lbl_min, self.lbl_max):
            w.setStyleSheet("font-size: 11px; border: none;")
        stats.addWidget(self.lbl_min)
        stats.addStretch()
        stats.addWidget(self.lbl_max)
        body.addLayout(stats)

        root.addWidget(self.content_widget)

        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._show_context_menu)

    # ---------------- Тема ----------------
    def _apply_theme(self):
        """Применяет тему к плавающему окну через QPalette (v3.3.19)"""
        from PyQt5.QtGui import QPalette, QColor
        pal = QPalette()
        if self._dark_theme:
            pal.setColor(QPalette.Window, QColor("#2b2b2b"))
            pal.setColor(QPalette.WindowText, QColor("#e0e0e0"))
            pal.setColor(QPalette.Button, QColor("#3d3d3d"))
            pal.setColor(QPalette.ButtonText, QColor("#e0e0e0"))
            pal.setColor(QPalette.Highlight, QColor("#0078d4"))
            pal.setColor(QPalette.HighlightedText, QColor("#ffffff"))
        else:
            pal.setColor(QPalette.Window, QColor("#f5f5f5"))
            pal.setColor(QPalette.WindowText, QColor("#222222"))
            pal.setColor(QPalette.Button, QColor("#e8e8e8"))
            pal.setColor(QPalette.ButtonText, QColor("#222222"))
            pal.setColor(QPalette.Highlight, QColor("#0078d4"))
            pal.setColor(QPalette.HighlightedText, QColor("#ffffff"))
        self.setPalette(pal)
        self.setAutoFillBackground(True)
        self._base_color = "#e0e0e0" if self._dark_theme else "#222222"
        self._sub_color = "#aaaaaa" if self._dark_theme else "#555555"
        self.lbl_mode.setStyleSheet(f"font-size: 13px; border: none; color: {self._sub_color};")
        self.lbl_min.setStyleSheet(f"font-size: 11px; border: none; color: {self._sub_color};")
        self.lbl_max.setStyleSheet(f"font-size: 11px; border: none; color: {self._sub_color};")
        self.lbl_compact.setStyleSheet(f"font-size: 18px; font-weight: bold; border: none; color: {self._base_color};")
        # v3.5.2-alpha.1: явный цвет кнопок через QSS.
        # Глобальный QSS приложения задаёт цвет QPushButton и перекрывает
        # палитру окна, поэтому при смене темы внутри плавающего окна
        # кнопки оставались цвета старой темы. Собственный stylesheet
        # виджета имеет приоритет над глобальным QSS.
        btn_qss = f"QPushButton {{ border: none; font-size: 14px; color: {self._base_color}; }}"
        for _name in ("btn_pin", "btn_collapse", "btn_close"):
            _btn = getattr(self, _name, None)
            if _btn is not None:
                _btn.setStyleSheet(btn_qss)
        self._paint_value(self.lbl_value.text(), self._current_state)
        # v3.5.3-alpha.2: нативный заголовок плавающего окна следует теме
        mw = getattr(self, 'main_window', None)
        if mw is not None and hasattr(mw, '_apply_titlebar_theme'):
            mw._apply_titlebar_theme(self._dark_theme, self)
            from PyQt5.QtCore import QTimer
            QTimer.singleShot(50, lambda: mw._apply_titlebar_theme(self._dark_theme, self))


    def _load_settings(self):
        s = QSettings('UT61E', 'UT61E_Logger')
        geo = s.value('floating_window_geometry')
        if geo:
            self.restoreGeometry(geo)
        self._always_on_top = s.value('floating_window_always_on_top', True, type=bool)
        self._opacity = s.value('floating_window_opacity', 0.95, type=float)
        self._dark_theme = s.value('floating_window_dark_theme', True, type=bool)
        self._collapsed = s.value('floating_window_collapsed', False, type=bool)
        self.setWindowOpacity(self._opacity)
        self._apply_pin_flag()
        if self._collapsed:
            self._do_collapse()

    def _save_settings(self):
        s = QSettings('UT61E', 'UT61E_Logger')
        s.setValue('floating_window_geometry', self.saveGeometry())
        s.setValue('floating_window_always_on_top', self._always_on_top)
        s.setValue('floating_window_opacity', self._opacity)
        s.setValue('floating_window_dark_theme', self._dark_theme)
        s.setValue('floating_window_collapsed', self._collapsed)

    # ---------------- Закрепление ----------------
    def _toggle_pin(self):
        self._always_on_top = not self._always_on_top
        self._apply_pin_flag()
        self._save_settings()

    def _apply_pin_flag(self):
        """Корректная смена флага без потери видимости окна"""
        was_visible = self.isVisible()
        self.setWindowFlag(Qt.WindowStaysOnTopHint, self._always_on_top)
        self.btn_pin.setText("📌" if self._always_on_top else "📍")
        self.btn_pin.setToolTip(self.tr("floating_unpin" if self._always_on_top else "floating_pin"))
        if was_visible:
            self.show()
            if self._always_on_top:
                self.raise_()
                self.activateWindow()
        # v3.5.3-alpha.2: смена флагов могла пересоздать HWND — обновляем заголовок
        mw = getattr(self, 'main_window', None)
        if mw is not None and hasattr(mw, '_apply_titlebar_theme'):
            mw._apply_titlebar_theme(self._dark_theme, self)

    # ---------------- Сворачивание ----------------
    def _toggle_collapse(self):
        self._collapsed = not self._collapsed
        if self._collapsed:
            self._do_collapse()
        else:
            self._do_expand()
        self._save_settings()

    def _do_collapse(self):
        self.content_widget.hide()
        self.lbl_compact.show()
        self.setFixedSize(280, 44)
        self.btn_collapse.setText("□")
        self.btn_collapse.setToolTip(self.tr("floating_expand"))

    def _do_expand(self):
        self.content_widget.show()
        self.lbl_compact.hide()
        self.setFixedSize(280, 180)
        self.btn_collapse.setText("─")
        self.btn_collapse.setToolTip(self.tr("floating_collapse"))

    # ---------------- Контекстное меню ----------------
    def _show_context_menu(self, pos):
        from PyQt5.QtWidgets import QMenu, QAction, QActionGroup
        menu = QMenu(self)

        m_op = menu.addMenu(self.tr("floating_opacity"))
        grp = QActionGroup(self)
        for val, label in ((1.0, "100%"), (0.9, "90%"), (0.75, "75%"), (0.5, "50%")):
            a = QAction(label, self, checkable=True)
            a.setChecked(abs(self._opacity - val) < 0.01)
            a.triggered.connect(lambda _c, v=val: self._set_opacity(v))
            grp.addAction(a)
            m_op.addAction(a)

        m_th = menu.addMenu(self.tr("floating_theme"))
        grp2 = QActionGroup(self)
        for dark, key in ((False, "floating_theme_light"), (True, "floating_theme_dark")):
            a = QAction(self.tr(key), self, checkable=True)
            a.setChecked(self._dark_theme == dark)
            a.triggered.connect(lambda _c, d=dark: self._set_theme(d))
            grp2.addAction(a)
            m_th.addAction(a)

        menu.addSeparator()
        a_pin = QAction(self.tr("floating_unpin" if self._always_on_top else "floating_pin"), self)
        a_pin.triggered.connect(self._toggle_pin)
        menu.addAction(a_pin)

        menu.exec_(self.mapToGlobal(pos))

    def _set_opacity(self, value):
        self._opacity = value
        self.setWindowOpacity(value)
        self._save_settings()

    def _set_theme(self, dark):
        self._dark_theme = dark
        self._apply_theme()
        self._save_settings()

    # ---------------- Данные ----------------
    _current_state = "normal"

    def _paint_value(self, text, state):
        self._current_state = state
        color = {"sc": "#ff4444", "ol": "#ffaa00"}.get(state, self._base_color)
        # v3.6.0-alpha.1: градиент режима диода в плавающем окне
        if state == "normal":
            mw = getattr(self, 'main_window', None)
            if mw is not None and getattr(mw, 'last_mode_str', None) == 'DIDOE':
                getter = getattr(mw, 'get_diode_color', None)
                if getter is not None:
                    dc = getter(text)
                    if dc:
                        color = dc
        self.lbl_value.setStyleSheet(
            "font-size: 34px; font-weight: bold; border: none; color: %s;" % color)
        self.lbl_compact.setStyleSheet(
            "font-size: 18px; font-weight: bold; border: none; color: %s;" % color)
        self.lbl_value.setText(text)
        self.lbl_compact.setText(text)

    def refresh(self):
        """Читает данные напрямую из главного окна (надёжно, без атрибутов драйвера)"""
        mw = self.main_window
        if mw is None:
            return

        value, mode, mn, mx, state, connected = "---", "---", "---", "---", "normal", False
        try:
            if hasattr(mw, 'value_label') and mw.value_label is not None:
                value = mw.value_label.text() or "---"
            if hasattr(mw, 'mode_label') and mw.mode_label is not None:
                mode = mw.mode_label.text() or "---"

            # Статистика из подписи главного окна, если есть
            for attr in ('stats_label', 'label_stats'):
                if hasattr(mw, attr):
                    txt = getattr(mw, attr).text()
                    if txt:
                        mode = mode + "   " + txt
                    break

            mn = self._fmt(getattr(mw, 'current_min', None))
            mx = self._fmt(getattr(mw, 'current_max', None))

            # Состояние: цвет главной подписи уже отражает КЗ
            if value.strip().upper() == "OL":
                state = "ol"
            elif hasattr(mw, 'value_label'):
                style = mw.value_label.styleSheet().lower()
                if ('#ff' in style and '000' in style) or 'red' in style:
                    state = "sc"

            connected = bool(self._driver_connected(mw))
        except Exception:
            pass

        self.lbl_status.setText("🟢" if connected else "🔴")
        self._paint_value(value, state)
        self.lbl_mode.setText(mode)
        self.lbl_min.setText("Min: %s" % mn)
        self.lbl_max.setText("Max: %s" % mx)

    @staticmethod
    def _fmt(v):
        try:
            if v is None:
                return "---"
            return "%.4g" % float(v)
        except Exception:
            return "---"

    @staticmethod
    def _driver_connected(mw):
        """Безопасное определение подключения для любого драйвера"""
        drv = getattr(mw, 'driver', None)
        if drv is None:
            return False
        for attr in ('is_connected', 'connected', '_connected', 'is_open', 'opened'):
            if hasattr(drv, attr):
                val = getattr(drv, attr)
                try:
                    return bool(val() if callable(val) else val)
                except Exception:
                    pass
        for attr in ('device', 'dev', 'handle', '_dev'):
            if hasattr(drv, attr) and getattr(drv, attr) is not None:
                return True
        return True  # драйвер создан - считаем подключённым

    # ---------------- Копирование ----------------
    def _copy_value(self):
        from PyQt5.QtWidgets import QApplication
        text = self.lbl_value.text()
        if text and text != "---":
            QApplication.clipboard().setText(text)
            old = self.lbl_value.styleSheet()
            self.lbl_value.setStyleSheet(old + " color: #00cc66;")
            QTimer.singleShot(250, lambda: self.lbl_value.setStyleSheet(old))

    def mouseDoubleClickEvent(self, event):
        self._copy_value()
        event.accept()

    # ---------------- Перетаскивание ----------------
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and self._drag_pos is not None:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_pos = None
        self._save_settings()

    def tr(self, text):
        if self.main_window is not None and hasattr(self.main_window, 'i18n'):
            return self.main_window.i18n.tr(text)
        return text


    def force_close(self):
        """Полное закрытие окна (в обход event.ignore() в closeEvent)"""
        self._save_settings()
        self._timer.stop()
        super().close()

    def closeEvent(self, event):
        self._save_settings()
        self.hide()
        event.ignore()



# ===== v3.7.0-alpha.1: комментарии — пресеты =====
from PyQt5.QtWidgets import QStyledItemDelegate

COMMENT_UI_STRINGS = {
    'ru': {
        'presets_menu': 'Частые записи',
        'add_to_list': 'Добавить «%s» в список',
        'apply_selected': 'Применить к выбранным строкам',
        'manage_list': 'Управление списком…',
        'manage_title': 'Список комментариев',
        'new_text': 'Новая запись…',
        'btn_add': 'Добавить',
        'btn_rename': 'Переименовать',
        'btn_delete': 'Удалить',
        'btn_close': 'Закрыть',
        'rename_title': 'Переименование',
        'rename_label': 'Новый текст:',
    },
    'en': {
        'presets_menu': 'Frequent entries',
        'add_to_list': 'Add "%s" to list',
        'apply_selected': 'Apply to selected rows',
        'manage_list': 'Manage list…',
        'manage_title': 'Comment presets',
        'new_text': 'New entry…',
        'btn_add': 'Add',
        'btn_rename': 'Rename',
        'btn_delete': 'Delete',
        'btn_close': 'Close',
        'rename_title': 'Rename',
        'rename_label': 'New text:',
    },
}

COMMENT_PRESETS_DEFAULT = [
    ('КЗ (Короткое замыкание)', 'Short circuit'),
    ('Обрыв цепи', 'Open circuit'),
    ('Утечка на корпус', 'Leakage to chassis'),
    ('Плохой контакт', 'Poor contact'),
    ('Диод исправен', 'Diode OK'),
    ('Диод пробит (КЗ)', 'Diode shorted'),
    ('Диод в обрыве', 'Diode open'),
    ('Утечка перехода', 'Junction leakage'),
    ('Стабилитрон исправен', 'Zener OK'),
    ('Пробой перехода', 'Junction breakdown'),
    ('Напряжение в норме', 'Voltage OK'),
    ('Просадка под нагрузкой', 'Voltage drop under load'),
    ('Пульсации выше нормы', 'Excessive ripple'),
    ('Батарея разряжена', 'Battery low'),
    ('БП исправен', 'PSU OK'),
    ('Ток утечки выше нормы', 'Excessive leakage current'),
    ('Емкость в норме', 'Capacitance OK'),
    ('Потеря емкости (высох)', 'Loss of capacitance (dried)'),
    ('КЗ конденсатора', 'Capacitor shorted'),
    ('Утечка конденсатора', 'Capacitor leakage'),
    ('Сопротивление в норме', 'Resistance OK'),
    ('VCC_CORE', 'VCC_CORE'),
    ('VCCGT', 'VCCGT'),
    ('PS_ON', 'PS_ON'),
    ('PWR', 'PWR'),
    ('USB', 'USB'),
    ('TX+', 'TX+'),
    ('TX-', 'TX-'),
    ('RX+', 'RX+'),
    ('RX-', 'RX-'),
    ('VBUS', 'VBUS'),
    ('USB_P', 'USB_P'),
    ('USB_N', 'USB_N'),
    ('USBP0+', 'USBP0+'),
    ('USBP0-', 'USBP0-'),
    ('USB_D+', 'USB_D+'),
    ('USB_D-', 'USB_D-'),
    ('USB_EN', 'USB_EN'),
    ('PWR_EN', 'PWR_EN'),
    ('GND', 'GND'),
]


class CommentDelegate(QStyledItemDelegate):
    """Редактор ячейки комментария: редактируемый QComboBox (v3.7.0-alpha.1)"""

    def __init__(self, parent, get_texts):
        super().__init__(parent)
        self._get_texts = get_texts

    def createEditor(self, parent, option, index):
        from PyQt5.QtWidgets import QComboBox, QCompleter
        combo = QComboBox(parent)
        combo.setEditable(True)
        combo.setInsertPolicy(QComboBox.NoInsert)
        combo.addItems(self._get_texts())
        combo.completer().setCompletionMode(QCompleter.PopupCompletion)
        combo.completer().setFilterMode(Qt.MatchContains)
        return combo

    def setEditorData(self, editor, index):
        editor.setCurrentText(index.data(Qt.DisplayRole) or '')
        editor.lineEdit().selectAll()

    def setModelData(self, editor, model, index):
        model.setData(index, editor.currentText(), Qt.EditRole)


# ===== v3.8.0-alpha.1: редактирование показаний =====
VALUE_UI_STRINGS = {
    'ru': {
        'chk_link': 'Обновлять выделенную строку',
        'tip_link': 'Если включено, новые измерения обновляют выделенную строку вместо создания записей',
        'font_size': 'Шрифт:',
        'bold': 'Жирный',
        'link': 'Привязать измерения к строке',
        'unlink': 'Отвязать измерения',
        'unmanual': 'Снять ручную фиксацию',
        'status_linked': 'Привязано к строке %d',
        'status_manual': 'Строка %d: значение зафиксировано вручную',
        'status_unmanual': 'Строка %d: ручная фиксация снята',
    },
    'en': {
        'chk_link': 'Update selected row',
        'tip_link': 'When enabled, new measurements update the selected row instead of creating records',
        'font_size': 'Font:',
        'bold': 'Bold',
        'link': 'Link measurements to row',
        'unlink': 'Unlink measurements',
        'unmanual': 'Clear manual lock',
        'status_linked': 'Linked to row %d',
        'status_manual': 'Row %d: value locked manually',
        'status_unmanual': 'Row %d: manual lock cleared',
    },
}


class ValueDelegate(QStyledItemDelegate):
    """Редактор показания: число или OL (v3.8.0-alpha.5)"""

    def createEditor(self, parent, option, index):
        from PyQt5.QtWidgets import QLineEdit
        return QLineEdit(parent)

    def setModelData(self, editor, model, index):
        mw = self.parent()
        val = mw._normalize_value(editor.text()) if hasattr(mw, '_normalize_value') else None
        if val is not None:
            mw._value_commit = True
            try:
                model.setData(index, val, Qt.EditRole)
            finally:
                mw._value_commit = False

class UnitDelegate(QStyledItemDelegate):
    """Редактор ячейки единиц: выпадающий список (v3.11.0-alpha.24)"""
    UNITS = ['Ω', 'kΩ', 'MΩ', 'V', 'mV', 'μV', 'A', 'mA', 'μA', 'uA', 'nA',
             'Hz', 'kHz', 'MHz', 'F', 'mF', 'μF', 'uF', 'nF', 'pF',
             '°C', '°F', '%', 'dB', 'dBm', 'H', 'mH', 'μH', 'B', 'NCV']

    def createEditor(self, parent, option, index):
        from PyQt5.QtWidgets import QComboBox
        combo = QComboBox(parent)
        combo.addItems(self.UNITS)
        combo.setEditable(True)
        combo.setInsertPolicy(QComboBox.NoInsert)
        return combo

    def setEditorData(self, editor, index):
        value = index.data(Qt.DisplayRole) or ''
        idx = editor.findText(str(value))
        if idx >= 0:
            editor.setCurrentIndex(idx)
        else:
            editor.setEditText(str(value))

    def setModelData(self, editor, model, index):
        model.setData(index, editor.currentText(), Qt.EditRole)




from PyQt5.QtWidgets import QSpinBox  # v3.8.0-alpha.13


import sys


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
        self.VERSION = '3.13.0'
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
        else:
            pass
        self.setMinimumSize(1100, 800)

        self.init_ui()
        self.load_settings()  # Загрузка настроек после init_ui
        self.apply_theme(self._dark_theme)  # v3.3.14: применение темы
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
        
        
        for attr_name, tip_key in tooltips_map.items():
            try:
                widget = getattr(self, attr_name, None)
                if widget is None:
                    continue
                
                tip_text = self.i18n.tr(tip_key)
                widget.setToolTip(tip_text)
                
                # Активируем hover для показа tooltip
                widget.setAttribute(Qt.WA_Hover, True)
                
                
                    
            except Exception:
                pass
        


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
        self.chk_tooltips.setChecked(False)
        self.chk_tooltips.stateChanged.connect(self.on_tooltips_toggled)
        # v3.4.7: Скрываем подсказки при запуске, если чекбокс выключен
        self.on_tooltips_toggled(False)  # По умолчанию выключен
        if self.tooltips_enabled: self.chk_tooltips.setToolTip(self.i18n.tr('tip_toggle_tooltips'))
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
        
        # === Кнопка "О программе" (v3.1.2) — в конце панели ===
        self.btn_about = QPushButton(self.i18n.tr('btn_about'))
        self.btn_about.clicked.connect(self.show_about_dialog)
        self.btn_about.setStyleSheet('padding: 5px 10px;')
        control_layout.addWidget(self.btn_about)

        

        # === Кнопка "Плавающее окно" (v3.2.0) ===

        self.btn_floating = QPushButton(self.i18n.tr('btn_floating'))

        self.btn_floating.clicked.connect(self.toggle_floating_window)

        self.btn_floating.setStyleSheet('padding: 5px 10px;')

        control_layout.addWidget(self.btn_floating)


        


        # === Кнопка переключения темы (v3.3.0) ===


        self.btn_theme = QPushButton(self.i18n.tr('theme_dark'))


        self.btn_theme.clicked.connect(self.toggle_theme)


        self.btn_theme.setStyleSheet('padding: 5px 10px;')


        control_layout.addWidget(self.btn_theme)


        # =============================================

        # =============================================
        # ====================================================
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
        if self.tooltips_enabled: self.chk_auto_record.setToolTip(self.i18n.tr('tip_auto_record'))
        auto_row1.addWidget(self.chk_auto_record)
        auto_row1.addSpacing(20)
        self.label_stabilization_delay = QLabel(self.i18n.tr('stabilization_delay'))
        if self.tooltips_enabled: self.label_stabilization_delay.setToolTip(self.i18n.tr('tip_stabilization_delay'))
        auto_row1.addWidget(self.label_stabilization_delay)
        self.spin_delay = QDoubleSpinBox()
        self.spin_delay.setRange(0.1, 5.0)
        self.spin_delay.setSingleStep(0.1)
        self.spin_delay.setValue(self.stabilization_delay)
        self.spin_delay.setSuffix(' ' + self.i18n.tr('sec'))
        if self.tooltips_enabled: self.spin_delay.setToolTip(self.i18n.tr('tip_stabilization_delay'))
        self.spin_delay.valueChanged.connect(self.on_delay_changed)
        if self.tooltips_enabled: self.spin_delay.setToolTip(self.i18n.tr('tip_stabilization_delay'))
        auto_row1.addWidget(self.spin_delay)
        auto_row1.addSpacing(15)
        self.chk_auto_ol = QCheckBox(self.i18n.tr('auto_record_ol'))
        self.chk_auto_ol.setChecked(self.auto_record_ol_enabled)
        self.chk_auto_ol.stateChanged.connect(self.on_auto_ol_changed)
        if self.tooltips_enabled: self.chk_auto_ol.setToolTip(self.i18n.tr('tip_auto_record_ol'))
        auto_row1.addWidget(self.chk_auto_ol)
        auto_row1.addSpacing(10)
        self.label_ol_duration = QLabel(self.i18n.tr('ol_duration'))
        if self.tooltips_enabled: self.label_ol_duration.setToolTip(self.i18n.tr('tip_ol_duration'))
        auto_row1.addWidget(self.label_ol_duration)
        self.spin_ol_duration = QDoubleSpinBox()
        self.spin_ol_duration.setRange(0.5, 10.0)
        self.spin_ol_duration.setSingleStep(0.5)
        self.spin_ol_duration.setValue(self.ol_duration_threshold)
        self.spin_ol_duration.setSuffix(' ' + self.i18n.tr('sec'))
        if self.tooltips_enabled: self.spin_ol_duration.setToolTip(self.i18n.tr('tip_ol_duration'))
        self.spin_ol_duration.valueChanged.connect(self.on_ol_duration_changed)
        if self.tooltips_enabled: self.spin_ol_duration.setToolTip(self.i18n.tr('tip_ol_duration'))
        auto_row1.addWidget(self.spin_ol_duration)
        auto_row1.addSpacing(15)
        self.label_noise_threshold = QLabel(self.i18n.tr('label_noise_threshold'))
        if self.tooltips_enabled: self.label_noise_threshold.setToolTip(self.i18n.tr('tip_noise_threshold'))
        auto_row1.addWidget(self.label_noise_threshold)
        self.spin_noise_threshold = QDoubleSpinBox()
        self.spin_noise_threshold.setRange(0.001, 1.0)
        self.spin_noise_threshold.setSingleStep(0.001)
        self.spin_noise_threshold.setDecimals(3)
        self.spin_noise_threshold.setValue(self.noise_threshold)
        self.spin_noise_threshold.setSuffix(' V')
        self.spin_noise_threshold.valueChanged.connect(self.on_noise_threshold_changed)
        if self.tooltips_enabled: self.spin_noise_threshold.setToolTip(self.i18n.tr('tip_noise_threshold'))
        auto_row1.addWidget(self.spin_noise_threshold)
        auto_row1.addSpacing(15)
        self.label_sc_threshold_cont = QLabel(self.i18n.tr('label_sc_threshold_cont'))
        if self.tooltips_enabled: self.label_sc_threshold_cont.setToolTip(self.i18n.tr('tip_sc_threshold_cont'))
        auto_row1.addWidget(self.label_sc_threshold_cont)
        self.spin_sc_threshold_cont = QDoubleSpinBox()
        self.spin_sc_threshold_cont.setRange(0.1, 100.0)
        self.spin_sc_threshold_cont.setSingleStep(0.1)
        self.spin_sc_threshold_cont.setDecimals(1)
        self.spin_sc_threshold_cont.setValue(self.short_circuit_threshold_cont)
        self.spin_sc_threshold_cont.setSuffix(' Ohm')
        self.spin_sc_threshold_cont.valueChanged.connect(self.on_sc_threshold_cont_changed)
        if self.tooltips_enabled: self.spin_sc_threshold_cont.setToolTip(self.i18n.tr('tip_sc_threshold_cont'))
        auto_row1.addWidget(self.spin_sc_threshold_cont)
        auto_row1.addSpacing(10)
        self.label_sc_threshold_diode = QLabel(self.i18n.tr('label_sc_threshold_diode'))
        if self.tooltips_enabled: self.label_sc_threshold_diode.setToolTip(self.i18n.tr('tip_sc_threshold_diode'))
        auto_row1.addWidget(self.label_sc_threshold_diode)
        self.spin_sc_threshold_diode = QDoubleSpinBox()
        self.spin_sc_threshold_diode.setRange(0.01, 1.0)
        self.spin_sc_threshold_diode.setSingleStep(0.01)
        self.spin_sc_threshold_diode.setDecimals(2)
        self.spin_sc_threshold_diode.setValue(self.short_circuit_threshold_diode)
        self.spin_sc_threshold_diode.setSuffix(' V')
        self.spin_sc_threshold_diode.valueChanged.connect(self.on_sc_threshold_diode_changed)
        if self.tooltips_enabled: self.spin_sc_threshold_diode.setToolTip(self.i18n.tr('tip_sc_threshold_diode'))
        auto_row1.addWidget(self.spin_sc_threshold_diode)
        auto_row1.addStretch()

        self.auto_state_label = QLabel(self.i18n.tr('state_idle'))
        self.auto_state_label.setFont(QFont('Arial', 11, QFont.Bold))
        if self.tooltips_enabled: self.auto_state_label.setToolTip(self.i18n.tr('tip_state_indicator'))
        self.auto_state_label.setStyleSheet('padding: 5px;')
        auto_row1.addWidget(self.auto_state_label)
        auto_layout.addLayout(auto_row1)
        auto_group.setLayout(auto_layout)
        table_main_layout.addWidget(auto_group)

        # Управление таблицей
        btn_layout = QHBoxLayout()
        self.btn_add_record = QPushButton(self.i18n.tr('add_record'))
        if self.tooltips_enabled: self.btn_add_record.setToolTip(self.i18n.tr('tip_add_record'))
        self.btn_add_record.clicked.connect(self.add_current_to_table)
        self.btn_add_record.setStyleSheet('background-color: #27ae60; color: white; font-weight: bold; padding: 5px;')
        btn_layout.addWidget(self.btn_add_record)
        self.btn_add_ol = QPushButton(self.i18n.tr('record_ol'))
        if self.tooltips_enabled: self.btn_add_ol.setToolTip(self.i18n.tr('tip_add_ol'))
        self.btn_add_ol.clicked.connect(self.add_ol_record)
        self.btn_add_ol.setStyleSheet('background-color: #e74c3c; color: white; font-weight: bold; padding: 5px;')
        btn_layout.addWidget(self.btn_add_ol)
        self.btn_delete_record = QPushButton(self.i18n.tr('delete_selected'))
        if self.tooltips_enabled: self.btn_delete_record.setToolTip(self.i18n.tr('tip_delete_record'))
        self.btn_delete_record.clicked.connect(self.delete_selected_records)
        btn_layout.addWidget(self.btn_delete_record)
        self.btn_clear_table = QPushButton(self.i18n.tr('clear_table'))
        if self.tooltips_enabled: self.btn_clear_table.setToolTip(self.i18n.tr('tip_clear_table'))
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
        # v3.8.0-alpha.1: opt-in привязка измерений к выделенной строке
        self.chk_link = QCheckBox(self._vtr('chk_link'))
        self.chk_link.setChecked(False)
        self.chk_link.stateChanged.connect(self.on_link_toggled)
        cols_layout.addWidget(self.chk_link)
        # v3.8.0-alpha.11: шрифт таблицы
        self.lbl_font_size = QLabel(self._vtr('font_size'))
        cols_layout.addWidget(self.lbl_font_size)
        self.spin_font = QSpinBox()
        self.spin_font.setRange(6, 28)
        self.spin_font.setValue(int(QSettings('UT61E', 'UT61E_Logger').value('table_font_size', 10)))
        self.spin_font.valueChanged.connect(self.on_table_font_changed)
        cols_layout.addWidget(self.spin_font)
        self.chk_bold = QCheckBox(self._vtr('bold'))
        self.chk_bold.setChecked(QSettings('UT61E', 'UT61E_Logger').value('table_font_bold', False, type=bool))
        self.chk_bold.stateChanged.connect(self.on_table_font_changed)
        cols_layout.addWidget(self.chk_bold)
        self._tbl_font_size = self.spin_font.value()
        self._tbl_bold = self.chk_bold.isChecked()
        self._apply_link_tooltip()
        self.chk_tooltips.stateChanged.connect(lambda _: self._apply_link_tooltip())
        QTimer.singleShot(0, self._apply_table_font)
        cols_layout.addStretch()
        table_main_layout.addLayout(cols_layout)

        # Таблица
        self.table = QTableWidget()
        self.table.setItemDelegateForColumn(self.COL_UNIT, UnitDelegate(self))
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
        # v3.7.0-alpha.1: редактор-комбобокс и контекстное меню комментариев
        self.table.setItemDelegateForColumn(
            self.COL_COMMENT, CommentDelegate(self, self.comment_preset_texts))
        self.table.setContextMenuPolicy(Qt.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_table_context_menu)
        # v3.8.0-alpha.1: редактор показания + сигналы
        self.link_enabled = False
        self.linked_row = None
        self._table_loading = False
        self.table.setItemDelegateForColumn(self.COL_VALUE, ValueDelegate(self))
        self.table.itemChanged.connect(self.on_table_item_changed)
        self.table.selectionModel().selectionChanged.connect(self.on_selection_changed)
        table_main_layout.addWidget(self.table)

        # Экспорт
        export_group = QGroupBox(self.i18n.tr('export_section'))
        export_layout = QHBoxLayout()
        self.btn_export_csv = QPushButton(self.i18n.tr('save_csv'))
        if self.tooltips_enabled: self.btn_export_csv.setToolTip(self.i18n.tr('tip_export_csv'))
        self.btn_export_csv.clicked.connect(self.export_table_csv)
        self.btn_export_csv.setStyleSheet('background-color: #3498db; color: white; font-weight: bold; padding: 5px;')
        export_layout.addWidget(self.btn_export_csv)
        self.btn_export_xlsx = QPushButton(self.i18n.tr('save_xlsx'))
        if self.tooltips_enabled: self.btn_export_xlsx.setToolTip(self.i18n.tr('tip_export_xlsx'))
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

    def on_sc_threshold_cont_changed(self, value):
        self.short_circuit_threshold_cont = round(value, 1)

    def on_sc_threshold_diode_changed(self, value):
        self.short_circuit_threshold_diode = round(value, 2)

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

        if getattr(self, 'link_enabled', False) and getattr(self, 'linked_row', None) is not None:
            self.auto_state_label.setText(self._vtr('status_linked') % (self.linked_row + 1))
            self.auto_state_label.setStyleSheet('padding: 5px; color: #3498db; font-weight: bold;')
            return
        # v3.8.0-alpha.4: статус привязки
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

    def get_diode_color(self, value):
        """Цвет показания в режиме DIDOE по диапазону напряжения (v3.6.0-alpha.1)"""
        try:
            v = abs(float(value))
        except (TypeError, ValueError):
            return None
        if v < self.short_circuit_threshold_diode:
            return '#ff4444'  # КЗ — красный
        if v < 0.45:
            return '#ff9800'  # ~0.2-0.4 В — оранжевый (Шоттки/германий)
        if v < 0.85:
            return '#4caf50'  # ~0.5-0.8 В — зелёный (кремний)
        return '#42a5f5'      # >=0.9 В — синий (LED/высокое падение)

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
        
        # ИСКЛЮЧАЕМ РЕЖИМЫ DIDOE И CONT из детектора шума
        # В этих режимах малые значения являются нормальными показаниями
        excluded_modes = {'DIDOE', 'CONT'}
        if hasattr(self, 'last_mode_str') and self.last_mode_str in excluded_modes:
            return False
        
        # ДЕТЕКТОР ШУМА РАБОТАЕТ ТОЛЬКО ДЛЯ НАПРЯЖЕНИЯ
        voltage_units = {'V', 'mV'}
        
        
        if unit not in voltage_units:
            return False
        
        abs_val = abs(value)
        is_noise = abs_val < self.noise_threshold
        
        
        return is_noise

    def process_auto_record(self, measurement):
        if not self.driver:
            return
        # v3.8.0-alpha.2: режим привязки — измерения идут в выделенную строку,
        # новые записи НЕ создаются (обновлением занимается _update_linked_row)
        if getattr(self, 'link_enabled', False) and getattr(self, 'linked_row', None) is not None:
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
            return
        
        # === Продолжение измерения: добавляем в сегмент ===
        # ПРОВЕРКА ШУМА ПРИ ДОБАВЛЕНИИ В СЕГМЕНТ
        if is_current_noise:
            return
        
        self.segment_values.append(v)
        
        # === ДЕТЕКТОР ЗНАЧИТЕЛЬНОГО ИЗМЕНЕНИЯ ЗНАЧЕНИЯ ===
        if self.recorded_for_segment and self.last_recorded_value is not None:
            last_val = abs(self.last_recorded_value)
            current_val = abs(v)
            
            # Порог изменения: 10% или минимум 0.01 для малых значений
            threshold = max(last_val * 0.10, 0.01)
            
            if abs(current_val - last_val) > threshold:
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
        self._table_loading = True  # v3.8.0-alpha.1
        
        # ВАЖНО: сначала синхронизируем комментарии из таблицы (пока она не очищена)
        # sync_comments_from_table() вызывается в delete_selected_records() ДО удаления
        
        # Теперь очищаем таблицу
        self.table.setRowCount(0)
        
        # Перерисовываем таблицу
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

            # v3.6.0-alpha.1: подсветка строки в режиме диода
            if rec.get('mode') == 'DIDOE':
                dcolor = self.get_diode_color(rec['value'])
                if dcolor:
                    from PyQt5.QtGui import QColor
                    for col in range(self.table.columnCount()):
                        if col == self.COL_COMMENT:
                            continue  # v3.6.0-alpha.2: комментарий без подсветки
                        it = self.table.item(i, col)
                        if it is not None:
                            it.setForeground(QColor(dcolor))

            # Блокируем редактирование всех колонок кроме комментария
            for col in [self.COL_NUM, self.COL_MIN, self.COL_MAX]:  # v3.8.0-alpha.1: COL_VALUE editable
                item = self.table.item(i, col)
                if item:
                    item.setFlags(item.flags() & ~Qt.ItemIsEditable)

        # Прокручиваем к последней строке
        if self.table_records:
            self.table.scrollToBottom()
        self._table_loading = False  # v3.8.0-alpha.1
        self._apply_row_markers()
        # v3.8.0-alpha.2: возвращаем выделение на привязанную строку
        if self.link_enabled and self.linked_row is not None and self.linked_row < self.table.rowCount():
            self.table.selectRow(self.linked_row)
    def delete_selected_records(self):
        '''Удаляет выбранные строки (v3.4.5)'''
        # ВАЖНО: сначала синхронизируем комментарии из таблицы,
        # пока таблица ещё соответствует table_records по индексам
        self.sync_comments_from_table()
        
        # Получаем выбранные строки
        selected = self.table.selectionModel().selectedRows()
        
        if not selected:
            return
        
        rows = sorted(set(idx.row() for idx in selected), reverse=True)
        
        for row in rows:
            if 0 <= row < len(self.table_records):
                rec = self.table_records.pop(row)
        
        # Перенумерация
        for i, rec in enumerate(self.table_records):
            rec['num'] = i + 1
        
        self.active_record_index = None
        self.recorded_for_segment = False
        
        
        # Очищаем и перерисовываем таблицу
        self.table.setRowCount(0)
        self.refresh_table()
        self._clear_link()  # v3.8.0-alpha.1

    def clear_table(self):
        '''Очищает всю таблицу'''
        reply = QMessageBox.question(self, self.i18n.tr('confirm'),
            self.i18n.tr('clear_table_confirm'), QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.table_records.clear()
            self.active_record_index = None
            self.recorded_for_segment = False
            self.refresh_table()
            self._clear_link()  # v3.8.0-alpha.1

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
            
            # v3.5.1-alpha.1: Формируем заголовки и данные с учётом видимости колонок
            headers = ['#', 'Value', 'Unit']
            if hasattr(self, 'chk_col_min') and self.chk_col_min.isChecked():
                headers.append('Min')
            if hasattr(self, 'chk_col_max') and self.chk_col_max.isChecked():
                headers.append('Max')
            if hasattr(self, 'chk_col_comment') and self.chk_col_comment.isChecked():
                headers.append('Comment')
            
            with open(filepath, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f, delimiter=';')
                writer.writerow(headers)
                for rec in self.table_records:
                    row = [rec['num'], rec['value'], rec['unit']]
                    if hasattr(self, 'chk_col_min') and self.chk_col_min.isChecked():
                        row.append(f"{rec['min']:.4f}" if rec['min'] is not None else '')
                    if hasattr(self, 'chk_col_max') and self.chk_col_max.isChecked():
                        row.append(f"{rec['max']:.4f}" if rec['max'] is not None else '')
                    if hasattr(self, 'chk_col_comment') and self.chk_col_comment.isChecked():
                        row.append(rec['comment'])
                    writer.writerow(row)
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

            # v3.5.1-alpha.1: Формируем заголовки с учётом видимости колонок
            headers = ['#', 'Value', 'Unit']
            col_indices = {1: 'num', 2: 'value', 3: 'unit'}
            next_col = 4
            
            if hasattr(self, 'chk_col_min') and self.chk_col_min.isChecked():
                headers.append('Min')
                col_indices[next_col] = 'min'
                next_col += 1
            if hasattr(self, 'chk_col_max') and self.chk_col_max.isChecked():
                headers.append('Max')
                col_indices[next_col] = 'max'
                next_col += 1
            if hasattr(self, 'chk_col_comment') and self.chk_col_comment.isChecked():
                headers.append('Comment')
                col_indices[next_col] = 'comment'
                next_col += 1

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
                for col, field in col_indices.items():
                    value = rec.get(field, '')
                    if field == 'min' or field == 'max':
                        if value is not None:
                            cell = ws.cell(row=row_idx, column=col, value=value)
                            cell.number_format = '0.0000'
                            cell.border = thin_border
                        else:
                            ws.cell(row=row_idx, column=col, value='').border = thin_border
                    else:
                        ws.cell(row=row_idx, column=col, value=value).border = thin_border
                # v3.6.0-alpha.1: цвет строки режима диода в XLSX
                if rec.get('mode') == 'DIDOE':
                    dcolor = self.get_diode_color(rec.get('value'))
                    if dcolor:
                        argb = 'FF' + dcolor.lstrip('#').upper()
                        for c_idx, c_field in col_indices.items():
                            if c_field == 'comment':
                                continue  # v3.6.0-alpha.2: комментарий без подсветки
                            ws.cell(row=row_idx, column=c_idx).font = Font(
                                color=argb, bold=(c_field == 'value'))

            # Ширина колонок
            ws.column_dimensions['A'].width = 8
            ws.column_dimensions['B'].width = 15
            ws.column_dimensions['C'].width = 12
            for _f, _w in (('min', 15), ('max', 15), ('comment', 30)):
                for _c, _fld in col_indices.items():
                    if _fld == _f:
                        ws.column_dimensions[chr(ord('A') + _c - 1)].width = _w

            wb.save(filepath)
            QMessageBox.information(self, self.i18n.tr('success'), self.i18n.tr('exported', len(self.table_records)))
        except ImportError:
            QMessageBox.critical(self, self.i18n.tr('error'), 'openpyxl not installed. Run: pip install openpyxl')
        except Exception as e:
            QMessageBox.critical(self, self.i18n.tr('error'), str(e))


    # ===== Комментарии: пресеты (v3.7.0-alpha.1) =====
    def _ctr(self, key):
        lang = getattr(self, 'current_language', 'ru')
        return COMMENT_UI_STRINGS.get(lang, COMMENT_UI_STRINGS['ru']).get(key, key)

    def get_comment_presets(self):
        import json
        s = QSettings('UT61E', 'UT61E_Logger')
        raw = s.value('comment_presets_json', '')
        if not raw:
            presets = [{'ru': ru, 'en': en} for ru, en in COMMENT_PRESETS_DEFAULT]
            s.setValue('comment_presets_json', json.dumps(presets, ensure_ascii=False))
            return presets
        try:
            presets = json.loads(raw)
        except Exception:
            presets = []
        return presets if isinstance(presets, list) else []

    def save_comment_presets(self, presets):
        import json
        QSettings('UT61E', 'UT61E_Logger').setValue(
            'comment_presets_json', json.dumps(presets, ensure_ascii=False))

    def comment_preset_texts(self):
        lang = getattr(self, 'current_language', 'ru')
        return [p.get(lang) or p.get('ru') or '' for p in self.get_comment_presets()]

    def add_comment_preset(self, text):
        text = (text or '').strip()
        if not text:
            return False
        presets = self.get_comment_presets()
        lang = getattr(self, 'current_language', 'ru')
        if any((p.get(lang) or '') == text for p in presets):
            return False
        presets.append({'ru': text, 'en': text})
        self.save_comment_presets(presets)
        return True

    def apply_comment_to_rows(self, text, rows):
        self.sync_comments_from_table()
        for row in rows:
            if 0 <= row < len(self.table_records):
                self.table_records[row]['comment'] = text
        self.refresh_table()

    def show_table_context_menu(self, pos):
        from PyQt5.QtWidgets import QMenu
        index = self.table.indexAt(pos)
        menu = QMenu(self.table)
        texts = self.comment_preset_texts()
        if index.isValid() and index.column() == self.COL_COMMENT:
            item = self.table.item(index.row(), self.COL_COMMENT)
            cell_text = item.text() if item is not None else ''
            sub = menu.addMenu(self._ctr('presets_menu'))
            for t in texts:
                act = sub.addAction(t)
                act.setData(('one', index.row(), t))
            if cell_text.strip():
                menu.addAction(self._ctr('add_to_list') % cell_text,
                               lambda: self.add_comment_preset(cell_text))
        bulk = menu.addMenu(self._ctr('apply_selected'))
        for t in texts:
            act = bulk.addAction(t)
            act.setData(('bulk', None, t))
        # v3.8.0-alpha.1: привязка / ручная фиксация
        if index.isValid():
            r = index.row()
            if self.link_enabled and self.linked_row == r:
                menu.addAction(self._vtr('unlink'), lambda: self._clear_link())
            else:
                menu.addAction(self._vtr('link'), lambda: self._link_to_row(r))
            rec = self.table_records[r] if r < len(self.table_records) else {}
            if rec.get('manual'):
                menu.addAction(self._vtr('unmanual'), lambda: self._unmanual(r))
        menu.addSeparator()
        menu.addAction(self._ctr('manage_list'), self.manage_comment_presets)
        chosen = menu.exec_(self.table.viewport().mapToGlobal(pos))
        if chosen is None:
            return
        data = chosen.data()
        if not data:
            return
        kind, row, text = data
        if kind == 'one':
            self.apply_comment_to_rows(text, [row])
        else:
            rows = sorted({i.row() for i in self.table.selectionModel().selectedRows()})
            if not rows and index.isValid():
                rows = [index.row()]
            self.apply_comment_to_rows(text, rows)

    def manage_comment_presets(self):
        from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QListWidget,
                                     QLineEdit, QPushButton, QInputDialog)
        dlg = QDialog(self)
        dlg.setWindowTitle(self._ctr('manage_title'))
        dlg.resize(420, 480)
        lay = QVBoxLayout(dlg)
        lst = QListWidget()
        lay.addWidget(lst)
        row = QHBoxLayout()
        edit = QLineEdit()
        edit.setPlaceholderText(self._ctr('new_text'))
        row.addWidget(edit)
        btn_add = QPushButton(self._ctr('btn_add'))
        row.addWidget(btn_add)
        lay.addLayout(row)
        row2 = QHBoxLayout()
        btn_ren = QPushButton(self._ctr('btn_rename'))
        btn_del = QPushButton(self._ctr('btn_delete'))
        btn_close = QPushButton(self._ctr('btn_close'))
        row2.addWidget(btn_ren)
        row2.addWidget(btn_del)
        row2.addStretch()
        row2.addWidget(btn_close)
        lay.addLayout(row2)

        def reload_list():
            lst.clear()
            lst.addItems(self.comment_preset_texts())

        def do_add():
            if self.add_comment_preset(edit.text()):
                edit.clear()
                reload_list()

        def do_rename():
            i = lst.currentRow()
            if i < 0:
                return
            presets = self.get_comment_presets()
            lang = getattr(self, 'current_language', 'ru')
            new, ok = QInputDialog.getText(dlg, self._ctr('rename_title'),
                                           self._ctr('rename_label'),
                                           text=presets[i].get(lang, ''))
            if ok and new.strip():
                presets[i][lang] = new.strip()
                self.save_comment_presets(presets)
                reload_list()

        def do_delete():
            i = lst.currentRow()
            if i < 0:
                return
            presets = self.get_comment_presets()
            presets.pop(i)
            self.save_comment_presets(presets)
            reload_list()

        btn_add.clicked.connect(do_add)
        edit.returnPressed.connect(do_add)
        btn_ren.clicked.connect(do_rename)
        btn_del.clicked.connect(do_delete)
        btn_close.clicked.connect(dlg.accept)
        reload_list()
        dlg.exec_()

    # ===== Редактирование показаний + привязка (v3.8.0-alpha.1) =====
    def _vtr(self, key):
        lang = getattr(self, 'current_language', 'ru')
        return VALUE_UI_STRINGS.get(lang, VALUE_UI_STRINGS['ru']).get(key, key)

    def _normalize_value(self, text):
        t = (text or '').strip().replace(',', '.')
        if t.upper() in ('OL', 'O.L', '.OL', 'OL.', '-OL'):
            return 'OL'
        import re as _re
        if _re.fullmatch(r'[+-]?(\d+(\.\d*)?|\.\d+)([eE][+-]?\d+)?', t):
            return t
        return None

    def on_table_item_changed(self, item):
        if not getattr(self, '_value_commit', False):
            return
        if item.column() != self.COL_VALUE:
            return
        row = item.row()
        if row >= len(self.table_records):
            return
        rec = self.table_records[row]
        val = self._normalize_value(item.text())
        if val is None:
            return
        rec['value'] = val
        rec['manual'] = True
        # v3.8.0-alpha.10: режим/цвет от ТЕКУЩЕГО измерения (OL-записи не имели DIDOE)
        mode = getattr(self, 'last_mode_str', None) or rec.get('mode')
        rec['mode'] = mode
        from PyQt5.QtGui import QColor, QBrush
        if mode == 'DIDOE':
            dc = self.get_diode_color(val)
            item.setForeground(QColor(dc) if dc else QBrush())
        else:
            item.setForeground(QBrush())
        # единица при ручной правке не меняется
        if val != 'OL':
            try:
                v = float(val)
                mn, mx = rec.get('min'), rec.get('max')
                rec['min'] = v if mn is None else min(mn, v)
                rec['max'] = v if mx is None else max(mx, v)
                for col, key in ((self.COL_MIN, 'min'), (self.COL_MAX, 'max')):
                    it = self.table.item(row, col)
                    if it is not None:
                        it.setText(f"{rec[key]:.4f}")
            except ValueError:
                pass
        self._apply_row_markers()
        self.statusBar().showMessage(self._vtr('status_manual') % (row + 1))


    def _apply_row_markers(self):
        from PyQt5.QtGui import QColor, QBrush, QFont
        dark = getattr(self, '_dark_theme', True)
        tint = QColor(60, 60, 40) if dark else QColor(255, 243, 205)
        size = getattr(self, '_tbl_font_size', 10)
        bold = getattr(self, '_tbl_bold', False)
        for row in range(self.table.rowCount()):
            rec = self.table_records[row] if row < len(self.table_records) else {}
            linked = self.link_enabled and row == self.linked_row
            for col in range(self.table.columnCount()):
                it = self.table.item(row, col)
                if it is None:
                    continue
                it.setBackground(QBrush(tint) if linked else QBrush())
                f = QFont()
                f.setPointSize(size)
                f.setBold(bold)
                f.setItalic(False)
                it.setFont(f)


    def on_link_toggled(self, state):
        self.sync_comments_from_table()  # v3.8.0-alpha.6: коммит перед сменой режима
        self.link_enabled = bool(state)
        if self.link_enabled:
            rows = sorted({i.row() for i in self.table.selectionModel().selectedRows()})
            if len(rows) == 1:
                self.linked_row = rows[0]
                if self.linked_row < len(self.table_records):
                    self.table_records[self.linked_row]['manual'] = False
            else:
                self.linked_row = None
        else:
            self.linked_row = None
        self._apply_row_markers()
        self.update_auto_state_label()


    def on_selection_changed(self):
        if getattr(self, '_table_loading', False):
            return
        self.sync_comments_from_table()
        if self.link_enabled:
            rows = sorted({i.row() for i in self.table.selectionModel().selectedRows()})
            self.linked_row = rows[0] if len(rows) == 1 else None
            # v3.8.0-alpha.9: привязка снимает ручную фиксацию с целевой строки
            if self.linked_row is not None and self.linked_row < len(self.table_records):
                self.table_records[self.linked_row]['manual'] = False
        else:
            self.linked_row = None
        self._apply_row_markers()
        self.update_auto_state_label()


    def _link_to_row(self, row):
        if not self.link_enabled:
            self.chk_link.setChecked(True)
        self.linked_row = row
        # v3.8.0-alpha.9: привязка через ПКМ снимает ручную фиксацию
        if row < len(self.table_records):
            self.table_records[row]['manual'] = False
        self._apply_row_markers()
        self.statusBar().showMessage(self._vtr('status_linked') % (row + 1))


    def _clear_link(self):
        self.linked_row = None
        if getattr(self, 'chk_link', None) is not None and self.chk_link.isChecked():
            self.chk_link.setChecked(False)
        self._apply_row_markers()

    def _unmanual(self, row):
        if row < len(self.table_records):
            self.table_records[row]['manual'] = False
            self._apply_row_markers()
            self.statusBar().showMessage(self._vtr('status_unmanual') % (row + 1))

    def _update_linked_row(self, latest):
        if not getattr(self, 'link_enabled', False):
            return
        sel = self.table.selectionModel().selectedRows()
        if len(sel) != 1:
            return
        row = sel[0].row()
        self.linked_row = row
        if row >= len(self.table_records):
            return
        if self.table.state() == QAbstractItemView.EditingState:
            return
        rec = self.table_records[row]
        if rec.get('manual'):
            return
        if latest.is_overload:
            return
        val = latest.display
        if not val:
            return
        from PyQt5.QtGui import QColor, QBrush
        self._table_loading = True
        try:
            rec['value'] = val
            rec['mode'] = latest.mode_str
            rec['unit'] = latest.display_unit
            self._link_last_value = val
            self._link_last_row = row
            vit = self.table.item(row, self.COL_VALUE)
            if vit is not None:
                vit.setText(val)
                # v3.8.0-alpha.9: цвет по ТЕКУЩЕМУ режиму, а не по rec['mode']
                if latest.mode_str == 'DIDOE':
                    dc = self.get_diode_color(val)
                    vit.setForeground(QColor(dc) if dc else QBrush())
                else:
                    vit.setForeground(QBrush())
            uit = self.table.item(row, self.COL_UNIT)
            if uit is not None:
                uit.setText(latest.display_unit)
            try:
                v = float(val)
                mn, mx = rec.get('min'), rec.get('max')
                rec['min'] = v if mn is None else min(mn, v)
                rec['max'] = v if mx is None else max(mx, v)
                for col, key in ((self.COL_MIN, 'min'), (self.COL_MAX, 'max')):
                    it = self.table.item(row, col)
                    if it is not None:
                        it.setText(f"{rec[key]:.4f}")
            except ValueError:
                pass
        finally:
            self._table_loading = False
        self.sync_comments_from_table()


    # ===== Подсказка привязки + шрифт таблицы (v3.8.0-alpha.11) =====
    def _apply_link_tooltip(self):
        tip = self._vtr('tip_link') if getattr(self, 'tooltips_enabled', False) else ''
        if getattr(self, 'chk_link', None) is not None:
            self.chk_link.setToolTip(tip)

    def on_table_font_changed(self, *a):
        self._tbl_font_size = self.spin_font.value()
        self._tbl_bold = self.chk_bold.isChecked()
        s = QSettings('UT61E', 'UT61E_Logger')
        s.setValue('table_font_size', self._tbl_font_size)
        s.setValue('table_font_bold', self._tbl_bold)
        self._apply_table_font()

    def _apply_table_font(self):
        if not hasattr(self, 'table'):
            return
        from PyQt5.QtGui import QFont
        f = QFont()
        f.setPointSize(getattr(self, '_tbl_font_size', 10))
        f.setBold(getattr(self, '_tbl_bold', False))
        self.table.setFont(f)
        self.table.horizontalHeader().setFont(f)
        self._apply_row_markers()

    def sync_comments_from_table(self):
        '''Синхронизирует комментарии из таблицы в self.table_records'''
        for i in range(min(len(self.table_records), self.table.rowCount())):
            item = self.table.item(i, self.COL_COMMENT)
            if item:
                self.table_records[i]['comment'] = item.text()
            vitem = self.table.item(i, self.COL_VALUE)
            if vitem:
                self.table_records[i]['value'] = vitem.text()

    # ===== Подключение =====
    def toggle_connection(self):
        if self.driver is not None:
            self.driver.disconnect()
            self.driver = None
            self.protocol = None
            self._clear_device_name()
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
                self._query_device_name()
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
            self._update_linked_row(pending[-1])  # v3.8.0-alpha.3

        if not self.measurements:
            return
        latest = self.measurements[-1]
        
        # === ДЕТЕКТОР СМЕНЫ РЕЖИМА МУЛЬТИМЕТРА ===
        current_mode = latest.mode_str
        if self.last_mode_str is not None and current_mode != self.last_mode_str:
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
            self._clear_link()  # v3.8.0-alpha.1: смена режима сбрасывает привязку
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
            if latest.mode_str == 'DIDOE':
                # v3.6.0-alpha.1: градиент по диапазону напряжения диода
                dcolor = self.get_diode_color(latest.display) or '#00aa00'
                self.value_label.setStyleSheet(f'color: {dcolor}; font-weight: bold;')
            elif self.is_short_circuit(latest.display, latest.mode_str):
                self.value_label.setStyleSheet('color: #ff0000; font-weight: bold;')
            else:
                self.value_label.setStyleSheet('color: #00aa00;')
        
        self.mode_label.setText(f'{self.i18n.tr("mode")}: {latest.mode_str}  |  {self.i18n.tr("unit")}: {latest.display_unit}')
        self._update_linked_row(latest)  # v3.8.0-alpha.1
        
        # Флаги
        flags = []
        if latest.is_hold: flags.append(self.i18n.tr('hold'))
        if latest.is_rel: flags.append(self.i18n.tr('rel'))
        if latest.has_battery_warning: flags.append(self.i18n.tr('low_bat'))
        if latest.has_hv_warning: flags.append(self.i18n.tr('hv_warn'))
        self.status_flags_label.setText('  '.join(flags))
        
        # Статистика и график
        self.update_statistics()
        self.update_graph()


    def update_statistics(self):
        # === Отладка ===
        
        # === Мин/Макс по segment_values ===
        if 'min' in self.stat_labels and 'max' in self.stat_labels and len(self.segment_values) > 0:
            try:
                min_v = min(self.segment_values)
                max_v = max(self.segment_values)
                
                min_str = f'{self.i18n.tr("min")}: {min_v:.4f}'
                max_str = f'{self.i18n.tr("max")}: {max_v:.4f}'
                
                # Отладка каждые 100 вызовов
                
                # Устанавливаем текст
                self.stat_labels['min'].setText(min_str)
                self.stat_labels['max'].setText(max_str)
                
                # === ПРИНУДИТЕЛЬНОЕ ОБНОВЛЕНИЕ ВИДЖЕТОВ ===
                self.stat_labels['min'].update()
                self.stat_labels['max'].update()
                
            except Exception as e:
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
        """Переключает язык интерфейса между русским и английским (v2.3.18)"""
        # v2.3.18: Полная перезапись метода для надёжного переключения языка
        
        # Переключаем текущий язык
        if self.current_language == 'ru':
            self.current_language = 'en'
        else:
            self.current_language = 'ru'
        
        # Обновляем объект i18n
        self.i18n.set_language(self.current_language)
        
        # Переводим интерфейс
        self.retranslate_ui()
        
        # Отладка

    def retranslate_ui(self):
        # v3.8.0-alpha.12: перевод привязки и шрифта
        if getattr(self, 'chk_link', None) is not None:
            self.chk_link.setText(self._vtr('chk_link'))
        self._apply_link_tooltip()
        if getattr(self, 'lbl_font_size', None) is not None:
            self.lbl_font_size.setText(self._vtr('font_size'))
        if getattr(self, 'chk_bold', None) is not None:
            self.chk_bold.setText(self._vtr('bold'))
        # v2.3.17: Синхронизация i18n с текущим языком ПЕРЕД переводом
        # Это гарантирует, что self.i18n.tr() возвращает текст на правильном языке
        if hasattr(self, "current_language"):
            self.i18n.set_language(self.current_language)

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
        if self.tooltips_enabled: self.chk_auto_record.setToolTip(self.i18n.tr('tip_auto_record'))
        self.spin_delay.setSuffix(' ' + self.i18n.tr('sec'))
        if self.tooltips_enabled: self.spin_delay.setToolTip(self.i18n.tr('tip_stabilization_delay'))
        self.btn_add_record.setText(self.i18n.tr('add_record'))
        if self.tooltips_enabled: self.spin_noise_threshold.setToolTip(self.i18n.tr('tip_noise_threshold'))
        if self.tooltips_enabled: self.spin_sc_threshold_cont.setToolTip(self.i18n.tr('tip_sc_threshold_cont'))
        if self.tooltips_enabled: self.spin_sc_threshold_diode.setToolTip(self.i18n.tr('tip_sc_threshold_diode'))
        if self.tooltips_enabled: self.auto_state_label.setToolTip(self.i18n.tr('tip_state_indicator'))
        self.btn_add_ol.setText(self.i18n.tr('record_ol'))
        self.chk_auto_ol.setText(self.i18n.tr('auto_record_ol'))
        if self.tooltips_enabled: self.chk_auto_ol.setToolTip(self.i18n.tr('tip_auto_record_ol'))
        self.spin_ol_duration.setSuffix(' ' + self.i18n.tr('sec'))
        if self.tooltips_enabled: self.spin_ol_duration.setToolTip(self.i18n.tr('tip_ol_duration'))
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
            if self.tooltips_enabled: self.label_stabilization_delay.setToolTip(self.i18n.tr('tip_stabilization_delay'))
        if hasattr(self, 'label_ol_duration'):
            self.label_ol_duration.setText(self.i18n.tr('ol_duration') + ':')
            if self.tooltips_enabled: self.label_ol_duration.setToolTip(self.i18n.tr('tip_ol_duration'))
        if hasattr(self, 'label_noise_threshold'):
            self.label_noise_threshold.setText(self.i18n.tr('label_noise_threshold'))
            if self.tooltips_enabled: self.label_noise_threshold.setToolTip(self.i18n.tr('tip_noise_threshold'))
        if hasattr(self, 'label_sc_threshold_cont'):
            self.label_sc_threshold_cont.setText(self.i18n.tr('label_sc_threshold_cont'))
            if self.tooltips_enabled: self.label_sc_threshold_cont.setToolTip(self.i18n.tr('tip_sc_threshold_cont'))
        if hasattr(self, 'label_sc_threshold_diode'):
            self.label_sc_threshold_diode.setText(self.i18n.tr('label_sc_threshold_diode'))
            if self.tooltips_enabled: self.label_sc_threshold_diode.setToolTip(self.i18n.tr('tip_sc_threshold_diode'))

        # Обновление переключателя подсказок
        if hasattr(self, 'chk_tooltips'):
            self.chk_tooltips.setText(self.i18n.tr('tooltips'))
            if self.tooltips_enabled: self.chk_tooltips.setToolTip(self.i18n.tr('tip_toggle_tooltips'))

        # v3.1.2: Обновление кнопки "О программе" при смене языка
        if hasattr(self, "btn_about"):
            self.btn_about.setText(self.i18n.tr("btn_about"))
        if hasattr(self, "btn_floating"):
            self.btn_floating.setText(self.i18n.tr("btn_floating"))

        # v3.3.3: Обновление кнопки темы при смене языка
        if hasattr(self, "btn_theme"):
            self.btn_theme.setText(
                self.i18n.tr("theme_light") if self._dark_theme else self.i18n.tr("theme_dark")
            )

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
            
            for attr_name in tooltips_widgets:
                widget = getattr(self, attr_name, None)
                if widget is not None:
                    widget.setToolTip('')
            


    def load_settings(self):
        """Загружает настройки из QSettings"""
        # v3.3.0: Загрузка темы
        self._dark_theme = QSettings("UT61E", "UT61E_Logger").value("dark_theme", True, type=bool)

        settings = QSettings('UT61E', 'UT61E_Logger')
        
        # Язык
        lang = settings.value('language', 'ru')
        if hasattr(self, 'i18n') and lang in ('ru', 'en'):
            self.i18n.set_language(lang)
            self.current_language = lang  # Синхронизируем с полем
        
        # Подсказки
        self.tooltips_enabled = settings.value('tooltips_enabled', False, type=bool)
        if hasattr(self, 'chk_tooltips'):
            self.chk_tooltips.blockSignals(True)
            self.chk_tooltips.setChecked(self.tooltips_enabled)
            self.chk_tooltips.blockSignals(False)
        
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
        self.floating_window = None  # v3.2.0: плавающее окно
        
        # Размер и позиция окна
        geometry = settings.value('window_geometry')
        if geometry is not None:
            self.restoreGeometry(geometry)
        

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


    def toggle_floating_window(self):
        """Показать/скрыть плавающее окно (v3.2.2)"""
        if not hasattr(self, 'floating_window'):
            self.floating_window = None
        if self.floating_window is None:
            self.floating_window = FloatingWindow(self)
        if self.floating_window.isVisible():
            self.floating_window.hide()
        else:
            self.floating_window.show()
            self.floating_window.raise_()
            self.floating_window.refresh()


    def _update_floating_window(self):
        """Обновление плавающего окна (v3.2.2, безопасное)"""
        fw = getattr(self, 'floating_window', None)
        if fw is not None and fw.isVisible():
            fw.refresh()


    def show_about_dialog(self):
        """Открывает диалоговое окно 'О программе' (v3.1.0)"""
        dialog = AboutDialog(self, self.VERSION)
        self._apply_titlebar_theme(self._dark_theme, dialog)  # v3.5.3-alpha.1
        dialog.exec_()


    def _apply_titlebar_theme(self, dark, widget=None):
        """Нативный заголовок Windows: тёмный/светлый через DWM API (v3.5.3-alpha.1)"""
        if os.name != 'nt':
            return
        try:
            import ctypes
            from ctypes import wintypes
            w = widget if widget is not None else self
            hwnd = int(w.winId())
            value = ctypes.c_int(1 if dark else 0)
            dwm = ctypes.windll.dwmapi
            dwm.DwmSetWindowAttribute.argtypes = [
                wintypes.HWND, wintypes.DWORD, ctypes.c_void_p, wintypes.DWORD]
            dwm.DwmSetWindowAttribute.restype = ctypes.c_long
            applied = False
            # 20 = Win10 20H1+/Win11; 19 = Win10 1809-1903 (старый номер атрибута)
            for attr in (20, 19):
                hr = dwm.DwmSetWindowAttribute(
                    wintypes.HWND(hwnd), attr,
                    ctypes.byref(value), ctypes.sizeof(value))
                if hr == 0:
                    applied = True
                    break
            if applied:
                # Пересчёт рамки, чтобы цвет применился сразу, без передёргивания окна
                SWP = 0x0001 | 0x0002 | 0x0004 | 0x0020  # NOSIZE|NOMOVE|NOZORDER|FRAMECHANGED
                ctypes.windll.user32.SetWindowPos(
                    wintypes.HWND(hwnd), None, 0, 0, 0, 0, SWP)
        except Exception as e:
            pass

    def apply_theme(self, dark: bool):
        """Применяет тему через QPalette + точечный QSS (v3.3.19)"""
        from PyQt5.QtWidgets import QApplication
        from PyQt5.QtGui import QPalette, QColor
        app = QApplication.instance()
        if app is None:
            return
        
        self._dark_theme = dark
        
        # === 1. QPalette — базовые цвета для всех виджетов ===
        palette = QPalette()
        if dark:
            palette.setColor(QPalette.Window,          QColor("#2b2b2b"))
            palette.setColor(QPalette.WindowText,      QColor("#e0e0e0"))
            palette.setColor(QPalette.Base,            QColor("#3d3d3d"))
            palette.setColor(QPalette.AlternateBase,   QColor("#333333"))
            palette.setColor(QPalette.Text,            QColor("#e0e0e0"))
            palette.setColor(QPalette.Button,          QColor("#3d3d3d"))
            palette.setColor(QPalette.ButtonText,      QColor("#e0e0e0"))
            palette.setColor(QPalette.Highlight,       QColor("#0078d4"))
            palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
            palette.setColor(QPalette.ToolTipBase,     QColor("#1e1e1e"))
            palette.setColor(QPalette.ToolTipText,     QColor("#e0e0e0"))
            palette.setColor(QPalette.PlaceholderText, QColor("#888888"))
            palette.setColor(QPalette.Link,            QColor("#4da3ff"))
            palette.setColor(QPalette.BrightText,      QColor("#ff4444"))
            # Disabled-состояния
            palette.setColor(QPalette.Disabled, QPalette.Text,      QColor("#666666"))
            palette.setColor(QPalette.Disabled, QPalette.ButtonText,QColor("#666666"))
            palette.setColor(QPalette.Disabled, QPalette.WindowText,QColor("#666666"))
        else:
            palette.setColor(QPalette.Window,          QColor("#f5f5f5"))
            palette.setColor(QPalette.WindowText,      QColor("#222222"))
            palette.setColor(QPalette.Base,            QColor("#ffffff"))
            palette.setColor(QPalette.AlternateBase,   QColor("#f5f5f5"))
            palette.setColor(QPalette.Text,            QColor("#222222"))
            palette.setColor(QPalette.Button,          QColor("#e8e8e8"))
            palette.setColor(QPalette.ButtonText,      QColor("#222222"))
            palette.setColor(QPalette.Highlight,       QColor("#0078d4"))
            palette.setColor(QPalette.HighlightedText, QColor("#ffffff"))
            palette.setColor(QPalette.ToolTipBase,     QColor("#ffffff"))
            palette.setColor(QPalette.ToolTipText,     QColor("#222222"))
            palette.setColor(QPalette.PlaceholderText, QColor("#999999"))
            palette.setColor(QPalette.Link,            QColor("#0066cc"))
            palette.setColor(QPalette.BrightText,      QColor("#cc0000"))
            palette.setColor(QPalette.Disabled, QPalette.Text,      QColor("#aaaaaa"))
            palette.setColor(QPalette.Disabled, QPalette.ButtonText,QColor("#aaaaaa"))
            palette.setColor(QPalette.Disabled, QPalette.WindowText,QColor("#aaaaaa"))
        
        app.setPalette(palette)
        
        # === 2. Точечный QSS — только специфичные элементы ===
        app.setStyleSheet(DARK_THEME_QSS if dark else LIGHT_THEME_QSS)
        
        # === 3. График pyqtgraph — всегда тёмный ===
        try:
            import pyqtgraph as pg
            pg.setConfigOption('background', '#2b2b2b')
            pg.setConfigOption('foreground', '#e0e0e0')
            if hasattr(self, 'plot_widget') and self.plot_widget is not None:
                self.plot_widget.setBackground('#2b2b2b')
                if hasattr(self.plot_widget, 'getPlotItem'):
                    plot_item = self.plot_widget.getPlotItem()
                    if plot_item is not None:
                        plot_item.getAxis('bottom').setPen('#e0e0e0')
                        plot_item.getAxis('left').setPen('#e0e0e0')
                        plot_item.getAxis('bottom').setTextPen('#e0e0e0')
                        plot_item.getAxis('left').setTextPen('#e0e0e0')
        except Exception as e:
            pass
        
        # === 4. Обновление кнопки темы ===
        if hasattr(self, 'btn_theme'):
            self.btn_theme.setText(
                self.i18n.tr('theme_light') if dark else self.i18n.tr('theme_dark')
            )
        
        # === 5. Синхронизация с плавающим окном ===
        if hasattr(self, 'floating_window') and self.floating_window is not None:
            try:
                self.floating_window._set_theme(dark)
            except Exception:
                pass
        
        # === 6. Сохранение выбора ===
        settings = QSettings('UT61E', 'UT61E_Logger')
        settings.setValue('dark_theme', dark)
        
        # v3.5.3-alpha.1: нативный заголовок Windows следует теме
        self._apply_titlebar_theme(dark)
        # Повтор после показа окна (при старте apply_theme вызывается до show)
        QTimer.singleShot(50, lambda: self._apply_titlebar_theme(dark))


    def toggle_theme(self):
        """Переключает тему (v3.3.0)"""
        current = getattr(self, '_dark_theme', True)
        self.apply_theme(not current)

    def closeEvent(self, event):
        """Закрытие главного окна с сохранением настроек и закрытием плавающего окна (v3.2.3)"""
        # Закрываем плавающее окно, если оно открыто
        if hasattr(self, 'floating_window') and self.floating_window is not None:
            try:
                self.floating_window.force_close()
            except Exception as e:
                pass
        
        # Сохраняем настройки
        self.save_settings()
        
        # Отключаем драйвер
        if hasattr(self, 'driver') and self.driver is not None:
            try:
                self.driver.disconnect()
            except Exception:
                pass
        
        event.accept()


# ===== v3.9.0-alpha.1: JSON-сессия таблицы =====
def _install_session_persistence():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_session_persistence', False):
        return
    import os
    import sys
    import json
    from datetime import datetime
    from PyQt5.QtCore import QTimer
    from PyQt5.QtWidgets import QMessageBox

    SESSION_FORMAT = 1
    FILENAME = 'last_session.json'

    def _session_path(self):
        if getattr(sys, 'frozen', False):
            base = os.path.dirname(sys.executable)
        else:
            base = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(base, FILENAME)

    def _snapshot(self):
        try:
            if hasattr(self, 'sync_comments_from_table'):
                self.sync_comments_from_table()
        except Exception:
            pass
        out = []
        for r in (getattr(self, 'table_records', None) or []):
            out.append({
                'num': r.get('num'),
                'value': r.get('value', ''),
                'unit': r.get('unit', ''),
                'mode': r.get('mode'),
                'min': r.get('min'),
                'max': r.get('max'),
                'comment': r.get('comment', '') or '',
                'manual': bool(r.get('manual', False)),
            })
        return out

    def _save_session(self, force=False):
        if getattr(self, '_table_loading', False):
            return
        if getattr(self, '_session_restoring', False):
            return
        try:
            records = _snapshot(self)
            payload = json.dumps(records, ensure_ascii=False, sort_keys=True)
            if not force and payload == getattr(self, '_session_last_payload', None):
                return
            path = _session_path(self)
            if not records:
                if os.path.exists(path):
                    try:
                        os.remove(path)
                    except Exception:
                        pass
                self._session_last_payload = payload
                return
            doc = {
                'format': SESSION_FORMAT,
                'app_version': getattr(self, 'VERSION', ''),
                'saved_at': datetime.now().isoformat(timespec='seconds'),
                'records': records,
            }
            tmp = path + '.tmp'
            with open(tmp, 'w', encoding='utf-8') as f:
                json.dump(doc, f, ensure_ascii=False, indent=1)
            os.replace(tmp, path)
            self._session_last_payload = payload
        except Exception as e:
            pass

    def _load_session(self):
        path = _session_path(self)
        if not os.path.exists(path):
            return None
        try:
            with open(path, 'r', encoding='utf-8') as f:
                doc = json.load(f)
            if not isinstance(doc, dict):
                return None
            recs = doc.get('records') or []
            if not isinstance(recs, list) or not recs:
                return None
            return recs
        except Exception as e:
            return None

    def _restore_records(self, recs):
        self._session_restoring = True
        try:
            clean = []
            for i, r in enumerate(recs, 1):
                if not isinstance(r, dict):
                    continue
                clean.append({
                    'num': r.get('num', i),
                    'value': str(r.get('value', '')),
                    'unit': r.get('unit', '') or '',
                    'mode': r.get('mode'),
                    'min': r.get('min'),
                    'max': r.get('max'),
                    'comment': r.get('comment', '') or '',
                    'manual': bool(r.get('manual', False)),
                })
            self.table_records = clean
            self.active_record_index = None
            self.recorded_for_segment = False
            if hasattr(self, 'refresh_table'):
                self.refresh_table()
            self._session_last_payload = json.dumps(
                _snapshot(self), ensure_ascii=False, sort_keys=True)
        finally:
            self._session_restoring = False

    def _start_autosave(self):
        if getattr(self, '_session_timer', None) is not None:
            return
        t = QTimer(self)
        t.setInterval(3000)
        t.timeout.connect(lambda: _save_session(self))
        t.start()
        self._session_timer = t

    def _ask_restore(self):
        recs = _load_session(self)
        if recs:
            lang = getattr(self, 'current_language', 'ru')
            if lang == 'en':
                title = 'Restore session'
                text = f'Saved table found: {len(recs)} records.\nRestore it?'
            else:
                title = 'Восстановление сессии'
                text = f'Найдена сохранённая таблица: {len(recs)} записей.\nВосстановить?'
            ans = QMessageBox.question(self, title, text,
                                       QMessageBox.Yes | QMessageBox.No,
                                       QMessageBox.Yes)
            if ans == QMessageBox.Yes:
                _restore_records(self, recs)
        _start_autosave(self)

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        self._session_timer = None
        self._session_last_payload = None
        QTimer.singleShot(400, lambda: _ask_restore(self))

    MW.__init__ = __init__

    orig_close = getattr(MW, 'closeEvent', None)

    def closeEvent(self, event):
        try:
            _save_session(self, force=True)
        except Exception:
            pass
        if orig_close is not None:
            orig_close(self, event)
        else:
            event.accept()

    MW.closeEvent = closeEvent
    MW._session_path = _session_path
    MW._save_session = _save_session
    MW._session_persistence = True


_install_session_persistence()


# ===== v3.10.0-alpha.12: вкладки с виджетами (fix setTabButton) =====
def _install_fluent_skin():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_fluent_skin', False):
        return
    import os
    import re as _re
    import sys
    import ctypes
    from ctypes import wintypes
    from PyQt5.QtCore import Qt, QTimer, QSize
    from PyQt5.QtGui import (QFont, QFontDatabase, QFontMetrics, QPixmap, QIcon,
                             QPainter, QPen, QColor, QPalette)
    from PyQt5.QtWidgets import (QPushButton, QToolButton, QCheckBox, QMenu, QLayout,
                                 QTabBar, QTabWidget, QSizePolicy, QLabel, QFrame,
                                 QTextEdit, QTextBrowser, QPlainTextEdit)

    BTN_H = 32
    TAB_PT = 12
    TAB_PAD = 26
    CHIP_WORDS = ('график', 'graph', 'таблица', 'table', 'гистограмма', 'histogram')
    SIZE_WORDS = ('подключить', 'connect', 'отключить', 'disconnect',
                  'запись', 'record', 'стоп', 'stop', 'очистить', 'clear',
                  'плавающее окно', 'floating', 'тёмная тема', 'темная тема',
                  'светлая тема', 'dark theme', 'light theme',
                  'записать текущее', 'save current', 'записать ol', 'save ol',
                  'удалить выбранное', 'delete selected')
    PLAIN_WORDS = ('подключить', 'connect', 'отключить', 'disconnect',
                   'очистить', 'clear', 'удалить выбранное', 'delete selected')
    WIDE_WORDS = ('подключить', 'connect', 'отключить', 'disconnect',
                  'запись', 'record', 'стоп', 'stop', 'очистить', 'clear')

    def _norm(b):
        t = (b.text() or '').strip().lower()
        return _re.sub(r'^[^0-9a-zа-яё]+', '', t).strip()

    def _adv(fm, txt):
        try:
            return fm.horizontalAdvance(txt)
        except AttributeError:
            return fm.width(txt)

    def _pal(dark):
        if dark:
            return dict(text='#f3f3f3', chip='#333333', bord='#6a6a6a',
                        hov='#3d3d3d', card='#2d2d2d', men='#2b2b2b')
        return dict(text='#1b1b1b', chip='#f5f6f8', bord='#b6bdc6',
                    hov='#e9ecf1', card='#ffffff', men='#f9f9f9')

    def _win_qss(dark):
        c = _pal(dark)
        return """
QGroupBox { background: %(card)s; border: 1px solid %(bord)s; border-radius: 8px;
            margin-top: 10px; padding: 6px; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; color: %(text)s; }
QMenu { background: %(men)s; border: 1px solid %(bord)s; border-radius: 8px; padding: 6px; }
QMenu::item { padding: 8px 22px 8px 14px; border-radius: 5px; color: %(text)s; }
QMenu::item:selected { background: %(hov)s; }
QMenu::separator { height: 1px; background: %(bord)s; margin: 5px 8px; }
QTabWidget::pane { border: none; top: 4px; }
""" % c

    def _bar_css(dark):
        c = _pal(dark)
        return """
QTabBar#flChipBar { background: transparent; }
QTabBar#flChipBar::tab { background: %(chip)s; color: %(text)s;
    border: 1px solid %(bord)s; border-radius: 8px; margin-right: 8px;
    padding: 0px; min-width: 0px; max-width: 16777215px; }
QTabBar#flChipBar::tab:selected { background: #3498db; border: 1px solid #2980b9; }
QTabBar#flChipBar::tab:hover:!selected { background: %(hov)s; }
""" % c

    def _lbl_css(dark, selected):
        col = '#ffffff' if selected else ('#f3f3f3' if dark else '#1b1b1b')
        return ("QLabel { color: %s; background: transparent; border: none;"
                " padding: 9px %dpx; font-size: %dpt; }" % (col, TAB_PAD, TAB_PT))

    def _menu_btn_qss(dark):
        c = _pal(dark)
        return ("QToolButton { background: %(chip)s; color: %(text)s; border: 1px solid %(bord)s;"
                " border-radius: 6px; padding: 6px 16px; font-size: 10pt; }"
                "QToolButton:hover { background: %(hov)s; border-color: #3498db; }"
                "QToolButton:pressed { background: #3498db; color: #ffffff; }"
                "QToolButton::menu-indicator { image: none; width: 0px; }") % c

    def _menu_icon(dark):
        pm = QPixmap(18, 18)
        pm.fill(Qt.transparent)
        pt = QPainter(pm)
        pen = QPen(QColor('#f3f3f3' if dark else '#1b1b1b'))
        pen.setWidth(2)
        pen.setCapStyle(Qt.RoundCap)
        pt.setPen(pen)
        for y in (5, 9, 13):
            pt.drawLine(3, y, 15, y)
        pt.end()
        return QIcon(pm)

    def _texts(self):
        en = getattr(self, 'current_language', 'ru') == 'en'
        tips = getattr(self, '_fl_tips', None)
        on = bool(tips.isChecked()) if tips is not None else False
        mark = '\u2611' if on else '\u2610'
        return {
            'btn': 'Menu' if en else 'Меню',
            'lang': 'Switch language \u2192 Русский' if en else 'Сменить язык \u2192 English',
            'tips': ('Tooltips   ' if en else 'Подсказки   ') + mark,
            'about': 'About' if en else 'О программе',
        }

    def _scan(self):
        lang = about = tips = theme = None
        sized = []
        for b in self.findChildren(QPushButton) + self.findChildren(QToolButton):
            if b.objectName() == 'fluentMore':
                continue
            t = _norm(b)
            if not t:
                continue
            if lang is None and 'ru' in t and 'en' in t:
                lang = b
            if about is None and ('о программе' in t or t.startswith('about')):
                about = b
            if t.startswith(CHIP_WORDS):
                continue
            if t.startswith(SIZE_WORDS):
                sized.append(b)
                if 'тем' in t or 'theme' in t:
                    theme = b
        for c in self.findChildren(QCheckBox):
            t = (c.text() or '').lower()
            if 'подсказ' in t or 'tooltip' in t:
                tips = c
        return lang, about, tips, theme, sized

    def _row_layout(w):
        par = w.parentWidget()
        while par is not None:
            cands = [l for l in par.findChildren(QLayout) if l.indexOf(w) >= 0]
            for l in cands:
                if hasattr(l, 'insertWidget'):
                    return l
            if cands:
                return cands[0]
            par = par.parentWidget()
        return None

    def _skin(self):
        fams = set(QFontDatabase().families())
        fam = ('Segoe UI Variable Text' if 'Segoe UI Variable Text' in fams
               else ('Segoe UI' if 'Segoe UI' in fams else self.font().family()))
        self.setFont(QFont(fam, 10))
        qss = _win_qss(bool(getattr(self, '_dark_theme', True)))
        ADcls = globals().get('AboutDialog')
        if ADcls is not None:
            qss += "\nAboutDialog QTabBar::tab { padding: 0px; border-radius: 6px; }"
        self.setStyleSheet(qss)

    def _sizes(self, sized):
        dark = bool(getattr(self, '_dark_theme', True))
        c = _pal(dark)
        for b in sized:
            if not hasattr(b, '_fl_base_qss'):
                b._fl_base_qss = b.styleSheet()
            t = _norm(b)
            extra = ("\nQPushButton, QToolButton { padding: 6px 16px; border-radius: 6px;"
                     " border: 1px solid %s; }" % c['bord'])
            if t.startswith(PLAIN_WORDS):
                extra += ("\nQPushButton, QToolButton { background: %s; color: %s; }"
                          % (c['chip'], c['text']))
            b.setStyleSheet(b._fl_base_qss + extra)
            b.setFixedHeight(BTN_H)
            f = b.font()
            f.setPointSize(10)
            b.setFont(f)
            if t.startswith(WIDE_WORDS):
                b.setMinimumWidth(120)

    def _recolor(self, bar):
        dark = bool(getattr(self, '_dark_theme', True))
        cur = bar.currentIndex()
        for i, lab in getattr(bar, '_fl_labels', {}).items():
            try:
                lab.setStyleSheet(_lbl_css(dark, i == cur))
            except RuntimeError:
                pass

    def _tabs(self):
        dark = bool(getattr(self, '_dark_theme', True))
        self._fl_tabs = []
        for tw in self.findChildren(QTabWidget):
            bar = tw.tabBar()
            if bar is None or bar.count() == 0:
                continue
            meta = getattr(bar, '_fl_meta', {})
            chips = {}
            for i in range(bar.count()):
                t = bar.tabText(i) or ''
                low = t.lower()
                if t and any(w in low for w in CHIP_WORDS):
                    chips[i] = t
                elif i in meta:
                    chips[i] = meta[i]
            if not chips:
                continue
            bar.setObjectName('flChipBar')
            bar._fl_meta = chips
            bar.setStyleSheet(_bar_css(dark))
            bar.setExpanding(False)
            bar.setDrawBase(False)
            bar.setElideMode(Qt.ElideNone)
            bar.setUsesScrollButtons(False)
            bar.setDocumentMode(False)
            cur = tw.currentIndex()
            labels = {}
            for i, txt in chips.items():
                lab = QLabel(txt, bar)
                lab.setAttribute(Qt.WA_TransparentForMouseEvents, True)
                lab.setAlignment(Qt.AlignCenter)
                f = lab.font()
                f.setPointSize(TAB_PT)
                lab.setFont(f)
                fb = QFont(f)
                fb.setBold(True)
                lab.setMinimumWidth(_adv(QFontMetrics(fb), txt) + TAB_PAD * 2 + 18)
                lab.setStyleSheet(_lbl_css(dark, i == cur))
                try:
                    bar.setTabButton(i, QTabBar.LeftSide, lab)
                except Exception as e:
                    lab.deleteLater()
                    bar.setTabText(i, txt)
                    continue
                bar.setTabText(i, '')
                bar.setTabIcon(i, QIcon())
                labels[i] = lab
            bar._fl_labels = labels
            if not getattr(bar, '_fl_hooked', False):
                bar.currentChanged.connect(lambda _i, b=bar: _recolor(self, b))
                bar._fl_hooked = True
            self._fl_tabs.append((tw, bar))

    def _fit(self):
        for tw, bar in getattr(self, '_fl_tabs', []):
            try:
                if bar.count() == 0:
                    continue
                need = sum(bar.tabSizeHint(i).width() for i in range(bar.count()))
                need += 8 * bar.count() + 20
                if bar.minimumWidth() < need:
                    bar.setMinimumWidth(need)
                    tw.setMinimumWidth(need + 24)
                    par = tw.parentWidget()
                    if par is not None and par.layout() is not None:
                        par.layout().activate()
                    bar.updateGeometry()
            except Exception as e:
                pass

    def _refresh(self):
        dark = bool(getattr(self, '_dark_theme', True))
        t = _texts(self)
        btn = getattr(self, '_fl_more', None)
        if btn is not None:
            btn.setText(t['btn'])
            btn.setIcon(_menu_icon(dark))
            btn.setIconSize(QSize(18, 18))
            btn.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
            btn.setVisible(True)
            btn.setStyleSheet(_menu_btn_qss(dark))
        for a, k in ((getattr(self, '_fl_a_lang', None), 'lang'),
                     (getattr(self, '_fl_a_tips', None), 'tips'),
                     (getattr(self, '_fl_a_about', None), 'about')):
            if a is not None:
                a.setText(t[k])
        for w in (getattr(self, '_fl_lang', None),
                  getattr(self, '_fl_about', None),
                  getattr(self, '_fl_tips', None)):
            if w is not None:
                w.setVisible(False)

    def _build_menu(self, lang, about, tips, theme):
        self._fl_lang, self._fl_about, self._fl_tips = lang, about, tips
        anchor = theme or about or lang or tips
        if anchor is None:
            return
        lay = _row_layout(anchor)
        if lay is None:
            return
        btn = QToolButton(self)
        btn.setObjectName('fluentMore')
        btn.setPopupMode(QToolButton.InstantPopup)
        btn.setFocusPolicy(Qt.NoFocus)
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedHeight(BTN_H)
        btn.setMinimumWidth(118)
        m = QMenu(btn)
        t = _texts(self)
        self._fl_a_lang = m.addAction(t['lang'])
        self._fl_a_tips = m.addAction(t['tips'])
        m.addSeparator()
        self._fl_a_about = m.addAction(t['about'])
        self._fl_a_lang.triggered.connect(lambda: lang.click() if lang else None)
        self._fl_a_tips.triggered.connect(lambda: tips.toggle() if tips else None)
        self._fl_a_about.triggered.connect(lambda: about.click() if about else None)
        btn.setMenu(m)
        i = lay.indexOf(anchor)
        if hasattr(lay, 'insertWidget') and i >= 0:
            lay.insertWidget(i + 1, btn)
        else:
            lay.addWidget(btn)
        self._fl_more = btn
        if tips is not None:
            tips.toggled.connect(lambda v: self._fl_a_tips.setText(_texts(self)['tips']))

    def _round_corners(self):
        if os.name != 'nt':
            return
        try:
            if sys.getwindowsversion().build < 22000:
                return
            dwm = ctypes.windll.dwmapi
            dwm.DwmSetWindowAttribute.argtypes = [wintypes.HWND, wintypes.DWORD,
                                                  ctypes.c_void_p, wintypes.DWORD]
            v = ctypes.c_int(2)
            dwm.DwmSetWindowAttribute(wintypes.HWND(int(self.winId())), 33,
                                      ctypes.byref(v), ctypes.sizeof(v))
        except Exception:
            pass

    def _apply_all(self):
        lang, about, tips, theme, sized = _scan(self)
        _skin(self)
        if getattr(self, '_fl_more', None) is None:
            _build_menu(self, lang, about, tips, theme)
        _sizes(self, sized)
        _tabs(self)
        _refresh(self)
        QTimer.singleShot(0, lambda: _fit(self))
        QTimer.singleShot(300, lambda: _fit(self))

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        try:
            _apply_all(self)
            QTimer.singleShot(0, lambda: _round_corners(self))
        except Exception as e:
            pass

    MW.__init__ = __init__

    orig_theme = getattr(MW, 'apply_theme', None)
    if orig_theme is not None:
        def apply_theme(self, dark, *a, **kw):
            orig_theme(self, dark, *a, **kw)
            try:
                _apply_all(self)
            except Exception as e:
                pass
        MW.apply_theme = apply_theme

    orig_rt = getattr(MW, 'retranslate_ui', None)
    if orig_rt is not None:
        def retranslate_ui(self, *a, **kw):
            orig_rt(self, *a, **kw)
            try:
                _apply_all(self)
            except Exception as e:
                pass
        MW.retranslate_ui = retranslate_ui

    orig_resize = getattr(MW, 'resizeEvent', None)

    def resizeEvent(self, e):
        if orig_resize is not None:
            orig_resize(self, e)
        else:
            super(MW, self).resizeEvent(e)
        try:
            _fit(self)
        except Exception:
            pass

    MW.resizeEvent = resizeEvent
    MW._fluent_skin = True

    AD = globals().get('AboutDialog')
    if AD is not None and not getattr(AD, '_fl_about_fixed', False):
        orig_ad = AD.__init__

        def ad_init(self, *a, **kw):
            orig_ad(self, *a, **kw)
            try:
                par = self.parent()
                dark = bool(getattr(par, '_dark_theme', True)) if par is not None else False
                surf = '#2b2b2b' if dark else '#f5f6f8'
                txtc = '#e8e8e8' if dark else '#333333'
                bord = '#4a4a4a' if dark else '#d8dde3'
                f = self.font()
                f.setPointSize(9)
                self.setFont(f)
                self.setMinimumWidth(680)
                self._fl_dark = dark
                mw = globals().get('MainWindow')
                if mw is not None and hasattr(mw, '_about_tabs'):
                    mw._about_tabs(self, dark)
                box_qss = ("background: %s; color: %s; border: 1px solid %s;"
                           " border-radius: 6px; padding: 14px 18px;" % (surf, txtc, bord))
                for w in (self.findChildren(QTextEdit) + self.findChildren(QTextBrowser)
                          + self.findChildren(QPlainTextEdit)):
                    w.setStyleSheet(box_qss)
                    pal = w.palette()
                    pal.setColor(QPalette.Base, QColor(surf))
                    pal.setColor(QPalette.Text, QColor(txtc))
                    w.setPalette(pal)
                    try:
                        w.document().setDocumentMargin(12)
                    except Exception:
                        pass
                inner = set()
                for fr in self.findChildren(QFrame):
                    if 'background' in (fr.styleSheet() or ''):
                        fr.setStyleSheet("QFrame { background: %s; border: 1px solid %s;"
                                         " border-radius: 6px; padding: 12px 16px; }"
                                         % (surf, bord))
                        lay = fr.layout()
                        if lay is not None:
                            lay.setContentsMargins(18, 14, 18, 14)
                            lay.setSpacing(8)
                        for lbl in fr.findChildren(QLabel):
                            inner.add(lbl)
                            lbl.setStyleSheet((lbl.styleSheet() or '') +
                                              "\nQLabel { color: %s; background: transparent;"
                                              " border: none; padding: 6px 4px; }" % txtc)
                for lbl in self.findChildren(QLabel):
                    if lbl in inner:
                        continue
                    if len(lbl.text() or '') > 80 or 'background' in (lbl.styleSheet() or ''):
                        lbl.setStyleSheet(box_qss)
                        lbl.setContentsMargins(8, 8, 8, 8)
            except Exception as e:
                pass

        AD.__init__ = ad_init
        AD._fl_about_fixed = True


_install_fluent_skin()


# ===== v3.10.0-alpha.15: нативные вкладки About =====
def _fix_about_tabs_native():
    AD = globals().get('AboutDialog')
    if AD is None or getattr(AD, '_fl_about_native', False):
        return
    from PyQt5.QtCore import Qt, QTimer
    from PyQt5.QtGui import QFont, QFontMetrics
    from PyQt5.QtWidgets import QTabWidget, QTabBar, QLabel

    def _adv(fm, t):
        try:
            return fm.horizontalAdvance(t)
        except AttributeError:
            return fm.width(t)

    def _fix(dlg):
        try:
            par = dlg.parent()
            dark = bool(getattr(par, '_dark_theme', True)) if par is not None else False
            text_c = '#f3f3f3' if dark else '#1b1b1b'
            chip = '#333333' if dark else '#f5f6f8'
            bord = '#6a6a6a' if dark else '#b6bdc6'
            hov = '#3d3d3d' if dark else '#e9ecf1'
            for tw in dlg.findChildren(QTabWidget):
                bar = tw.tabBar()
                if bar is None or bar.count() == 0:
                    continue
                for i in range(bar.count()):
                    if not (bar.tabText(i) or ''):
                        txt = ''
                        for pos in (QTabBar.LeftSide, QTabBar.RightSide):
                            w = bar.tabButton(i, pos)
                            if isinstance(w, QLabel) and w.text():
                                txt = w.text()
                                break
                        if not txt:
                            meta = getattr(bar, '_fl_ab_meta', None) or getattr(bar, '_fl_meta', None) or {}
                            txt = meta.get(i, '')
                        if txt:
                            bar.setTabText(i, txt)
                    for pos in (QTabBar.LeftSide, QTabBar.RightSide):
                        if bar.tabButton(i, pos) is not None:
                            bar.setTabButton(i, pos, None)
                bar.setObjectName('flAboutNative')
                f = bar.font()
                f.setPointSize(9)
                bar.setFont(f)
                fb = QFont(f)
                fb.setBold(True)
                fm = QFontMetrics(fb)
                widest = 0
                for i in range(bar.count()):
                    widest = max(widest, _adv(fm, bar.tabText(i) or ''))
                content = widest + 14
                bar.setStyleSheet("""
QTabBar#flAboutNative { background: transparent; }
QTabBar#flAboutNative::tab { background: %s; color: %s;
    border: 1px solid %s; border-radius: 6px; margin-right: 6px;
    padding: 7px 14px; font-size: 9pt;
    min-width: %dpx; max-width: 16777215px; min-height: 24px; }
QTabBar#flAboutNative::tab:selected { background: #3498db; color: #ffffff;
    border: 1px solid #2980b9; }
QTabBar#flAboutNative::tab:hover:!selected { background: %s; }
""" % (chip, text_c, bord, content, hov))
                tw.setStyleSheet("QTabWidget::pane { border: none; top: 4px; }")
                bar.setExpanding(False)
                bar.setDrawBase(False)
                bar.setElideMode(Qt.ElideNone)
                bar.setUsesScrollButtons(True)
                bar.setDocumentMode(False)
                need = (content + 30) * max(1, bar.count()) + 24
                bar.setMinimumWidth(need)
                tw.setMinimumWidth(need + 24)
                if dlg.minimumWidth() < max(need + 80, 700):
                    dlg.setMinimumWidth(max(need + 80, 700))
                bar.updateGeometry()
                tw.updateGeometry()
        except Exception as e:
            pass

    orig_ad_init = AD.__init__

    def ad_init(self, *a, **kw):
        orig_ad_init(self, *a, **kw)
        _fix(self)
        QTimer.singleShot(0, lambda: _fix(self))

    AD.__init__ = ad_init
    AD._fl_about_native = True


_fix_about_tabs_native()


# ===== v3.11.0-alpha.18: сравнение с эталоном (исправленные единицы) =====
def _install_reference_compare():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_ref_compare_installed', False):
        return
    import os
    import re as _re
    import csv
    import io
    from datetime import datetime
    from PyQt5.QtCore import Qt, QTimer, QSettings
    from PyQt5.QtGui import QColor, QBrush
    from PyQt5.QtWidgets import (QFileDialog, QDialog, QVBoxLayout, QHBoxLayout,
                                 QTableWidget, QTableWidgetItem, QLabel, QPushButton,
                                 QDoubleSpinBox, QMessageBox, QWidget)

    SET = QSettings('UT61E', 'UT61E_Logger')
    BG = {'OK': QColor(46, 160, 67, 55), 'WARN': QColor(210, 153, 34, 65),
          'FAIL': QColor(248, 81, 73, 65), 'UNIT': QColor(140, 140, 140, 55),
          'AMBIG': QColor(140, 140, 140, 55),
          'N/A': QColor(255, 165, 0, 65)}

    COL_MAP = {
        'num': ('№', 'no', 'row', 'номер', 'n', 'index', 'num'),
        'value': ('показание', 'value', 'значение', 'reading'),
        'unit': ('единица', 'unit', 'ед', 'units'),
        'min': ('мин', 'min', 'minimum'),
        'max': ('макс', 'max', 'maximum'),
        'comment': ('комментарий', 'comment', 'точка', 'point', 'name', 'имя'),
        'mode': ('режим', 'mode'),
        'tol': ('допуск', 'tol', 'tolerance', 'доп'),
    }

    def _nname(s):
        s = (s or '').strip().upper()
        return _re.sub(r'[^0-9A-ZА-ЯЁ_+.\-]', '', s)

    def _nunit(s):
        # Ω/° сохраняем; μ/µ/Μ -> латинская u (драйвер даёт uA/uF)
        s = (s or '').strip()
        for _ch in ('μ', 'µ', 'Μ'):
            s = s.replace(_ch, 'u')
        s = s.upper()
        return _re.sub(r'[^0-9A-ZА-ЯЁΩ°_+.\-]', '', s)

    def _unit_unknown(u):
        n = _nunit(u)
        return n in ('', '?', '??', '---', '--', '-', 'NA', 'N/A', 'NONE', 'UNKNOWN')

    def _num(v):
        if v is None:
            return None
        if isinstance(v, (int, float)):
            return float(v)
        t = str(v).strip().replace(',', '.')
        if t.upper() in ('OL', 'O.L', 'OL.', '.OL', '-OL'):
            return 'OL'
        try:
            return float(t)
        except Exception:
            return None

    def _tol(v):
        if v is None:
            return None
        t = str(v).strip().replace(',', '.')
        if not t:
            return None
        if '..' in t:
            a, b = t.split('..', 1)
            try:
                return {'type': 'range', 'lo': float(a), 'hi': float(b)}
            except Exception:
                return None
        if t.endswith('%'):
            try:
                return {'type': 'pct', 'value': float(t[:-1])}
            except Exception:
                return None
        try:
            return {'type': 'abs', 'value': float(t)}
        except Exception:
            return None

    def _tol_str(t):
        if not t:
            return ''
        if t['type'] == 'abs':
            return str(t['value'])
        if t['type'] == 'pct':
            return str(t['value']) + '%'
        return '%s..%s' % (t['lo'], t['hi'])

    def _hkey(h):
        return _re.sub(r'[^0-9a-zа-яё№%.\-]', '', (h or '').strip().lower())

    def _map_header(cells):
        idx = {}
        for j, c in enumerate(cells):
            k = _hkey(c)
            for field, names in COL_MAP.items():
                if field in idx:
                    continue
                if k in names:
                    idx[field] = j
                    break
        return idx

    def _load_csv(path):
        raw = open(path, 'rb').read()
        text = None
        for enc in ('utf-8-sig', 'cp1251'):
            try:
                text = raw.decode(enc)
                break
            except Exception:
                continue
        if text is None:
            text = raw.decode('utf-8', errors='replace')
        lines = text.splitlines()
        first = lines[0] if lines else ''
        delim = max([';', ',', '\t'], key=lambda d: first.count(d))
        rows = list(csv.reader(io.StringIO(text), delimiter=delim))
        return [r for r in rows if any((c or '').strip() for c in r)]

    def _load_xlsx(path):
        import openpyxl
        wb = openpyxl.load_workbook(path, data_only=True, read_only=True)
        ws = wb.worksheets[0]
        out = []
        for r in ws.iter_rows(values_only=True):
            if any(c is not None and str(c).strip() for c in r):
                out.append(['' if c is None else str(c) for c in r])
        wb.close()
        return out

    def _build_ref(grid):
        if not grid:
            return []
        idx = _map_header(grid[0])
        if 'value' not in idx and 'comment' not in idx:
            idx = {'num': 0, 'value': 1, 'unit': 2, 'min': 3, 'max': 4, 'comment': 5, 'mode': 6}
            if len(grid[0]) <= 5:
                idx = {'num': 0, 'value': 1, 'unit': 2, 'comment': 3}
        refs = []
        for i, r in enumerate(grid[1:], start=1):
            def g(f):
                j = idx.get(f)
                return r[j] if j is not None and j < len(r) else None
            val = _num(g('value'))
            if val is None:
                continue
            num = _num(g('num'))
            if num is None:
                num = i
            refs.append({'num': num, 'value': val, 'unit': _nunit(g('unit')),
                         'raw_unit': (g('unit') or '').strip(),
                         'min': _num(g('min')), 'max': _num(g('max')),
                         'comment': _nname(g('comment')), 'mode': _nname(g('mode')),
                         'tol': _tol(g('tol')), 'src_row': i})
        return refs

    def _judge(self):
        recs = getattr(self, 'table_records', None) or []
        refs = (getattr(self, 'reference', None) or {}).get('rows') or []
        by_name, by_row = {}, {}
        for j, rf in enumerate(refs):
            if rf['comment']:
                by_name.setdefault(rf['comment'], []).append(j)
            if rf['num'] is not None:
                by_row.setdefault(int(rf['num']), []).append(j)
        used = set()
        result = {}
        gtol = {'type': 'abs', 'value': float(SET.value('ref_default_tol', 0.05, type=float))}
        for i, rec in enumerate(recs):
            num = rec.get('num')
            key_name = _nname(rec.get('comment'))
            j, key = None, None
            if key_name and key_name in by_name:
                cands = by_name[key_name]
                if len(cands) == 1:
                    j, key = cands[0], 'name'
                else:
                    pick = [c for c in cands if refs[c]['num'] == num]
                    if len(pick) == 1:
                        j, key = pick[0], 'name+row'
                    else:
                        result[i] = {'status': 'AMBIG', 'key': 'name', 'reason': 'duplicate_name',
                                     'expected': None, 'tol': None, 'delta': None, 'delta_pct': None,
                                     'rec_unit': '', 'ref_unit': '', 'unit_status': '', 'value_status': ''}
                        continue
            elif num is not None and int(num) in by_row:
                j, key = by_row[int(num)][0], 'row'
            elif (i + 1) in by_row:
                j, key = by_row[i + 1][0], 'position'
            if j is None:
                result[i] = {'status': 'N/A', 'key': 'none', 'reason': 'no_reference',
                             'expected': None, 'tol': None, 'delta': None, 'delta_pct': None,
                             'rec_unit': '', 'ref_unit': '', 'unit_status': '', 'value_status': ''}
                continue
            used.add(j)
            rf = refs[j]
            m = _num(rec.get('value'))
            e = rf['value']
            tol = rf['tol'] or gtol
            rec_u_raw = (rec.get('unit') or '').strip()
            ref_u_raw = rf.get('raw_unit', '') or ''
            rec_u = _nunit(rec.get('unit'))
            ref_u = _nunit(rf['unit'])
            if _unit_unknown(rec.get('unit')) or _unit_unknown(rf['unit']):
                unit_status = 'unknown'
            elif rec_u == ref_u:
                unit_status = 'match'
            else:
                unit_status = 'mismatch'
            st = {'expected': e, 'tol': tol, 'key': key, 'note': rf.get('comment', ''),
                  'delta': None, 'delta_pct': None, 'reason': '', 'status': 'OK',
                  'rec_unit': rec_u_raw, 'ref_unit': ref_u_raw,
                  'unit_status': unit_status, 'value_status': ''}
            # --- единицы: расхождение -> UNIT (приоритет) ---
            if unit_status == 'mismatch':
                st['status'] = 'UNIT'
                st['reason'] = 'unit_mismatch'
                if isinstance(m, float) and isinstance(e, float):
                    st['delta'] = m - e
                    st['value_status'] = 'diff' if abs(m - e) > 1e-9 else 'same'
                else:
                    st['value_status'] = 'na'
                result[i] = st
                continue
            # --- OL спец-случаи ---
            if e == 'OL' and m == 'OL':
                st['status'] = 'OK'
                st['value_status'] = 'same'
            elif e == 'OL':
                st['status'] = 'FAIL'
                st['reason'] = 'expected_OL_got_value'
                st['value_status'] = 'diff'
            elif m == 'OL' or m is None:
                st['status'] = 'FAIL'
                st['reason'] = 'expected_value_got_OL'
                st['value_status'] = 'diff'
            else:
                d = m - e
                st['delta'] = d
                st['delta_pct'] = (d / abs(e) * 100.0) if e else None
                lim = None
                if tol['type'] == 'abs':
                    lim = tol['value']
                    ok = abs(d) <= lim
                elif tol['type'] == 'pct':
                    lim = abs(e) * tol['value'] / 100.0
                    ok = abs(d) <= lim
                else:
                    ok = tol['lo'] <= m <= tol['hi']
                if not ok:
                    st['status'] = 'FAIL'
                    st['reason'] = 'out_of_tolerance'
                    st['value_status'] = 'diff'
                elif lim is not None and lim > 0 and abs(d) > 0.8 * lim:
                    st['status'] = 'WARN'
                    st['reason'] = 'near_limit'
                    st['value_status'] = 'warn'
                elif tol['type'] == 'range':
                    span = tol['hi'] - tol['lo']
                    if span > 0 and (m < tol['lo'] + 0.1 * span or m > tol['hi'] - 0.1 * span):
                        st['status'] = 'WARN'
                        st['reason'] = 'near_limit'
                        st['value_status'] = 'warn'
                    else:
                        st['value_status'] = 'same'
                else:
                    st['value_status'] = 'same'
            result[i] = st
        missing = [j for j in range(len(refs)) if j not in used]
        return result, missing

    def _tip(self, row, st):
        en = getattr(self, 'current_language', 'ru') == 'en'
        rec = self.table_records[row] if row < len(self.table_records) else {}
        if st['status'] == 'N/A':
            return 'No reference for this row' if en else 'Нет эталона для этой строки'
        if st['status'] == 'AMBIG':
            return 'Ambiguous: duplicate point name' if en else 'Неоднозначно: дубликат имени точки'
        ru = st.get('rec_unit') or ('—')
        fu = st.get('ref_unit') or ('—')
        e = st['expected']
        es = 'OL' if e == 'OL' else ('%.4f' % e)
        ms = rec.get('value', '')
        lines = []
        # вердикт по единицам
        us = st.get('unit_status')
        if us == 'mismatch':
            lines.append(('Units: MISMATCH (%s != %s)' if en else 'Единицы: НЕ СОВПАДАЮТ (%s ≠ %s)')
                         % (ru, fu))
        elif us == 'match':
            lines.append(('Units: match (%s)' if en else 'Единицы: совпадают (%s)') % (fu,))
        else:
            lines.append(('Units: not specified' if en else 'Единицы: не заданы'))
        # вердикт по показаниям
        vs = st.get('value_status')
        if vs == 'na':
            lines.append(('Values: not compared (units differ)' if en else 'Показания: не сравнивались (единицы разные)'))
        elif vs == 'same':
            lines.append(('Values: match (ref %s %s / meas %s %s)' if en else 'Показания: совпадают (эталон %s %s / факт %s %s)')
                         % (es, fu, ms, ru))
        elif vs == 'warn':
            lines.append(('Values: near limit (ref %s %s / meas %s %s, Δ %+.4f)' if en else 'Показания: у границы (эталон %s %s / факт %s %s, Δ %+.4f)')
                         % (es, fu, ms, ru, st.get('delta') or 0))
        elif vs == 'diff':
            lines.append(('Values: MISMATCH (ref %s %s / meas %s %s, Δ %+.4f)' if en else 'Показания: НЕ СОВПАДАЮТ (эталон %s %s / факт %s %s, Δ %+.4f)')
                         % (es, fu, ms, ru, st.get('delta') or 0))
        else:
            lines.append(('Reference: %s %s (tol %s)' if en else 'Эталон: %s %s (допуск %s)')
                         % (es, fu, _tol_str(st['tol']) or '-'))
            lines.append(('Measured: %s %s' if en else 'Измерено: %s %s') % (ms, ru))
        lbl = {'OK': ('OK', 'OK'), 'WARN': ('WARN', 'ПРЕДУПРЕЖДЕНИЕ'),
               'FAIL': ('FAIL', 'БРАК'), 'UNIT': ('UNIT MISMATCH', 'НЕСОВПАДЕНИЕ ЕДИНИЦ'),
               'N/A': ('N/A', 'Н/Д')}.get(st['status'], (st['status'], st['status']))
        lines.append(('Status: %s (key: %s)' if en else 'Статус: %s (ключ: %s)')
                     % (lbl[0 if en else 1], st['key']))
        return '\n'.join(lines)

    def _apply_compare(self):
        if getattr(self, '_cmp_updating', False):
            return
        res = getattr(self, 'compare_result', None) or {}
        linked = getattr(self, 'linked_row', None) if getattr(self, 'link_enabled', False) else None
        self._cmp_updating = True
        try:
            self.table.blockSignals(True)
            try:
                for row in range(self.table.rowCount()):
                    st = res.get(row)
                    for col in range(self.table.columnCount()):
                        it = self.table.item(row, col)
                        if it is None:
                            continue
                        if st is None:
                            it.setToolTip('')
                            continue
                        it.setToolTip(_tip(self, row, st))
                        if row != linked:
                            bg = BG.get(st['status'])
                            if bg is not None:
                                it.setBackground(QBrush(bg))
            finally:
                self.table.blockSignals(False)
        finally:
            self._cmp_updating = False

    def _sig(self):
        recs = getattr(self, 'table_records', None) or []
        return (len(recs), tuple((r.get('value'), r.get('comment')) for r in recs))

    def _update_summary(self):
        if getattr(self, '_cmp_panel', None) is None:
            return
        ref = getattr(self, 'reference', None)
        if not ref:
            self._cmp_panel.setVisible(False)
            return
        res = getattr(self, 'compare_result', None) or {}
        cnt = {}
        for st in res.values():
            cnt[st['status']] = cnt.get(st['status'], 0) + 1
        en = getattr(self, 'current_language', 'ru') == 'en'
        txt = ('Reference: %s · OK %d / WARN %d / FAIL %d / UNIT %d / N/A %d' if en else
               'Эталон: %s · OK %d / WARN %d / БРАК %d / ЕД %d / Н/Д %d') % (
            os.path.basename(ref.get('path', '')), cnt.get('OK', 0), cnt.get('WARN', 0),
            cnt.get('FAIL', 0), cnt.get('UNIT', 0), cnt.get('N/A', 0))
        if cnt.get('AMBIG'):
            txt += ' · AMB %d' % cnt['AMBIG']
        if getattr(self, 'compare_stale', False):
            txt += ' · [stale]' if en else ' · [устарело]'
        self._cmp_label.setText(txt)
        col = '#f85147' if cnt.get('FAIL') or cnt.get('UNIT') else ('#d29922' if cnt.get('WARN') else '#3fb950')
        self._cmp_label.setStyleSheet('color: %s; font-weight: bold;' % col)
        self._cmp_panel.setVisible(True)

    def _build_summary(self):
        if getattr(self, '_cmp_panel', None) is not None:
            return
        host = self.table.parentWidget()
        lay = host.layout() if host is not None else None
        if lay is None:
            return
        w = QWidget(host)
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(6)
        lbl = QLabel('')
        lbl.setObjectName('cmpSummary')
        self._cmp_label = lbl
        h.addWidget(lbl, 1)
        b_re = QPushButton('Пересчитать')
        b_rs = QPushButton('Сбросить')
        b_re.clicked.connect(lambda: self._cmp_recalc())
        b_rs.clicked.connect(lambda: self._cmp_reset())
        self._cmp_recalc_btn = b_re
        self._cmp_reset_btn = b_rs
        h.addWidget(b_re)
        h.addWidget(b_rs)
        w.setVisible(False)
        self._cmp_panel = w
        idx = lay.indexOf(self.table)
        if idx >= 0:
            lay.insertWidget(idx, w)
        else:
            lay.addWidget(w)

    def _cmp_recalc(self):
        if not getattr(self, 'reference', None):
            return
        res, missing = _judge(self)
        self.compare_result = res
        self.compare_missing = missing
        self.compare_stale = False
        self._cmp_sig = _sig(self)
        self._apply_row_markers()
        self._update_summary()

    def _cmp_reset(self):
        self.reference = None
        self.compare_result = {}
        self.compare_missing = []
        self.compare_stale = False
        self._cmp_sig = None
        self._apply_row_markers()
        self._update_summary()

    def _cmp_watch(self):
        if not getattr(self, 'reference', None):
            return
        s = _sig(self)
        if getattr(self, '_cmp_sig', None) is not None and s != self._cmp_sig \
                and not getattr(self, 'compare_stale', False):
            self.compare_stale = True
            self._update_summary()

    class RefDialog(QDialog):
        def __init__(self, parent):
            super().__init__(parent)
            en = getattr(parent, 'current_language', 'ru') == 'en'
            self.en = en
            self.setWindowTitle('Import reference' if en else 'Импорт эталона')
            self.resize(780, 500)
            v = QVBoxLayout(self)
            self.lbl_path = QLabel('')
            btn_open = QPushButton('Choose CSV/XLSX…' if en else 'Выбрать CSV/XLSX…')
            btn_open.clicked.connect(self.pick)
            top = QHBoxLayout()
            top.addWidget(self.lbl_path, 1)
            top.addWidget(btn_open)
            v.addLayout(top)
            self.prev = QTableWidget(0, 7)
            self.prev.setHorizontalHeaderLabels(
                ['Row', 'Point', 'Unit', 'Key', 'Reference', 'Tol', 'Match'] if en else
                ['№ табл.', 'Точка', 'Единица', 'Ключ', 'Эталон', 'Допуск', 'Сопоставление'])
            v.addWidget(self.prev, 1)
            opt = QHBoxLayout()
            opt.addWidget(QLabel('Default tolerance:' if en else 'Допуск по умолчанию:'))
            self.spin = QDoubleSpinBox()
            self.spin.setRange(0, 0.999)
            self.spin.setSingleStep(0.01)
            self.spin.setDecimals(3)
            self.spin.setValue(float(SET.value('ref_default_tol', 0.05, type=float)))
            opt.addWidget(self.spin)
            opt.addStretch()
            v.addLayout(opt)
            bb = QHBoxLayout()
            ok = QPushButton('Apply' if en else 'Применить')
            ok.clicked.connect(self.accept)
            cancel = QPushButton('Cancel' if en else 'Отмена')
            cancel.clicked.connect(self.reject)
            bb.addStretch()
            bb.addWidget(ok)
            bb.addWidget(cancel)
            v.addLayout(bb)
            self.refs = []
            self.path = ''

        def pick(self):
            last = SET.value('reference_path', '', type=str) or ''
            path, _ = QFileDialog.getOpenFileName(
                self, 'Reference', os.path.dirname(last) or '',
                'Reference (*.csv *.xlsx);;All files (*)')
            if not path:
                return
            try:
                grid = _load_xlsx(path) if path.lower().endswith(('.xlsx', '.xlsm')) else _load_csv(path)
                self.refs = _build_ref(grid)
            except Exception as e:
                QMessageBox.warning(self, 'Error', str(e))
                return
            self.path = path
            self.lbl_path.setText(os.path.basename(path))
            self.fill()

        def fill(self):
            recs = self.parent().table_records if self.parent() else []
            by_name, by_row = {}, {}
            for i, r in enumerate(recs):
                nm = _nname(r.get('comment'))
                if nm:
                    by_name.setdefault(nm, []).append(i)
                if r.get('num') is not None:
                    by_row.setdefault(int(r.get('num')), []).append(i)
            self.prev.setRowCount(len(self.refs))
            for j, rf in enumerate(self.refs):
                trow, key = '', ''
                if rf['comment'] and rf['comment'] in by_name:
                    hits = by_name[rf['comment']]
                    if len(hits) == 1:
                        trow, key = hits[0] + 1, 'name'
                    else:
                        pick = [i for i in hits if recs[i].get('num') == rf['num']]
                        if len(pick) == 1:
                            trow, key = pick[0] + 1, 'name+row'
                        else:
                            key = 'dup'
                if not trow and rf['num'] is not None and int(rf['num']) in by_row:
                    trow, key = by_row[int(rf['num'])][0] + 1, (key or 'row')
                if not trow:
                    trow, key = j + 1, (key or 'position')
                nom = ('OL' if rf['value'] == 'OL'
                       else ('' if rf['value'] is None else str(rf['value'])))
                vals = [str(trow), rf['comment'] or '',
                        rf.get('raw_unit', '') or '',
                        key, nom, _tol_str(rf['tol']),
                        ('match' if trow else 'no pair')]
                for c, txt in enumerate(vals):
                    self.prev.setItem(j, c, QTableWidgetItem(txt))

        def accept(self):
            if not getattr(self, 'refs', None):
                QMessageBox.information(self, '', 'Choose a file first' if self.en else 'Сначала выберите файл')
                return
            SET.setValue('ref_default_tol', self.spin.value())
            if getattr(self, 'path', ''):
                SET.setValue('reference_path', self.path)
            super().accept()

    def _cmp_open(self):
        d = RefDialog(self)
        if d.exec_() == QDialog.Accepted:
            self.reference = {'path': getattr(d, 'path', ''), 'rows': d.refs,
                              'loaded_at': datetime.now().isoformat(timespec='seconds')}
            self._cmp_recalc()

    def _cmp_export(self, kind):
        res = getattr(self, 'compare_result', None) or {}
        if not res:
            QMessageBox.information(self, '', 'Нет результатов сравнения')
            return
        recs = self.table_records
        path, _ = QFileDialog.getSaveFileName(self, 'Report', 'compare_report.' + kind,
                                              'Report (*.' + kind + ')')
        if not path:
            return
        header = ['№', 'Точка', 'Измерено', 'Ед.', 'Эталон', 'Ед.эт.', 'Допуск', 'Δ', 'Δ%',
                  'Статус', 'Ключ', 'Причина']
        rows = []
        for i, st in sorted(res.items()):
            rec = recs[i] if i < len(recs) else {}
            rows.append([rec.get('num'), rec.get('comment'), rec.get('value'), rec.get('unit'),
                         st.get('expected'), st.get('ref_unit'), _tol_str(st.get('tol')),
                         ('' if st.get('delta') is None else round(st['delta'], 4)),
                         ('' if st.get('delta_pct') is None else round(st['delta_pct'], 2)),
                         st['status'], st.get('key'), st.get('reason')])
        try:
            if kind == 'csv':
                with open(path, 'w', newline='', encoding='utf-8-sig') as f:
                    w = csv.writer(f, delimiter=';')
                    w.writerow(header)
                    w.writerows(rows)
            else:
                import openpyxl
                from openpyxl.styles import PatternFill
                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = 'Отчёт'
                ws.append(header)
                fills = {'OK': 'C6EFCE', 'WARN': 'FFEB9C', 'FAIL': 'FFC7CE',
                         'UNIT': 'D9D9D9', 'AMBIG': 'D9D9D9', 'N/A': 'FFE0B2'}
                for r in rows:
                    ws.append(r)
                    fill = fills.get(r[9])
                    if fill:
                        for c in range(1, len(header) + 1):
                            ws.cell(row=ws.max_row, column=c).fill = PatternFill('solid', fgColor=fill)
                ws2 = wb.create_sheet('Сводка')
                ref = getattr(self, 'reference', None) or {}
                cnt = {}
                for st in res.values():
                    cnt[st['status']] = cnt.get(st['status'], 0) + 1
                ws2.append(['Эталон', os.path.basename(ref.get('path', ''))])
                ws2.append(['Дата', datetime.now().isoformat(timespec='seconds')])
                for k in ('OK', 'WARN', 'FAIL', 'UNIT', 'N/A', 'AMBIG'):
                    if cnt.get(k):
                        ws2.append([k, cnt[k]])
                miss = getattr(self, 'compare_missing', None) or []
                if miss:
                    ws2.append([])
                    ws2.append(['Не измерено (нет пары в таблице):'])
                    rws = (ref.get('rows') or [])
                    for j in miss:
                        ws2.append([rws[j]['comment'] or ('row %s' % rws[j]['num']), rws[j]['value']])
                wb.save(path)
            QMessageBox.information(self, '', 'Отчёт сохранён: ' + path)
        except Exception as e:
            QMessageBox.warning(self, 'Ошибка экспорта', str(e))

    def _cmp_menu(self):
        if getattr(self, '_cmp_menu_added', False):
            return
        btn = getattr(self, '_fl_more', None)
        m = btn.menu() if btn is not None else None
        if m is None:
            return
        en = getattr(self, 'current_language', 'ru') == 'en'
        m.addSeparator()
        a_open = m.addAction('Compare with reference…' if en else 'Сравнить с эталоном…')
        a_re = m.addAction('Recalculate comparison' if en else 'Пересчитать сравнение')
        a_rs = m.addAction('Reset comparison' if en else 'Сбросить сравнение')
        m.addSeparator()
        a_csv = m.addAction('Export report CSV' if en else 'Экспорт отчёта CSV')
        a_xl = m.addAction('Export report XLSX' if en else 'Экспорт отчёта XLSX')
        a_open.triggered.connect(lambda: self._cmp_open())
        a_re.triggered.connect(lambda: self._cmp_recalc())
        a_rs.triggered.connect(lambda: self._cmp_reset())
        a_csv.triggered.connect(lambda: self._cmp_export('csv'))
        a_xl.triggered.connect(lambda: self._cmp_export('xlsx'))
        self._cmp_menu_added = True
        self._cmp_menu_actions = (a_open, a_re, a_rs, a_csv, a_xl)

    def _cmp_retranslate(self):
        en = getattr(self, 'current_language', 'ru') == 'en'
        acts = getattr(self, '_cmp_menu_actions', None)
        if acts:
            texts = [('Compare with reference…', 'Сравнить с эталоном…'),
                     ('Recalculate comparison', 'Пересчитать сравнение'),
                     ('Reset comparison', 'Сбросить сравнение'),
                     ('Export report CSV', 'Экспорт отчёта CSV'),
                     ('Export report XLSX', 'Экспорт отчёта XLSX')]
            for a, t in zip(acts, texts):
                a.setText(t[0] if en else t[1])
        if getattr(self, '_cmp_recalc_btn', None) is not None:
            self._cmp_recalc_btn.setText('Recalculate' if en else 'Пересчитать')
        if getattr(self, '_cmp_reset_btn', None) is not None:
            self._cmp_reset_btn.setText('Reset' if en else 'Сбросить')
        self._update_summary()

    orig_markers = getattr(MW, '_apply_row_markers', None)
    if orig_markers is not None:
        def _apply_row_markers(self, *a, **kw):
            orig_markers(self, *a, **kw)
            try:
                _apply_compare(self)
            except Exception as e:
                pass
        MW._apply_row_markers = _apply_row_markers
    else:
        def _apply_row_markers(self, *a, **kw):
            _apply_compare(self)
        MW._apply_row_markers = _apply_row_markers

    orig_on_change = getattr(MW, 'on_table_item_changed', None)
    if orig_on_change is not None:
        def on_table_item_changed(self, item):
            if getattr(self, '_manual_updating', False) or getattr(self, '_cmp_updating', False):
                return
            self._manual_updating = True
            try:
                self.table.blockSignals(True)
                try:
                    orig_on_change(self, item)
                finally:
                    self.table.blockSignals(False)
            finally:
                self._manual_updating = False
        MW.on_table_item_changed = on_table_item_changed

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        self.reference = None
        self.compare_result = {}
        self.compare_missing = []
        self.compare_stale = False
        self._cmp_sig = None
        self._cmp_updating = False
        self._manual_updating = False
        try:
            _build_summary(self)
            _cmp_menu(self)
            t = QTimer(self)
            t.setInterval(2000)
            t.timeout.connect(lambda: _cmp_watch(self))
            t.start()
            self._cmp_timer = t
            _apply_compare(self)
        except Exception as e:
            pass

    MW.__init__ = __init__

    orig_rt = getattr(MW, 'retranslate_ui', None)
    if orig_rt is not None:
        def retranslate_ui(self, *a, **kw):
            orig_rt(self, *a, **kw)
            try:
                _cmp_retranslate(self)
                _apply_compare(self)
            except Exception:
                pass
        MW.retranslate_ui = retranslate_ui

    for _n in ('_cmp_open', '_cmp_recalc', '_cmp_reset', '_cmp_export',
               '_update_summary', '_apply_compare', '_cmp_retranslate',
               '_cmp_menu', '_build_summary', '_cmp_watch'):
        setattr(MW, _n, locals()[_n])
    MW._ref_compare_installed = True


_install_reference_compare()


# ===== v3.11.0-alpha.31: редактируемость COL_UNIT =====
def _install_unit_editable():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_unit_editable_installed', False):
        return
    from PyQt5.QtCore import Qt
    from PyQt5.QtWidgets import QAbstractItemView

    orig_refresh = getattr(MW, 'refresh_table', None)
    if orig_refresh is None:
        return

    def refresh_table(self, *a, **kw):
        r = orig_refresh(self, *a, **kw)
        try:
            col = getattr(self, 'COL_UNIT', 2)
            tbl = getattr(self, 'table', None)
            if tbl is not None:
                for row in range(tbl.rowCount()):
                    it = tbl.item(row, col)
                    if it is not None and not (it.flags() & Qt.ItemIsEditable):
                        it.setFlags(it.flags() | Qt.ItemIsEditable)
                tbl.setEditTriggers(
                    QAbstractItemView.DoubleClicked |
                    QAbstractItemView.SelectedClicked |
                    QAbstractItemView.EditKeyPressed)
        except Exception as e:
            pass
        return r

    MW.refresh_table = refresh_table
    MW._unit_editable_installed = True


_install_unit_editable()


# ===== v3.11.1-alpha.1: показания без курсива =====
def _install_flat_value_font():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_flat_font_installed', False):
        return

    def _flat(self):
        if getattr(self, '_flat_font_busy', False):
            return
        tbl = getattr(self, 'table', None)
        if tbl is None:
            return
        self._flat_font_busy = True
        try:
            blocked = tbl.signalsBlocked()
            tbl.blockSignals(True)
            try:
                recs = getattr(self, 'table_records', None) or []
                vcol = getattr(self, 'COL_VALUE', 1)
                ncols = tbl.columnCount()
                for row in range(tbl.rowCount()):
                    manual = bool(recs[row].get('manual')) if row < len(recs) else False
                    cols = range(ncols) if manual else (vcol,)
                    for col in cols:
                        it = tbl.item(row, col)
                        if it is None:
                            continue
                        f = it.font()
                        if f.italic():
                            f.setItalic(False)
                            it.setFont(f)
            finally:
                tbl.blockSignals(blocked)
        except Exception:
            pass
        finally:
            self._flat_font_busy = False

    def _make(orig):
        def wrapper(self, *a, **kw):
            r = orig(self, *a, **kw)
            _flat(self)
            return r
        return wrapper

    for _name in ('refresh_table', '_apply_row_markers', 'on_table_item_changed'):
        _orig = getattr(MW, _name, None)
        if _orig is not None:
            setattr(MW, _name, _make(_orig))

    MW._flat_value_font = _flat
    MW._flat_font_installed = True


_install_flat_value_font()


# ===== v3.11.1-alpha.5: сохранение единиц измерения =====
def _install_unit_sync():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_unit_sync_installed', False):
        return

    def _ucol(self):
        return getattr(self, 'COL_UNIT', 2)

    def _num(t):
        try:
            return float(str(t).strip().replace(',', '.'))
        except (TypeError, ValueError):
            return None

    def _sync_units(self):
        tbl = getattr(self, 'table', None)
        recs = getattr(self, 'table_records', None)
        if tbl is None or not recs:
            return
        col = _ucol(self)
        for i in range(min(len(recs), tbl.rowCount())):
            it = tbl.item(i, col)
            if it is None:
                continue
            txt = (it.text() or '').strip()
            if not txt or recs[i].get('unit') == txt:
                continue
            recs[i]['unit'] = txt
            v = _num(recs[i].get('value'))
            recs[i]['min'] = v
            recs[i]['max'] = v

    orig_sync = getattr(MW, 'sync_comments_from_table', None)
    if orig_sync is not None:
        def sync_comments_from_table(self, *a, **kw):
            r = orig_sync(self, *a, **kw)
            try:
                _sync_units(self)
            except Exception:
                pass
            return r
        MW.sync_comments_from_table = sync_comments_from_table

    orig_change = getattr(MW, 'on_table_item_changed', None)

    def on_table_item_changed(self, item):
        try:
            if item is not None and item.column() == _ucol(self):
                if (getattr(self, '_table_loading', False)
                        or getattr(self, '_cmp_updating', False)
                        or getattr(self, '_unit_busy', False)):
                    return
                row = item.row()
                recs = getattr(self, 'table_records', None) or []
                if row >= len(recs):
                    return
                txt = (item.text() or '').strip()
                if not txt or recs[row].get('unit') == txt:
                    return
                self._unit_busy = True
                try:
                    recs[row]['unit'] = txt
                    v = _num(recs[row].get('value'))
                    recs[row]['min'] = v
                    recs[row]['max'] = v
                    tbl = self.table
                    blocked = tbl.signalsBlocked()
                    tbl.blockSignals(True)
                    try:
                        for c, k in ((getattr(self, 'COL_MIN', 3), 'min'),
                                     (getattr(self, 'COL_MAX', 4), 'max')):
                            it = tbl.item(row, c)
                            if it is not None:
                                it.setText('' if recs[row][k] is None
                                           else '%.4f' % recs[row][k])
                    finally:
                        tbl.blockSignals(blocked)
                finally:
                    self._unit_busy = False
                try:
                    if getattr(self, 'reference', None):
                        self._cmp_recalc()
                except Exception:
                    pass
                try:
                    self._save_session()
                except Exception:
                    pass
                return
        except Exception:
            pass
        if orig_change is not None:
            return orig_change(self, item)

    MW.on_table_item_changed = on_table_item_changed
    MW._unit_sync_installed = True


_install_unit_sync()


# ===== v3.12.0-alpha.1: пауза графика + ручной зум =====
GRAPH_UI_STRINGS = {
    'ru': {
        'pause': '\u23f8 Пауза',
        'resume': '\u25b6 Продолжить',
        'auto': '\U0001f50d Авто-масштаб',
        'fit': '\u2922 Вписать всё',
        'st_live': '\u25cf Авто',
        'st_manual': '\u270b Ручной масштаб',
        'st_paused': '\u23f8 Пауза',
        'tip_pause': 'Заморозить отрисовку графика для осмотра. Приём данных продолжается',
        'tip_auto': 'Вернуть автоматическое слежение за диапазоном осей',
        'tip_fit': 'Разово вписать все данные в окно',
    },
    'en': {
        'pause': '\u23f8 Pause',
        'resume': '\u25b6 Resume',
        'auto': '\U0001f50d Auto scale',
        'fit': '\u2922 Fit all',
        'st_live': '\u25cf Auto',
        'st_manual': '\u270b Manual zoom',
        'st_paused': '\u23f8 Paused',
        'tip_pause': 'Freeze graph rendering for inspection. Data acquisition continues',
        'tip_auto': 'Resume automatic axis range tracking',
        'tip_fit': 'Fit all data into the view once',
    },
}


def _install_graph_controls():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_graph_ctrl_installed', False):
        return
    from PyQt5.QtCore import Qt
    from PyQt5.QtWidgets import QHBoxLayout, QPushButton, QLabel, QWidget
    import numpy as _np

    def _gtr(self, key):
        lang = getattr(self, 'current_language', 'ru')
        return GRAPH_UI_STRINGS.get(lang, GRAPH_UI_STRINGS['ru']).get(key, key)

    def _sync(self):
        b = getattr(self, '_g_pause', None)
        lbl = getattr(self, '_g_state', None)
        if b is None or lbl is None:
            return
        paused = bool(getattr(self, '_graph_paused', False))
        manual = bool(getattr(self, '_graph_manual', False))
        b.blockSignals(True)
        b.setChecked(paused)
        b.blockSignals(False)
        b.setText(_gtr(self, 'resume' if paused else 'pause'))
        if paused:
            lbl.setText(_gtr(self, 'st_paused'))
            lbl.setStyleSheet('color: #ff9800; font-weight: bold; padding: 2px 6px;')
        elif manual:
            lbl.setText(_gtr(self, 'st_manual'))
            lbl.setStyleSheet('color: #3498db; font-weight: bold; padding: 2px 6px;')
        else:
            lbl.setText(_gtr(self, 'st_live'))
            lbl.setStyleSheet('color: #3fb950; font-weight: bold; padding: 2px 6px;')

    def _tips(self):
        on = bool(getattr(self, 'tooltips_enabled', False))
        for attr, key in (('_g_pause', 'tip_pause'),
                          ('_g_auto', 'tip_auto'),
                          ('_g_fit', 'tip_fit')):
            w = getattr(self, attr, None)
            if w is not None:
                w.setToolTip(_gtr(self, key) if on else '')

    def _set_paused(self, on):
        self._graph_paused = bool(on)
        _sync(self)

    def _on_manual(self, *a):
        if getattr(self, '_graph_setting_range', False):
            return
        if not getattr(self, '_graph_manual', False):
            self._graph_manual = True
            _sync(self)

    def _set_auto(self, *a):
        self._graph_manual = False
        pw = getattr(self, 'plot_widget', None)
        if pw is not None:
            try:
                pw.getViewBox().enableAutoRange()
            except Exception:
                pass
        _sync(self)
        try:
            self.update_graph()
        except Exception:
            pass

    def _fit_all(self, *a):
        pw = getattr(self, 'plot_widget', None)
        if pw is None:
            return
        try:
            self._graph_setting_range = True
            pw.getViewBox().autoRange()
        except Exception:
            pass
        finally:
            self._graph_setting_range = False

    def _build(self):
        host = getattr(self, 'graph_tab', None)
        pw = getattr(self, 'plot_widget', None)
        if host is None or pw is None:
            return
        lay = host.layout()
        if lay is None:
            return
        bar = QWidget(host)
        h = QHBoxLayout(bar)
        h.setContentsMargins(0, 0, 0, 4)
        h.setSpacing(8)
        b_pause = QPushButton(_gtr(self, 'pause'), bar)
        b_pause.setCheckable(True)
        b_auto = QPushButton(_gtr(self, 'auto'), bar)
        b_fit = QPushButton(_gtr(self, 'fit'), bar)
        for b in (b_pause, b_auto, b_fit):
            b.setFixedHeight(28)
            b.setCursor(Qt.PointingHandCursor)
            b.setFocusPolicy(Qt.NoFocus)
        lbl = QLabel('', bar)
        h.addWidget(b_pause)
        h.addWidget(b_auto)
        h.addWidget(b_fit)
        h.addWidget(lbl, 1)
        idx = lay.indexOf(pw)
        lay.insertWidget(idx if idx >= 0 else 0, bar)
        self._graph_bar = bar
        self._g_pause = b_pause
        self._g_auto = b_auto
        self._g_fit = b_fit
        self._g_state = lbl
        b_pause.toggled.connect(lambda on: _set_paused(self, on))
        b_auto.clicked.connect(lambda: _set_auto(self))
        b_fit.clicked.connect(lambda: _fit_all(self))
        try:
            vb = pw.getViewBox()
            if hasattr(vb, 'sigRangeChangedManually'):
                vb.sigRangeChangedManually.connect(lambda *a: _on_manual(self))
            else:
                vb.sigRangeChanged.connect(lambda *a: _on_manual(self))
        except Exception:
            pass
        try:
            btn = pw.getPlotItem().buttons.get('auto')
            if btn is not None and hasattr(btn, 'sigClicked'):
                btn.sigClicked.connect(lambda *a: _set_auto(self))
        except Exception:
            pass
        _tips(self)
        _sync(self)

    def update_graph(self, *a, **kw):
        if getattr(self, '_graph_paused', False):
            return
        ms = getattr(self, 'measurements', None) or []
        if len(ms) < 2:
            return
        pw = getattr(self, 'plot_widget', None)
        curve = getattr(self, 'plot_curve', None)
        if pw is None or curve is None:
            return
        n = int(getattr(self, 'max_points', 1000))
        recent = ms[-n:]
        x = [i * 0.33 for i in range(len(recent))]
        y = []
        for m in recent:
            if getattr(m, 'is_overload', False):
                y.append(_np.nan)
                continue
            try:
                y.append(float(m.value))
            except Exception:
                y.append(_np.nan)
        curve.setData(x, y)
        if not getattr(self, '_graph_manual', False) and len(x) > 1:
            try:
                self._graph_setting_range = True
                pw.setXRange(x[0], x[-1], padding=0.05)
            except Exception:
                pass
            finally:
                self._graph_setting_range = False

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        self._graph_paused = False
        self._graph_manual = False
        self._graph_setting_range = False
        try:
            _build(self)
        except Exception:
            pass

    MW.__init__ = __init__
    MW.update_graph = update_graph

    orig_rt = getattr(MW, 'retranslate_ui', None)
    if orig_rt is not None:
        def retranslate_ui(self, *a, **kw):
            r = orig_rt(self, *a, **kw)
            try:
                if getattr(self, '_g_auto', None) is not None:
                    self._g_auto.setText(_gtr(self, 'auto'))
                if getattr(self, '_g_fit', None) is not None:
                    self._g_fit.setText(_gtr(self, 'fit'))
                _tips(self)
                _sync(self)
            except Exception:
                pass
            return r
        MW.retranslate_ui = retranslate_ui

    orig_clear = getattr(MW, 'clear_data', None)
    if orig_clear is not None:
        def clear_data(self):
            r = orig_clear(self)
            self._graph_manual = False
            _sync(self)
            return r
        MW.clear_data = clear_data

    MW._graph_tr = _gtr
    MW._graph_sync_ui = _sync
    MW._graph_set_auto = _set_auto
    MW._graph_ctrl_installed = True


_install_graph_controls()


# ===== v3.12.0: панель графика + ручной зум =====
GRAPH_UI_STRINGS = {
    'ru': {
        'pause': '\u23f8 Пауза', 'resume': '\u25b6 Продолжить',
        'auto': '\U0001f50d Авто-масштаб', 'fit': '\u2922 Вписать всё',
        'st_live': '\u25cf Авто', 'st_manual': '\u270b Ручной масштаб',
        'st_paused': '\u23f8 Пауза',
        'tip_pause': 'Заморозить отрисовку графика. Приём данных продолжается',
        'tip_auto': 'Вернуть автоматическое слежение за диапазоном осей',
        'tip_fit': 'Разово вписать все данные в окно',
    },
    'en': {
        'pause': '\u23f8 Pause', 'resume': '\u25b6 Resume',
        'auto': '\U0001f50d Auto scale', 'fit': '\u2922 Fit all',
        'st_live': '\u25cf Auto', 'st_manual': '\u270b Manual zoom',
        'st_paused': '\u23f8 Paused',
        'tip_pause': 'Freeze graph rendering. Data acquisition continues',
        'tip_auto': 'Resume automatic axis range tracking',
        'tip_fit': 'Fit all data into the view once',
    },
}


def _install_graph_controls():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_graph_ctrl_installed', False):
        return
    from PyQt5.QtCore import Qt
    from PyQt5.QtWidgets import QHBoxLayout, QPushButton, QLabel, QWidget
    import numpy as _np

    def _gtr(self, key):
        lang = getattr(self, 'current_language', 'ru')
        return GRAPH_UI_STRINGS.get(lang, GRAPH_UI_STRINGS['ru']).get(key, key)

    def _sync(self):
        b = getattr(self, '_g_pause', None)
        lbl = getattr(self, '_g_state', None)
        if b is None or lbl is None:
            return
        paused = bool(getattr(self, '_graph_paused', False))
        manual = bool(getattr(self, '_graph_manual', False))
        b.blockSignals(True)
        b.setChecked(paused)
        b.blockSignals(False)
        b.setText(_gtr(self, 'resume' if paused else 'pause'))
        if paused:
            lbl.setText(_gtr(self, 'st_paused'))
            lbl.setStyleSheet('color: #ff9800; font-weight: bold; padding: 2px 6px;')
        elif manual:
            lbl.setText(_gtr(self, 'st_manual'))
            lbl.setStyleSheet('color: #3498db; font-weight: bold; padding: 2px 6px;')
        else:
            lbl.setText(_gtr(self, 'st_live'))
            lbl.setStyleSheet('color: #3fb950; font-weight: bold; padding: 2px 6px;')

    def _tips(self):
        on = bool(getattr(self, 'tooltips_enabled', False))
        for attr, key in (('_g_pause', 'tip_pause'), ('_g_auto', 'tip_auto'),
                          ('_g_fit', 'tip_fit')):
            wg = getattr(self, attr, None)
            if wg is not None:
                wg.setToolTip(_gtr(self, key) if on else '')

    def _set_paused(self, on):
        self._graph_paused = bool(on)
        _sync(self)

    def _on_manual(self, *a):
        if getattr(self, '_graph_setting_range', False):
            return
        if not getattr(self, '_graph_manual', False):
            self._graph_manual = True
            _sync(self)

    def _set_auto(self, *a):
        self._graph_manual = False
        pw = getattr(self, 'plot_widget', None)
        if pw is not None:
            try:
                pw.getViewBox().enableAutoRange()
            except Exception:
                pass
        _sync(self)
        try:
            self.update_graph()
        except Exception:
            pass

    def _fit_all(self, *a):
        pw = getattr(self, 'plot_widget', None)
        if pw is None:
            return
        try:
            self._graph_setting_range = True
            pw.getViewBox().autoRange()
        except Exception:
            pass
        finally:
            self._graph_setting_range = False

    def _build(self):
        host = getattr(self, 'graph_tab', None)
        pw = getattr(self, 'plot_widget', None)
        if host is None or pw is None:
            return
        lay = host.layout()
        if lay is None:
            return
        bar = QWidget(host)
        h = QHBoxLayout(bar)
        h.setContentsMargins(0, 0, 0, 4)
        h.setSpacing(8)
        b_pause = QPushButton(_gtr(self, 'pause'), bar)
        b_pause.setCheckable(True)
        b_auto = QPushButton(_gtr(self, 'auto'), bar)
        b_fit = QPushButton(_gtr(self, 'fit'), bar)
        for b in (b_pause, b_auto, b_fit):
            b.setFixedHeight(28)
            b.setCursor(Qt.PointingHandCursor)
            b.setFocusPolicy(Qt.NoFocus)
        lbl = QLabel('', bar)
        h.addWidget(b_pause)
        h.addWidget(b_auto)
        h.addWidget(b_fit)
        h.addWidget(lbl, 1)
        idx = lay.indexOf(pw)
        lay.insertWidget(idx if idx >= 0 else 0, bar)
        self._graph_bar = bar
        self._g_pause = b_pause
        self._g_auto = b_auto
        self._g_fit = b_fit
        self._g_state = lbl
        b_pause.toggled.connect(lambda on: _set_paused(self, on))
        b_auto.clicked.connect(lambda: _set_auto(self))
        b_fit.clicked.connect(lambda: _fit_all(self))
        try:
            vb = pw.getViewBox()
            if hasattr(vb, 'sigRangeChangedManually'):
                vb.sigRangeChangedManually.connect(lambda *a: _on_manual(self))
            else:
                vb.sigRangeChanged.connect(lambda *a: _on_manual(self))
        except Exception:
            pass
        try:
            btn = pw.getPlotItem().buttons.get('auto')
            if btn is not None and hasattr(btn, 'sigClicked'):
                btn.sigClicked.connect(lambda *a: _set_auto(self))
        except Exception:
            pass
        _tips(self)
        _sync(self)

    def update_graph(self, *a, **kw):
        if getattr(self, '_graph_paused', False):
            return
        ms = getattr(self, 'measurements', None) or []
        if len(ms) < 2:
            return
        pw = getattr(self, 'plot_widget', None)
        curve = getattr(self, 'plot_curve', None)
        if pw is None or curve is None:
            return
        n = int(getattr(self, 'max_points', 1000))
        recent = ms[-n:]
        x = [i * 0.33 for i in range(len(recent))]
        y = []
        for m in recent:
            if getattr(m, 'is_overload', False):
                y.append(_np.nan)
                continue
            try:
                y.append(float(m.value))
            except Exception:
                y.append(_np.nan)
        curve.setData(x, y)
        if not getattr(self, '_graph_manual', False) and len(x) > 1:
            try:
                self._graph_setting_range = True
                pw.setXRange(x[0], x[-1], padding=0.05)
            except Exception:
                pass
            finally:
                self._graph_setting_range = False

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        self._graph_paused = False
        self._graph_manual = False
        self._graph_setting_range = False
        try:
            _build(self)
        except Exception:
            pass

    MW.__init__ = __init__
    MW.update_graph = update_graph

    orig_rt = getattr(MW, 'retranslate_ui', None)
    if orig_rt is not None:
        def retranslate_ui(self, *a, **kw):
            r = orig_rt(self, *a, **kw)
            try:
                if getattr(self, '_g_auto', None) is not None:
                    self._g_auto.setText(_gtr(self, 'auto'))
                if getattr(self, '_g_fit', None) is not None:
                    self._g_fit.setText(_gtr(self, 'fit'))
                _tips(self)
                _sync(self)
            except Exception:
                pass
            return r
        MW.retranslate_ui = retranslate_ui

    orig_clear = getattr(MW, 'clear_data', None)
    if orig_clear is not None:
        def clear_data(self):
            r = orig_clear(self)
            self._graph_manual = False
            _sync(self)
            return r
        MW.clear_data = clear_data

    MW._graph_sync_ui = _sync
    MW._graph_set_auto = _set_auto
    MW._graph_ctrl_installed = True


_install_graph_controls()


# ===== v3.12.0-alpha.3: индикаторы прибора + имя устройства =====
DEVICE_UI_STRINGS = {
    'ru': {'bar': 'Шкала прибора:',
           'tip_bar': 'Аналоговая шкала самого мультиметра (поле progress из пакета)',
           'tip_name': 'Модель / прошивка, сообщённые прибором',
           'name_unknown': 'имя не сообщено'},
    'en': {'bar': 'Device bar:',
           'tip_bar': 'Analog bargraph reported by the multimeter (packet progress field)',
           'tip_name': 'Model / firmware reported by the device',
           'name_unknown': 'name not reported'},
}
DC_AC_MODES = {'ACV', 'DCV', 'ACmV', 'DCmV', 'DCA', 'ACA', 'DCmA', 'ACmA',
               'DCuA', 'ACuA', 'AC/DC', 'AC+DC', 'AC+DC2', 'LPF', 'LozV'}


def _install_device_info():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_device_info_installed', False):
        return
    from PyQt5.QtCore import Qt
    from PyQt5.QtWidgets import (QLabel, QWidget, QHBoxLayout, QProgressBar,
                                 QLayout)

    def _dtr(self, key):
        lang = getattr(self, 'current_language', 'ru')
        return DEVICE_UI_STRINGS.get(lang, DEVICE_UI_STRINGS['ru']).get(key, key)

    def _find_layout(w):
        par = w.parentWidget()
        while par is not None:
            for lay in par.findChildren(QLayout):
                if lay.indexOf(w) >= 0 and hasattr(lay, 'insertWidget'):
                    return lay
            par = par.parentWidget()
        return None

    def _build_name(self):
        sl = getattr(self, 'status_label', None)
        if sl is None:
            return
        lay = _find_layout(sl)
        if lay is None:
            return
        lbl = QLabel('', sl.parentWidget())
        lbl.setStyleSheet('color: #3498db; font-weight: bold; padding: 5px 2px;')
        lbl.setVisible(False)
        i = lay.indexOf(sl)
        lay.insertWidget(i + 1 if i >= 0 else 1, lbl)
        self._dev_name_label = lbl

    def _build_bar(self):
        grp = getattr(self, 'display_group', None)
        if grp is None or grp.layout() is None:
            return
        host = QWidget(grp)
        h = QHBoxLayout(host)
        h.setContentsMargins(0, 2, 0, 0)
        h.setSpacing(8)
        cap = QLabel(_dtr(self, 'bar'), host)
        bar = QProgressBar(host)
        bar.setRange(0, 60)
        bar.setValue(0)
        bar.setTextVisible(True)
        bar.setFormat('%v')
        bar.setFixedHeight(16)
        h.addWidget(cap)
        h.addWidget(bar, 1)
        grp.layout().addWidget(host)
        self._bar_caption = cap
        self._bar_widget = bar
        self._bar_host = host
        self._bar_max = 60
        self._bar_mode = None

    def _query_device_name(self):
        lbl = getattr(self, '_dev_name_label', None)
        if lbl is None:
            return
        name = None
        drv = getattr(self, 'driver', None)
        try:
            if drv is not None and hasattr(drv, 'get_name'):
                name = drv.get_name()
        except Exception:
            name = None
        if name:
            lbl.setText('\u00b7 ' + name)
            lbl.setToolTip(_dtr(self, 'tip_name'))
            lbl.setVisible(True)
        else:
            lbl.setText('')
            lbl.setVisible(False)

    def _clear_device_name(self):
        lbl = getattr(self, '_dev_name_label', None)
        if lbl is not None:
            lbl.setText('')
            lbl.setVisible(False)

    def _decorate(self):
        if getattr(self, '_deco_busy', False):
            return
        ms = getattr(self, 'measurements', None) or []
        if not ms:
            return
        m = ms[-1]
        self._deco_busy = True
        try:
            mode = getattr(m, 'mode_str', '')
            lbl = getattr(self, 'mode_label', None)
            if lbl is not None:
                base = '%s: %s  |  %s: %s' % (
                    self.i18n.tr('mode'), mode,
                    self.i18n.tr('unit'), getattr(m, 'display_unit', ''))
                extra = []
                if hasattr(m, 'is_auto'):
                    extra.append('AUTO' if m.is_auto else 'MANUAL')
                _ad = getattr(m, 'ac_dc', None)
                if _ad:
                    extra.append(_ad)
                _txt = base + ('  |  ' + '  |  '.join(extra) if extra else '')
                if lbl.text() != _txt:
                    lbl.setText(_txt)
            fl = getattr(self, 'status_flags_label', None)
            if fl is not None:
                flags = []
                if getattr(m, 'is_hold', False):
                    flags.append(self.i18n.tr('hold'))
                if getattr(m, 'is_rel', False):
                    flags.append(self.i18n.tr('rel'))
                if getattr(m, 'is_min', False):
                    flags.append('MIN')
                if getattr(m, 'is_max', False):
                    flags.append('MAX')
                if getattr(m, 'is_peak_max', False):
                    flags.append('PEAK\u2191')
                if getattr(m, 'is_peak_min', False):
                    flags.append('PEAK\u2193')
                if getattr(m, 'has_battery_warning', False):
                    flags.append(self.i18n.tr('low_bat'))
                if getattr(m, 'has_hv_warning', False):
                    flags.append(self.i18n.tr('hv_warn'))
                _ft = '  '.join(flags)
                if fl.text() != _ft:
                    fl.setText(_ft)
            bar = getattr(self, '_bar_widget', None)
            if bar is not None:
                if self._bar_mode != mode:
                    self._bar_mode = mode
                    self._bar_max = 60
                    bar.setRange(0, 60)
                try:
                    val = int(getattr(m, 'progress', 0) or 0)
                except Exception:
                    val = 0
                if val < 0:
                    val = 0
                if val > self._bar_max:
                    self._bar_max = ((val // 10) + 1) * 10
                    bar.setRange(0, self._bar_max)
                _bv = min(val, self._bar_max)
                if bar.value() != _bv:
                    bar.setValue(_bv)
                bar.setToolTip(_dtr(self, 'tip_bar') if
                               getattr(self, 'tooltips_enabled', False) else '')
        except Exception:
            pass
        finally:
            self._deco_busy = False

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        self._deco_busy = False
        try:
            _build_name(self)
            _build_bar(self)
        except Exception:
            pass

    MW.__init__ = __init__

    orig_ui = getattr(MW, 'update_ui', None)
    if orig_ui is not None:
        def update_ui(self):
            r = orig_ui(self)
            try:
                _decorate(self)
            except Exception:
                pass
            return r
        MW.update_ui = update_ui

    orig_rt = getattr(MW, 'retranslate_ui', None)
    if orig_rt is not None:
        def retranslate_ui(self, *a, **kw):
            r = orig_rt(self, *a, **kw)
            try:
                cap = getattr(self, '_bar_caption', None)
                if cap is not None:
                    cap.setText(_dtr(self, 'bar'))
                lbl = getattr(self, '_dev_name_label', None)
                if lbl is not None and lbl.isVisible():
                    lbl.setToolTip(_dtr(self, 'tip_name'))
                _decorate(self)
            except Exception:
                pass
            return r
        MW.retranslate_ui = retranslate_ui

    MW._query_device_name = _query_device_name
    MW._clear_device_name = _clear_device_name
    MW._device_decorate = _decorate
    MW._device_info_installed = True


_install_device_info()


# ===== v3.12.0-alpha.6: стабильные метки дисплея =====
def _install_stable_labels():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_stable_labels_installed', False):
        return
    import re as _re

    DCAC = globals().get('DC_AC_MODES') or {
        'ACV', 'DCV', 'ACmV', 'DCmV', 'DCA', 'ACA', 'DCmA', 'ACmA',
        'DCuA', 'ACuA', 'AC/DC', 'AC+DC', 'AC+DC2', 'LPF', 'LozV'}

    _SUF = _re.compile(r'(?:\s*\|\s*(?:AUTO|MANUAL|AC\+DC|DC|AC)\s*)+$')
    _TOK = ('MIN', 'MAX', 'PEAK\u2191', 'PEAK\u2193')

    def _latest(self):
        ms = getattr(self, 'measurements', None) or []
        return ms[-1] if ms else None

    def _mode_final(self, text):
        t = _SUF.sub('', text or '').rstrip()
        m = _latest(self)
        if m is None:
            return t
        parts = []
        if hasattr(m, 'is_auto'):
            parts.append('AUTO' if m.is_auto else 'MANUAL')
        _ad = getattr(m, 'ac_dc', None)
        if _ad:
            parts.append(_ad)
        return t + ('  |  ' + '  |  '.join(parts) if parts else '')

    def _flags_final(self, text):
        base = (text or '').strip()
        parts = [x for x in base.split('  ') if x and x not in _TOK]
        m = _latest(self)
        if m is not None:
            if getattr(m, 'is_min', False):
                parts.append('MIN')
            if getattr(m, 'is_max', False):
                parts.append('MAX')
            if getattr(m, 'is_peak_max', False):
                parts.append('PEAK\u2191')
            if getattr(m, 'is_peak_min', False):
                parts.append('PEAK\u2193')
        return '  '.join(parts)

    def _hook(self):
        for attr, fn in (('mode_label', _mode_final),
                         ('status_flags_label', _flags_final)):
            lbl = getattr(self, attr, None)
            if lbl is None or getattr(lbl, '_stable_hooked', False):
                continue
            orig = lbl.setText

            def make(lbl=lbl, orig=orig, fn=fn, owner=self):
                def setText(text):
                    new = fn(owner, text)
                    if lbl.text() != new:
                        orig(new)
                return setText

            lbl.setText = make()
            lbl._stable_hooked = True

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        try:
            _hook(self)
        except Exception:
            pass

    MW.__init__ = __init__
    MW._stable_labels_hook = _hook
    MW._stable_labels_installed = True


_install_stable_labels()


# ===== v3.12.0-alpha.8: очередь CSV (запись в GUI-потоке) =====
def _install_csv_queue():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_csv_queue_installed', False):
        return
    import queue as _queue
    from datetime import datetime as _dt

    def _clear(self):
        q = getattr(self, '_csv_queue', None)
        if q is None:
            return
        while True:
            try:
                q.get_nowait()
            except _queue.Empty:
                break
            except Exception:
                break

    def _drain(self, limit=500):
        """Пишем накопленные строки. Вызывается ТОЛЬКО из GUI-потока."""
        q = getattr(self, '_csv_queue', None)
        w = getattr(self, 'csv_writer', None)
        if q is None or w is None or not getattr(self, 'is_recording', False):
            return 0
        n = 0
        while n < limit:
            try:
                row = q.get_nowait()
            except _queue.Empty:
                break
            except Exception:
                break
            try:
                w.writerow(row)
                n += 1
            except Exception:
                break
        return n

    def on_data_received(self, measurement):
        """Поток драйвера: только буферизация, никакого файлового I/O."""
        ms = self.measurements
        ms.append(measurement)
        if len(ms) > 100000:
            self.measurements = ms[-50000:]
        self.pending_measurements.append(measurement)
        if not getattr(self, 'is_recording', False):
            return
        q = getattr(self, '_csv_queue', None)
        if q is None:
            return
        try:
            val = 'OL' if measurement.is_overload else str(measurement.value)
        except Exception:
            val = 'OL'
        try:
            q.put_nowait([_dt.now().isoformat(), val,
                          measurement.display_unit, measurement.mode_str,
                          measurement.is_hold, measurement.is_rel,
                          measurement.has_battery_warning,
                          measurement.has_hv_warning])
        except Exception:
            pass          # очередь переполнена — строка отбрасывается

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        self._csv_queue = _queue.Queue(maxsize=10000)

    MW.__init__ = __init__
    MW.on_data_received = on_data_received

    orig_ui = getattr(MW, 'update_ui', None)
    if orig_ui is not None:
        def update_ui(self):
            try:
                _drain(self)
            except Exception:
                pass
            return orig_ui(self)
        MW.update_ui = update_ui

    orig_toggle = getattr(MW, 'toggle_recording', None)
    if orig_toggle is not None:
        def toggle_recording(self):
            was = bool(getattr(self, 'is_recording', False))
            if was:
                try:
                    _drain(self, limit=100000)   # флаш ДО закрытия файла
                except Exception:
                    pass
            r = orig_toggle(self)
            now = bool(getattr(self, 'is_recording', False))
            if was and not now:
                self.csv_writer = None
            if was != now:
                _clear(self)
            return r
        MW.toggle_recording = toggle_recording

    orig_close = getattr(MW, 'closeEvent', None)

    def closeEvent(self, event):
        try:
            if getattr(self, 'is_recording', False):
                _drain(self, limit=100000)
                f = getattr(self, 'log_file', None)
                self.csv_writer = None
                self.is_recording = False
                self.log_file = None
                if f is not None:
                    try:
                        f.flush()
                        f.close()
                    except Exception:
                        pass
                _clear(self)
        except Exception:
            pass
        if orig_close is not None:
            return orig_close(self, event)
        event.accept()

    MW.closeEvent = closeEvent
    MW._csv_drain = _drain
    MW._csv_queue_installed = True


_install_csv_queue()


# ===== v3.12.0-alpha.10: управление прибором (экспериментально) =====
DEVICE_CMD_STRINGS = {
    'ru': {
        'menu_on': 'Управление прибором (экспериментально)',
        'group': 'Управление прибором · экспериментально',
        'warn_title': 'Экспериментальная функция',
        'warn': ('Команды управляют реальным мультиметром:\n'
                 '· REL обнуляет показания относительно текущего\n'
                 '· RANGE отключает автовыбор диапазона\n'
                 '· HOLD замораживает показание\n\n'
                 'Включить панель управления прибором?'),
        'lamp': '💡 Подсветка', 'hold': '⏸ HOLD', 'rel': 'Δ REL',
        'range': '🔒 RANGE', 'auto': '🔄 AUTO',
        'minmax': '↕ MIN/MAX', 'peak': '⚡ PEAK',
        'tip': 'Отправляет команду на прибор. Эффект — в течение ~0.3 с',
    },
    'en': {
        'menu_on': 'Device control (experimental)',
        'group': 'Device control · experimental',
        'warn_title': 'Experimental feature',
        'warn': ('Commands control the real multimeter:\n'
                 '· REL zeroes readings relative to current\n'
                 '· RANGE disables auto-ranging\n'
                 '· HOLD freezes the reading\n\n'
                 'Enable the device control panel?'),
        'lamp': '💡 Backlight', 'hold': '⏸ HOLD', 'rel': 'Δ REL',
        'range': '🔒 RANGE', 'auto': '🔄 AUTO',
        'minmax': '↕ MIN/MAX', 'peak': '⚡ PEAK',
        'tip': 'Sends a command to the device. Effect within ~0.3 s',
    },
}


def _install_device_control():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_device_control_installed', False):
        return
    from PyQt5.QtCore import Qt, QSettings
    from PyQt5.QtWidgets import (QGroupBox, QHBoxLayout, QPushButton, QMessageBox)

    def _tr(self, key):
        lang = getattr(self, 'current_language', 'ru')
        return DEVICE_CMD_STRINGS.get(lang, DEVICE_CMD_STRINGS['ru']).get(key, key)

    def _send(self, cmd):
        drv = getattr(self, 'driver', None)
        if drv is not None and hasattr(drv, 'send_command'):
            drv.send_command(cmd)

    def _build(self):
        grp = getattr(self, 'display_group', None)
        if grp is None or grp.layout() is None:
            return
        box = QGroupBox(_tr(self, 'group'), grp)
        h = QHBoxLayout(box)
        h.setContentsMargins(8, 4, 8, 4)
        h.setSpacing(6)
        self._dev_btns = {}
        for key, cmd in (('lamp', 'lamp'), ('hold', 'hold'), ('rel', 'rel'),
                         ('range', 'range'), ('auto', 'auto'),
                         ('minmax', 'min_max'), ('peak', 'p_min_max')):
            b = QPushButton(_tr(self, key), box)
            b.setFixedHeight(28)
            b.setCursor(Qt.PointingHandCursor)
            b.setFocusPolicy(Qt.NoFocus)
            b.setToolTip(_tr(self, 'tip'))
            b.clicked.connect(lambda _c, k=key: _on_click(self, k))
            h.addWidget(b)
            self._dev_btns[key] = b
        h.addStretch()
        grp.layout().addWidget(box)
        self._dev_box = box
        box.setVisible(bool(getattr(self, '_dev_enabled', False)))
        _refresh_enabled(self)

    def _on_click(self, key):
        # переключатели: отправляем обратную команду, если флаг уже включён
        ms = getattr(self, 'measurements', None) or []
        m = ms[-1] if ms else None
        if key == 'minmax':
            on = bool(getattr(m, 'is_min', False) or getattr(m, 'is_max', False))
            _send(self, 'not_min_max' if on else 'min_max')
        elif key == 'peak':
            on = bool(getattr(m, 'is_peak_max', False) or getattr(m, 'is_peak_min', False))
            _send(self, 'not_peak' if on else 'p_min_max')
        else:
            _send(self, {'lamp': 'lamp', 'hold': 'hold', 'rel': 'rel',
                         'range': 'range', 'auto': 'auto'}.get(key, key))

    def _refresh_enabled(self):
        on = bool(getattr(self, 'driver', None)) and bool(getattr(self, '_dev_enabled', False))
        for b in getattr(self, '_dev_btns', {}).values():
            b.setEnabled(on)

    def _update(self):
        box = getattr(self, '_dev_box', None)
        if box is None:
            return
        box.setVisible(bool(getattr(self, '_dev_enabled', False)))
        _refresh_enabled(self)
        if not getattr(self, '_dev_enabled', False):
            return
        ms = getattr(self, 'measurements', None) or []
        if not ms:
            return
        m = ms[-1]
        btns = getattr(self, '_dev_btns', {})
        states = {
            'hold': bool(getattr(m, 'is_hold', False)),
            'rel': bool(getattr(m, 'is_rel', False)),
            'minmax': bool(getattr(m, 'is_min', False) or getattr(m, 'is_max', False)),
            'peak': bool(getattr(m, 'is_peak_max', False) or getattr(m, 'is_peak_min', False)),
            'auto': bool(getattr(m, 'is_auto', False)),
            'range': not bool(getattr(m, 'is_auto', True)),
        }
        for key, active in states.items():
            b = btns.get(key)
            if b is None:
                continue
            b.setStyleSheet('font-weight: bold; color: #ffffff; background: #3498db;'
                            if active else '')

    def _toggle(self):
        if not getattr(self, '_dev_enabled', False):
            ans = QMessageBox.question(
                self, _tr(self, 'warn_title'), _tr(self, 'warn'),
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if ans != QMessageBox.Yes:
                return
        self._dev_enabled = not bool(getattr(self, '_dev_enabled', False))
        QSettings('UT61E', 'UT61E_Logger').setValue('device_control_enabled', self._dev_enabled)
        _update(self)

    def _menu(self):
        if getattr(self, '_dev_menu_added', False):
            return
        btn = getattr(self, '_fl_more', None)
        m = btn.menu() if btn is not None else None
        if m is None:
            return
        m.addSeparator()
        a = m.addAction(_tr(self, 'menu_on'))
        a.setCheckable(True)
        a.setChecked(bool(getattr(self, '_dev_enabled', False)))
        a.triggered.connect(lambda: _toggle(self))
        self._dev_menu_action = a
        self._dev_menu_added = True

    def _retranslate(self):
        box = getattr(self, '_dev_box', None)
        if box is not None:
            box.setTitle(_tr(self, 'group'))
        for key, b in getattr(self, '_dev_btns', {}).items():
            b.setText(_tr(self, key))
            b.setToolTip(_tr(self, 'tip'))
        a = getattr(self, '_dev_menu_action', None)
        if a is not None:
            a.setText(_tr(self, 'menu_on'))
            a.setChecked(bool(getattr(self, '_dev_enabled', False)))

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        self._dev_enabled = QSettings('UT61E', 'UT61E_Logger').value(
            'device_control_enabled', False, type=bool)
        try:
            _build(self)
            _menu(self)
        except Exception:
            pass

    MW.__init__ = __init__

    orig_ui = getattr(MW, 'update_ui', None)
    if orig_ui is not None:
        def update_ui(self, *a, **kw):
            r = orig_ui(self, *a, **kw)
            try:
                _update(self)
            except Exception:
                pass
            return r
        MW.update_ui = update_ui

    orig_rt = getattr(MW, 'retranslate_ui', None)
    if orig_rt is not None:
        def retranslate_ui(self, *a, **kw):
            r = orig_rt(self, *a, **kw)
            try:
                _retranslate(self)
            except Exception:
                pass
            return r
        MW.retranslate_ui = retranslate_ui

    MW._device_control_installed = True


_install_device_control()


# ===== v3.12.0-alpha.11: авто-фиксация диапазона при привязке =====
RANGELOCK_UI = {
    'ru': {
        'chk': 'Фиксировать диапазон',
        'tip': ('При включённой привязке к строке переводит мультиметр в MANUAL '
                '(команда RANGE). Убирает «хвост» авторанжа на MΩ при отрыве щупов. '
                'При снятии привязки возвращается AUTO'),
        'locked': '· диапазон зафиксирован',
        'pending': '· фиксация диапазона…',
        'failed': '· прибор остался в AUTO',
    },
    'en': {
        'chk': 'Lock range',
        'tip': ('While a row is linked, switches the multimeter to MANUAL (RANGE command). '
                'Removes the MΩ autorange tail when probes are lifted. '
                'AUTO is restored when the link is cleared'),
        'locked': '· range locked',
        'pending': '· locking range…',
        'failed': '· device stayed in AUTO',
    },
}


def _install_range_autolock():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_range_autolock_installed', False):
        return
    import time as _t
    from PyQt5.QtCore import Qt, QSettings
    from PyQt5.QtWidgets import QCheckBox, QLabel, QLayout

    def _tr(self, key):
        lang = getattr(self, 'current_language', 'ru')
        return RANGELOCK_UI.get(lang, RANGELOCK_UI['ru']).get(key, key)

    def _find_layout(w):
        par = w.parentWidget()
        while par is not None:
            for lay in par.findChildren(QLayout):
                if lay.indexOf(w) >= 0 and hasattr(lay, 'insertWidget'):
                    return lay
            par = par.parentWidget()
        return None

    def _label(self):
        lbl = getattr(self, '_rl_lbl', None)
        if lbl is None:
            return
        st = self._rl_state
        if not st['active']:
            txt, col = '', '#888888'
        elif st['ok']:
            txt, col = _tr(self, 'locked'), '#3fb950'
        elif st['tries'] >= 3:
            txt, col = _tr(self, 'failed'), '#d29922'
        else:
            txt, col = _tr(self, 'pending'), '#ff9800'
        if lbl.text() != txt:
            lbl.setText(txt)
            lbl.setStyleSheet('color: %s; font-weight: bold; padding: 0 4px;' % col)

    def _send(self, cmd):
        drv = getattr(self, 'driver', None)
        if drv is not None and hasattr(drv, 'send_command'):
            try:
                drv.send_command(cmd)
                return True
            except Exception:
                return False
        return False

    def _release(self):
        st = self._rl_state
        if st['active']:
            _send(self, 'auto')
        st['active'] = False
        st['ok'] = False
        st['tries'] = 0
        _label(self)

    def _on_toggle(self, on):
        self._rl_enabled = bool(on)
        QSettings('UT61E', 'UT61E_Logger').setValue('autolock_range_on_link', bool(on))
        if not on:
            _release(self)

    def _build(self):
        anchor = getattr(self, 'chk_link', None)
        if anchor is None:
            return
        lay = _find_layout(anchor)
        if lay is None:
            return
        par = anchor.parentWidget()
        cb = QCheckBox(_tr(self, 'chk'), par)
        cb.setChecked(QSettings('UT61E', 'UT61E_Logger').value(
            'autolock_range_on_link', False, type=bool))
        cb.setToolTip(_tr(self, 'tip') if getattr(self, 'tooltips_enabled', False) else '')
        cb.toggled.connect(lambda v: _on_toggle(self, v))
        i = lay.indexOf(anchor)
        lay.insertWidget(i + 1 if i >= 0 else lay.count(), cb)
        lbl = QLabel('', par)
        lay.insertWidget(lay.indexOf(cb) + 1, lbl)
        self._rl_chk = cb
        self._rl_lbl = lbl
        self._rl_enabled = cb.isChecked()
        _label(self)

    def _tick(self):
        pass  # alpha.12: логика перенесена в _install_range_autolock_v2

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        self._rl_state = {'active': False, 'ok': False, 'tries': 0, 't': 0.0}
        self._rl_enabled = False
        try:
            _build(self)
        except Exception:
            pass

    MW.__init__ = __init__

    orig_ui = getattr(MW, 'update_ui', None)
    if orig_ui is not None:
        def update_ui(self):
            r = orig_ui(self)
            try:
                _tick(self)
            except Exception:
                pass
            return r
        MW.update_ui = update_ui

    orig_tc = getattr(MW, 'toggle_connection', None)
    if orig_tc is not None:
        def toggle_connection(self):
            if getattr(self, 'driver', None) is not None:
                try:
                    if self._rl_state['active']:
                        _release(self)
                        _t.sleep(0.45)   # дать потоку отправить AUTO до disconnect
                except Exception:
                    pass
            return orig_tc(self)
        MW.toggle_connection = toggle_connection

    orig_close = getattr(MW, 'closeEvent', None)

    def closeEvent(self, event):
        try:
            if getattr(self, 'driver', None) is not None and self._rl_state['active']:
                _release(self)
                _t.sleep(0.45)
        except Exception:
            pass
        if orig_close is not None:
            return orig_close(self, event)
        event.accept()

    MW.closeEvent = closeEvent

    orig_rt = getattr(MW, 'retranslate_ui', None)
    if orig_rt is not None:
        def retranslate_ui(self):
            r = orig_rt(self)
            try:
                cb = getattr(self, '_rl_chk', None)
                if cb is not None:
                    cb.setText(_tr(self, 'chk'))
                    cb.setToolTip(_tr(self, 'tip') if getattr(self, 'tooltips_enabled', False) else '')
                _label(self)
            except Exception:
                pass
            return r
        MW.retranslate_ui = retranslate_ui

    MW._rl_release = _release
    MW._range_autolock_installed = True


_install_range_autolock()


# ===== v3.12.0-alpha.12: фиксация после стабилизации + защёлка =====
RL2_UI = {
    'ru': {'settling': '\u00b7 стабилизация\u2026',
           'locking': '\u00b7 фиксация\u2026',
           'locked': '\u00b7 зафиксирован R%s',
           'held': '\u00b7 значение удержано'},
    'en': {'settling': '\u00b7 settling\u2026',
           'locking': '\u00b7 locking\u2026',
           'locked': '\u00b7 locked R%s',
           'held': '\u00b7 value held'},
}


def _install_range_autolock_v2():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_rl2_installed', False):
        return
    import time as _t

    WIN = 5
    TOL = 0.005
    NEW = 0.10

    def _tr2(self, k):
        lang = getattr(self, 'current_language', 'ru')
        return RL2_UI.get(lang, RL2_UI['ru']).get(k, k)

    def _st(self):
        st = getattr(self, '_rl_state', None)
        if st is None:
            st = self._rl_state = {}
        for k, v in (('active', False), ('ok', False), ('tries', 0), ('t', 0.0),
                     ('row', None), ('win', []), ('rngs', []),
                     ('latched', None), ('allow', 0.0), ('locked_range', None)):
            st.setdefault(k, v)
        return st

    def _lbl2(self, txt, col):
        lbl = getattr(self, '_rl_lbl', None)
        if lbl is not None and lbl.text() != txt:
            lbl.setText(txt)
            lbl.setStyleSheet('color: %s; font-weight: bold; padding: 0 4px;' % col)

    def _send2(self, cmd):
        drv = getattr(self, 'driver', None)
        if drv is not None and hasattr(drv, 'send_command'):
            try:
                drv.send_command(cmd)
                return True
            except Exception:
                return False
        return False

    def _release2(self):
        st = _st(self)
        if st['active']:
            _send2(self, 'auto')
        st['active'] = False
        st['ok'] = False
        st['tries'] = 0
        st['win'] = []
        st['rngs'] = []
        st['latched'] = None
        st['allow'] = 0.0
        st['locked_range'] = None
        st['row'] = None
        _lbl2(self, '', '#888888')

    def _on(self):
        return bool(getattr(self, '_rl_enabled', False))

    def _tick2(self):
        pass  # alpha.13: логика перенесена

    def _gate(self):
        return True  # alpha.13: гейт перенесён

    orig_link = getattr(MW, '_update_linked_row', None)
    if orig_link is not None:
        def _update_linked_row(self, latest):
            try:
                if not _gate(self):
                    return
            except Exception:
                pass
            return orig_link(self, latest)
        MW._update_linked_row = _update_linked_row

    orig_ui = getattr(MW, 'update_ui', None)
    if orig_ui is not None:
        def update_ui(self):
            r = orig_ui(self)
            try:
                _tick2(self)
            except Exception:
                pass
            return r
        MW.update_ui = update_ui

    orig_tc = getattr(MW, 'toggle_connection', None)
    if orig_tc is not None:
        def toggle_connection(self):
            try:
                if getattr(self, 'driver', None) is not None and _st(self)['active']:
                    _release2(self)
                    _t.sleep(0.45)
            except Exception:
                pass
            return orig_tc(self)
        MW.toggle_connection = toggle_connection

    orig_close = getattr(MW, 'closeEvent', None)

    def closeEvent(self, event):
        try:
            if getattr(self, 'driver', None) is not None and _st(self)['active']:
                _release2(self)
                _t.sleep(0.45)
        except Exception:
            pass
        if orig_close is not None:
            return orig_close(self, event)
        event.accept()

    MW.closeEvent = closeEvent

    orig_rt = getattr(MW, 'retranslate_ui', None)
    if orig_rt is not None:
        def retranslate_ui(self):
            r = orig_rt(self)
            try:
                _tick2(self)
            except Exception:
                pass
            return r
        MW.retranslate_ui = retranslate_ui

    MW._rl2_release = _release2
    MW._rl2_installed = True


_install_range_autolock_v2()


# ===== v3.12.0-alpha.13: только установившееся =====
RL3_UI = {
    'ru': {
        'chk': 'Показывать только установившееся',
        'tip': ('Пока показание не установилось, привязанная строка сохраняет '
                'прежнее значение. Запись — только после устойчивого плато '
                '(5 отсчётов, разброс \u22640.5%, диапазон постоянный)'),
        'settling': '\u00b7 стабилизация\u2026',
        'settled': '\u00b7 установившееся',
        'locking': '\u00b7 фиксация\u2026',
        'locked': '\u00b7 зафиксирован R%s',
        'held': '\u00b7 значение удержано',
    },
    'en': {
        'chk': 'Show settled values only',
        'tip': ('Until the reading settles, the linked row keeps its previous value. '
                'Writing happens only after a stable plateau '
                '(5 samples, spread \u22640.5%, constant range)'),
        'settling': '\u00b7 settling\u2026',
        'settled': '\u00b7 settled',
        'locking': '\u00b7 locking\u2026',
        'locked': '\u00b7 locked R%s',
        'held': '\u00b7 value held',
    },
}


def _install_settled_only():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_rl3_installed', False):
        return
    import time as _t
    from PyQt5.QtCore import Qt, QSettings
    from PyQt5.QtWidgets import QCheckBox, QLayout

    WIN = 5
    TOL = 0.005
    NEW = 0.10

    def _tr3(self, k):
        lang = getattr(self, 'current_language', 'ru')
        return RL3_UI.get(lang, RL3_UI['ru']).get(k, k)

    def _st3(self):
        st = getattr(self, '_rl_state', None)
        if st is None:
            st = self._rl_state = {}
        for k, v in (('active', False), ('ok', False), ('tries', 0), ('t', 0.0),
                     ('row', None), ('win', []), ('rngs', []),
                     ('latched', None), ('allow', 0.0), ('locked_range', None)):
            st.setdefault(k, v)
        return st

    def _lock_on(self):
        return bool(getattr(self, '_rl_enabled', False))

    def _settled_on(self):
        return bool(getattr(self, '_rl_settled_only', False))

    def _lbl3(self, txt, col):
        lbl = getattr(self, '_rl_lbl', None)
        if lbl is not None and lbl.text() != txt:
            lbl.setText(txt)
            lbl.setStyleSheet('color: %s; font-weight: bold; padding: 0 4px;' % col)

    def _send3(self, cmd):
        drv = getattr(self, 'driver', None)
        if drv is not None and hasattr(drv, 'send_command'):
            try:
                drv.send_command(cmd)
                return True
            except Exception:
                return False
        return False

    def _tips3(self):
        on = bool(getattr(self, 'tooltips_enabled', False))
        lang = getattr(self, 'current_language', 'ru')
        rlui = globals().get('RANGELOCK_UI') or {}
        lock_tip = rlui.get(lang, rlui.get('ru', {})).get('tip', '')
        cb = getattr(self, '_rl_chk', None)
        if cb is not None:
            cb.setToolTip(lock_tip if on else '')
        cb2 = getattr(self, '_rl_settled_chk', None)
        if cb2 is not None:
            cb2.setToolTip(_tr3(self, 'tip') if on else '')

    def _find_layout(w):
        par = w.parentWidget()
        while par is not None:
            for lay in par.findChildren(QLayout):
                if lay.indexOf(w) >= 0 and hasattr(lay, 'insertWidget'):
                    return lay
            par = par.parentWidget()
        return None

    def _release3(self):
        st = _st3(self)
        if st['active']:
            _send3(self, 'auto')
        st['active'] = False
        st['ok'] = False
        st['tries'] = 0
        st['win'] = []
        st['rngs'] = []
        st['latched'] = None
        st['allow'] = 0.0
        st['locked_range'] = None
        st['row'] = None
        _lbl3(self, '', '#888888')

    def _on_settled(self, on):
        self._rl_settled_only = bool(on)
        QSettings('UT61E', 'UT61E_Logger').setValue('link_settled_only', bool(on))
        st = _st3(self)
        st['win'] = []
        st['rngs'] = []
        st['latched'] = None
        st['allow'] = 0.0
        if not on and not _lock_on(self):
            _release3(self)

    def _build3(self):
        anchor = getattr(self, '_rl_chk', None) or getattr(self, 'chk_link', None)
        if anchor is None:
            return
        lay = _find_layout(anchor)
        if lay is None:
            return
        cb = QCheckBox(_tr3(self, 'chk'), anchor.parentWidget())
        cb.setChecked(QSettings('UT61E', 'UT61E_Logger').value(
            'link_settled_only', False, type=bool))
        cb.toggled.connect(lambda v: _on_settled(self, v))
        i = lay.indexOf(anchor)
        lay.insertWidget(i + 1 if i >= 0 else lay.count(), cb)
        self._rl_settled_chk = cb
        self._rl_settled_only = cb.isChecked()
        _tips3(self)

    def _tick3(self):
        pass  # alpha.14: логика перенесена

    def _gate3(self):
        return True  # alpha.14: гейт перенесён

    orig_link = getattr(MW, '_update_linked_row', None)
    if orig_link is not None:
        def _update_linked_row(self, latest):
            try:
                if not _gate3(self):
                    return
            except Exception:
                pass
            return orig_link(self, latest)
        MW._update_linked_row = _update_linked_row

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        self._rl_settled_only = False
        try:
            _build3(self)
            t = getattr(self, 'chk_tooltips', None)
            if t is not None:
                t.stateChanged.connect(lambda _s: _tips3(self))
        except Exception:
            pass

    MW.__init__ = __init__

    orig_ui = getattr(MW, 'update_ui', None)
    if orig_ui is not None:
        def update_ui(self):
            r = orig_ui(self)
            try:
                _tick3(self)
            except Exception:
                pass
            return r
        MW.update_ui = update_ui

    orig_rt = getattr(MW, 'retranslate_ui', None)
    if orig_rt is not None:
        def retranslate_ui(self):
            r = orig_rt(self)
            try:
                cb = getattr(self, '_rl_settled_chk', None)
                if cb is not None:
                    cb.setText(_tr3(self, 'chk'))
                _tips3(self)
                _tick3(self)
            except Exception:
                pass
            return r
        MW.retranslate_ui = retranslate_ui

    MW._rl3_release = _release3
    MW._rl3_tips = _tips3
    MW._rl3_installed = True


_install_settled_only()


# ===== v3.12.0-alpha.14: предикат stable =====
RL4_UI = {
    'ru': {'settling': '\u00b7 стабилизация\u2026',
           'settled': '\u00b7 установившееся',
           'locking': '\u00b7 фиксация\u2026',
           'locked': '\u00b7 зафиксирован R%s',
           'held': '\u00b7 значение удержано',
           'nostable': '\u00b7 не стабилизируется'},
    'en': {'settling': '\u00b7 settling\u2026',
           'settled': '\u00b7 settled',
           'locking': '\u00b7 locking\u2026',
           'locked': '\u00b7 locked R%s',
           'held': '\u00b7 value held',
           'nostable': '\u00b7 not settling'},
}


def _install_stable_gate():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_rl4_installed', False):
        return
    import time as _t

    WIN = 5
    TOL = 0.005
    NEW = 0.10
    NOSTABLE_SEC = 8.0

    def _tr4(self, k):
        lang = getattr(self, 'current_language', 'ru')
        return RL4_UI.get(lang, RL4_UI['ru']).get(k, k)

    def _st4(self):
        st = getattr(self, '_rl_state', None)
        if st is None:
            st = self._rl_state = {}
        for k, v in (('active', False), ('ok', False), ('tries', 0), ('t', 0.0),
                     ('row', None), ('win', []), ('rngs', []), ('latched', None),
                     ('locked_range', None), ('stable', False), ('since', 0.0)):
            st.setdefault(k, v)
        return st

    def _lock4(self):
        return bool(getattr(self, '_rl_enabled', False))

    def _sett4(self):
        return bool(getattr(self, '_rl_settled_only', False))

    def _lbl4(self, txt, col):
        lbl = getattr(self, '_rl_lbl', None)
        if lbl is not None and lbl.text() != txt:
            lbl.setText(txt)
            lbl.setStyleSheet('color: %s; font-weight: bold; padding: 0 4px;' % col)

    def _send4(self, cmd):
        drv = getattr(self, 'driver', None)
        if drv is not None and hasattr(drv, 'send_command'):
            try:
                drv.send_command(cmd)
                return True
            except Exception:
                return False
        return False

    def _release4(self):
        st = _st4(self)
        if st['active']:
            _send4(self, 'auto')
        st['active'] = False
        st['ok'] = False
        st['tries'] = 0
        st['win'] = []
        st['rngs'] = []
        st['latched'] = None
        st['locked_range'] = None
        st['stable'] = False
        st['since'] = 0.0
        st['row'] = None
        _lbl4(self, '', '#888888')

    def _tick4(self):
        # alpha.15: окно по измерениям, а не по тикам UI
        MIN_SPAN = 1.0
        st = _st4(self)
        st.setdefault('last_m', None)
        st.setdefault('ts', [])
        drv = getattr(self, 'driver', None)
        row = getattr(self, 'linked_row', None)
        want = (drv is not None and (_lock4(self) or _sett4(self))
                and bool(getattr(self, 'link_enabled', False))
                and row is not None)
        if not want:
            if st['active'] or st['latched'] is not None or st['win'] or st['stable']:
                _release4(self)
            st['last_m'] = None
            st['ts'] = []
            st['stable'] = False
            return
        if st['row'] != row:
            _release4(self)
            st['row'] = row
            st['last_m'] = None
            st['ts'] = []
        ms = getattr(self, 'measurements', None) or []
        if not ms:
            return
        m = ms[-1]
        if m is st['last_m']:
            return                      # новых данных нет — состояние не меняем
        st['last_m'] = m
        now = _t.time()
        if getattr(m, 'is_overload', False):
            st['win'] = []
            st['rngs'] = []
            st['ts'] = []
            st['since'] = 0.0
            st['stable'] = False
            if st['latched'] is not None:
                _lbl4(self, _tr4(self, 'held'), '#3fb950')
            else:
                _lbl4(self, _tr4(self, 'settling'), '#ff9800')
            return
        try:
            v = float(m.value)
        except Exception:
            return
        if v != v:
            return
        st['win'].append(v)
        st['rngs'].append(getattr(m, 'range_char', None))
        st['ts'].append(now)
        if len(st['win']) > WIN:
            del st['win'][0]
            del st['rngs'][0]
            del st['ts'][0]
        if not st['since']:
            st['since'] = now
        span_t = (st['ts'][-1] - st['ts'][0]) if len(st['ts']) > 1 else 0.0
        if len(st['win']) < WIN or span_t < MIN_SPAN:
            st['stable'] = False
            _lbl4(self, _tr4(self, 'settling'), '#ff9800')
            return
        mean = sum(st['win']) / len(st['win'])
        spread = max(st['win']) - min(st['win'])
        if spread > max(abs(mean) * TOL, 1e-9) or len(set(st['rngs'])) != 1:
            st['stable'] = False
            if now - st['since'] > NOSTABLE_SEC:
                _lbl4(self, _tr4(self, 'nostable'), '#d29922')
            else:
                _lbl4(self, _tr4(self, 'settling'), '#ff9800')
            return
        st['since'] = 0.0
        st['stable'] = True
        if st['latched'] is None or \
                abs(mean - st['latched']) > max(abs(st['latched']) * NEW, 1e-9):
            st['latched'] = mean
        if _lock4(self):
            if not st['active']:
                if _send4(self, 'range'):
                    st['active'] = True
                    st['locked_range'] = st['rngs'][-1]
            st['ok'] = not bool(getattr(m, 'is_auto', True))
            if st['ok']:
                _lbl4(self, _tr4(self, 'locked') % (st['locked_range'] or '?'), '#3fb950')
            else:
                _lbl4(self, _tr4(self, 'locking'), '#ff9800')
        else:
            _lbl4(self, _tr4(self, 'settled'), '#3fb950')

    def _gate4(self):
        if not (_lock4(self) or _sett4(self)):
            return True
        return bool(_st4(self)['stable'])

    orig_link = getattr(MW, '_update_linked_row', None)
    if orig_link is not None:
        def _update_linked_row(self, latest):
            try:
                if not _gate4(self):
                    return
            except Exception:
                pass
            return orig_link(self, latest)
        MW._update_linked_row = _update_linked_row

    orig_ui = getattr(MW, 'update_ui', None)
    if orig_ui is not None:
        def update_ui(self):
            try:
                _tick4(self)      # ДО базового метода: гейт видит свежее состояние
            except Exception:
                pass
            return orig_ui(self)
        MW.update_ui = update_ui

    orig_tc = getattr(MW, 'toggle_connection', None)
    if orig_tc is not None:
        def toggle_connection(self):
            try:
                if getattr(self, 'driver', None) is not None and _st4(self)['active']:
                    _release4(self)
                    _t.sleep(0.45)
            except Exception:
                pass
            return orig_tc(self)
        MW.toggle_connection = toggle_connection

    orig_close = getattr(MW, 'closeEvent', None)

    def closeEvent(self, event):
        try:
            if getattr(self, 'driver', None) is not None and _st4(self)['active']:
                _release4(self)
                _t.sleep(0.45)
        except Exception:
            pass
        if orig_close is not None:
            return orig_close(self, event)
        event.accept()

    MW.closeEvent = closeEvent

    orig_rt = getattr(MW, 'retranslate_ui', None)
    if orig_rt is not None:
        def retranslate_ui(self):
            r = orig_rt(self)
            try:
                _tick4(self)
            except Exception:
                pass
            return r
        MW.retranslate_ui = retranslate_ui

    MW._rl4_tick = _tick4
    MW._rl4_gate = _gate4
    MW._rl4_release = _release4
    MW._rl4_installed = True


_install_stable_gate()


# ===== v3.12.0-alpha.16: Min/Max в единицах показания =====
def _install_minmax_units():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_mm_units_installed', False):
        return
    import time as _t

    PREFIX = {'k': 1e3, 'M': 1e6, 'm': 1e-3, 'u': 1e-6,
              '\u00b5': 1e-6, '\u03bc': 1e-6, 'n': 1e-9}

    def _factor(u):
        s = (u or '').strip()
        return PREFIX.get(s[0], 1.0) if len(s) > 1 else 1.0

    def _num(t):
        try:
            return float(str(t).strip().replace(',', '.'))
        except (TypeError, ValueError):
            return None

    def _rng(m):
        try:
            return m._data.get('range')
        except Exception:
            return getattr(m, 'range_char', None)

    # --- 1. автозапись: делим на множитель приставки ---
    orig_add = getattr(MW, 'add_record_auto', None)
    if orig_add is not None:
        def add_record_auto(self, value, unit, min_v, max_v):
            f = _factor(unit)
            if f != 1.0:
                if isinstance(min_v, (int, float)):
                    min_v = min_v / f
                if isinstance(max_v, (int, float)):
                    max_v = max_v / f
            return orig_add(self, value, unit, min_v, max_v)
        MW.add_record_auto = add_record_auto

    # --- 2. обновление Min/Max активной записи ---
    orig_mm = getattr(MW, 'update_active_record_minmax', None)
    if orig_mm is not None:
        def update_active_record_minmax(self, min_v, max_v):
            idx = getattr(self, 'active_record_index', None)
            recs = getattr(self, 'table_records', None) or []
            if idx is not None and idx < len(recs):
                f = _factor(recs[idx].get('unit'))
                if f != 1.0:
                    if isinstance(min_v, (int, float)):
                        min_v = min_v / f
                    if isinstance(max_v, (int, float)):
                        max_v = max_v / f
            return orig_mm(self, min_v, max_v)
        MW.update_active_record_minmax = update_active_record_minmax

    # --- 3. смена диапазона -> окно сегмента заново ---
    orig_auto = getattr(MW, 'process_auto_record', None)
    if orig_auto is not None:
        def process_auto_record(self, m):
            try:
                r = _rng(m)
                prev = getattr(self, '_mm_range', None)
                self._mm_range = r
                linked = (getattr(self, 'link_enabled', False)
                          and getattr(self, 'linked_row', None) is not None)
                if (prev is not None and r != prev and not linked
                        and not getattr(m, 'is_overload', False)):
                    v = _num(getattr(m, 'value', None))
                    if v is not None and v == v:
                        self.segment_values = [v]
                        self.stabilization_start = _t.time()
            except Exception:
                pass
            return orig_auto(self, m)
        MW.process_auto_record = process_auto_record

    # --- 4. привязка: смена единиц -> Min/Max заново ---
    orig_link = getattr(MW, '_update_linked_row', None)
    if orig_link is not None:
        def _update_linked_row(self, latest):
            row = getattr(self, 'linked_row', None)
            recs = getattr(self, 'table_records', None) or []
            prev = recs[row].get('unit') if (row is not None and row < len(recs)) else None
            r = orig_link(self, latest)
            try:
                if row is not None and row < len(recs):
                    rec = recs[row]
                    if prev is not None and rec.get('unit') != prev:
                        v = _num(rec.get('value'))
                        rec['min'] = v
                        rec['max'] = v
                        tbl = self.table
                        blocked = tbl.signalsBlocked()
                        tbl.blockSignals(True)
                        try:
                            for c, k in ((getattr(self, 'COL_MIN', 3), 'min'),
                                         (getattr(self, 'COL_MAX', 4), 'max')):
                                it = tbl.item(row, c)
                                if it is not None:
                                    it.setText('' if v is None else '%.4f' % v)
                        finally:
                            tbl.blockSignals(blocked)
            except Exception:
                pass
            return r
        MW._update_linked_row = _update_linked_row

    MW._mm_units_installed = True


_install_minmax_units()


# ===== v3.12.0-alpha.18: вид — плотная таблица, размер дисплея, сброс =====
L18_UI = {
    'ru': {'menu': 'Вид', 'dense': 'Плотная таблица',
           'font': 'Размер дисплея', 'reset': 'Сбросить вид'},
    'en': {'menu': 'View', 'dense': 'Dense table',
           'font': 'Display size', 'reset': 'Reset layout'},
}


def _install_layout_slim():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_layout_slim_installed', False):
        return
    from PyQt5.QtCore import QSettings, QTimer
    from PyQt5.QtGui import QFont
    from PyQt5.QtWidgets import QActionGroup, QHeaderView

    SET = lambda: QSettings('UT61E', 'UT61E_Logger')

    def _tr(self, k):
        lang = getattr(self, 'current_language', 'ru')
        return L18_UI.get(lang, L18_UI['ru']).get(k, k)

    def _st(self):
        st = getattr(self, '_lay18', None)
        if st is None:
            st = self._lay18 = {'dense': False, 'pt': 72, 'font_acts': []}
        return st

    def _dense(self, on):
        st = _st(self)
        st['dense'] = bool(on)
        SET().setValue('layout_dense', bool(on))
        tbl = getattr(self, 'table', None)
        if tbl is None:
            return
        if not hasattr(tbl, '_lay_base_qss'):
            tbl._lay_base_qss = tbl.styleSheet() or ''
        extra = ("\nQTableWidget::item { padding: 1px 4px; }" if on
                 else "\nQTableWidget::item { padding: 4px; }")
        tbl.setStyleSheet(tbl._lay_base_qss + extra)
        size = int(getattr(self, '_tbl_font_size', 10))
        h = size + (7 if on else 15)
        vh = tbl.verticalHeader()
        vh.setSectionResizeMode(QHeaderView.Fixed)
        vh.setDefaultSectionSize(h)
        for r in range(tbl.rowCount()):
            tbl.setRowHeight(r, h)
        a = getattr(self, '_lay18_a_dense', None)
        if a is not None:
            a.setChecked(bool(on))

    def _font(self, pt):
        pt = int(pt)
        st = _st(self)
        st['pt'] = pt
        SET().setValue('layout_value_pt', pt)
        lbl = getattr(self, 'value_label', None)
        if lbl is not None:
            lbl.setFont(QFont('Consolas', pt, QFont.Bold))
        for a, v in st.get('font_acts', []):
            a.setChecked(v == pt)

    def _reset(self):
        _dense(self, False)
        _font(self, 72)
        s = SET()
        for k in ('layout_collapsed_display', 'layout_collapsed_stats',
                  'layout_collapsed_auto', 'layout_collapsed_export',
                  'layout_compact', 'layout_sb_stats', 'layout_anim'):
            s.remove(k)
        _menu_sync(self)

    def _menu_sync(self):
        st = _st(self)
        a = getattr(self, '_lay18_a_dense', None)
        if a is not None:
            a.setChecked(bool(st['dense']))
        for act, v in st.get('font_acts', []):
            act.setChecked(v == st['pt'])

    def _menu(self):
        if getattr(self, '_lay18_menu_added', False):
            return
        btn = getattr(self, '_fl_more', None)
        m = btn.menu() if btn is not None else None
        if m is None:
            return
        st = _st(self)
        m.addSeparator()
        sub = m.addMenu(_tr(self, 'menu'))
        self._lay18_menu = sub
        a_d = sub.addAction(_tr(self, 'dense'))
        a_d.setCheckable(True)
        a_d.setShortcut('Ctrl+D')
        a_d.triggered.connect(lambda v: _dense(self, v))
        self._lay18_a_dense = a_d
        fsub = sub.addMenu(_tr(self, 'font'))
        self._lay18_fmenu = fsub
        grp = QActionGroup(self)
        st['font_acts'] = []
        for pt in (40, 56, 72, 88):
            a = fsub.addAction('%d pt' % pt)
            a.setCheckable(True)
            a.setChecked(pt == st['pt'])
            a.triggered.connect(lambda _c, v=pt: _font(self, v))
            grp.addAction(a)
            st['font_acts'].append((a, pt))
        sub.addSeparator()
        a_r = sub.addAction(_tr(self, 'reset'))
        a_r.triggered.connect(lambda: _reset(self))
        self._lay18_a_reset = a_r
        self._lay18_menu_added = True
        _menu_sync(self)

    def _retranslate(self):
        sub = getattr(self, '_lay18_menu', None)
        if sub is not None:
            sub.setTitle(_tr(self, 'menu'))
        a = getattr(self, '_lay18_a_dense', None)
        if a is not None:
            a.setText(_tr(self, 'dense'))
        fm = getattr(self, '_lay18_fmenu', None)
        if fm is not None:
            fm.setTitle(_tr(self, 'font'))
        ar = getattr(self, '_lay18_a_reset', None)
        if ar is not None:
            ar.setText(_tr(self, 'reset'))

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        st = _st(self)
        s = SET()
        st['dense'] = s.value('layout_dense', False, type=bool)
        st['pt'] = int(s.value('layout_value_pt', 72))
        try:
            _dense(self, st['dense'])
            _font(self, st['pt'])
            _menu(self)
            QTimer.singleShot(0, lambda: _menu(self))
        except Exception:
            pass

    MW.__init__ = __init__

    orig_rt = getattr(MW, 'retranslate_ui', None)
    if orig_rt is not None:
        def retranslate_ui(self):
            r = orig_rt(self)
            try:
                _retranslate(self)
            except Exception:
                pass
            return r
        MW.retranslate_ui = retranslate_ui

    orig_refresh = getattr(MW, 'refresh_table', None)
    if orig_refresh is not None:
        def refresh_table(self, *a, **kw):
            r = orig_refresh(self, *a, **kw)
            try:
                if _st(self)['dense']:
                    _dense(self, True)
            except Exception:
                pass
            return r
        MW.refresh_table = refresh_table

    MW._lay18_dense = _dense
    MW._lay18_font = _font
    MW._lay18_reset = _reset
    MW._layout_slim_installed = True


_install_layout_slim()


# ===== v3.12.0-alpha.21: выравнивание меню =====
def _install_menu_marks():
    MW = globals().get('MainWindow')
    if MW is None or getattr(MW, '_menu_marks_installed', False):
        return
    import re as _re
    from PyQt5.QtCore import QTimer
    from PyQt5.QtGui import QIcon
    from PyQt5.QtWidgets import QMenu

    STRIP = _re.compile(r'[\s\u2610\u2611\u25cb\u25cf]+$')

    def _refresh(self):
        for a, get, kind in getattr(self, '_mk_items', []):
            try:
                base = STRIP.sub('', a.text() or '').rstrip()
                on = bool(get(self))
                if kind == 'radio':
                    mark = '\u25cf' if on else '\u25cb'
                else:
                    mark = '\u2611' if on else '\u2610'
                txt = base + '   ' + mark
                if a.text() != txt:
                    a.setText(txt)
            except Exception:
                pass

    def _walk(self, menu, seen=None):
        if menu is None:
            return
        seen = set() if seen is None else seen
        if id(menu) in seen:
            return
        seen.add(id(menu))
        blank = QIcon()
        for a in menu.actions():
            if a.isSeparator():
                continue
            if not a.icon().isNull():
                a.setIcon(blank)
            if not a.property('_mk_hooked'):
                a.setProperty('_mk_hooked', True)
                a.triggered.connect(
                    lambda _c=False: QTimer.singleShot(0, lambda: _refresh(self)))
            sub = a.menu()
            if sub is not None:
                _walk(self, sub, seen)
        if not menu.property('_mk_hooked'):
            menu.setProperty('_mk_hooked', True)
            menu.aboutToShow.connect(lambda: _refresh(self))

    def _install(self):
        items = []
        st = lambda s: getattr(s, '_lay18', {}) or {}

        a = getattr(self, '_lay18_a_dense', None)
        if a is not None:
            try:
                a.triggered.disconnect()
            except Exception:
                pass
            a.setCheckable(False)
            a.setIcon(QIcon())
            a.triggered.connect(
                lambda _c=False: self._lay18_dense(not bool(st(self).get('dense'))))
            items.append((a, lambda s: bool(st(s).get('dense')), 'check'))

        d = getattr(self, '_dev_menu_action', None)
        if d is not None:
            d.setCheckable(False)
            d.setIcon(QIcon())
            items.append((d, lambda s: bool(getattr(s, '_dev_enabled', False)), 'check'))

        for act, pt in st(self).get('font_acts', []):
            act.setCheckable(False)
            act.setIcon(QIcon())
            items.append((act,
                          lambda s, v=pt: int(st(s).get('pt', 72)) == v, 'radio'))

        self._mk_items = items
        btn = getattr(self, '_fl_more', None)
        root = btn.menu() if btn is not None else None
        if root is not None:
            root.setStyleSheet('')      # оформление берётся из fluent-скина
            _walk(self, root)
        _refresh(self)

    orig_init = MW.__init__

    def __init__(self, *a, **kw):
        orig_init(self, *a, **kw)
        try:
            _install(self)
            QTimer.singleShot(0, lambda: _install(self))
            QTimer.singleShot(400, lambda: _install(self))
        except Exception:
            pass

    MW.__init__ = __init__

    for _name in ('retranslate_ui', 'apply_theme'):
        _orig = getattr(MW, _name, None)
        if _orig is None:
            continue

        def _wrap(orig):
            def wrapper(self, *a, **kw):
                r = orig(self, *a, **kw)
                try:
                    QTimer.singleShot(0, lambda: _refresh(self))
                except Exception:
                    pass
                return r
            return wrapper

        setattr(MW, _name, _wrap(_orig))

    MW._mk_refresh = _refresh
    MW._menu_marks_installed = True


_install_menu_marks()
