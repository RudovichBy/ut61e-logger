# Чек-лист разработки Android

## 0. Окружение
- [ ] Android Studio + JDK 17
- [ ] SDK target API 34/35 + NDK
- [ ] Chaquopy plugin
- [ ] Телефон с USB-OTG + адаптер + мультиметр

## 1. Python-ядро
- [ ] Извлечь ut61e_core (десктоп 3.8.0-alpha.1)
- [ ] Убрать импорты Qt/hid
- [ ] Юнит-тесты парсера
- [ ] Копия в android/app/src/main/python/

## 2. USB-спайк (Kotlin) — первым
- [ ] UsbManager + фильтр VID/PID
- [ ] Разрешение + BroadcastReceiver
- [ ] CP2110: usb-serial-for-android; CH9329: UsbRequest
- [ ] detach / reconnect / питание OTG

## 3. Chaquopy-мост
- [ ] CoreBridge.kt -> ut61e_core.feed(bytes)
- [ ] pip install openpyxl

## 4. UI (Compose)
- [ ] Дисплей + цвет диода
- [ ] Таблица + комментарии + пресеты
- [ ] Экспорт SAF (CSV/XLSX)
- [ ] Темы + RU/EN
- [ ] БЕЗ подсказок и плавающего окна

## 5. Сборка
- [ ] assembleDebug -> APK
- [ ] assembleRelease -> AAB + подпись
- [ ] Публикация
