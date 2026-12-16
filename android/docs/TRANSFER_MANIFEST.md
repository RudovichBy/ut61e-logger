# Манифест переноса файлов (десктоп -> android)

## Переносим (чистый Python, без Qt)
| Источник | Destination | Способ |
|---|---|---|
| ut61e_driver.py (парсер + Measurement) | python/ut61e_core/protocol.py | извлечь |
| main_window.py (автозапись/шум/КЗ/сегменты) | python/ut61e_core/logic.py | извлечь |
| main_window.py (get_diode_color) | python/ut61e_core/colors.py | извлечь |
| main_window.py (пресеты) | python/ut61e_core/presets.py | извлечь |
| main_window.py (экспорт CSV/XLSX) | python/ut61e_core/export.py | извлечь |
| i18n.py | python/i18n.py | копия |

## Исключаем
- PyQt5 UI, подсказки, плавающее окно
- DWM-заголовок, winreg (Windows-only)
- hid/hidapi (заменяем Kotlin USB)
- pyqtgraph (заменяем Compose-графиком)
- QSettings (заменяем DataStore)

## VID/PID адаптеров
- WCH CH9329: VID 0x1A86
- Silicon Labs CP2110: VID 0x10C4
