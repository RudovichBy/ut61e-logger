# -*- coding: utf-8 -*-
"""
Генератор PDF-документации для UNI-T UT61E+ Data Logger
Версия на русском языке
"""
import os
import warnings
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
import numpy as np
from fpdf import FPDF, XPos, YPos

# Отключаем предупреждения
warnings.filterwarnings('ignore', category=UserWarning)

# ===================== Настройки =====================
OUTPUT_PDF = "UT61E_Plus_Logger_Documentation_RU.pdf"
IMAGES_DIR = "_pdf_images"

# Поиск шрифта с поддержкой кириллицы
FONT_PATHS = [
    "C:/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "C:/Windows/Fonts/dejavu.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]

def find_font():
    for p in FONT_PATHS:
        if os.path.exists(p):
            return p
    return None

# Настройка matplotlib для кириллицы
def setup_matplotlib_font():
    """Настраивает шрифт matplotlib для поддержки кириллицы"""
    font_candidates = ['Arial', 'DejaVu Sans', 'Segoe UI', 'Helvetica']
    available = [f.name for f in fm.fontManager.ttflist]
    for font_name in font_candidates:
        if font_name in available:
            plt.rcParams['font.family'] = font_name
            plt.rcParams['axes.unicode_minus'] = False
            print(f"matplotlib использует шрифт: {font_name}")
            return font_name
    print("Предупреждение: не найден шрифт с поддержкой кириллицы для matplotlib")
    return None

# ===================== Генерация изображений =====================
os.makedirs(IMAGES_DIR, exist_ok=True)
setup_matplotlib_font()

