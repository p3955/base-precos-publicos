"""Coleta diária do PNCP: compras publicadas em cada dia e seus itens.

Uso:
  python coleta/coletar.py --de 2026-11-01 --ate 2026-11-30
  python coleta/coletar.py --ontem

Grava um arquivo Parquet por dia em
  dados/compras/AAAA/MM/AAAA-MM-DD.parquet
  dados/itens/AAAA/MM/AAAA-MM-DD.parquet
Dias já coletados são pulados (use --refazer para coletar de novo).
Os preços homologados (resultados) são buscados sob demanda por consultar.py.
"""
import argparse
import datetime as dt
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import pyarrow as pa
import pyarrow.parquet as pq

sys.path.insert(0, os.path.dirname(__file__))
import pncp  # noqa: E402

RAIZ = os.path.join(os.path.dirname(__file__), "..", "dados")
# 4 concorrência eletr., 5 concorrência presencial, 6 pregão eletr.,
# 7 pregão presencial, 8 dispensa
MODALIDADES = [6, 8, 4, 7, 5]
THREADS = int(os.environ.get("THREADS", "4"))


def caminho(tabela, dia):
    a, m, _ = dia.split("-")
    return os.path.join(RAIZ, tabela, a, m, f"{dia}.parquet")


def compras_do_dia(dia):
    linhas = []
    for mod in MODALIDADES:
        p1 = pncp.pagina_contratacoes(dia, mod, 1)
        if not p1 or not p1.get("data"):
            continue
        paginas = [p1] + [None] * (p1["totalPaginas"] - 1)
        with ThreadPoolExecutor(THREADS) as ex:
            resto = list(ex.map(lambda p: pncp.pagina_contratacoes(dia, mod, p),
                                range(2, p1["totalPaginas"] + 1)))
        paginas[1:] = resto
        for pg in paginas:
            for c in (pg or {}).get("data", []):
                o, u = c.get("orgaoEntidade") or {}, c.get("unidadeOrgao") or {}
                linhas.append({
                    "id_compra": c["numeroControlePNCP"],
                    "cnpj": o.get("cnpj"), "ano": c.get("anoCompra"),
                    "seq": c.get("sequencialCompra"),
                    "orgao": o.get("razaoSocial"), "esfera": o.get("esferaId"),
                    "poder": o.get("poderId"),
                    "unidade": u.get("nomeUnidade"), "municipio": u.get("municipioNome"),
                    "ibge": u.get("codigoIbge"), "uf": u.get("ufSigla"),
                    "modalidade_id": c.get("modalidadeId"),
                    "modalidade": c.get("modalidadeNome"),
                    "srp": c.get("srp"), "objeto": c.get("objetoCompra"),
                    "processo": c.get("processo"),
                    "situacao": c.get("situacaoCompraNome"),
                    "data_publicacao": c.get("dataPublicacaoPncp"),
                    "data_abertura": c.get("dataAberturaProposta"),
                    "valor_estimado": c.get("valorTotalEstimado"),
                    "valor_homologado": c.get("valorTotalHomologado"),
                    "link_origem": c.get("linkSistemaOrigem"),
                    "sistema": c.get("usuarioNome"),
                })
    # o PNCP às vezes repete registros entre páginas
    vistos, unicos = set(), []
    for l in linhas:
        if l["id_compra"] not in vistos:
            vistos.add(l["id_compra"])
            unicos.append(l)
    return unicos


def itens(compra):
    try:
        brutos = pncp.itens_da_compra(compra["cnpj"], compra["ano"], compra["seq"])
    except RuntimeError as e:
        print("  aviso:", e, flush=True)
        return None
    out = []
    for i in brutos:
        out.append({
            "id_compra": compra["id_compra"],
            "n_item": i.get("numeroItem"),
            "descricao": i.get("descricao"),
            "complemento": i.get("informacaoComplementar"),
            "tipo": i.get("materialOuServico"),
            "unidade_medida": i.get("unidadeMedida"),
            "quantidade": i.get("quantidade"),
            "valor_unit_estimado": i.get("valorUnitarioEstimado"),
            "valor_total_estimado": i.get("valorTotal"),
            "sigiloso": i.get("orcamentoSigiloso"),
            "criterio": i.get("criterioJulgamentoNome"),
            "situacao_item": i.get("situacaoCompraItemNome"),
            "tem_resultado": i.get("temResultado"),
            "catalogo_codigo": i.get("catalogoCodigoItem"),
            "ncm": i.get("ncmNbsCodigo"),
            "categoria": i.get("itemCategoriaNome"),
        })
    return out


SCHEMA_COMPRAS = None  # inferido


def gravar(tabela, dia, linhas):
    arq = caminho(tabela, dia)
    os.makedirs(os.path.dirname(arq), exist_ok=True)
    tmp = arq + ".tmp"
    pq.write_table(pa.Table.from_pylist(linhas), tmp, compression="zstd")
    os.replace(tmp, arq)


def coletar_dia(dia, refazer=False):
    if not refazer and os.path.exists(caminho("itens", dia)):
        print(dia, "já coletado", flush=True)
        return
    t = time.time()
    compras = compras_do_dia(dia)
    with ThreadPoolExecutor(THREADS) as ex:
        res = list(ex.map(itens, compras))
    falhas = sum(r is None for r in res)
    todos = [x for r in res if r for x in r]
    if not compras:
        print(dia, "sem compras", flush=True)
    gravar("compras", dia, compras or [{"id_compra": None}])
    gravar("itens", dia, todos or [{"id_compra": None}])
    print(f"{dia}: {len(compras)} compras, {len(todos)} itens, "
          f"{falhas} falhas, {time.time() - t:.0f}s", flush=True)
    if falhas > max(5, 0.02 * len(compras)):
        # muitas falhas: apaga para tentar de novo na próxima execução
        os.remove(caminho("itens", dia))
        raise SystemExit(f"{dia}: falhas demais ({falhas}); será refeito")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--de")
    ap.add_argument("--ate")
    ap.add_argument("--ontem", action="store_true")
    ap.add_argument("--refazer", action="store_true")
    a = ap.parse_args()
    if a.ontem:
        hoje = dt.date.today()
        # últimos 14 dias: recupera dias que falharam em execuções anteriores
        # (o PNCP às vezes fica fora do ar ou com o certificado inválido)
        dias = [hoje - dt.timedelta(days=k) for k in range(1, 15)]
        dias.reverse()
    else:
        d0, d1 = dt.date.fromisoformat(a.de), dt.date.fromisoformat(a.ate or a.de)
        dias = [d0 + dt.timedelta(days=k) for k in range((d1 - d0).days + 1)]
    erros = []
    for d in dias:
        try:
            coletar_dia(d.isoformat(), a.refazer)
        except SystemExit as e:
            print(e, flush=True)
            erros.append(d)
        except Exception as e:  # um dia com erro não derruba os outros
            print(f"{d}: erro, será refeito na próxima execução ({e})", flush=True)
            erros.append(d)
    if a.ontem:
        # na rotina diária, só acusa erro se um dia saiu da janela sem ser coletado
        perdidos = [d for d in erros if d == dias[0]]
        if perdidos:
            print(f"ATENÇÃO: {perdidos[0]} não foi coletado em 14 tentativas diárias", flush=True)
            sys.exit(1)
    elif erros:
        sys.exit(1)


if __name__ == "__main__":
    main()
