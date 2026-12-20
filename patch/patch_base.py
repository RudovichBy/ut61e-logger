# -*- coding: utf-8 -*-
"""
Базовый модуль для всех патчей проекта.

Использование:
    from patch_base import Patch
    
    p = Patch("2.3.15")
    p.backup("main_window.py")
    content = p.read("main_window.py")
    # ... изменения ...
    p.write("main_window.py", content)
    p.report()
"""
import os
import sys
import shutil
import re
from datetime import datetime


class Patch:
    """Базовый класс для патчей проекта."""
    
    def __init__(self, version: str, description: str = ""):
        """
        Инициализация патча.
        
        Args:
            version: Версия патча (например, "2.3.15")
            description: Краткое описание изменений
        """
        self.version = version
        self.description = description
        self.report_lines = []
        
        # Определяем корень проекта (на уровень выше папки patch/)
        self.patch_dir = os.path.dirname(os.path.abspath(__file__))
        self.root_dir = os.path.dirname(self.patch_dir)
        self.bak_dir = os.path.join(self.root_dir, "bak")
        
        # Переходим в корень проекта (чтобы пути работали одинаково)
        os.chdir(self.root_dir)
        
        # Создаём папку bak/, если её нет
        if not os.path.exists(self.bak_dir):
            os.makedirs(self.bak_dir)
            self._log("[OK]   Создана папка bak/")
        
        # Заголовок отчёта
        self._log(f"🔧 Патч версии {version}")
        if description:
            self._log(f"   {description}")
        self._log("=" * 60)
        self._log(f"📁 Корень проекта: {self.root_dir}")
        self._log(f"📁 Папка бэкапов:  {self.bak_dir}")
        self._log("")
    
    def _log(self, msg: str):
        """Добавляет строку в отчёт и выводит в консоль."""
        self.report_lines.append(msg)
        print(msg)
    
    def path(self, filename: str) -> str:
        """Возвращает абсолютный путь к файлу в корне проекта."""
        return os.path.join(self.root_dir, filename)
    
    def exists(self, filename: str) -> bool:
        """Проверяет существование файла."""
        return os.path.exists(self.path(filename))
    
    def backup(self, filename: str) -> bool:
        """
        Создаёт резервную копию файла в папке bak/.
        
        Args:
            filename: Имя файла (например, "main_window.py")
            
        Returns:
            True если бэкап создан, False если файл не найден
        """
        src = self.path(filename)
        if not os.path.exists(src):
            self._log(f"[FAIL] Файл не найден: {filename}")
            return False
        
        # Имя бэкапа: main_window.py.bak_v2.3.15
        bak_name = f"{filename}.bak_v{self.version}"
        dst = os.path.join(self.bak_dir, bak_name)
        
        # Если бэкап уже существует — не перезаписываем
        if os.path.exists(dst):
            self._log(f"[SKIP] Бэкап уже есть: bak/{bak_name}")
            return True
        
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            self._log(f"[OK]   Бэкап создан: bak/{bak_name}")
            return True
        except Exception as e:
            self._log(f"[FAIL] Ошибка создания бэкапа: {e}")
            return False
    
    def read(self, filename: str) -> str:
        """Читает файл из корня проекта."""
        with open(self.path(filename), 'r', encoding='utf-8') as f:
            return f.read()
    
    def write(self, filename: str, content: str):
        """Записывает файл в корень проекта."""
        with open(self.path(filename), 'w', encoding='utf-8') as f:
            f.write(content)
        self._log(f"[OK]   Сохранён: {filename}")
    
    def replace(self, filename: str, old: str, new: str, label: str = "") -> bool:
        """
        Заменяет строку в файле.
        
        Returns:
            True если замена выполнена
        """
        content = self.read(filename)
        if old not in content:
            self._log(f"[FAIL] Не найдено для замены: {label or old[:50]}")
            return False
        
        content = content.replace(old, new, 1)
        self.write(filename, content)
        self._log(f"[OK]   {label or 'Замена выполнена'}")
        return True
    
    def replace_regex(self, filename: str, pattern: str, replacement, 
                      label: str = "", flags=re.DOTALL) -> bool:
        """Замена по регулярному выражению."""
        content = self.read(filename)
        new_content, n = re.subn(pattern, replacement, content, flags=flags)
        if n == 0:
            self._log(f"[FAIL] Regex не нашёл совпадений: {label}")
            return False
        self.write(filename, new_content)
        self._log(f"[OK]   {label}")
        return True
    
    def ok(self, msg: str):
        """Добавляет OK-сообщение в отчёт."""
        self._log(f"[OK]   {msg}")
    
    def skip(self, msg: str):
        """Добавляет SKIP-сообщение в отчёт."""
        self._log(f"[SKIP] {msg}")
    
    def fail(self, msg: str):
        """Добавляет FAIL-сообщение в отчёт."""
        self._log(f"[FAIL] {msg}")
    
    def info(self, msg: str):
        """Добавляет информационное сообщение."""
        self._log(f"[INFO] {msg}")
    
    def report(self):
        """Выводит итоговый отчёт."""
        self._log("")
        self._log("=" * 60)
        self._log("ИТОГОВЫЙ ОТЧЁТ")
        self._log("=" * 60)
        
        ok_count = sum(1 for r in self.report_lines if r.startswith("[OK]"))
        skip_count = sum(1 for r in self.report_lines if r.startswith("[SKIP]"))
        fail_count = sum(1 for r in self.report_lines if r.startswith("[FAIL]"))
        
        self._log(f"✅ Успешно: {ok_count}")
        self._log(f"⏭️  Пропущено: {skip_count}")
        self._log(f"❌ Ошибок: {fail_count}")
        self._log("=" * 60)
        
        if fail_count == 0:
            self._log("\n✅ Все изменения применены успешно!")
            self._log(f"\n🚀 Запускайте: python main.py")
        else:
            self._log(f"\n⚠️  Есть ошибки — проверьте отчёт выше.")
            self._log(f"   Бэкапы в папке: bak/")
        
        return fail_count == 0

# ===== Дополнение: метод warn для Patch =====
if 'Patch' in globals() and not hasattr(Patch, 'warn'):
    def _patch_warn(self, msg):
        try:
            self.info('WARN: ' + str(msg))
        except Exception:
            print('[WARN]', msg)
    Patch.warn = _patch_warn
