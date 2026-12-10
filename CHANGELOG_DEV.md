# Changelog (Development) / История изменений (Разработка)

Этот файл содержит все промежуточные патчи и попытки исправлений.
Только стабильные релизы переносятся в основной CHANGELOG.md.

Формат основан на [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
и этот проект придерживается [Semantic Versioning](https://semver.org/lang/en/).

## [3.5.1-alpha.1] - 2026-12-07

### 🔧 Исправлено
- Начало работы над исправлением отображения подсказок при запуске программы
- Исследование проблемы: setToolTip() вызывается в init_ui() и retranslate_ui() без проверки tooltips_enabled

