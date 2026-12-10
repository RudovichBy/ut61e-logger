# -*- coding: utf-8 -*-
"""
Утилита управления версиями для UT61E+ Data Logger.

Использование:
    python version_manager.py show              # Показать текущую версию
    python version_manager.py bump alpha        # Промежуточный патч (3.5.1-alpha.1)
    python version_manager.py bump beta         # Бета-версия (3.5.1-beta.1)
    python version_manager.py bump rc           # Release candidate (3.5.1-rc.1)
    python version_manager.py bump release      # Стабильный релиз (3.5.1)
    python version_manager.py changelog         # Показать последние записи CHANGELOG
"""
import re
import os
import sys
from datetime import datetime


def get_current_version():
    """Получает текущую версию из main_window.py"""
    if not os.path.exists('main_window.py'):
        print("❌ main_window.py не найден!")
        return None
    
    with open('main_window.py', 'r', encoding='utf-8') as f:
        content = f.read()
    
    match = re.search(r"self\.VERSION\s*=\s*['\"]([^'\"]+)['\"]", content)
    if match:
        return match.group(1)
    return None


def parse_version(version):
    """Парсит версию на компоненты"""
    # Формат: 3.5.1-alpha.2 или 3.5.1
    match = re.match(r'(\d+\.\d+\.\d+)(?:-(alpha|beta|rc)\.(\d+))?', version)
    if match:
        base = match.group(1)
        pre_type = match.group(2)
        pre_num = int(match.group(3)) if match.group(3) else 0
        return base, pre_type, pre_num
    return None, None, 0


def bump_version(current, bump_type):
    """Повышает версию"""
    base, pre_type, pre_num = parse_version(current)
    
    if bump_type == 'alpha':
        if pre_type == 'alpha':
            return f"{base}-alpha.{pre_num + 1}"
        else:
            # Начинаем новую серию alpha
            parts = base.split('.')
            parts[2] = str(int(parts[2]) + 1)
            new_base = '.'.join(parts)
            return f"{new_base}-alpha.1"
    
    elif bump_type == 'beta':
        if pre_type in ['alpha', 'beta']:
            return f"{base}-beta.{pre_num + 1 if pre_type == 'beta' else 1}"
        else:
            parts = base.split('.')
            parts[2] = str(int(parts[2]) + 1)
            new_base = '.'.join(parts)
            return f"{new_base}-beta.1"
    
    elif bump_type == 'rc':
        if pre_type in ['alpha', 'beta', 'rc']:
            return f"{base}-rc.{pre_num + 1 if pre_type == 'rc' else 1}"
        else:
            parts = base.split('.')
            parts[2] = str(int(parts[2]) + 1)
            new_base = '.'.join(parts)
            return f"{new_base}-rc.1"
    
    elif bump_type == 'release':
        # Стабильный релиз — убираем pre-release тег
        return base
    
    return current


def update_version_files(new_version):
    """Обновляет версию во всех файлах"""
    # main_window.py
    if os.path.exists('main_window.py'):
        with open('main_window.py', 'r', encoding='utf-8') as f:
            content = f.read()
        content = re.sub(
            r"self\.VERSION\s*=\s*['\"]\d+\.\d+\.\d+(?:-(?:alpha|beta|rc)\.\d+)?['\"]",
            f"self.VERSION = '{new_version}'",
            content
        )
        with open('main_window.py', 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ main_window.py обновлён")
    
    # main.py
    if os.path.exists('main.py'):
        with open('main.py', 'r', encoding='utf-8') as f:
            content = f.read()
        content = re.sub(
            r"setApplicationVersion\(['\"]\d+\.\d+\.\d+(?:-(?:alpha|beta|rc)\.\d+)?['\"]\)",
            f"setApplicationVersion('{new_version}')",
            content
        )
        with open('main.py', 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ main.py обновлён")
    
    print(f"✅ Версия обновлена до {new_version}")


def add_changelog_entry(version, description, is_dev=False):
    """Добавляет запись в CHANGELOG"""
    filename = 'CHANGELOG_DEV.md' if is_dev else 'CHANGELOG.md'
    
    entry = f"## [{version}] - {datetime.now().strftime('%Y-%m-%d')}\n\n{description}\n"
    
    if os.path.exists(filename):
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Вставляем после заголовка
        header_pattern = r'# Changelog.*?\n\n'
        header_match = re.search(header_pattern, content, re.DOTALL)
        
        if header_match:
            insert_pos = header_match.end()
            content = content[:insert_pos] + entry + '\n' + content[insert_pos:]
        else:
            content = entry + '\n' + content
    else:
        content = f"# Changelog\n\n{entry}\n"
    
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ Запись добавлена в {filename}")


def show_changelog(limit=5):
    """Показывает последние записи CHANGELOG"""
    for filename in ['CHANGELOG.md', 'CHANGELOG_DEV.md']:
        if os.path.exists(filename):
            print(f"\n{'=' * 70}")
            print(f"📋 {filename} (последние {limit} записей):")
            print('=' * 70)
            
            with open(filename, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Находим все заголовки версий
            version_pattern = r'## \[(\d+\.\d+\.\d+(?:-(?:alpha|beta|rc)\.\d+)?)\] - (\d{4}-\d{2}-\d{2})\n\n(.*?)(?=## \[|\Z)'
            versions = re.findall(version_pattern, content, re.DOTALL)
            
            for i, (ver, date, desc) in enumerate(versions[:limit], 1):
                print(f"\n{i}. {ver} ({date})")
                print(f"   {desc[:100]}{'...' if len(desc) > 100 else ''}")


def main():
    if len(sys.argv) < 2:
        print("Использование: python version_manager.py <command> [args]")
        print("\nКоманды:")
        print("  show              - Показать текущую версию")
        print("  bump alpha        - Промежуточный патч (alpha)")
        print("  bump beta         - Бета-версия")
        print("  bump rc           - Release candidate")
        print("  bump release      - Стабильный релиз")
        print("  changelog [N]     - Показать последние N записей CHANGELOG (по умолчанию 5)")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == 'show':
        version = get_current_version()
        if version:
            print(f"📦 Текущая версия: {version}")
        else:
            print("❌ Не удалось получить версию")
    
    elif command == 'bump':
        if len(sys.argv) < 3:
            print("❌ Укажите тип: alpha, beta, rc, release")
            sys.exit(1)
        
        bump_type = sys.argv[2]
        current = get_current_version()
        
        if not current:
            print("❌ Не удалось получить текущую версию")
            sys.exit(1)
        
        new_version = bump_version(current, bump_type)
        
        print(f"📦 Текущая версия: {current}")
        print(f"📦 Новая версия: {new_version}")
        
        # Спрашиваем подтверждение
        confirm = input("\nПрименить? (y/n): ")
        if confirm.lower() == 'y':
            update_version_files(new_version)
            
            # Добавляем запись в CHANGELOG
            is_dev = bump_type != 'release'
            description = input("Описание изменений: ")
            add_changelog_entry(new_version, description, is_dev)
            
            print(f"\n✅ Версия {new_version} готова!")
        else:
            print("❌ Отменено")
    
    elif command == 'changelog':
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 5
        show_changelog(limit)
    
    else:
        print(f"❌ Неизвестная команда: {command}")


if __name__ == '__main__':
    main()
