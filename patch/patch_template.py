# -*- coding: utf-8 -*-
"""
ШАБЛОН ПАТЧА — скопируйте этот файл и переименуйте в patch_vX.Y.Z.py

Перед использованием:
1. Замените "X.Y.Z" на номер версии во всех местах
2. Опишите изменения в description
3. Добавьте свои действия в секции ниже
"""
from patch_base import Patch


# Инициализация патча
p = Patch(
    version="X.Y.Z",
    description="Краткое описание изменений"
)

# ===========================================================================
# 1. Обновление версии в main_window.py
# ===========================================================================
if p.exists("main_window.py"):
    p.backup("main_window.py")
    content = p.read("main_window.py")
    
    # Замените на актуальную предыдущую версию
    if "self.VERSION = '2.3.14'" in content:
        content = content.replace(
            "self.VERSION = '2.3.14'",
            f"self.VERSION = '{p.version}'"
        )
        p.write("main_window.py", content)
        p.ok(f"Версия обновлена до {p.version}")
    else:
        p.skip("Версия уже актуальна или не найдена")

# ===========================================================================
# 2. Обновление версии в main.py
# ===========================================================================
if p.exists("main.py"):
    p.backup("main.py")
    content = p.read("main.py")
    
    if "setApplicationVersion('2.3.14')" in content:
        content = content.replace(
            "setApplicationVersion('2.3.14')",
            f"setApplicationVersion('{p.version}')"
        )
        p.write("main.py", content)
        p.ok(f"Версия в main.py обновлена до {p.version}")
    else:
        p.skip("Версия в main.py уже актуальна")

# ===========================================================================
# 3. Ваши изменения здесь
# ===========================================================================
# Пример:
# if p.exists("main_window.py"):
#     content = p.read("main_window.py")
#     if "old_string" in content:
#         content = content.replace("old_string", "new_string")
#         p.write("main_window.py", content)
#         p.ok("Замена выполнена")

# ===========================================================================
# 4. Обновление CHANGELOG.md
# ===========================================================================
if p.exists("CHANGELOG.md"):
    p.backup("CHANGELOG.md")
    content = p.read("CHANGELOG.md")
    
    marker = f"[{p.version}]"
    if marker not in content:
        new_entry = f"""## [{p.version}] - 2026-12-04

### ✨ Добавлено
- Описание изменений

## [2.3.14] - 2026-12-04

"""
        content = content.replace("## [2.3.14] - 2026-12-04\n", new_entry)
        p.write("CHANGELOG.md", content)
        p.ok("CHANGELOG.md обновлён")
    else:
        p.skip("CHANGELOG.md уже содержит эту версию")

# ===========================================================================
# Итоговый отчёт
# ===========================================================================
p.report()