def generate_main_window_image():
    """Схема главного окна программы"""
    fig, ax = plt.subplots(figsize=(10, 7))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    ax.set_facecolor('#f0f0f0')
    fig.patch.set_facecolor('#f0f0f0')

    # Заголовок окна
    ax.add_patch(plt.Rectangle((2, 92), 96, 6, facecolor='#34495e', edgecolor='black'))
    ax.text(50, 95, 'UNI-T UT61E+ Логгер данных                              [RU / EN]',
            ha='center', va='center', color='white', fontsize=10, weight='bold')

    # Панель статуса
    ax.add_patch(plt.Rectangle((2, 85), 96, 6, facecolor='#ecf0f1', edgecolor='black'))
    ax.add_patch(plt.Circle((6, 88), 1, facecolor='#27ae60', edgecolor='black'))
    ax.text(9, 88, 'Подключено (WCH HID)', ha='left', va='center', fontsize=9, color='green', weight='bold')
    ax.add_patch(plt.Rectangle((60, 86), 12, 4, facecolor='#3498db', edgecolor='black'))
    ax.text(66, 88, 'Отключить', ha='center', va='center', fontsize=8, color='white')
    ax.add_patch(plt.Rectangle((74, 86), 10, 4, facecolor='#e74c3c', edgecolor='black'))
    ax.text(79, 88, 'Запись', ha='center', va='center', fontsize=8, color='white')
    ax.add_patch(plt.Rectangle((86, 86), 10, 4, facecolor='#95a5a6', edgecolor='black'))
    ax.text(91, 88, 'Очистить', ha='center', va='center', fontsize=8, color='white')

    # Большой дисплей
    ax.add_patch(plt.Rectangle((2, 65), 96, 18, facecolor='white', edgecolor='black', linewidth=2))
    ax.text(50, 76, '12.345', ha='center', va='center', fontsize=36, weight='bold', color='#00aa00')
    ax.text(50, 69, 'Режим: DCV  |  Ед.изм: V', ha='center', va='center', fontsize=10)

    # Статистика
    ax.add_patch(plt.Rectangle((2, 60), 96, 4, facecolor='#ecf0f1', edgecolor='black'))
    ax.text(50, 62, 'Мин: 10.234 V  |  Макс: 14.567 V  |  Среднее: 12.456 V  |  Точек: 1234',
            ha='center', va='center', fontsize=8)

    # Вкладки
    ax.add_patch(plt.Rectangle((2, 55), 48, 4, facecolor='#3498db', edgecolor='black'))
    ax.text(26, 57, '[ График ]', ha='center', va='center', fontsize=9, color='white', weight='bold')
    ax.add_patch(plt.Rectangle((50, 55), 48, 4, facecolor='#bdc3c7', edgecolor='black'))
    ax.text(74, 57, '[ Таблица записей ]', ha='center', va='center', fontsize=9)

    # Область графика
    ax.add_patch(plt.Rectangle((2, 5), 96, 49, facecolor='#1e1e1e', edgecolor='black', linewidth=2))
    ax.text(50, 30, 'График в реальном времени', ha='center', va='center',
            fontsize=12, color='white', style='italic')

    # Подписи
    ax.annotate('1. Строка статуса', xy=(2, 92), xytext=(-15, 95),
                fontsize=8, arrowprops=dict(arrowstyle='->', color='red'))
    ax.annotate('2. Большой дисплей', xy=(2, 76), xytext=(-15, 76),
                fontsize=8, arrowprops=dict(arrowstyle='->', color='red'))
    ax.annotate('3. Статистика', xy=(2, 62), xytext=(-15, 62),
                fontsize=8, arrowprops=dict(arrowstyle='->', color='red'))
    ax.annotate('4. Переключатель вкладок', xy=(2, 57), xytext=(-15, 57),
                fontsize=8, arrowprops=dict(arrowstyle='->', color='red'))
    ax.annotate('5. Область контента', xy=(2, 30), xytext=(-15, 30),
                fontsize=8, arrowprops=dict(arrowstyle='->', color='red'))

    plt.tight_layout()
    path = os.path.join(IMAGES_DIR, 'main_window.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path

def generate_graph_tab_image():
    """Демонстрационный график"""
    fig, ax = plt.subplots(figsize=(10, 4))
    t = np.linspace(0, 60, 180)
    signal = 12 + 2 * np.sin(t * 0.3) + 0.3 * np.random.randn(len(t))

    ax.plot(t, signal, color='#00ff00', linewidth=2)
    ax.axhline(y=signal.min(), color='#ff4444', linestyle='--', label=f'Мин: {signal.min():.2f} V')
    ax.axhline(y=signal.max(), color='#4444ff', linestyle='--', label=f'Макс: {signal.max():.2f} V')
    ax.axhline(y=signal.mean(), color='#ffff00', linestyle='--', label=f'Среднее: {signal.mean():.2f} V')

    ax.set_xlabel('Время, с', fontsize=10)
    ax.set_ylabel('Значение, V', fontsize=10)
    ax.set_title('График в реальном времени', fontsize=12, weight='bold')
    ax.grid(True, alpha=0.3)
    ax.legend(loc='upper right')
    ax.set_facecolor('#1e1e1e')
    fig.patch.set_facecolor('#1e1e1e')
    ax.tick_params(colors='white')
    ax.xaxis.label.set_color('white')
    ax.yaxis.label.set_color('white')
    ax.title.set_color('white')
    for spine in ax.spines.values():
        spine.set_edgecolor('white')

    plt.tight_layout()
    path = os.path.join(IMAGES_DIR, 'graph_tab.png')
    plt.savefig(path, dpi=150, bbox_inches='tight', facecolor='#1e1e1e')
    plt.close()
    return path

def generate_table_image():
    """Схема таблицы записей"""
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Панель настроек
    ax.add_patch(plt.Rectangle((2, 85), 96, 13, facecolor='#ecf0f1', edgecolor='black'))
    ax.text(5, 95, 'Настройки автозаписи:', fontsize=9, weight='bold')
    ax.text(5, 91, '[x] Автозапись при касании щупом   Задержка: [0.5] сек', fontsize=8)
    ax.text(5, 87, '[ ] Автозапись OL (длительный обрыв)   Длительность: [1.0] сек', fontsize=8)

    # Кнопки управления
    ax.add_patch(plt.Rectangle((2, 78), 96, 6, facecolor='white', edgecolor='black'))
    ax.add_patch(plt.Rectangle((3, 79), 18, 4, facecolor='#27ae60', edgecolor='black'))
    ax.text(12, 81, '[+] Записать текущее', ha='center', va='center', fontsize=7, color='white')
    ax.add_patch(plt.Rectangle((22, 79), 14, 4, facecolor='#e74c3c', edgecolor='black'))
    ax.text(29, 81, '[!] Записать OL', ha='center', va='center', fontsize=7, color='white')
    ax.add_patch(plt.Rectangle((37, 79), 14, 4, facecolor='#95a5a6', edgecolor='black'))
    ax.text(44, 81, '[x] Удалить', ha='center', va='center', fontsize=7, color='white')
    ax.add_patch(plt.Rectangle((52, 79), 14, 4, facecolor='#95a5a6', edgecolor='black'))
    ax.text(59, 81, '[c] Очистить', ha='center', va='center', fontsize=7, color='white')

    # Чекбоксы колонок
    ax.text(5, 75, 'Показать колонки:  [x] №   [x] Показание   [x] Единица   [ ] Мин   [ ] Макс   [ ] Комментарий',
            fontsize=8)

    # Таблица
    headers = ['№', 'Показание', 'Единица', 'Мин', 'Макс', 'Комментарий']
    col_x = [5, 12, 28, 42, 56, 70]
    col_w = [6, 15, 13, 13, 13, 25]

    for x, w, h in zip(col_x, col_w, headers):
        ax.add_patch(plt.Rectangle((x, 65), w, 5, facecolor='#3498db', edgecolor='black'))
        ax.text(x + w/2, 67.5, h, ha='center', va='center', fontsize=8, color='white', weight='bold')

    data = [
        ['1', '12.345', 'V', '10.234', '14.567', 'Батарея AAA'],
        ['2', '13.456', 'V', '11.345', '15.678', ''],
        ['3', '11.234', 'V', '9.123', '13.345', 'Точка 1'],
        ['4', '14.567', 'V', '12.456', '16.678', ''],
        ['5', 'OL', 'Ом', '', '', 'Обрыв цепи'],
    ]
    for i, row in enumerate(data):
        y = 60 - i * 5
        bg = '#ffffff' if i % 2 == 0 else '#f9f9f9'
        for x, w, val in zip(col_x, col_w, row):
            ax.add_patch(plt.Rectangle((x, y), w, 5, facecolor=bg, edgecolor='black'))
            color = '#e74c3c' if val == 'OL' else 'black'
            ax.text(x + w/2, y + 2.5, val, ha='center', va='center', fontsize=8, color=color)

    # Кнопки экспорта
    ax.add_patch(plt.Rectangle((2, 5), 96, 10, facecolor='#ecf0f1', edgecolor='black'))
    ax.text(5, 12, 'Экспорт данных:', fontsize=9, weight='bold')
    ax.add_patch(plt.Rectangle((5, 6), 20, 4, facecolor='#3498db', edgecolor='black'))
    ax.text(15, 8, 'Сохранить CSV', ha='center', va='center', fontsize=8, color='white')
    ax.add_patch(plt.Rectangle((27, 6), 25, 4, facecolor='#27ae60', edgecolor='black'))
    ax.text(39.5, 8, 'Сохранить Excel (XLSX)', ha='center', va='center', fontsize=8, color='white')

    plt.tight_layout()
    path = os.path.join(IMAGES_DIR, 'table_tab.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path

def generate_autorecord_flowchart():
    """Блок-схема автозаписи"""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    def draw_box(x, y, w, h, text, color='#3498db'):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=color, edgecolor='black', linewidth=1.5))
        ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=8, color='white', weight='bold')

    def draw_diamond(x, y, w, h, text, color='#f39c12'):
        diamond = plt.Polygon([(x+w/2, y+h), (x+w, y+h/2), (x+w/2, y), (x, y+h/2)],
                              facecolor=color, edgecolor='black', linewidth=1.5)
        ax.add_patch(diamond)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=7, color='white', weight='bold')

    def arrow(x1, y1, x2, y2, label=''):
        ax.annotate('', xy=(x2, y2), xytext=(x1, y1),
                    arrowprops=dict(arrowstyle='->', color='black', lw=1.5))
        if label:
            ax.text((x1+x2)/2, (y1+y2)/2 + 1, label, ha='center', fontsize=7, style='italic')

    draw_box(5, 80, 25, 8, 'Ожидание\n(OL на дисплее)', '#95a5a6')
    draw_diamond(40, 78, 20, 12, 'Щуп\nприложен?\n(OL -> значение)', '#f39c12')
    draw_box(70, 80, 25, 8, 'Стабилизация\n(0.5 сек)', '#e67e22')
    draw_diamond(70, 55, 25, 12, 'Значение\nстабильно?', '#f39c12')
    draw_box(35, 35, 30, 10, 'Запись в таблицу\n(значение + Мин/Макс)', '#27ae60')
    draw_box(5, 35, 25, 10, 'OL записан\n(если включено)', '#e74c3c')
    draw_diamond(40, 10, 20, 12, 'Щуп\nубран?', '#f39c12')

    arrow(30, 84, 40, 84)
    arrow(60, 84, 70, 84, 'Да')
    arrow(40, 78, 17, 45, 'Нет')
    arrow(82, 80, 82, 67)
    arrow(70, 55, 50, 45, 'Да')
    arrow(70, 55, 17, 45, 'Нет')
    arrow(35, 35, 50, 22)
    arrow(40, 10, 17, 45, 'Да')
    arrow(60, 16, 82, 22, 'Нет ->\nожидание')
    arrow(17, 35, 17, 80)

    plt.tight_layout()
    path = os.path.join(IMAGES_DIR, 'autorecord_flow.png')
    plt.savefig(path, dpi=150, bbox_inches='tight')
    plt.close()
    return path

