"""Arka Plan Silici kurulum programı. Yönetici izni istemez (her şey kullanıcı hesabına yazılır).
payload.zip içindeki uygulamayı seçilen klasöre açar, kısayol / sağ tık menüsü / kaldırma kaydı ekler."""
import os, json, time, csv, ctypes, threading, zipfile, subprocess, winreg
from ctypes import byref
import webview
from winframe import Frame
import ortak
from ortak import APP, VERSION, EXE, HERE, UNINST_KEY, MENU_KEY, tr

webview.settings["ALLOW_FILE_URLS"] = False
PAYLOAD = os.path.join(HERE, "payload.zip")
k32 = ctypes.windll.kernel32


def _drives():
    out = []
    mask = k32.GetLogicalDrives()
    for i in range(26):
        if not mask & (1 << i):
            continue
        root = f"{chr(65 + i)}:\\"
        t = k32.GetDriveTypeW(root)
        if t not in (2, 3):  # çıkarılabilir, sabit
            continue
        free, total = ctypes.c_ulonglong(), ctypes.c_ulonglong()
        if not k32.GetDiskFreeSpaceExW(root, None, byref(total), byref(free)):
            continue
        name = ctypes.create_unicode_buffer(261)
        k32.GetVolumeInformationW(root, name, 261, None, None, None, None, 0)
        out.append({"root": root, "letter": root[0], "label": name.value or tr("Yerel Disk" if t == 3 else "Çıkarılabilir"),
                    "free": free.value, "total": total.value, "removable": t == 2, "path": _default_for(root)})
    return out


def _default_for(root):
    if root[0].upper() == os.environ.get("SystemDrive", "C:")[0].upper():
        return os.path.join(os.environ["LOCALAPPDATA"], "Programs", APP)
    return os.path.join(root, "Programlar", APP)


def _existing():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, UNINST_KEY) as k:
            p = winreg.QueryValueEx(k, "InstallLocation")[0]
            v = winreg.QueryValueEx(k, "DisplayVersion")[0]
            if os.path.isfile(os.path.join(p, EXE)):
                return {"path": p, "version": v}
    except OSError:
        pass
    return None


def _payload_size():
    with zipfile.ZipFile(PAYLOAD) as z:
        return sum(i.file_size for i in z.infolist())


def _norm(path):
    path = os.path.abspath(os.path.expandvars(path.strip().strip('"')))
    # sürücü köküne ya da adı farklı bir klasöre doğrudan kurulmaz: hep kendi klasörü açılır
    if os.path.basename(path.rstrip("\\/")).lower() != APP.lower():
        path = os.path.join(path, APP)
    return path


def _lock_down(path):
    """Kurulum klasörünü yalnızca bu kullanıcı, yöneticiler ve sistem değiştirebilsin. C: dışındaki sürücülerde
    yeni klasörler bilgisayardaki HER hesaba yazma izni verir; başka bir hesap exe'yi değiştirebilirdi.
    İzin desteklemeyen diskte (FAT32 / exFAT) komut başarısız olur, kurulum sürer."""
    try:
        out = ortak.run(["whoami.exe", "/user", "/fo", "csv", "/nh"]).stdout.decode("ascii", "replace")
        sid = next(csv.reader([out.strip()]))[-1]
        if sid.startswith("S-1-"):
            ortak.run(["icacls.exe", path, "/inheritance:r", "/grant:r",
                       *(f"*{s}:(OI)(CI)F" for s in (sid, "S-1-5-18", "S-1-5-32-544"))])
    except Exception:
        pass


def _shortcut(folder, target, workdir):
    """Yollar betiğin içine yazılmaz, ortam değişkeniyle verilir: tırnaklı bir klasör adı komut olarak çalışamaz."""
    d = ortak.known_folder(folder)
    env = dict(os.environ, APS_LNK=os.path.join(d, ortak.brand() + ".lnk"), APS_EXE=target, APS_DIR=workdir,
               APS_DESC=tr("Resimlerin arka planını siler"))
    r = ortak.run([ortak.POWERSHELL, "-NoProfile", "-NonInteractive", "-Command",
                   "$ErrorActionPreference='Stop'; $s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:APS_LNK);"
                   "$s.TargetPath=$env:APS_EXE; $s.WorkingDirectory=$env:APS_DIR; $s.IconLocation=$env:APS_EXE+',0';"
                   "$s.Description=$env:APS_DESC; $s.Save()"], env=env)
    if r.returncode:
        raise RuntimeError(tr("Kısayol oluşturulamadı."))
    for name in ortak.BRAND.values():  # diğer dilde kalmış eski kısayol
        p = os.path.join(d, name + ".lnk")
        if name != ortak.brand() and os.path.isfile(p):
            os.remove(p)


