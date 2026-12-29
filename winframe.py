"""Çerçevesiz pencere için Mac tarzı başlık çubuğu desteği: taşıma, kenardan boyutlandırma,
tam ekran (görev çubuğunu örtmeden), simge durumu. Windows API ile doğrudan yapılır."""
import ctypes, threading, time
from ctypes import wintypes, byref

user32 = ctypes.windll.user32
dwm = ctypes.windll.dwmapi

class _PT(ctypes.Structure):
    _fields_ = [("x", ctypes.c_long), ("y", ctypes.c_long)]

class _RC(ctypes.Structure):
    _fields_ = [("l", ctypes.c_long), ("t", ctypes.c_long), ("r", ctypes.c_long), ("b", ctypes.c_long)]

class _MI(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", _RC), ("rcWork", _RC), ("dwFlags", wintypes.DWORD)]

user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(_RC)]
user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint]
user32.MonitorFromWindow.restype = wintypes.HMONITOR
user32.MonitorFromWindow.argtypes = [wintypes.HWND, wintypes.DWORD]
user32.MonitorFromPoint.restype = wintypes.HMONITOR
user32.MonitorFromPoint.argtypes = [_PT, wintypes.DWORD]
user32.GetMonitorInfoW.argtypes = [wintypes.HMONITOR, ctypes.POINTER(_MI)]
user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.FindWindowW.restype = wintypes.HWND
user32.IsIconic.argtypes = [wintypes.HWND]

NOZ, NOACT, NOSIZE = 0x0004, 0x0010, 0x0001

def cursor():
    p = _PT(); user32.GetCursorPos(byref(p)); return p

def work_area(hwnd=None, pt=None):
    mon = user32.MonitorFromPoint(pt, 2) if pt is not None else user32.MonitorFromWindow(hwnd, 2)
    mi = _MI(); mi.cbSize = ctypes.sizeof(_MI); user32.GetMonitorInfoW(mon, byref(mi))
    return mi.rcWork

def lmb_down():
    return bool(user32.GetAsyncKeyState(0x01) & 0x8000)

