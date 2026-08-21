import pathlib, zipfile, io, os, textwrap, shutil

ROOT = pathlib.Path(__file__).parent
DIST_DIR = ROOT / "dist" / "沃盘下载器"
EXE = DIST_DIR / "沃盘下载器.exe"
ICO = ROOT / "OIP.ico"
OUT_ZIP = ROOT / "dist" / "沃盘下载器_便携版.zip"
OUT_INSTALLER = ROOT / "dist" / "沃盘下载器_安装版.exe"
VERSION = "1.0.0"

def make_zip():
    OUT_ZIP.parent.mkdir(parents=True, exist_ok=True)
    if OUT_ZIP.exists():
        OUT_ZIP.unlink()
    # pack dist/沃盘下载器 -> zip with top-level folder 沃盘下载器/
    with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in DIST_DIR.rglob("*"):
            if p.is_file():
                arc = pathlib.Path("沃盘下载器") / p.relative_to(DIST_DIR)
                z.write(p, arc.as_posix())
        # also add README
        z.writestr("沃盘下载器/说明.txt", "沃盘下载器 便携版\n\n解压后直接运行 沃盘下载器.exe\n默认下载目录：D:\\沃盘下载器\\下载（可在软件内“保存到”处修改）\n")
    print(f"zip: {OUT_ZIP} {OUT_ZIP.stat().st_size/1024/1024:.1f} MB")

