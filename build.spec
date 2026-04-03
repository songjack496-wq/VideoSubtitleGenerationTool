block_cipher = None

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    datas=[
        ("subgen/assets/models", "subgen/assets/models"),
        ("subgen/bin", "subgen/bin"),
        ("subgen/ui/styles.qss", "subgen/ui"),
        ("subgen/assets/README.txt", "subgen/assets"),
        ("COMMERCIAL_READINESS.md", "."),
        ("THIRD_PARTY_NOTICES.md", "."),
        ("RELEASE_CHECKLIST.md", "."),
        ("EULA_TEMPLATE.md", "."),
        ("PRIVACY_POLICY_TEMPLATE.md", "."),
        ("ACTIVATION_GUIDE.md", "."),
        ("INSTALLER_README.md", "."),
        ("SELLER_GUIDE.md", "."),
        ("PUBLISHING_GUIDE.md", "."),
        ("RELEASE_TEXT_TEMPLATES.md", "."),
        ("subgen/assets/app_icon.svg", "subgen/assets"),
        ("subgen/assets/app_icon.png", "subgen/assets"),
        ("subgen/assets/app_icon.ico", "subgen/assets"),
    ],
    hiddenimports=[
        "whisper",
        "torch",
        "numpy",
        "imageio_ffmpeg",
        "PySide6.QtCore",
        "PySide6.QtGui",
        "PySide6.QtWidgets",
    ],
    excludes=[
        "matplotlib",
        "scipy",
        "IPython",
        "torchvision",
        "torchaudio",
    ],
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name="SubGen",
    icon="subgen/assets/app_icon.ico",
    console=False,
    onefile=True,
)