class Frame:
    def __init__(self, min_w=760, min_h=520):
        self.min_w, self.min_h = min_w, min_h
        self.hwnd = None; self.window = None
        self.prev = None; self.maxed = False; self._busy = False
        self.on_state = None  # maxed değişince çağrılır

    def attach(self, window, title):
        self.window = window
        h = None
        try:
            h = int(window.native.Handle.ToInt64())
        except Exception:
            pass
        for _ in range(50):
            if h:
                break
            h = user32.FindWindowW(None, title); time.sleep(0.05)
        self.hwnd = h
        s = self.scale()  # en küçük boyut mantıksal pikseldir; ekran ölçeğine çevir
        self.min_w, self.min_h = int(self.min_w * s), int(self.min_h * s)
        if h:  # Windows 11: yuvarlak köşe + gölge
            try:
                v = ctypes.c_int(2); dwm.DwmSetWindowAttribute(wintypes.HWND(h), 33, byref(v), 4)
            except Exception:
                pass

    def scale(self):
        """Ekran ölçeği (%100 = 1.0, %150 = 1.5)."""
        try:
            if self.hwnd:
                d = user32.GetDpiForWindow(wintypes.HWND(self.hwnd))
                if d: return d / 96
            return user32.GetDpiForSystem() / 96
        except Exception:
            return 1.0

    def center(self, w, h):
        """Pencereyi mantıksal w×h boyutunda (ekran ölçeğiyle büyütülerek), ekrana sığacak şekilde ortalar."""
        if not self.hwnd: return
        s = self.scale(); wa = work_area(self.hwnd)
        W, H = wa.r - wa.l, wa.b - wa.t
        ww, hh = min(int(w * s), W - 40), min(int(h * s), H - 40)
        self._set(wa.l + (W - ww) // 2, wa.t + (H - hh) // 2, ww, hh)

    def center_screen(self, frac=0.5, aspect=1.5, min_w=900, max_w=1500):
        """Ekranın genişliğine göre boyutlanır (frac oranında), en/boy oranı korunur, ekrana sığar."""
        if not self.hwnd: return
        s = self.scale(); wa = work_area(self.hwnd)
        W, H = wa.r - wa.l, wa.b - wa.t
        ww = int(max(min_w * s, min(max_w * s, W * frac)))
        hh = int(ww / aspect)
        if hh > H - 60: hh = H - 60; ww = int(hh * aspect)
        ww = min(ww, W - 40)
        self._set(wa.l + (W - ww) // 2, wa.t + (H - hh) // 2, ww, hh)

    def rect(self):
        r = _RC(); user32.GetWindowRect(self.hwnd, byref(r)); return r

    def _set(self, x, y, w, h):
        user32.SetWindowPos(self.hwnd, None, int(x), int(y), int(w), int(h), NOZ | NOACT)

    def _notify(self):
        if self.on_state:
            try: self.on_state(self.maxed)
            except Exception: pass

    # --- düğmeler ---
    def minimize(self):
        if self.hwnd: user32.ShowWindow(self.hwnd, 6)

    def toggle_max(self):
        if not self.hwnd: return self.maxed
        if self.maxed:
            r = self.prev; self._set(r[0], r[1], r[2], r[3]); self.maxed = False
        else:
            r = self.rect(); self.prev = (r.l, r.t, r.r - r.l, r.b - r.t)
            w = work_area(self.hwnd); self._set(w.l, w.t, w.r - w.l, w.b - w.t); self.maxed = True
        return self.maxed

    # --- sürükleme ---
    def drag(self):
        if not self.hwnd or self._busy: return
        self._busy = True
        def run():
            try:
                p0 = cursor(); r = self.rect()
                # tam ekrandayken çekilirse eski boyuta dönerek imlecin altında kalır
                moved = False
                ox, oy = p0.x - r.l, p0.y - r.t
                while lmb_down():
                    p = cursor()
                    if not moved and abs(p.x - p0.x) + abs(p.y - p0.y) < 4:
                        time.sleep(0.008); continue
                    if not moved and self.maxed:
                        pw, ph = self.prev[2], self.prev[3]
                        frac = (p0.x - r.l) / max(1, r.r - r.l)
                        ox, oy = int(pw * frac), p0.y - r.t
                        self._set(p.x - ox, p.y - oy, pw, ph); self.maxed = False; self._notify()
                    moved = True
                    user32.SetWindowPos(self.hwnd, None, p.x - ox, p.y - oy, 0, 0, NOZ | NOACT | NOSIZE)
                    time.sleep(0.008)
                if moved:  # ekranın üst kenarına bırakılırsa tam ekran
                    p = cursor(); w = work_area(pt=p)
                    if p.y <= w.t + 2 and not self.maxed:
                        r = self.rect(); self.prev = (r.l, max(w.t, r.t), r.r - r.l, r.b - r.t)
                        self._set(w.l, w.t, w.r - w.l, w.b - w.t); self.maxed = True; self._notify()
            finally:
                self._busy = False
        threading.Thread(target=run, daemon=True).start()

    # --- kenardan boyutlandırma: edge = 'l','r','t','b','tl','tr','bl','br' ---
    def resize(self, edge):
        if not self.hwnd or self._busy or self.maxed: return
        self._busy = True
        def run():
            try:
                p0 = cursor(); r = self.rect(); L, T, R, B = r.l, r.t, r.r, r.b
                while lmb_down():
                    p = cursor(); dx, dy = p.x - p0.x, p.y - p0.y
                    l, t, rr, b = L, T, R, B
                    if "l" in edge: l = min(L + dx, R - self.min_w)
                    if "r" in edge: rr = max(R + dx, L + self.min_w)
                    if "t" in edge: t = min(T + dy, B - self.min_h)
                    if "b" in edge: b = max(B + dy, T + self.min_h)
                    self._set(l, t, rr - l, b - t)
                    time.sleep(0.012)
            finally:
                self._busy = False
        threading.Thread(target=run, daemon=True).start()

def initial_size(frac_w=0.82, frac_h=0.86, max_w=1600, max_h=1000):
    w = work_area(pt=cursor())
    W, H = w.r - w.l, w.b - w.t
    return min(max_w, int(W * frac_w)), min(max_h, int(H * frac_h))