print("Генерация изображений...")
img_main = generate_main_window_image()
img_graph = generate_graph_tab_image()
img_table = generate_table_image()
img_flow = generate_autorecord_flowchart()
print("Изображения готовы")

# ===================== Генерация PDF =====================
print("Генерация PDF-документа...")

class PDF(FPDF):
    def __init__(self, font_path):
        super().__init__()
        self.font_path = font_path
        self.set_auto_page_break(auto=True, margin=15)

    def header(self):
        if self.page_no() > 1:
            self.set_font('MainFont', 'B', 10)
            self.set_text_color(52, 73, 94)
            self.cell(0, 8, 'UNI-T UT61E+ Data Logger - Документация',
                      new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
            self.line(10, 15, 200, 15)
            self.ln(3)

    def footer(self):
        self.set_y(-15)
        self.set_font('MainFont', 'I', 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f'Страница {self.page_no()}/{{nb}}',
                  new_x=XPos.RIGHT, new_y=YPos.TOP, align='C')

    def chapter_title(self, title, num=None):
        self.set_font('MainFont', 'B', 16)
        self.set_text_color(41, 128, 185)
        prefix = f'{num}. ' if num else ''
        self.cell(0, 12, f'{prefix}{title}',
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='L')
        self.set_draw_color(41, 128, 185)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(4)

    def section_title(self, title):
        self.set_font('MainFont', 'B', 12)
        self.set_text_color(44, 62, 80)
        self.cell(0, 8, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='L')
        self.ln(1)

    def body_text(self, text):
        self.set_font('MainFont', '', 10)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 5, text)
        self.ln(2)

    def bullet(self, text, indent=10):
        """Маркированный список"""
        self.set_font('MainFont', '', 10)
        self.set_text_color(0, 0, 0)
        x_start = self.get_x()
        y_start = self.get_y()
        self.set_x(x_start + indent)
        self.cell(4, 5, '-')
        text_x = self.get_x()
        text_w = self.w - self.r_margin - text_x
        self.set_xy(text_x, y_start)
        self.multi_cell(text_w, 5, text)
        self.set_x(x_start)

    def add_image_centered(self, path, width=180):
        if self.get_y() > 150:
            self.add_page()
        x = (self.w - width) / 2
        self.image(path, x=x, w=width)
        self.ln(4)

    def info_box(self, title, text, color=(241, 196, 15)):
        self.set_fill_color(*color)
        self.set_draw_color(0, 0, 0)
        self.set_font('MainFont', 'B', 10)
        self.set_text_color(0, 0, 0)
        self.cell(0, 7, f'  {title}', border=1,
                  new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='L', fill=True)
        self.set_font('MainFont', '', 9)
        self.multi_cell(0, 5, f'  {text}', border=1, align='L', fill=True)
        self.ln(3)


