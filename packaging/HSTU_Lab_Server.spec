# -*- mode: python ; coding: utf-8 -*-
"""
Minimal-size PyInstaller spec for HSTU Lab Monitor — Admin Server (.exe)
Build with: pyinstaller --clean packaging/HSTU_Lab_Server.spec
"""

import os

ROOT_DIR = os.path.abspath(os.path.join(SPECPATH, ".."))
SERVER_DIR = os.path.join(ROOT_DIR, "server")

# Only keep the exact Qt6 DLLs and plugins required by QWidget + QPainter + PNG/ICO
QT6_KEEP_EXACT = {
    "qt6core.dll",
    "qt6gui.dll",
    "qt6widgets.dll",
    "qwindows.dll",
    "qmodernwindowsstyle.dll",
    "qico.dll",
    "qjpeg.dll",
    "qwebp.dll",
    "msvcp140.dll",
    "msvcp140_1.dll",
    "msvcp140_2.dll",
    "vcruntime140.dll",
    "vcruntime140_1.dll",
    "concrt140.dll",
}

EXCLUDES = [
    # Unused client-only / third-party packages
    "psutil",
    "PIL",
    "Pillow",
    # Unused heavy mysql-connector subpackages
    "mysql.ai",
    "mysql.connector.aio",
    "mysql.connector.django",
    # Unused PyQt6 modules
    "PyQt6.QtNetwork",
    "PyQt6.QtSvg",
    "PyQt6.QtSvgWidgets",
    "PyQt6.QtOpenGL",
    "PyQt6.QtOpenGLWidgets",
    "PyQt6.QtQml",
    "PyQt6.QtQuick",
    "PyQt6.QtQuickWidgets",
    "PyQt6.QtQuick3D",
    "PyQt6.QtSql",
    "PyQt6.QtMultimedia",
    "PyQt6.QtMultimediaWidgets",
    "PyQt6.QtPrintSupport",
    "PyQt6.QtDBus",
    "PyQt6.QtPdf",
    "PyQt6.QtPdfWidgets",
    "PyQt6.QtBluetooth",
    "PyQt6.QtNfc",
    "PyQt6.QtPositioning",
    "PyQt6.QtSensors",
    "PyQt6.QtSerialPort",
    "PyQt6.QtSpatialAudio",
    "PyQt6.QtTest",
    "PyQt6.QtTextToSpeech",
    "PyQt6.QtWebChannel",
    "PyQt6.QtWebSockets",
    "PyQt6.QtXml",
    "PyQt6.QtDesigner",
    "PyQt6.QtHelp",
    "PyQt6.QtRemoteObjects",
    "PyQt6.QtStateMachine",
    "PyQt6.uic",
    # Heavy unused stdlib modules
    "tkinter",
    "_tkinter",
    "tcl",
    "tk",
    "sqlite3",
    "_sqlite3",
    "unittest",
    "pydoc",
    "doctest",
    "pdb",
    "xmlrpc",
    "ftplib",
    "imaplib",
    "poplib",
    "smtplib",
    "turtle",
    "turtledemo",
    "venv",
    "ensurepip",
    "setuptools",
    "pkg_resources",
    "pip",
    "wheel",
    "distutils",
    "lib2to3",
    "asyncio",
    "multiprocessing",
    "concurrent",
    "bz2",
    "_bz2",
    "lzma",
    "_lzma",
    "curses",
    "xml",
    "pyexpat",
    "html",
]

a = Analysis(
    [os.path.join(SERVER_DIR, "login_app.py")],
    pathex=[ROOT_DIR, SERVER_DIR],
    binaries=[],
    datas=[
        (os.path.join(ROOT_DIR, "assets", "hstu_lab_logo.png"), "assets"),
    ],
    hiddenimports=[
        "server_app",
        "server_backend",
        "auth",
        "config",
        "theme",
        "database.schema",
        "mysql.connector.plugins.caching_sha2_password",
        "mysql.connector.plugins.mysql_native_password",
        "mysql.connector.plugins.sha256_password",
        "mysql.connector.locales.eng.client_error",
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=EXCLUDES,
    noarchive=False,
    optimize=2,
)


def _keep_binary(entry):
    dest_name, src_path, _ = entry
    norm_dest = dest_name.replace("\\", "/").lower()
    norm_src = (src_path or "").replace("\\", "/").lower()
    base = os.path.basename(norm_dest)

    # Strip all unused Qt6 DLLs and plugins
    if "pyqt6/qt6/" in norm_dest or "pyqt6/qt6/" in norm_src:
        return base in QT6_KEEP_EXACT

    # Drop unused SQLite / Tcl-Tk / OpenGL / compression DLLs if pulled indirectly
    drop_prefixes = (
        "sqlite3",
        "tcl",
        "tk",
        "opengl32sw",
        "d3dcompiler",
        "api-ms-win-",
        "ucrtbase",
    )
    if base.startswith(drop_prefixes):
        return False
    if base in ("_sqlite3.pyd", "_bz2.pyd", "_lzma.pyd", "pyexpat.pyd"):
        return False

    return True


def _keep_data(entry):
    dest_name = entry[0].replace("\\", "/").lower()
    if "pyqt6/qt6/translations/" in dest_name or "pyqt6/qt6/qml/" in dest_name:
        return False
    return True


a.binaries = [b for b in a.binaries if _keep_binary(b)]
a.datas = [d for d in a.datas if _keep_data(d)]

pyz = PYZ(a.pure, a.zipped_data)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    [],
    name="HSTU_Lab_Server",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=["vcruntime140.dll", "vcruntime140_1.dll", "msvcp140.dll", "msvcp140_1.dll", "msvcp140_2.dll", "python312.dll"],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=os.path.join(ROOT_DIR, "assets", "hstu_lab_logo.ico"),
)
