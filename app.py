"""Arka Plan Silici — masaüstü uygulaması (kendi penceresi, tarayıcı/sunucu yok).
Kullanım:  Arka Plan Silici.exe [resim]      → düzenleyici
           Arka Plan Silici.exe --kaldir      → programı kaldırır
Arayüz ile Python arasındaki her şey pywebview köprüsünden geçer; ağ portu açılmaz."""
import os, sys, io, base64, shutil, tempfile, threading, time, json, subprocess, winreg

import ortak
from ortak import APP, VERSION, DATA, HERE, UNINST_KEY, MENU_KEY, SYS32, NOWIN, tr

IMG_EXT = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif", ".tif", ".tiff", ".jfif")
MAX_BYTES = 300 * 1024 * 1024
FORMATS = ("PNG", "JPEG", "WEBP", "BMP", "GIF", "TIFF")  # Pillow yalnızca bunları çözer (EPS gibi dış program çalıştıranlar kapalı)

import webview
webview.settings["ALLOW_FILE_URLS"] = False  # sayfa diskteki başka dosyaları okuyamasın
from winframe import Frame, initial_size, work_area, cursor

ai_lock = threading.Lock()

def _b64file(p):
    if os.path.getsize(p) > MAX_BYTES:
        raise ValueError(tr("Dosya çok büyük (en çok 300 MB)."))
    with open(p, "rb") as f:
        return base64.b64encode(f.read()).decode()

def _decode_png(b64):
    data = base64.b64decode(b64)
    if not data.startswith(b"\x89PNG"):
        raise ValueError(tr("Geçersiz resim verisi."))
    return data

def _write_image(path, data):
    if path.lower().endswith(".webp"):
        from PIL import Image
        buf = io.BytesIO()
        Image.open(io.BytesIO(data), formats=("PNG",)).save(buf, "WEBP", lossless=True, exact=True)
        data = buf.getvalue()
    ortak.atomic_write(path, data)

def _tiff_png(p):
    """WebView TIFF gösteremez; ilk sayfası PNG'ye çevrilip gönderilir."""
    if os.path.getsize(p) > MAX_BYTES:
        raise ValueError(tr("Dosya çok büyük (en çok 300 MB)."))
    from PIL import Image, ImageOps
    with Image.open(p, formats=("TIFF",)) as im:
        im = ImageOps.exif_transpose(im)
        if im.mode.startswith("I;16"):  # 16 bit gri: 8 bite indir
            import numpy as np
            im = Image.fromarray((np.asarray(im) >> 8).astype("uint8"))
        elif im.mode not in ("RGB", "RGBA", "L", "LA"):
            im = im.convert("RGBA" if "transparency" in im.info or im.mode in ("PA", "RGBa") else "RGB")
        buf = io.BytesIO(); im.save(buf, "PNG", compress_level=1)
    return base64.b64encode(buf.getvalue()).decode()