# Инициализация PDF
font_path = find_font()
if not font_path:
    raise SystemExit("TTF-шрифт не найден. Установите Arial или DejaVu.")

print(f"Используется шрифт: {font_path}")

pdf = PDF(font_path)
pdf.alias_nb_pages()
pdf.add_font('MainFont', '', font_path)
pdf.add_font('MainFont', 'B', font_path)
pdf.add_font('MainFont', 'I', font_path)

# ===================== Титульная страница =====================
pdf.add_page()
pdf.ln(40)
pdf.set_font('MainFont', 'B', 28)
pdf.set_text_color(41, 128, 185)
pdf.cell(0, 15, 'UNI-T UT61E+', new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
pdf.cell(0, 15, 'Data Logger', new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')

pdf.ln(10)
pdf.set_font('MainFont', '', 14)
pdf.set_text_color(44, 62, 80)
pdf.cell(0, 10, 'Документация пользователя', new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
pdf.cell(0, 10, 'Версия 2.0', new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')

pdf.ln(20)
pdf.set_draw_color(41, 128, 185)
pdf.line(50, pdf.get_y(), 160, pdf.get_y())
pdf.ln(10)

pdf.set_font('MainFont', '', 11)
pdf.cell(0, 8, 'Приложение для сбора, анализа и экспорта данных',
         new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
pdf.cell(0, 8, 'с цифрового мультиметра UNI-T UT61E+',
         new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')

pdf.ln(20)
pdf.set_font('MainFont', 'I', 10)
pdf.set_text_color(128, 128, 128)
pdf.cell(0, 7, 'Дата: Декабрь 2026', new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')
pdf.cell(0, 7, 'Поддерживаемые адаптеры: WCH (CH9329), Silicon Labs CP2110',
         new_x=XPos.LMARGIN, new_y=YPos.NEXT, align='C')

# ===================== Содержание =====================
pdf.add_page()
pdf.chapter_title('Содержание')
pdf.set_font('MainFont', '', 11)
toc = [
    '1. О программе',
    '2. Системные требования и установка',
    '3. Подключение мультиметра',
    '4. Обзор интерфейса',
    '5. Вкладка "График"',
    '6. Вкладка "Таблица записей"',
    '7. Функция автозаписи',
    '8. Запись OL-значений',
    '9. Экспорт данных',
    '10. Примеры использования',
    '11. Решение проблем',
]
for item in toc:
    pdf.cell(0, 7, item, new_x=XPos.LMARGIN, new_y=YPos.NEXT)

# ===================== 1. О программе =====================
pdf.add_page()
pdf.chapter_title('О программе', 1)
pdf.body_text(
    'UNI-T UT61E+ Data Logger — это десктопное приложение для работы с цифровым мультиметром '
    'UNI-T UT61E+ через USB-адаптер. Программа обеспечивает приём данных в реальном времени, '
    'визуализацию измерений в виде графика, ведение таблицы записей с автоматической фиксацией '
    'показаний и экспорт результатов в форматы CSV и Excel (XLSX).'
)

pdf.section_title('Ключевые возможности')
features = [
    'Поддержка двух типов USB-адаптеров: WCH (CH9329) и Silicon Labs CP2110',
    'Автоматическое определение типа подключённого адаптера',
    'График измерений в реальном времени с отображением мин/макс/среднего',
    'Таблица записей с настраиваемыми колонками',
    'Автозапись при касании щупом (переход OL -> значение)',
    'Ручная и автоматическая запись OL-значений',
    'Экспорт в CSV и XLSX с форматированием',
    'Двуязычный интерфейс (русский/английский)',
    'Статистика измерений: мин, макс, среднее, количество точек',
]
for f in features:
    pdf.bullet(f)

pdf.ln(3)
pdf.info_box('Примечание',
             'Программа работает только с мультиметром UNI-T UT61E+. '
             'Другие модели серии UT61 (A, B, C, D) имеют другой протокол.')

# ===================== 2. Системные требования =====================
pdf.add_page()
pdf.chapter_title('Системные требования и установка', 2)

pdf.section_title('Системные требования')
reqs = [
    'Операционная система: Windows 10/11 (64-bit), Linux, macOS',
    'Python 3.9 - 3.12',
    'Свободный USB-порт',
    'Мультиметр UNI-T UT61E+ с USB-адаптером',
]
for r in reqs:
    pdf.bullet(r)

pdf.ln(2)
pdf.section_title('Установка')
pdf.body_text('1. Установите Python с сайта python.org (отметьте галочку "Add Python to PATH")')
pdf.body_text('2. Распакуйте архив с программой в любую папку')
pdf.body_text('3. Откройте командную строку в папке программы')
pdf.body_text('4. Создайте виртуальное окружение:')
pdf.set_font('MainFont', '', 9)
pdf.set_fill_color(240, 240, 240)
pdf.multi_cell(0, 5, '    python -m venv venv\n    venv\\Scripts\\activate', border=1, fill=True)
pdf.ln(2)
pdf.body_text('5. Установите зависимости:')
pdf.set_font('MainFont', '', 9)
pdf.multi_cell(0, 5, '    pip install -r requirements.txt', border=1, fill=True)
pdf.ln(2)
pdf.body_text('6. Запустите программу:')
pdf.set_font('MainFont', '', 9)
pdf.multi_cell(0, 5, '    python main.py', border=1, fill=True)

pdf.ln(3)
pdf.section_title('Список зависимостей')
deps = [
    'PyQt5 - графический интерфейс',
    'pyqtgraph - высокопроизводительные графики',
    'numpy - математические операции',
    'hidapi - работа с HID-устройствами',
    'openpyxl - экспорт в Excel',
]
for d in deps:
    pdf.bullet(d)

# ===================== 3. Подключение =====================
pdf.add_page()
pdf.chapter_title('Подключение мультиметра', 3)

pdf.section_title('Подготовка мультиметра')
steps = [
    'Включите мультиметр (поверните ручку из положения OFF)',
    'Вставьте USB-адаптер в разъём сзади мультиметра',
    'Подключите USB-кабель от адаптера к компьютеру',
    'Активируйте передачу данных — на экране мультиметра должен появиться значок USB/SEND',
    'Если значка нет — зажмите кнопку SELECT на 2-3 секунды',
]
for i, s in enumerate(steps, 1):
    pdf.body_text(f'{i}. {s}')

pdf.ln(2)
pdf.info_box('Важно',
             'Если на экране мультиметра не появляется значок USB, передача данных не активна. '
             'Программа не сможет получать показания.')

pdf.section_title('Подключение в программе')
pdf.body_text(
    'После запуска программы нажмите кнопку "Подключить". Программа автоматически определит '
    'тип адаптера (WCH или CP2110) и установит соединение. В строке статуса появится '
    '"Подключено (WCH HID)" или "Подключено (CP2110)".'
)

# ===================== 4. Обзор интерфейса =====================
pdf.add_page()
pdf.chapter_title('Обзор интерфейса', 4)
pdf.body_text(
    'Интерфейс программы разделён на три основные зоны: верхняя панель с элементами управления, '
    'информационная область с текущим показанием и статистикой, и нижняя область с переключаемыми '
    'вкладками "График" и "Таблица записей".'
)
pdf.add_image_centered(img_main, width=170)

pdf.section_title('Описание элементов')
elements = [
    ('1. Строка статуса', 'Отображает состояние подключения и тип используемого протокола'),
    ('2. Переключатель языка', 'Кнопка RU / EN для смены языка интерфейса'),
    ('3. Кнопки управления', 'Подключить/Отключить, Запись, Очистить'),
    ('4. Большой дисплей', 'Крупное отображение текущего показания мультиметра'),
    ('5. Режим и единицы', 'Текущий режим измерения и единицы'),
    ('6. Индикаторы флагов', 'HOLD, REL, НИЗКИЙ ЗАРЯД, ВЫСОКОЕ НАПРЯЖЕНИЕ'),
    ('7. Строка статистики', 'Мин, Макс, Среднее, количество точек, время'),
    ('8. Переключатель вкладок', 'Выбор между Графиком и Таблицей записей'),
    ('9. Область контента', 'Содержимое выбранной вкладки'),
]
for title, desc in elements:
    pdf.set_font('MainFont', 'B', 10)
    pdf.cell(50, 5, title)
    pdf.set_font('MainFont', '', 10)
    pdf.multi_cell(0, 5, '- ' + desc)
    pdf.ln(1)

# ===================== 5. Вкладка График =====================
pdf.add_page()
pdf.chapter_title('Вкладка "График"', 5)
pdf.body_text(
    'Вкладка "График" отображает измерения в реальном времени в виде временной диаграммы. '
    'Это основная вкладка для наблюдения за динамикой измеряемого параметра.'
)
pdf.add_image_centered(img_graph, width=170)

pdf.section_title('Возможности вкладки')
graph_features = [
    'Непрерывное обновление графика с частотой ~3 Гц',
    'Автоматическое масштабирование осей X (время) и Y (значение)',
    'Отображение трёх горизонтальных линий: Мин (красная), Макс (синяя), Среднее (жёлтая)',
    'Автоматическая обработка пропусков при OL (обрыв цепи)',
    'Тёмная тема для комфортного наблюдения',
]
for f in graph_features:
    pdf.bullet(f)

pdf.ln(2)
pdf.info_box('Совет',
             'Для детального анализа используйте вкладку "Таблица записей" — '
             'она позволяет сохранить конкретные измерения с привязкой к моменту времени.')

# ===================== 6. Вкладка Таблица =====================
pdf.add_page()
pdf.chapter_title('Вкладка "Таблица записей"', 6)
pdf.body_text(
    'Вкладка "Таблица записей" — это мощный инструмент для фиксации и систематизации измерений. '
    'Каждая запись содержит номер, показание, единицу измерения, минимальное и максимальное '
    'значение за текущее касание щупом, а также редактируемый комментарий.'
)
pdf.add_image_centered(img_table, width=170)

pdf.section_title('Колонки таблицы')
cols = [
    ('№', 'Автоматическая нумерация записей'),
    ('Показание', 'Зафиксированное значение измерения'),
    ('Единица', 'Единица измерения (V, mV, A, Ом и т.д.)'),
    ('Мин', 'Минимальное значение за текущий цикл касания'),
    ('Макс', 'Максимальное значение за текущий цикл касания'),
    ('Комментарий', 'Редактируемое поле для заметок пользователя'),
]
for name, desc in cols:
    pdf.set_font('MainFont', 'B', 10)
    pdf.cell(30, 5, name)
    pdf.set_font('MainFont', '', 10)
    pdf.multi_cell(0, 5, '- ' + desc)
    pdf.ln(1)

pdf.ln(2)
pdf.section_title('Управление видимостью колонок')
pdf.body_text(
    'Колонки "Мин", "Макс" и "Комментарий" можно скрывать/показывать с помощью чекбоксов. '
    'Это удобно, когда нужно упростить таблицу для экспорта или печати.'
)

pdf.section_title('Кнопки управления')
buttons = [
    ('[+] Записать текущее', 'Ручная фиксация текущего показания в таблицу'),
    ('[!] Записать OL', 'Фиксация обрыва цепи (OL) как отдельной записи'),
    ('[x] Удалить выбранное', 'Удаление выбранных строк из таблицы'),
    ('[c] Очистить таблицу', 'Полная очистка таблицы с подтверждением'),
]
for name, desc in buttons:
    pdf.set_font('MainFont', 'B', 10)
    pdf.cell(50, 5, name)
    pdf.set_font('MainFont', '', 10)
    pdf.multi_cell(0, 5, '- ' + desc)
    pdf.ln(1)

# ===================== 7. Автозапись =====================
pdf.add_page()
pdf.chapter_title('Функция автозаписи', 7)
pdf.body_text(
    'Автозапись — это интеллектуальная функция, которая автоматически фиксирует показания '
    'в таблице в момент касания щупом точки измерения. Программа отслеживает переход от '
    'состояния OL (обрыв цепи, щуп убран) к состоянию измерения (щуп приложен) и после '
    'стабилизации показания добавляет запись в таблицу.'
)

pdf.add_image_centered(img_flow, width=170)

pdf.section_title('Настройки автозаписи')
pdf.body_text('[x] Автозапись при касании щупом — главный переключатель функции')
pdf.body_text('Задержка стабилизации — время (0.1-5.0 сек), в течение которого значение должно оставаться стабильным. По умолчанию 0.5 сек.')

pdf.ln(2)
pdf.info_box('Как работает стабилизация',
             'После перехода OL -> значение программа ждёт заданное время. '
             'Если за последние 5 отсчётов разброс значений не превышает 1% от среднего — '
             'запись добавляется. Это защищает от ложных срабатываний при нестабильном контакте.')

pdf.section_title('Индикатор состояния')
states = [
    ('Неактивно', 'Автозапись выключена или мультиметр не подключён'),
    ('Ожидание касания', 'Программа ждёт, пока щуп будет приложен к точке'),
    ('Стабилизация...', 'Идёт отсчёт времени стабилизации'),
    ('Записано!', 'Запись успешно добавлена в таблицу'),
]
for state, desc in states:
    pdf.set_font('MainFont', 'B', 10)
    pdf.cell(50, 5, state)
    pdf.set_font('MainFont', '', 10)
    pdf.multi_cell(0, 5, '- ' + desc)
    pdf.ln(1)

# ===================== 8. Запись OL =====================
pdf.add_page()
pdf.chapter_title('Запись OL-значений', 8)
pdf.body_text(
    'OL (OverLoad) — это индикация обрыва цепи или превышения диапазона измерения. '
    'В некоторых сценариях работы (проверка предохранителей, прозвонка проводов) '
    'важно фиксировать сам факт обрыва как отдельное измерение.'
)

pdf.section_title('Способы записи OL')
pdf.set_font('MainFont', 'B', 11)
pdf.cell(0, 6, '1. Ручная запись (кнопка "[!] Записать OL")', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font('MainFont', '', 10)
pdf.body_text(
    'Нажмите красную кнопку "[!] Записать OL" в любой момент. В таблицу будет добавлена '
    'запись со значением "OL" и текущей единицей измерения. Это удобно для точечной '
    'фиксации обрывов.'
)

pdf.set_font('MainFont', 'B', 11)
pdf.cell(0, 6, '2. Автоматическая запись OL', new_x=XPos.LMARGIN, new_y=YPos.NEXT)
pdf.set_font('MainFont', '', 10)
pdf.body_text(
    'Включите чекбокс "Автозапись OL (при длительном обрыве)" и настройте длительность '
    '(0.5-10 сек). Если OL держится дольше указанного времени — запись добавится автоматически. '
    'Это удобно для серийных проверок.'
)

pdf.ln(2)
pdf.info_box('Пример',
             'При проверке 10 предохранителей: прикладывайте щупы к каждому — '
             'исправные запишутся как сопротивление, сгоревшие зафиксируются как OL. '
             'Вся история проверок сохраняется в таблице.')

# ===================== 9. Экспорт =====================
pdf.add_page()
pdf.chapter_title('Экспорт данных', 9)

pdf.section_title('Экспорт в CSV')
pdf.body_text(
    'CSV (Comma-Separated Values) — универсальный текстовый формат. Файл открывается '
    'в Excel, LibreOffice Calc, Google Sheets и любом текстовом редакторе. '
    'Разделитель — точка с запятой (;) для корректного отображения в Excel.'
)
pdf.body_text('Структура CSV-файла:')
pdf.set_font('MainFont', '', 9)
csv_example = (
    '#;Value;Unit;Min;Max;Comment\n'
    '1;12.345;V;10.2340;14.5670;Батарея AAA\n'
    '2;13.456;V;11.3450;15.6780;\n'
    '3;OL;Ом;;;Обрыв цепи'
)
pdf.multi_cell(0, 4, csv_example, border=1, fill=True)
pdf.set_font('MainFont', '', 10)

pdf.ln(3)
pdf.section_title('Экспорт в Excel (XLSX)')
pdf.body_text(
    'XLSX — нативный формат Microsoft Excel. Файл содержит форматирование: '
    'цветные заголовки, границы ячеек, настроенную ширину колонок, числовые форматы. '
    'Для работы требуется библиотека openpyxl (устанавливается автоматически).'
)

pdf.section_title('Что экспортируется')
export_cols = [
    'Номер записи',
    'Значение измерения (или "OL")',
    'Единица измерения',
    'Минимальное значение',
    'Максимальное значение',
    'Комментарий (введённый пользователем)',
]
for c in export_cols:
    pdf.bullet(c)

# ===================== 10. Примеры =====================
pdf.add_page()
pdf.chapter_title('Примеры использования', 10)

pdf.section_title('Сценарий 1: Измерение батарей')
pdf.body_text(
    '1. Переключите мультиметр в режим измерения постоянного напряжения (DCV)\n'
    '2. Подключитесь к программе, убедитесь, что идёт приём данных\n'
    '3. Приложите щупы к батарее — запись добавится автоматически\n'
    '4. Введите в комментарий тип батареи (AAA, AA, CR2032)\n'
    '5. Перейдите к следующей батарее\n'
    '6. После измерения всех батарей экспортируйте таблицу в Excel'
)

pdf.section_title('Сценарий 2: Проверка резисторов')
pdf.body_text(
    '1. Режим измерения сопротивления (Ом)\n'
    '2. Включите автозапись с задержкой 0.3 сек (быстрая фиксация)\n'
    '3. Берите каждый резистор и прикладывайте щупы\n'
    '4. Программа автоматически запишет каждое измерение\n'
    '5. Мин/Макс покажут разброс в пределах одного резистора\n'
    '6. Экспортируйте в CSV для анализа партии'
)

pdf.section_title('Сценарий 3: Прозвонка проводов')
pdf.body_text(
    '1. Режим прозвонки (CONT)\n'
    '2. Включите "Автозапись OL" с длительностью 1 сек\n'
    '3. Прикладывайте щупы к концам провода\n'
    '4. Целый провод запишется как низкое сопротивление\n'
    '5. Обрыв (сгоревший провод) запишется как OL автоматически\n'
    '6. В таблице будет полная история проверки'
)

pdf.section_title('Сценарий 4: Мониторинг напряжения')
pdf.body_text(
    '1. Режим DCV\n'
    '2. Откройте вкладку "График"\n'
    '3. Наблюдайте за изменением напряжения в реальном времени\n'
    '4. Линии Мин/Макс/Среднее покажут стабильность источника\n'
    '5. При необходимости зафиксируйте ключевые точки вручную'
)

# ===================== 11. Решение проблем =====================
pdf.add_page()
pdf.chapter_title('Решение проблем', 11)

problems = [
    ('Ошибка "Connection failed: open failed"',
     'Драйвер Windows захватил устройство. Используйте Zadig для замены драйвера на WinUSB: '
     'zadig.akeo.ie -> Options -> List All Devices -> выбрать CP2110 -> Replace Driver -> WinUSB.'),
    ('Мультиметр не определяется',
     'Проверьте: 1) мультиметр включён, 2) USB-адаптер вставлен, 3) кабель исправен, '
     '4) на экране мультиметра горит значок USB.'),
    ('В таблице единицы отображаются как "?"',
     'Установлен патч версии 2.0+. Если проблема осталась — переустановите программу.'),
    ('Мин/Макс берутся из предыдущих измерений',
     'Убедитесь, что установлен патч с сегментной логикой. Мин/Макс должны сбрасываться '
     'при переходе в OL.'),
    ('График не обновляется',
     'Проверьте, что мультиметр передаёт данные (значок USB на экране). '
     'Если да — возможно, другая программа заняла устройство.'),
    ('Ошибка при экспорте в XLSX',
     'Установите openpyxl: pip install openpyxl'),
]

for title, solution in problems:
    pdf.set_font('MainFont', 'B', 10)
    pdf.set_text_color(192, 57, 43)
    pdf.cell(0, 6, '(!) ' + title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font('MainFont', '', 10)
    pdf.set_text_color(0, 0, 0)
    pdf.multi_cell(0, 5, 'Решение: ' + solution)
    pdf.ln(3)

# ===================== Сохранение =====================
pdf.output(OUTPUT_PDF)
print(f"\nPDF-документ успешно создан: {OUTPUT_PDF}")
print(f"Размер: {os.path.getsize(OUTPUT_PDF) / 1024:.1f} KB")
print(f"Страниц: {pdf.page_no()}")