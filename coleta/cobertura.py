"""Mostra o período coberto pela base e os dias que ainda faltam.

Uso: python coleta/cobertura.py [--desde 2026-01-01]
"""
import argparse
import datetime as dt
import glob
import os

RAIZ = os.path.join(os.path.dirname(__file__), "..", "dados")

ap = argparse.ArgumentParser()
ap.add_argument("--desde", default="2026-01-01")
a = ap.parse_args()

tem = {os.path.basename(f)[:10] for f in glob.glob(os.path.join(RAIZ, "itens", "*", "*", "*.parquet"))}
d0 = dt.date.fromisoformat(a.desde)
d1 = dt.date.today() - dt.timedelta(days=1)
faltam, d = [], d0
while d <= d1:
    if d.isoformat() not in tem:
        faltam.append(d.isoformat())
    d += dt.timedelta(days=1)
print(f"Base: {len(tem)} dias coletados; primeiro {min(tem) if tem else '-'}, último {max(tem) if tem else '-'}")
print(f"Faltam {len(faltam)} dias entre {d0} e {d1}" + (":" if faltam else "."))
for x in faltam:
    print(" ", x)