class Api:
    """Arayüzün çağırdığı işlevler. Alt çizgili alanlar arayüze açılmaz."""

    def __init__(self, src, frame):
        self._src = src
        self._frame = frame
        self._window = None
        self._dirty = False
        self._force = False
        self._backed = set()
        self._known = set()  # bu pencerede açılan / kaydedilen dosyalar; "Kaydet" yalnızca bunlara yazar

    # ---- dosya ----
    def _pack(self, p):
        tiff = p.lower().endswith((".tif", ".tiff"))
        b64 = _tiff_png(p) if tiff else _b64file(p)
        self._known.add(p)
        return {"name": os.path.basename(p), "path": p, "b64": b64, "mime": "image/png" if tiff else None,
                "dir": os.path.dirname(p), "saveName": os.path.basename(self._target(p))}

    def initial(self):
        return self._pack(self._src) if self._src else None

    def open(self):
        r = self._window.create_file_dialog(webview.FileDialog.OPEN, file_types=(
            tr("Resimler") + " (*.png;*.jpg;*.jpeg;*.webp;*.bmp;*.gif;*.tif;*.tiff;*.jfif)", tr("Tüm dosyalar") + " (*.*)"))
        if not r:
            return None
        return self._pack(r[0] if isinstance(r, (list, tuple)) else r)

    def read_path(self, p):
        if not (p and os.path.isfile(p) and p.lower().endswith(IMG_EXT)):
            return None
        return self._pack(p)

    @staticmethod
    def _target(p):
        """Kaydet = üzerine yaz. PNG/WEBP kendisine; JPG gibi şeffaflık tutmayanlarda yanına aynı adla .png.
        O adda bir dosya zaten varsa ona dokunulmaz, "ad (2).png" denenir."""
        stem, ext = os.path.splitext(p)
        if ext.lower() in (".png", ".webp"):
            return p
        t, n = stem + ".png", 2
        while os.path.exists(t):
            t, n = f"{stem} ({n}).png", n + 1
        return t

    def _backup(self, p):
        """Oturumda bir dosyanın üzerine ilk kez yazmadan önce yedek alır."""
        if p in self._backed or not os.path.isfile(p):
            return
        d = os.path.join(DATA, "yedek"); os.makedirs(d, exist_ok=True)
        shutil.copy2(p, os.path.join(d, time.strftime("%Y%m%d-%H%M%S_") + os.path.basename(p)))
        self._backed.add(p)

    def save(self, b64, path):
        try:
            if path not in self._known:
                raise ValueError(tr("Bu dosya bu pencerede açılmadı."))
            data = _decode_png(b64)
            t = self._target(path)
            self._backup(t)
            _write_image(t, data)
            self._known.add(t)
            return {"ok": True, "path": t, "name": os.path.basename(t)}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def save_as(self, b64, suggested, directory):
        try:
            data = _decode_png(b64)
            d = directory if directory and os.path.isdir(directory) else os.path.join(os.path.expanduser("~"), "Pictures")
            r = self._window.create_file_dialog(webview.FileDialog.SAVE, directory=d, save_filename=suggested,
                                                file_types=(tr("PNG resim") + " (*.png)", tr("WEBP resim") + " (*.webp)"))
            if not r:
                return None
            p = r[0] if isinstance(r, (list, tuple)) else r
            if not os.path.splitext(p)[1].lower() in (".png", ".webp"):
                p += ".png"
            if os.path.isfile(p):
                self._backup(p)
            _write_image(p, data)
            self._known.add(p)
            return {"ok": True, "path": p, "name": os.path.basename(p)}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    # ---- yapay zeka ----
    def mask(self, b64):
        import ai
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(io.BytesIO(base64.b64decode(b64)), formats=FORMATS))
        with ai_lock:
            m = ai.mask(im)
        buf = io.BytesIO(); m.save(buf, "PNG")
        return base64.b64encode(buf.getvalue()).decode()

    # ---- dil ----
    def set_lang(self, l):
        ortak.set_lang(l)
        ortak.update_menu_label()

    # ---- pencere ----
    def set_dirty(self, v):
        self._dirty = bool(v)

    def win_min(self):
        self._frame.minimize()

    def win_max(self):
        return self._frame.toggle_max()

    def win_drag(self):
        self._frame.drag()

    def win_resize(self, edge):
        if edge in ("l", "r", "t", "b", "tl", "tr", "bl", "br"):
            self._frame.resize(edge)

    def win_close(self, force=False):
        if self._dirty and not force:
            return False
        self._force = True
        threading.Thread(target=self._window.destroy, daemon=True).start()
        return True

    def version(self):
        return VERSION


def _on_drop(api, e):
    try:
        files = e.get("dataTransfer", {}).get("files", [])
        p = next((f.get("pywebviewFullPath") for f in files if f.get("pywebviewFullPath")), None)
        if p and p.lower().endswith(IMG_EXT):
            api._window.evaluate_js(f"window.__dropPath && window.__dropPath({json.dumps(p)})")
    except Exception:
        pass


def _warm():
    try:
        import ai
        from PIL import Image
        with ai_lock:
            ai.mask(Image.new("RGB", (64, 64)))
    except Exception:
        pass


