"""Acesso às APIs públicas do PNCP (sem login)."""
import json
import random
import time
import urllib.error
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0 (base-precos-publicos; coleta de dados abertos)"}
CONSULTA = "https://pncp.gov.br/api/consulta/v1"
PNCP = "https://pncp.gov.br/api/pncp/v1"


def get_json(url, tentativas=10, timeout=180):
    """GET com novas tentativas. Devolve None para 404/204 (sem dados).

    O PNCP limita o número de requisições (HTTP 429): nesse caso espera
    o tempo pedido pelo servidor (Retry-After) ou um tempo crescente.
    """
    erro = None
    for i in range(tentativas):
        espera = min(300, 5 * 2 ** i)
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                corpo = r.read()
                return json.loads(corpo) if corpo else None
        except urllib.error.HTTPError as e:
            if e.code in (404, 204):
                return None
            erro = e
            if e.code == 429:
                ra = e.headers.get("Retry-After")
                if ra and ra.isdigit():
                    espera = max(espera, int(ra))
                espera = max(espera, 30)
        except Exception as e:  # timeout, conexão, JSON truncado
            erro = e
        time.sleep(espera + random.uniform(0, 5))
    raise RuntimeError(f"falhou após {tentativas} tentativas: {url} ({erro})")


def pagina_contratacoes(dia, modalidade, pagina, tamanho=50):
    q = urllib.parse.urlencode({
        "dataInicial": dia.replace("-", ""), "dataFinal": dia.replace("-", ""),
        "codigoModalidadeContratacao": modalidade,
        "pagina": pagina, "tamanhoPagina": tamanho,
    })
    return get_json(f"{CONSULTA}/contratacoes/publicacao?{q}")


def itens_da_compra(cnpj, ano, seq):
    out, pag = [], 1
    while True:
        d = get_json(f"{PNCP}/orgaos/{cnpj}/compras/{ano}/{seq}/itens?pagina={pag}&tamanhoPagina=500")
        if not d:
            break
        out += d
        if len(d) < 500:
            break
        pag += 1
    return out


def resultados_do_item(cnpj, ano, seq, n):
    return get_json(f"{PNCP}/orgaos/{cnpj}/compras/{ano}/{seq}/itens/{n}/resultados") or []
