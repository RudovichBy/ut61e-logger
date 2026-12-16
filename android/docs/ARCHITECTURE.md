# Архитектура Android (вариант B: Chaquopy)

[Compose UI] <-> [ViewModel Kotlin] <-> [Chaquopy bridge] <-> [ut61e_core Python]
                        |
             [UsbTransport Kotlin] --байты--> core.feed() --> Measurement

- Python = мозг: парсер, автозапись, шум, КЗ, цвета, пресеты, экспорт
- Kotlin = оболочка + транспорт: UI, разрешения, USB, сервисы, SAF
- Исключено: подсказки, плавающее окно, DWM, winreg, hid, pyqtgraph, QSettings
- Версионирование Android: независимое (0.1.0, 0.2.0, ...)
