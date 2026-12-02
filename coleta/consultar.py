"""Consulta a base local e busca os preços homologados sob demanda.

Exemplo:
  python coleta/consultar.py --termos "mesa" "gaveta" --sem infantil escolar \
      --desde 2025-11-01 --tipo M --resultados --saida /tmp/mesa.csv

--termos: todas as palavras precisam aparecer na descrição (sem acento, sem caixa).
  Use | para alternativas dentro de um termo: "mdp|mdf".
--sem: descarta itens que contenham qualquer dessas palavras.
--resultados: consulta o PNCP para trazer o valor homologado e o fornecedor
  (uma chamada por compra e uma por item com resultado) e guarda em cache.
"""
import argparse
import warnings
import glob
import os
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(__file__))
import pncp  # noqa: E402

warnings.filterwarnings("ignore", category=UserWarning)

RAIZ = os.path.join(os.path.dirname(__file__), "..", "dados")
CACHE = os.path.join(RAIZ, "resultados")


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def buscar(termos, sem=(), desde=None, ate=None, tipo=None, uf=None, limite=None):
    con = duckdb.connect()
    itens = os.path.join(RAIZ, "itens", "*", "*", "*.parquet")
    compras = os.path.join(RAIZ, "compras", "*", "*", "*.parquet")
    txt = "strip_accents(lower(i.descricao || ' ' || coalesce(i.complemento,'')))"
    cond, par = [], []
    for t in termos:
        alts = [norm(x) for x in t.split("|")]
        cond.append("(" + " or ".join(f"{txt} like ?" for _ in alts) + ")")
        par += [f"%{x}%" for x in alts]
    for t in sem:
        cond.append(f"{txt} not like ?")
        par.append(f"%{norm(t)}%")
    if desde:
        cond.append("c.data_publicacao >= ?"); par.append(desde)
    if ate:
        cond.append("c.data_publicacao < ?"); par.append(ate)
    if tipo:
        cond.append("i.tipo = ?"); par.append(tipo)
    if uf:
        cond.append("c.uf in (" + ",".join("?" * len(uf)) + ")"); par += list(uf)
    sql = f"""
      select c.id_compra, c.cnpj, c.ano, c.seq, c.orgao, c.esfera, c.unidade,
             c.municipio, c.uf, c.modalidade, c.srp, c.objeto, c.data_publicacao,
             i.n_item, i.descricao, i.complemento, i.tipo, i.unidade_medida,
             i.quantidade, i.valor_unit_estimado, i.sigiloso, i.catalogo_codigo
      from read_parquet('{itens}', union_by_name=true) i
      join read_parquet('{compras}', union_by_name=true) c using (id_compra)
      where {' and '.join(cond) if cond else 'true'}
      order by c.data_publicacao desc
      {f'limit {int(limite)}' if limite else ''}"""
    r = con.execute(sql, par)
    return r.to_arrow_table() if hasattr(r, 'to_arrow_table') else r.fetch_arrow_table()


def _cache():
    arqs = glob.glob(os.path.join(CACHE, "*.parquet"))
    if not arqs:
        return {}
    t = duckdb.connect().execute(
        f"select * from read_parquet({arqs!r}, union_by_name=true)").fetchall()
    cols = [d[0] for d in duckdb.connect().execute(
        f"describe select * from read_parquet({arqs!r}, union_by_name=true)").fetchall()]
    out = {}
    for row in t:
        r = dict(zip(cols, row))
        out.setdefault((r["id_compra"], r["n_item"]), []).append(r)
    return out


def resultados(tab, threads=8, salvar=True):
    """Devolve lista de dicts com os resultados (homologados) dos itens da tabela."""
    linhas = tab.to_pylist()
    cache = _cache()
    falta = [l for l in linhas if (l["id_compra"], l["n_item"]) not in cache]
    compras = {}
    for l in falta:
        compras.setdefault(l["id_compra"], l)

    # 1) uma chamada por compra para saber quais itens já têm resultado
    def itens_com_resultado(c):
        try:
            its = pncp.itens_da_compra(c["cnpj"], c["ano"], c["seq"])
        except RuntimeError:
            return c["id_compra"], None
        return c["id_compra"], {i["numeroItem"] for i in its if i.get("temResultado")}

    with ThreadPoolExecutor(threads) as ex:
        com_res = dict(ex.map(itens_com_resultado, compras.values()))
    alvo = [l for l in falta if com_res.get(l["id_compra"]) and l["n_item"] in com_res[l["id_compra"]]]

    # 2) uma chamada por item com resultado
    def res_item(l):
        try:
            rs = pncp.resultados_do_item(l["cnpj"], l["ano"], l["seq"], l["n_item"])
        except RuntimeError:
            return []
        return [{
            "id_compra": l["id_compra"], "n_item": l["n_item"],
            "sequencial_resultado": r.get("sequencialResultado"),
            "valor_unit_homologado": r.get("valorUnitarioHomologado"),
            "quantidade_homologada": r.get("quantidadeHomologada"),
            "valor_total_homologado": r.get("valorTotalHomologado"),
            "percentual_desconto": r.get("percentualDesconto"),
            "fornecedor_ni": r.get("niFornecedor"),
            "fornecedor": r.get("nomeRazaoSocialFornecedor"),
            "porte_fornecedor": r.get("porteFornecedorNome"),
            "data_resultado": r.get("dataResultado"),
            "situacao_resultado": r.get("situacaoCompraItemResultadoNome"),
        } for r in rs]

    with ThreadPoolExecutor(threads) as ex:
        novos = [r for rs in ex.map(res_item, alvo) for r in rs]
    if salvar and novos:
        os.makedirs(CACHE, exist_ok=True)
        import datetime as dt
        nome = dt.datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".parquet"
        pq.write_table(pa.Table.from_pylist(novos), os.path.join(CACHE, nome), compression="zstd")
    for r in novos:
        cache.setdefault((r["id_compra"], r["n_item"]), []).append(r)
    out = []
    for l in linhas:
        for r in cache.get((l["id_compra"], l["n_item"]), []):
            if r.get("valor_unit_homologado") is not None:
                out.append({**l, **r})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--termos", nargs="+", required=True)
    ap.add_argument("--sem", nargs="*", default=[])
    ap.add_argument("--desde")
    ap.add_argument("--ate")
    ap.add_argument("--tipo", choices=["M", "S"])
    ap.add_argument("--uf", nargs="*")
    ap.add_argument("--limite", type=int)
    ap.add_argument("--resultados", action="store_true")
    ap.add_argument("--saida")
    a = ap.parse_args()
    tab = buscar(a.termos, a.sem, a.desde, a.ate, a.tipo, a.uf, a.limite)
    print(f"{tab.num_rows} itens encontrados", file=sys.stderr)
    if a.resultados:
        rows = resultados(tab)
        print(f"{len(rows)} itens com preço homologado", file=sys.stderr)
        tab = pa.Table.from_pylist(rows) if rows else tab.slice(0, 0)
    if a.saida:
        import pyarrow.csv as pc
        pc.write_csv(tab, a.saida)
    else:
        print(tab.to_pandas().to_string(max_colwidth=60, max_rows=50))


if __name__ == "__main__":
    main()
