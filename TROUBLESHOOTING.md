# 🐛 Решение проблем / Troubleshooting

Подробное руководство по решению типичных проблем с UNI-T UT61E+ Data Logger.

Detailed guide for solving common issues with UNI-T UT61E+ Data Logger.

---

## 🔌 Адаптер не обнаружен / Adapter not detected

### Симптомы / Symptoms

- В строке статуса: "Отключено" / Status line shows: "Disconnected"
- Программа не видит мультиметр / Program doesn't see multimeter

### Решение / Solution

#### 1. Проверьте подключение / Check connection

- [ ] USB-адаптер подключён к мультиметру / USB adapter connected to multimeter
- [ ] Адаптер подключён к USB-порту компьютера / Adapter connected to computer USB port
- [ ] Попробуйте другой USB-порт / Try another USB port
- [ ] Кабель работает (не только для зарядки!) / Cable works (not charging-only!)

#### 2. Проверьте драйверы / Check drivers

**Для WCH CH9329 / For WCH CH9329:**

1. Откройте "Диспетчер устройств" / Open "Device Manager"
2. Найдите устройство в разделе "Устройства HID" / Find device in "HID devices"
3. Если есть жёлтый восклицательный знак — переустановите драйвер
   If yellow exclamation mark - reinstall driver
4. Скачайте драйвер с [официального сайта WCH](http://www.wch-ic.com/downloads/)
   Download driver from [WCH official site](http://www.wch-ic.com/downloads/)

**Для Silicon Labs CP2110 / For Silicon Labs CP2110:**

1. Скачайте драйвер с [официального сайта Silicon Labs](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers)
   Download driver from [Silicon Labs official site](https://www.silabs.com/developers/usb-to-uart-bridge-vcp-drivers)
2. Если драйвер не работает, используйте **Zadig**:
   If driver doesn't work, use **Zadig**:
   - Скачайте Zadig: https://zadig.akeo.ie/
   - Запустите от имени администратора / Run as administrator
   - **Options → List All Devices**
   - Выберите **CP2110** (VID 10C4, PID EA80)
   - Замените драйвер на **WinUSB** / Replace driver with **WinUSB**
   - Перезагрузите компьютер / Reboot computer

#### 3. Проверьте VID/PID / Check VID/PID

Откройте "Диспетчер устройств" → свойства устройства → вкладка "Сведения" → "ИД оборудования":

Open "Device Manager" → device properties → "Details" tab → "Hardware Ids":

Должно быть одно из / Should be one of:
- `VID_1A86&PID_E429` (WCH CH9329)
- `VID_10C4&PID_EA80` (Silicon Labs CP2110)

Если VID/PID другой — у вас несовместимый адаптер.

If VID/PID is different - you have incompatible adapter.

#### 4. Перезапустите программу / Restart program

- Закройте программу полностью / Close program completely
- Отключите и подключите адаптер / Disconnect and reconnect adapter
- Запустите программу снова / Run program again

---

## 💻 Программа не запускается / Program doesn't start

### Симптомы / Symptoms

- EXE-файл запускается и сразу закрывается / EXE starts and immediately closes
- Ошибка при запуске `python main.py` / Error when running `python main.py`

### Решение / Solution

#### 1. Запустите с консолью для просмотра ошибки / Run with console to see error

Соберите DEBUG-версию / Build DEBUG version:

```cmd
pyinstaller --onefile --console --name "UT61E_Logger_DEBUG" main.py
dist\UT61E_Logger_DEBUG.exe