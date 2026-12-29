"""Builds the Windows installer:  python build.py
Output: build/release/Background-Remover-Setup-<version>.exe (needs birefnet_lite.onnx, see download_model.py)"""
import os, shutil, subprocess, sys, zipfile
import ortak

ROOT = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(ROOT, "build")
PAYLOAD = os.path.join(ROOT, "payload.zip")
env = dict(os.environ, PYINSTALLER_CONFIG_DIR=os.path.join(B, "cache"))

def pyi(spec, out):
    subprocess.run([sys.executable, "-m", "PyInstaller", "--noconfirm", "--log-level", "WARN", "--distpath", out,
                    "--workpath", os.path.join(B, "work"), os.path.join(ROOT, spec)], check=True, env=env, cwd=ROOT)

if not os.path.isfile(os.path.join(ROOT, "birefnet_lite.onnx")):
    sys.exit("birefnet_lite.onnx is missing. Run: python download_model.py")
pyi("Arka Plan Silici.spec", os.path.join(B, "app"))
app = os.path.join(B, "app", ortak.APP)
try:
    with zipfile.ZipFile(PAYLOAD, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for d, _, files in os.walk(app):
            for f in files:
                p = os.path.join(d, f)
                z.write(p, os.path.relpath(p, app))
    pyi("Arka Plan Silici Kurulum.spec", os.path.join(B, "setup"))
finally:
    if os.path.exists(PAYLOAD): os.remove(PAYLOAD)
os.makedirs(os.path.join(B, "release"), exist_ok=True)
out = os.path.join(B, "release", f"Background-Remover-Setup-{ortak.VERSION}.exe")
shutil.move(os.path.join(B, "setup", ortak.APP + " Kurulum.exe"), out)
print(out)
