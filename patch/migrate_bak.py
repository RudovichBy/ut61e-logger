# -*- coding: utf-8 -*-
"""
Перемещает все старые бэкапы (*.bak_*) из корня проекта в папку bak/.
Запустите один раз для очистки корня.
"""
import os
import shutil
import glob


def main():
    # Определяем корень проекта
    patch_dir = os.path.dirname(os.path.abspath(__file__))
    root_dir = os.path.dirname(patch_dir)
    bak_dir = os.path.join(root_dir, "bak")
    
    os.chdir(root_dir)
    
    if not os.path.exists(bak_dir):
        os.makedirs(bak_dir)
        print(f"[OK]   Создана папка: bak/")
    
    # Ищем все бэкапы в корне
    patterns = ['*.bak_*', '*.backup', '*.old']
    moved = 0
    
    for pattern in patterns:
        for file in glob.glob(pattern):
            # Пропускаем файлы внутри подпапок
            if os.sep in file or '/' in file:
                continue
            
            dst = os.path.join(bak_dir, file)
            if not os.path.exists(dst):
                shutil.move(file, dst)
                print(f"[MOVE] {file} -> bak/{file}")
                moved += 1
            else:
                print(f"[SKIP] bak/{file} уже существует")
    
    print("\n" + "=" * 60)
    print(f"✅ Перемещено файлов: {moved}")
    print(f"📁 Все бэкапы теперь в: {bak_dir}")
    print("=" * 60)


if __name__ == '__main__':
    main()