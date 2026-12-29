"""Çevirisi eksik metin var mı? (python test/dil_testi.py)"""
import ast, os, re, sys
K = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, K)
import ortak
bad = []
for fn in ("app.py", "installer.py", "ortak.py"):
    for n in ast.walk(ast.parse(open(os.path.join(K, fn), encoding="utf-8").read())):
        if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "tr":
            for c in ast.walk(n):
                if isinstance(c, ast.Constant) and isinstance(c.value, str) and c.value not in ortak.EN: bad.append((fn, c.value))
js = open(os.path.join(K, "dil.js"), encoding="utf-8").read()
en = dict(re.findall(r"'([^'\n]+)':'([^'\n]*)'", js))
for k, v in en.items():
    if sorted(re.findall(r"\{\d\}", k)) != sorted(re.findall(r"\{\d\}", v)): bad.append(("yer tutucu", k))
for fn in ("editor.html", "installer.html", "kaldir.html"):
    s = open(os.path.join(K, fn), encoding="utf-8").read()
    for k in re.findall(r"(?:\bT|aiStatus|setInfo)\('([^']+)'", s) + re.findall(r"[?:]'([^']*[çğıöşüÇĞİÖŞÜ][^']*)'(?=[:)])", s):
        if k not in en: bad.append((fn, k))
    for a, b in re.findall(r"\bn:'([^']+)',k:.*?\bd:'([^']+)'", s):
        bad += [(fn, k) for k in (a, b) if k not in en]
print("EKSİK:" if bad else "tamam", *bad, sep="\n"); sys.exit(bool(bad))
