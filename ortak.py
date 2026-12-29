"""Program ve kurulumun ortak parçaları: dil seçimi, güvenli sistem çağrıları, kayıt defteri adları."""
import csv, ctypes, io, json, os, subprocess, sys, tempfile, uuid, winreg
from pathlib import Path

APP = "Arka Plan Silici"            # klasör, exe ve kayıt adı: dile göre DEĞİŞMEZ
BRAND = {"tr": "Arka Plan Silici", "en": "Background Remover"}  # ekranda ve kısayolda görünen ad
VERSION = "2.1"
EXE = APP + ".exe"
HERE = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(os.environ.get("LOCALAPPDATA", HERE), "ArkaPlanSilici")
UNINST_KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\ArkaPlanSilici"
MENU_KEY = r"Software\Classes\SystemFileAssociations\image\shell\ArkaPlanSilici"
NOWIN = 0x08000000

# ---------------- sistem araçları ----------------
# Windows, yolu verilmeyen bir programı önce exe'nin klasöründe ve çalışma klasöründe arar. Kurulum
# İndirilenler'den, düzenleyici de resmin klasöründen açıldığı için oraya bırakılmış sahte bir
# tasklist.exe / powershell.exe çalışabilirdi. Bu yüzden hep System32'deki tam yol kullanılır.
def _system32():
    buf = ctypes.create_unicode_buffer(260)
    ctypes.windll.kernel32.GetSystemDirectoryW(buf, 260)
    return buf.value

SYS32 = _system32()
POWERSHELL = os.path.join(SYS32, "WindowsPowerShell", "v1.0", "powershell.exe")

def run(args, **kw):
    """args[0] System32 içindeki bir program adı ya da tam yoldur. Çıktı bayt olarak döner."""
    exe = args[0] if os.path.isabs(args[0]) else os.path.join(SYS32, args[0])
    return subprocess.run([exe, *args[1:]], capture_output=True, creationflags=NOWIN, cwd=SYS32, **kw)

def other_pids(name=EXE):
    """Bu süreç dışında çalışan aynı adlı programlar."""
    out = run(["tasklist.exe", "/FI", f"IMAGENAME eq {name}", "/FO", "CSV", "/NH"]).stdout.decode("ascii", "replace")
    return [int(r[1]) for r in csv.reader(io.StringIO(out))
            if len(r) > 1 and r[0].lower() == name.lower() and r[1].isdigit() and int(r[1]) != os.getpid()]

_FOLDERS = {"Desktop": "B4BFCC3A-DB2C-424C-B029-7FE99A87C641", "Programs": "A77F5D77-2E2B-44C3-A6A2-ABA601054A51"}

def known_folder(name):
    """Masaüstü / Başlat menüsü klasörü. Windows'tan doğrudan sorulur: PowerShell çıktısı
    "Masaüstü" gibi Türkçe harfli yolları bozuyordu ve kısayol silinemiyordu."""
    guid = (ctypes.c_ubyte * 16).from_buffer_copy(uuid.UUID(_FOLDERS[name]).bytes_le)
    p = ctypes.c_void_p()
    if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(p)) != 0:
        raise OSError(name)
    try:
        return ctypes.wstring_at(p.value)
    finally:
        ctypes.windll.ole32.CoTaskMemFree(p)

def del_tree(root, path):
    try:
        with winreg.OpenKey(root, path, 0, winreg.KEY_ALL_ACCESS) as k:
            while True:
                try:
                    sub = winreg.EnumKey(k, 0)
                except OSError:
                    break
                del_tree(root, path + "\\" + sub)
        winreg.DeleteKey(root, path)
    except FileNotFoundError:
        pass

def page_url(name):
    """Sayfayı file:// ile açar. Düz yol verilirse pywebview 127.0.0.1'de şifresiz bir sunucu başlatıyor."""
    return Path(HERE, name).as_uri() + "#" + lang()

def atomic_write(path, data):
    """Önce yanına geçici dosya yazar, sonra yerine koyar: yarıda kalırsa eski dosya bozulmaz."""
    fd, tmp = tempfile.mkstemp(prefix=".aps-", suffix=".tmp", dir=os.path.dirname(os.path.abspath(path)))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    except BaseException:
        try: os.remove(tmp)
        except OSError: pass
        raise

# ---------------- dil ----------------
_SETTINGS = os.path.join(DATA, "ayarlar.json")
_lang = None

def lang():
    """Kayıtlı seçim; yoksa Windows Türkçe ise tr, değilse en."""
    global _lang
    if _lang is None:
        try:
            with open(_SETTINGS, encoding="utf-8") as f:
                _lang = json.load(f).get("dil")
        except (OSError, ValueError, AttributeError):
            pass
        if _lang not in BRAND:
            _lang = "tr" if ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF == 0x1F else "en"
    return _lang

def set_lang(l, save=True):
    global _lang
    if l not in BRAND:
        return
    _lang = l
    if save:
        os.makedirs(DATA, exist_ok=True)
        atomic_write(_SETTINGS, json.dumps({"dil": l}).encode())

def update_menu_label():
    """Sağ tık seçeneği kuruluysa yazısını seçili dile çevirir."""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, MENU_KEY, 0, winreg.KEY_SET_VALUE) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, tr("Arka planı sil"))
    except OSError:
        pass

def brand():
    return BRAND[lang()]

EN = {
    "Arka planı sil": "Remove background",
    "Resimler": "Images",
    "Tüm dosyalar": "All files",
    "PNG resim": "PNG image",
    "WEBP resim": "WEBP image",
    "Dosya çok büyük (en çok 300 MB).": "The file is too large (300 MB maximum).",
    "Geçersiz resim verisi.": "Invalid image data.",
    "Bu dosya bu pencerede açılmadı.": "This file was not opened in this window.",
    "Kaldır": "Uninstall",
    "Kurulum": "Setup",
    "Bu kopya kurulumla yüklenmemiş, kaldırılacak bir şey yok.": "This copy was not installed with the setup program, so there is nothing to uninstall.",
    "Program şu an açık. Önce açık pencereleri kapat.": "The app is still open. Close its windows first.",
    "Yerel Disk": "Local Disk",
    "Çıkarılabilir": "Removable",
    "Bu sürücü bulunamadı.": "This drive was not found.",
    "Bu sürücüde yeterli boş alan yok.": "There is not enough free space on this drive.",
    "Program şu an açık. Kapatıp “Tekrar Dene”ye bas.": "The app is open. Close it and press “Try Again”.",
    "Klasör hazırlanıyor…": "Preparing the folder…",
    "Bu klasöre yazma izni yok. Başka bir yer seç (örneğin başka bir sürücü).": "You can't write to this folder. Choose another place, such as a different drive.",
    "Kopyalanıyor: ": "Copying: ",
    "Kısayollar oluşturuluyor…": "Creating shortcuts…",
    "Kısayol oluşturulamadı.": "The shortcut could not be created.",
    "Windows'a kaydediliyor…": "Registering with Windows…",
    "Bitti": "Done",
    "Resimlerin arka planını siler": "Removes the background from images",
}

def tr(s):
    return EN[s] if lang() == "en" else s