def make_self_extracting_exe():
    # Build a self-extracting installer EXE via 7z SFX if 7z available, otherwise craft a Python-based SFX stub.
    # Here we craft a Python stub embedded in a bootstrap exe using PyInstaller onefile trick,
    # but simpler: create a .exe that is actually a zip with a small batch installer.
    # Approach: generate installer script (installer.py) and bundle as onefile exe.
    installer_py = ROOT / "_installer_stub.py"
    payload_zip = ROOT / "_payload.zip"
    # create payload zip (same as portable)
    with zipfile.ZipFile(payload_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for p in DIST_DIR.rglob("*"):
            if p.is_file():
                z.write(p, (pathlib.Path("沃盘下载器") / p.relative_to(DIST_DIR)).as_posix())
    payload_bytes = payload_zip.read_bytes()
    # encode payload as base64 inside stub to avoid binary embedding issues with PyInstaller COLLECT
    import base64
    b64 = base64.b64encode(payload_bytes).decode()
    stub = textwrap.dedent(f'''
        import base64, zipfile, io, pathlib, os, sys, shutil, subprocess, textwrap, ctypes
        PAYLOAD_B64 = """{b64}"""
        APP_NAME = "沃盘下载器"
        DEFAULT_DIR = pathlib.Path("D:/沃盘下载器")
        VERSION = "{VERSION}"
        def ask_dir(default):
            try:
                import tkinter as tk
                from tkinter import filedialog
                root = tk.Tk(); root.withdraw(); root.attributes("-topmost", True)
                d = filedialog.askdirectory(title="选择安装目录", initialdir=str(default))
                root.destroy()
                if d:
                    return pathlib.Path(d)
            except Exception:
                pass
            return default
        def main():
            # choose install dir
            inst = ask_dir(DEFAULT_DIR)
            # handle cancel
            if not inst:
                return
            # if user picked a file, use its parent
            if inst.is_file():
                inst = inst.parent
            # ensure D:\\沃盘下载器 default if user picks non-D but allow override
            inst = pathlib.Path(inst)
            # extract
            data = base64.b64decode(PAYLOAD_B64)
            # extract to inst (payload already contains 沃盘下载器/ subfolder)
            # We want final layout: <inst>/沃盘下载器.exe etc OR <inst>/沃盘下载器/xxx if payload has subdir.
            # Our payload has 沃盘下载器/ prefix, so strip it and install directly into inst.
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                for info in z.infolist():
                    # strip leading 沃盘下载器/
                    name = info.filename
                    if name.startswith("沃盘下载器/"):
                        name = name[len("沃盘下载器/"):]
                    if not name:
                        continue
                    dest = inst / name
                    if info.is_dir():
                        dest.mkdir(parents=True, exist_ok=True)
                    else:
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        dest.write_bytes(z.read(info.filename))
            # ensure download dir
            (inst / "下载").mkdir(parents=True, exist_ok=True)
            exe = inst / "沃盘下载器.exe"
            # create desktop shortcut
            try:
                desktop = pathlib.Path.home() / "Desktop"
                if not desktop.exists():
                    desktop = pathlib.Path(os.environ.get("USERPROFILE", str(pathlib.Path.home()))) / "Desktop"
                lnk = desktop / "沃盘下载器.lnk"
                # use powershell to create shortcut (no extra dep)
                ps = f'$s=(New-Object -COM WScript.Shell).CreateShortcut(\\'{{lnk}}\\' ); $s.TargetPath=\\'{{exe}}\\' ; $s.WorkingDirectory=\\'{{inst}}\\' ; $s.IconLocation=\\'{{exe}}\\' ; $s.Save()'
                subprocess.run(["powershell","-NoProfile","-Command", ps], check=False)
            except Exception:
                pass
            # start menu
            try:
                sm = pathlib.Path(os.environ.get("APPDATA", "")) / "Microsoft" / "Windows" / "Start Menu" / "Programs" / APP_NAME
                sm.mkdir(parents=True, exist_ok=True)
                lnk2 = sm / "沃盘下载器.lnk"
                ps2 = f'$s=(New-Object -COM WScript.Shell).CreateShortcut(\\'{{lnk2}}\\' ); $s.TargetPath=\\'{{exe}}\\' ; $s.WorkingDirectory=\\'{{inst}}\\' ; $s.IconLocation=\\'{{exe}}\\' ; $s.Save()'
                subprocess.run(["powershell","-NoProfile","-Command", ps2], check=False)
            except Exception:
                pass
            # write uninstall info
            try:
                import winreg
                key = winreg.CreateKey(winreg.HKEY_CURRENT_USER, r"Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\沃盘下载器")
                winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, "沃盘下载器")
                winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, VERSION)
                winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, "沃盘下载器")
                winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, str(inst))
                winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, str(exe))
                _lnk_name = "沃盘下载器.lnk"
                winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'powershell -NoProfile -Command "Remove-Item -Recurse -Force \\'{{inst}}\\' ; Remove-Item \\'{{desktop / _lnk_name}}\\' -Force -ErrorAction SilentlyContinue"')
                winreg.CloseKey(key)
            except Exception:
                pass
            # launch
            try:
                os.startfile(str(exe))
            except Exception:
                pass
            # msg
            try:
                import tkinter.messagebox as mb
                import tkinter as tk
                r=tk.Tk(); r.withdraw()
                mb.showinfo("沃盘下载器", f"已安装到 {{inst}}\\n桌面快捷方式已创建\\n默认下载目录：{{inst / '下载'}}")
                r.destroy()
            except Exception:
                print(f"installed to {{inst}}")
        if __name__=="__main__":
            main()
    ''')
    installer_py.write_text(stub, encoding="utf-8")
    # build onefile exe
    import subprocess
    spec = textwrap.dedent(f'''
        # -*- mode: python ; coding: utf-8 -*-
        a = Analysis(
            ['_installer_stub.py'],
            pathex=[],
            binaries=[],
            datas=[],
            hiddenimports=[],
            hookspath=[],
            hooksconfig={{}},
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
            name='installer_tmp',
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
            icon='OIP.ico',
        )
        coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=True, name='installer_tmp')
    ''')
    # Instead build directly via pyinstaller CLI onefile for installer
    cmd = ["pyinstaller", "--onefile", "--noconsole", "--icon", "OIP.ico", "--name", "沃盘下载器_安装版", "_installer_stub.py", "--noconfirm"]
    print("building installer exe ...")
    subprocess.run(cmd, cwd=str(ROOT), check=False)
    built = ROOT / "dist" / "沃盘下载器_安装版.exe"
    if built.exists():
        print(f"installer: {{built}} {{built.stat().st_size/1024/1024:.1f}} MB")
    else:
        print("installer build failed, check dist/")
    # cleanup
    try:
        payload_zip.unlink(missing_ok=True)
        # keep stub for debugging
    except: pass

if __name__=="__main__":
    if not EXE.exists():
        print(f"missing {{EXE}} - build wo_downloader first")
        raise SystemExit(1)
    make_zip()
    make_self_extracting_exe()
