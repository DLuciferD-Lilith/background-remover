"""Yerel yapay zeka ile arka plan maskesi (BiRefNet-lite, ONNX). İnternet gerekmez."""
import os, numpy as np
from PIL import Image
import onnxruntime as ort

import sys
_dirs = ([sys._MEIPASS] if hasattr(sys, "_MEIPASS") else []) + [os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else os.path.dirname(os.path.abspath(__file__)),
         os.path.join(os.environ.get("LOCALAPPDATA", ""), "ArkaPlanSilici")]
MODEL = next((os.path.join(d, "birefnet_lite.onnx") for d in _dirs if os.path.isfile(os.path.join(d, "birefnet_lite.onnx"))),
             os.path.join(_dirs[-1], "birefnet_lite.onnx"))
_sess = None

def _session():
    global _sess
    if _sess is None:
        # Ekran kartı (DirectML) kullanılmaz: tam yükte bilgisayarı donduruyordu (7 Ara 2026).
        # İşlemcinin 4 çekirdeği, düşük öncelik: ~8 sn, sistem rahat kalır.
        try:
            import ctypes
            ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)  # BELOW_NORMAL
        except Exception:
            pass
        so = ort.SessionOptions()
        so.intra_op_num_threads = 4
        so.inter_op_num_threads = 1
        so.add_session_config_entry("session.intra_op.allow_spinning", "0")
        so.enable_cpu_mem_arena = False  # iş bitince belleği geri ver (yoksa 6-11 GB tutuyordu)
        so.enable_mem_pattern = False
        _sess = ort.InferenceSession(MODEL, so, providers=["CPUExecutionProvider"])
    return _sess

def mask(img: Image.Image) -> Image.Image:
    """Ön plan maskesi döndürür (L modu, resimle aynı boyut, 255 = kalacak)."""
    s = _session()
    inp = s.get_inputs()[0]
    rgb = img.convert("RGB")
    x = np.asarray(rgb.resize((1024, 1024), Image.BICUBIC), dtype=np.float32) / 255.0
    x = (x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]
    x = x.transpose(2, 0, 1)[None].astype(np.float32)
    out = s.run(None, {inp.name: x})[-1][0, 0]
    if out.min() < 0 or out.max() > 1:
        out = 1 / (1 + np.exp(-out))
    m = Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "L")
    return m.resize(rgb.size, Image.BICUBIC)

if __name__ == "__main__":
    import sys, time
    t = time.time(); im = Image.open(sys.argv[1]); m = mask(im)
    im = im.convert("RGBA"); im.putalpha(m); im.save(sys.argv[2])
    print("ok", round(time.time() - t, 1), "sn")