def _set(root, path, values):
    with winreg.CreateKeyEx(root, path, 0, winreg.KEY_SET_VALUE) as k:
        for name, (typ, val) in values.items():
            winreg.SetValueEx(k, name, 0, typ, val)


class Api:
    def __init__(self, frame):
        self._frame = frame; self._window = None; self._path = None; self._busy = False

    def info(self):
        need = _payload_size()
        ex = _existing()
        return {"version": VERSION, "need": need, "existing": ex, "drives": _drives(),
                "default": ex["path"] if ex else _default_for(os.environ.get("SystemDrive", "C:") + "\\")}

    def pick_folder(self, current):
        start = current if current and os.path.isdir(os.path.dirname(current)) else ""
        r = self._window.create_file_dialog(webview.FileDialog.FOLDER, directory=os.path.dirname(start) if start else "")
        if not r:
            return None
        return _norm(r[0] if isinstance(r, (list, tuple)) else r)

    def check(self, path):
        try:
            p = _norm(path)
            drive = os.path.splitdrive(p)[0] + "\\"
            if not os.path.isdir(drive):
                return {"ok": False, "path": p, "error": tr("Bu sürücü bulunamadı.")}
            free = ctypes.c_ulonglong()
            k32.GetDiskFreeSpaceExW(drive, byref(free), None, None)
            if free.value < _payload_size() + 50 * 1024 * 1024:
                return {"ok": False, "path": p, "error": tr("Bu sürücüde yeterli boş alan yok.")}
            return {"ok": True, "path": p, "free": free.value}
        except Exception as e:
            return {"ok": False, "path": path, "error": str(e)}

    def install(self, path, opts):
        if self._busy:
            return
        self._busy = True
        threading.Thread(target=self._install, args=(_norm(path), opts or {}), daemon=True).start()

    def set_lang(self, l):
        ortak.set_lang(l, save=False)  # kurulum tamamlanınca kaydedilir

    def _js(self, code):
        try: self._window.evaluate_js(code)
        except Exception: pass

    def _prog(self, pct, text):
        self._js(f"window.__prog({pct:.1f},{json.dumps(text)})")

    def _install(self, path, opts):
        try:
            if ortak.other_pids():
                raise RuntimeError(tr("Program şu an açık. Kapatıp “Tekrar Dene”ye bas."))
            self._prog(1, tr("Klasör hazırlanıyor…"))
            ours = not os.path.isdir(path) or not os.listdir(path) or os.path.isfile(os.path.join(path, "kurulum.json"))
            os.makedirs(path, exist_ok=True)
            test = os.path.join(path, ".yazma-testi")
            try:
                open(test, "w").close(); os.remove(test)
            except OSError:
                raise RuntimeError(tr("Bu klasöre yazma izni yok. Başka bir yer seç (örneğin başka bir sürücü)."))
            if ours:
                _lock_down(path)
            old = []
            mf = os.path.join(path, "kurulum.json")
            if os.path.isfile(mf):
                try:
                    with open(mf, encoding="utf-8") as f: old = json.load(f).get("files", [])
                except Exception: old = []
            with zipfile.ZipFile(PAYLOAD) as z:
                items = [i for i in z.infolist() if not i.is_dir()]
                total = sum(i.file_size for i in items) or 1
                done = 0; files = []; last = 0
                root = os.path.realpath(path)
                for i in items:
                    dest = os.path.realpath(os.path.join(root, i.filename))
                    if os.path.commonpath([root, dest]) != root:
                        continue  # zip içinden klasör dışına yazma engeli
                    os.makedirs(os.path.dirname(dest), exist_ok=True)
                    try:
                        with z.open(i) as src, open(dest + ".yeni", "wb") as out:
                            while True:
                                b = src.read(1 << 20)
                                if not b: break
                                out.write(b); done += len(b)
                                if time.time() - last > 0.08:
                                    last = time.time()
                                    self._prog(3 + 87 * done / total, tr("Kopyalanıyor: ") + os.path.basename(i.filename))
                        os.replace(dest + ".yeni", dest)
                    except BaseException:  # disk dolması gibi: yarım dosya bırakma
                        try: os.remove(dest + ".yeni")
                        except OSError: pass
                        raise
                    files.append(i.filename.replace("/", "\\"))
            # eski sürümden kalan, yenisinde olmayan dosyalar
            for rel in set(old) - set(files):
                p = os.path.realpath(os.path.join(path, rel))
                if os.path.commonpath([os.path.realpath(path), p]) == os.path.realpath(path) and os.path.isfile(p):
                    try: os.remove(p)
                    except OSError: pass
            ortak.atomic_write(mf, json.dumps({"app": APP, "version": VERSION, "files": files,
                                               "installed": time.strftime("%Y-%m-%d %H:%M")},
                                              ensure_ascii=False, indent=1).encode("utf-8"))
            ortak.set_lang(ortak.lang())  # program kurulumda seçilen dille açılsın
            exe = os.path.join(path, EXE)
            self._prog(92, tr("Kısayollar oluşturuluyor…"))
            if opts.get("desktop"): _shortcut("Desktop", exe, path)
            if opts.get("start"): _shortcut("Programs", exe, path)
            self._prog(96, tr("Windows'a kaydediliyor…"))
            S, D = winreg.REG_SZ, winreg.REG_DWORD
            size_kb = sum(os.path.getsize(os.path.join(path, f)) for f in files) // 1024
            _set(winreg.HKEY_CURRENT_USER, UNINST_KEY, {
                "DisplayName": (S, ortak.brand()), "DisplayVersion": (S, VERSION), "Publisher": (S, ortak.brand()),
                "DisplayIcon": (S, exe + ",0"), "InstallLocation": (S, path),
                "UninstallString": (S, f'"{exe}" --kaldir'),
                "EstimatedSize": (D, size_kb), "NoModify": (D, 1), "NoRepair": (D, 1),
                "InstallDate": (S, time.strftime("%Y%m%d"))})
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, UNINST_KEY, 0, winreg.KEY_SET_VALUE) as k:
                try: winreg.DeleteValue(k, "QuietUninstallString")  # 2.0 yazıyordu ama sessiz kaldırma yok
                except FileNotFoundError: pass
            if opts.get("menu"):
                _set(winreg.HKEY_CURRENT_USER, MENU_KEY, {"": (S, tr("Arka planı sil")), "Icon": (S, exe + ",0")})
                _set(winreg.HKEY_CURRENT_USER, MENU_KEY + r"\command", {"": (S, f'"{exe}" "%1"')})
            else:
                ortak.del_tree(winreg.HKEY_CURRENT_USER, MENU_KEY)
            self._path = path
            self._prog(100, tr("Bitti"))
            self._js("window.__done(true)")
        except Exception as e:
            self._js(f"window.__done(false,{json.dumps(str(e))})")
        finally:
            self._busy = False

    def launch(self):
        if self._path:
            subprocess.Popen([os.path.join(self._path, EXE)], cwd=self._path, close_fds=True)
        self.win_close()

    def win_drag(self): self._frame.drag()
    def win_min(self): self._frame.minimize()
    def win_max(self): return self._frame.toggle_max()
    def win_resize(self, edge):
        if edge in ("l", "r", "t", "b", "tl", "tr", "bl", "br"):
            self._frame.resize(edge)
    def win_close(self):
        if self._busy:
            return False
        threading.Thread(target=self._window.destroy, daemon=True).start()
        return True


def main():
    frame = Frame(720, 500)
    api = Api(frame)
    title = ortak.brand() + " " + tr("Kurulum")
    win = webview.create_window(title, ortak.page_url("installer.html"), js_api=api, frameless=True,
                                easy_drag=False, width=900, height=600, background_color="#1c1c1e")
    api._window = win
    def shown():
        frame.attach(win, title)
        frame.on_state = lambda m: win.evaluate_js(f"window.__maxState && window.__maxState({str(m).lower()})")
        frame.center_screen(0.5, 1.5, 900, 1500)
    win.events.shown += shown
    win.events.closing += lambda: not api._busy
    data = os.path.join(os.environ.get("TEMP", HERE), "ArkaPlanSiliciKurulum")
    webview.start(private_mode=True, storage_path=data)


if __name__ == "__main__":
    main()
