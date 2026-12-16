# -*- mode: python ; coding: utf-8 -*-
# Spec для сборки UT61E+ Data Logger v3.8.1-alpha.1
# Fix numpy C-extensions: UPX отключён, numpy собирается полностью.
from PyInstaller.utils.hooks import collect_all

_np_datas, _np_binaries, _np_hidden = collect_all('numpy')

block_cipher = None

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=_np_binaries,
    datas=[
        ('icon.ico', '.'),
        ('CHANGELOG.md', '.'),
        ('CHANGELOG_EN.md', '.'),
        ('LICENSE', '.'),
        ('README.md', '.'),
    ] + _np_datas,
    hiddenimports=[
        'hid', 'hidapi',
        'openpyxl', 'openpyxl.cell', 'openpyxl.cell.cell', 'openpyxl.styles',
        'pyqtgraph', 'pyqtgraph.Qt', 'pyqtgraph.Qt.QtCore',
        'pyqtgraph.Qt.QtGui', 'pyqtgraph.Qt.QtWidgets',
        'PyQt5', 'PyQt5.QtWidgets', 'PyQt5.QtCore', 'PyQt5.QtGui', 'PyQt5.sip',
        'webbrowser', 'subprocess', 'platform', 'decimal', 'csv', 'time',
        'datetime', 'typing', 'shutil', 'pathlib', 'winreg', 'ctypes', 'json',
        'main_window', 'ut61e_driver', 'i18n',
        'numpy', 'numpy.core', 'numpy.core._multiarray_umath',
        'numpy._core', 'numpy._core._multiarray_umath',
        'numpy.linalg', 'numpy.linalg.lapack_lite',
        'numpy.random', 'numpy.random.mtrand',
    ] + _np_hidden,
    hookspath=[], hooksconfig={}, runtime_hooks=[],
    excludes=['matplotlib', 'scipy', 'pandas', 'PIL', 'tkinter', 'unittest', 'pytest'],
    win_no_prefer_redirects=False, win_private_assemblies=False,
    cipher=block_cipher, noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz, a.scripts, a.binaries, a.zipfiles, a.datas, [],
    name='UT61E_Logger_v3.8.1-alpha.1',
    debug=False, bootloader_ignore_signals=False, strip=False,
    upx=False,
    upx_exclude=[], runtime_tmpdir=None,
    console=False, disable_windowed_traceback=False,
    argv_emulation=False, target_arch=None,
    codesign_identity=None, entitlements_file=None,
    icon='icon.ico',
)
