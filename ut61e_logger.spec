# -*- mode: python ; coding: utf-8 -*-
# Spec для сборки UT61E+ Data Logger v3.10.0
# numpy-fix: UPX отключён, бинарники numpy собираются полностью (collect_all).
# Оптимизация: тесты/f2py/conftest исключены, несуществующий hidapi убран.
from PyInstaller.utils.hooks import collect_all

_np_datas, _np_binaries, _np_hidden = collect_all('numpy')


def _keep(m):
    if '.tests' in m:
        return False
    if m.endswith('.conftest') or m == 'numpy.conftest':
        return False
    if m.startswith('numpy.f2py'):
        return False
    if m.startswith('numpy.typing.mypy_plugin'):
        return False
    if m.startswith('numpy._pyinstaller'):
        return False
    return True


_np_hidden = [m for m in _np_hidden if _keep(m)]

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
        'hid',
        'openpyxl', 'openpyxl.cell', 'openpyxl.cell.cell', 'openpyxl.styles',
        'pyqtgraph', 'pyqtgraph.Qt', 'pyqtgraph.Qt.QtCore',
        'pyqtgraph.Qt.QtGui', 'pyqtgraph.Qt.QtWidgets',
        'PyQt5', 'PyQt5.QtWidgets', 'PyQt5.QtCore', 'PyQt5.QtGui', 'PyQt5.sip',
        'webbrowser', 'subprocess', 'platform', 'decimal', 'csv', 'time',
        'datetime', 'typing', 'shutil', 'pathlib', 'winreg', 'ctypes', 'json',
        'main_window', 'ut61e_driver', 'i18n',
        'numpy', 'numpy._core', 'numpy._core._multiarray_umath',
        'numpy.linalg', 'numpy.linalg.lapack_lite',
        'numpy.random', 'numpy.random.mtrand',
    ] + _np_hidden,
    hookspath=[], hooksconfig={}, runtime_hooks=[],
    excludes=[
        'matplotlib', 'scipy', 'pandas', 'PIL', 'tkinter', 'unittest', 'pytest',
        'numpy.tests', 'numpy._core.tests', 'numpy.compat.tests',
        'numpy.fft.tests', 'numpy.lib.tests', 'numpy.linalg.tests',
        'numpy.ma.tests', 'numpy.matrixlib.tests', 'numpy.polynomial.tests',
        'numpy.random.tests', 'numpy.testing.tests', 'numpy.typing.tests',
        'numpy.f2py', 'numpy.conftest', 'numpy.typing.mypy_plugin',
        'pyqtgraph.opengl', 'OpenGL',
    ],
    win_no_prefer_redirects=False, win_private_assemblies=False,
    cipher=block_cipher, noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz, a.scripts, a.binaries, a.zipfiles, a.datas, [],
    name='UT61E_Logger_v3.10.0',
    debug=False, bootloader_ignore_signals=False, strip=False,
    upx=False,
    upx_exclude=[], runtime_tmpdir=None,
    console=False, disable_windowed_traceback=False,
    argv_emulation=False, target_arch=None,
    codesign_identity=None, entitlements_file=None,
    icon='icon.ico',
)
