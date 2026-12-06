import os
import sys
import pyqtgraph as pg
from PyQt5.QtWidgets import QApplication
from main_window import MainWindow

def main():
    pg.setConfigOptions(antialias=True, background='#1e1e1e', foreground='#ffffff')
    app = QApplication(sys.argv)
    
    # Установка иконки приложения
    icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon.ico')
    if os.path.exists(icon_path):
        from PyQt5.QtGui import QIcon
        app.setWindowIcon(QIcon(icon_path))
        print(f"[DEBUG] Иконка приложения загружена: {icon_path}")
    else:
        print(f"[DEBUG] Иконка не найдена: {icon_path}")
    app.setApplicationName('UT61E+ Data Logger')
    app.setApplicationVersion('3.3.13')
    app.setStyle('Fusion')
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == '__main__':
    main()
