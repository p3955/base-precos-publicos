# Base de preços públicos

Base própria de compras públicas, coletada automaticamente do
[PNCP](https://pncp.gov.br) (dados abertos, sem login), para pesquisas de preço
feitas pelo Claude seguindo a metodologia de pesquisa de preços.

## O que é coletado

Todo dia, as compras publicadas no PNCP no dia anterior, de todo o país e de
todas as esferas (federal, estadual, municipal), nas modalidades:
pregão (eletrônico e presencial), concorrência (eletrônica e presencial) e dispensa.

| Pasta | Conteúdo |
|---|---|
| `dados/compras/AAAA/MM/` | uma linha por compra: órgão, UF, município, modalidade, objeto, data, valores |
| `dados/itens/AAAA/MM/` | uma linha por item: descrição, unidade, quantidade, valor unitário estimado |
| `dados/resultados/` | preços homologados e fornecedores, buscados sob demanda e guardados em cache |

Os preços homologados saem depois da publicação (às vezes meses depois). Por isso
não são coletados no dia: `consultar.py` busca no PNCP o resultado dos itens que
casam com a pesquisa e guarda o que encontrou.

## Rotinas automáticas (GitHub Actions)

- **Coleta diária** (`coleta-diaria.yml`): roda todo dia às 06:17 (Brasília) e
  coleta os dias das últimas duas semanas que ainda faltam (recupera falhas do PNCP) e apaga os dados com mais de 14 meses (`coleta/limpar.py`).
- **Carga histórica** (`carga-historica.yml`): execução manual, qualquer período
  (aba *Actions* → *Carga histórica* → *Run workflow* → informar o primeiro e o último mês, `AAAA-MM`).

## Consulta

```bash
pip install -r requirements.txt
python coleta/consultar.py --termos mesa gaveta "mdp|mdf" --sem infantil escolar \
    --desde 2025-12-01 --tipo M --resultados --saida mesa.csv
```

Nenhuma senha ou chave é usada: todas as fontes são públicas.
