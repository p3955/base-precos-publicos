"""Apaga da base os dados antigos que não servem mais para pesquisa de preço.

Uso: python coleta/limpar.py [--meses 14]

Mantém as compras publicadas nos últimos N meses (padrão 14). São 14 e não 12
porque o resultado (preço homologado) costuma sair meses depois da publicação:
uma compra publicada há 13 meses pode ter resultado dentro da janela de 12 meses
da pesquisa. O cache de resultados é podado pela mesma data.
"""
import argparse
import datetime as dt
import glob
import os

import pyarrow.compute as pc
import pyarrow.parquet as pq

RAIZ = os.path.join(os.path.dirname(__file__), "..", "dados")

ap = argparse.ArgumentParser()
ap.add_argument("--meses", type=int, default=14)
a = ap.parse_args()

hoje = dt.date.today()
m = hoje.year * 12 + hoje.month - 1 - a.meses
corte = dt.date(m // 12, m % 12 + 1, 1).isoformat()
print(f"Mantendo dados a partir de {corte}")

apagados = 0
for tabela in ("compras", "itens"):
    for arq in glob.glob(os.path.join(RAIZ, tabela, "*", "*", "*.parquet")):
        if os.path.basename(arq)[:10] < corte:
            os.remove(arq)
            apagados += 1
    for pasta in sorted(glob.glob(os.path.join(RAIZ, tabela, "*", "*")) +
                        glob.glob(os.path.join(RAIZ, tabela, "*")), reverse=True):
        if os.path.isdir(pasta) and not os.listdir(pasta):
            os.rmdir(pasta)

for arq in glob.glob(os.path.join(RAIZ, "resultados", "*.parquet")):
    t = pq.read_table(arq)
    if "data_resultado" not in t.column_names:
        continue
    datas = pc.fill_null(t["data_resultado"].cast("string"), "9999")
    manter = pc.greater_equal(datas, corte)
    if pc.all(manter).as_py():
        continue
    t = t.filter(manter)
    if t.num_rows:
        pq.write_table(t, arq, compression="zstd")
    else:
        os.remove(arq)
    apagados += 1

print(f"{apagados} arquivos apagados ou podados")
