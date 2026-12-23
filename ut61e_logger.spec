# -*- mode: python ; coding: utf-8 -*-
# UT61E+ Data Logger v3.11.0 — совместим с PyInstaller 5.x и 6.x
from PyInstaller.utils.hooks import collect_all

_d, _b, _h = collect_all('numpy')


def _keep(m):
    if '.tests' in m:
        return False
    if m.endswith('.conftest') or m == 'numpy.conftest':
        return False
    for pfx in ('numpy.f2py', 'numpy.typing.mypy_plugin', 'numpy._pyinstaller'):
        if m.startswith(pfx):
            return False
    return True


_h = [m for m in _h if _keep(m)]

a = Analysis(
    ['main.py'], pathex=[], binaries=_b,
    datas=[('icon.ico', '.'), ('CHANGELOG.md', '.'), ('CHANGELOG_EN.md', '.'),
           ('LICENSE', '.'), ('README.md', '.')] + _d,
    hiddenimports=[
        'hid', 'openpyxl', 'openpyxl.cell', 'openpyxl.cell.cell', 'openpyxl.styles',
        'pyqtgraph', 'pyqtgraph.Qt', 'pyqtgraph.Qt.QtCore', 'pyqtgraph.Qt.QtGui',
        'pyqtgraph.Qt.QtWidgets', 'PyQt5', 'PyQt5.QtWidgets', 'PyQt5.QtCore',
        'PyQt5.QtGui', 'PyQt5.sip', 'webbrowser', 'subprocess', 'platform',
        'decimal', 'csv', 'time', 'datetime', 'typing', 'shutil', 'pathlib',
        'winreg', 'ctypes', 'json', 'main_window', 'ut61e_driver', 'i18n',
        'numpy', 'numpy._core', 'numpy._core._multiarray_umath',
        'numpy.core', 'numpy.core._multiarray_umath',
        'numpy.linalg', 'numpy.linalg.lapack_lite',
        'numpy.random', 'numpy.random.mtrand',
    ] + _h,
    hookspath=[], hooksconfig={}, runtime_hooks=[],
    excludes=['matplotlib', 'scipy', 'pandas', 'PIL', 'tkinter', 'unittest', 'pytest',
              'numpy.tests', 'numpy._core.tests', 'numpy.compat.tests',
              'numpy.fft.tests', 'numpy.lib.tests', 'numpy.linalg.tests',
              'numpy.ma.tests', 'numpy.matrixlib.tests', 'numpy.polynomial.tests',
              'numpy.random.tests', 'numpy.testing.tests', 'numpy.typing.tests',
              'numpy.f2py', 'numpy.conftest', 'numpy.typing.mypy_plugin',
              'pyqtgraph.opengl', 'OpenGL'],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name='UT61E_Logger_v3.12.0',
    debug=False, bootloader_ignore_signals=False, strip=False,
    upx=False, upx_exclude=[], runtime_tmpdir=None,
    console=False, disable_windowed_traceback=False,
    argv_emulation=False, target_arch=None,
    codesign_identity=None, entitlements_file=None, icon='icon.ico',
)
