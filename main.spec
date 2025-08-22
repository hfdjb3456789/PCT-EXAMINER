# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['main.py', 'abstract_extractor.py', 'article_info.py', 'claims_cite.py', 'claims_cite_other1.py', 'figure_extractor.py', 'img_extractor.py', 'prompt.py', 'related_info.py', 'two_one_zero_i.py', 'two_one_zero_ii.py', 'two_one_zero_iii.py', 'two_three_seven_i.py', 'prompt_check.py', 'prompt_check_multi.py'],
    pathex=[],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='main',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['PCT_ico.ico'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='main',
)