def run_editor(src):
    frame = Frame(760, 520)
    api = Api(src, frame)
    title = ortak.brand()
    w, h = initial_size()
    win = webview.create_window(title, ortak.page_url("editor.html"), js_api=api, frameless=True,
                                easy_drag=False, width=w, height=h, min_size=(760, 520),
                                background_color="#1c1c1e", text_select=False)
    api._window = win

    def closing():
        if api._dirty and not api._force:
            threading.Thread(target=lambda: win.evaluate_js("window.__askClose && window.__askClose()"),
                             daemon=True).start()
            return False
        return True
    win.events.closing += closing

    def shown():
        frame.attach(win, title)
        frame.on_state = lambda m: win.evaluate_js(f"window.__maxState && window.__maxState({str(m).lower()})")
        try:  # ekranın ortasına, fiziksel piksellerle
            wa = work_area(pt=cursor()); W, H = wa.r - wa.l, wa.b - wa.t
            ww, hh = min(1600, int(W * .82)), min(1000, int(H * .86))
            frame._set(wa.l + (W - ww) // 2, wa.t + (H - hh) // 2, ww, hh)
        except Exception:
            pass
    win.events.shown += shown

    def loaded():
        try:
            from webview.dom import DOMEventHandler
            win.dom.document.events.drop += DOMEventHandler(lambda e: _on_drop(api, e), True, True)
        except Exception:
            pass
    win.events.loaded += loaded

    test_out = os.environ.get("ARKA_TEST_OUT")  # yalnızca otomatik test: gizli pencere, sonucu dosyaya yazar
    if test_out:
        win.hidden = True
        def selftest():
            res = {}
            try:
                for _ in range(240):
                    st = win.evaluate_js("document.getElementById('aiSt').className")
                    if st in ("ready", "err"):
                        break
                    time.sleep(0.5)
                res["ai"] = st
                res["title"] = win.evaluate_js("document.getElementById('docTitle').textContent")
                win.evaluate_js("document.getElementById('bAuto').click()")
                time.sleep(0.5)
                res["corner_alpha"] = win.evaluate_js("wctx.getImageData(2,2,1,1).data[3]")
                res["center_alpha"] = win.evaluate_js("wctx.getImageData(work.width>>1,work.height>>1,1,1).data[3]")
                res["dirty"] = api._dirty
                r = win.evaluate_js("save().then(v=>v)")
                time.sleep(1.5)
                res["saved_exists"] = bool(src) and os.path.isfile(win.evaluate_js("curPath") or "")
                res["saved_path"] = win.evaluate_js("curPath")
                res["lang"] = win.evaluate_js("LANG")
                res["url"] = win.evaluate_js("location.href")
                res["save_text"] = win.evaluate_js("$('bSave').textContent")
            except Exception as e:
                res["error"] = repr(e)
            with open(test_out, "w", encoding="utf-8") as f:
                json.dump(res, f, ensure_ascii=False)
            api._force = True
            win.destroy()
        win.events.loaded += lambda: threading.Thread(target=selftest, daemon=True).start()
    threading.Thread(target=_warm, daemon=True).start()
    os.makedirs(DATA, exist_ok=True)
    webview.start(private_mode=True, storage_path=os.path.join(DATA, "webview"))


# ---------------- kaldırma ----------------
def uninstall_script(root, files, bat):
    """Program kapanınca çalışacak .cmd metni. SADECE kurulumun yazdığı dosyalar silinir (listesi
    kurulum.json'da), sonra boş kalan klasörler kaldırılır. Klasör toptan silinmez: yanlış yere
    kurulsa bile kullanıcının başka dosyasına dokunulmaz."""
    root = os.path.realpath(root)
    paths, dirs = [], set()
    for rel in list(files) + ["kurulum.json"]:
        p = os.path.realpath(os.path.join(root, rel))
        if os.path.splitdrive(p)[0].lower() != os.path.splitdrive(root)[0].lower() \
                or os.path.commonpath([root, p]) != root or p == root:
            continue
        paths.append(p)
        d = os.path.dirname(p)
        while d != root and os.path.commonpath([root, d]) == root:
            dirs.add(d); d = os.path.dirname(d)
    q = lambda p: '"' + p.replace("%", "%%") + '"'  # % işareti .cmd içinde değişken sayılmasın
    exe = q(os.path.join(root, APP + ".exe"))
    lines = ["@echo off", "chcp 65001 >nul",
             # program tamamen kapanana kadar (en çok ~20 sn) bekle
             f"for /l %%i in (1,1,20) do if exist {exe} ( ping 127.0.0.1 -n 2 >nul & del /f /q {exe} 2>nul )"]
    lines += [f"del /f /q {q(p)} 2>nul" for p in paths]
    lines += [f"rmdir {q(d)} 2>nul" for d in sorted(dirs, key=len, reverse=True)]
    lines += [f"rmdir {q(root)} 2>nul", f"(goto) 2>nul & rmdir /s /q {q(os.path.dirname(bat))}"]
    return "\r\n".join(lines) + "\r\n"


class UninstallApi:
    def __init__(self, frame):
        self._frame = frame; self._window = None; self._done = False

    def info(self):
        return {"dir": os.path.dirname(sys.executable), "version": VERSION}

    def uninstall(self):
        exe = sys.executable
        inst = os.path.dirname(exe)
        if not getattr(sys, "frozen", False) or not os.path.isfile(os.path.join(inst, "kurulum.json")):
            return {"ok": False, "error": tr("Bu kopya kurulumla yüklenmemiş, kaldırılacak bir şey yok.")}
        if ortak.other_pids():
            return {"ok": False, "error": tr("Program şu an açık. Önce açık pencereleri kapat.")}
        try:
            with open(os.path.join(inst, "kurulum.json"), encoding="utf-8") as f:
                files = json.load(f).get("files", [])
            bat = os.path.join(tempfile.mkdtemp(prefix="arkaplansilici-"), "kaldir.cmd")  # adı tahmin edilemez
            with open(bat, "w", encoding="utf-8", newline="") as f:
                f.write(uninstall_script(inst, files, bat))
            for folder in ("Desktop", "Programs"):
                for name in ortak.BRAND.values():
                    p = os.path.join(ortak.known_folder(folder), name + ".lnk")
                    if os.path.isfile(p):
                        os.remove(p)
            ortak.del_tree(winreg.HKEY_CURRENT_USER, MENU_KEY)
            ortak.del_tree(winreg.HKEY_CURRENT_USER, UNINST_KEY)
            self._bat = bat  # pencere kapanınca çalıştırılır
            self._done = True
            return {"ok": True}
        except Exception as e:
            return {"ok": False, "error": str(e)}

    def win_drag(self): self._frame.drag()
    def win_min(self): self._frame.minimize()
    def win_close(self):
        threading.Thread(target=self._window.destroy, daemon=True).start()


def run_uninstall():
    frame = Frame(460, 340)
    api = UninstallApi(frame)
    title = ortak.brand() + " — " + tr("Kaldır")
    win = webview.create_window(title, ortak.page_url("kaldir.html"), js_api=api, frameless=True,
                                easy_drag=False, width=480, height=360, resizable=False,
                                background_color="#1c1c1e")
    api._window = win
    def shown():
        frame.attach(win, title); frame.center(480, 360)
    win.events.shown += shown
    webview.start(private_mode=True, storage_path=os.path.join(DATA, "webview"))
    if api._done:
        cmd = os.path.join(SYS32, "cmd.exe")
        subprocess.Popen(f'"{cmd}" /d /s /c ""{api._bat}""', executable=cmd, creationflags=NOWIN, close_fds=True, cwd=SYS32)


def main():
    args = sys.argv[1:]
    if "--kaldir" in args:
        return run_uninstall()
    src = next((os.path.abspath(a) for a in args if os.path.isfile(a)), None)
    os.chdir(HERE)  # resmin klasörü kilitli kalmasın ve oradan program/DLL yüklenmesin
    run_editor(src)


if __name__ == "__main__":
    main()
