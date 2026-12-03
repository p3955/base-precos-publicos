# Metodologia de pesquisa de preços para contratações públicas — configuração para o Claude

Versão 9 — 03/12/2026

Este arquivo é a configuração padrão para fazer uma pesquisa de preços com o Claude. Qualquer pessoa pode entregá-lo ao Claude junto com a lista de itens e o Termo de Referência (TR). Ele descreve o método, não os resultados de nenhuma pesquisa específica. As características de cada item (o que é essencial, que materiais são equivalentes ou superiores etc.) são definidas a cada pesquisa a partir do TR, conforme a seção 4.

## 1. Princípios

- **Pesquisa independente:** cada pesquisa começa do zero. Não há comparação com preços de pesquisas, contratos ou ordens de fornecimento anteriores.
- **Fontes públicas como regra:** contratações similares publicadas no PNCP, consultadas na base própria (seção 5.0), e Painel de Preços/Compras.gov.br (Lei 14.133/2021, art. 23, § 1º, I e II; IN 65/2021, art. 5º, § 1º). Sites especializados e cotação com fornecedores só como exceção (seções 5.5 e 6).
- **O TR manda:** a especificação de referência é a do TR do objeto.
- **Método antes do resultado:** os critérios de correspondência, tolerância, saneamento e estimativa são fixados antes de olhar os preços e não mudam conforme o resultado.
- **Tudo comprovável:** cada preço usado tem fonte, link, documento e conferência.
- **Decisão do usuário:** quando o Claude usa amostras que não são idênticas ao TR, ele as destaca e explica as diferenças; quem decide se atendem é o servidor responsável pela pesquisa.

## 2. Fluxo

1. O usuário envia a lista de itens e o TR.
2. O Claude extrai do TR as características de cada item, separando **essenciais** e **secundárias** (seção 4), e envia essa lista ao usuário antes de buscar.
3. Busca dos candidatos na base própria (seções 5.0 e 5.1), no período e na abrangência da seção 3, seguindo as etapas da seção 5.3.
4. Verificação de cada candidato (descrição do item e, quando preciso, TR/edital da compra de origem) e revisão manual das amostras válidas.
5. Saneamento (seção 7) e estimativa (seção 8).
6. Conferência de cada preço válido contra o resultado homologado no PNCP e download dos documentos (seção 10).
7. Entrega: planilha (seção 9) e pacote de documentos (seção 10). Se houver amostras da etapa 4, o usuário as revisa; o Claude retira as que ele rejeitar e refaz o cálculo.

## 3. Período, abrangência e esfera

- **Período:** prioridade para compras com resultado nos **últimos 180 dias**; se não houver 3 amostras válidas, amplia para **12 meses**. Não se usa prazo maior.
- **Abrangência:** estado do órgão e estados vizinhos → região → Brasil. (Configuração atual: PI, CE e MA → Nordeste → Brasil.)
- **Ordem de ampliação:** especificação > período > região. Primeiro se esgota a etapa mais próxima do TR; dentro dela, o período; dentro do período, a região.
- **Esfera:** todas (federal, estadual, municipal, autarquias e conselhos).
- **Quantidade comparável (Lei 14.133, art. 23, caput — quantidades e economia de escala):** em cada combinação de etapa, período e região, usam-se primeiro as compras com quantidade homologada de até 10 vezes a quantidade a contratar (mínimo de 20 unidades). Lotes maiores só entram se, mesmo no Brasil e em 12 meses, não houver 3 amostras válidas de porte comparável; nesse caso, isso fica registrado na observação do item.

## 4. Características do item

A cada pesquisa, o Claude monta para cada item, a partir do TR:
- **Essenciais:** definem o item e eliminam o candidato que as contrariar — tipo e função do bem, componentes que o compõem, dimensões, quantidades (gavetas, portas, peças), material e espessuras, desempenho, certificações exigidas.
- **Secundárias:** detalhes que não mudam a natureza do item (cor, acabamento, acessórios menores). São registradas, sem eliminar.
- **Material do TR primeiro:** nas etapas 1 e 2 só entram amostras do material exigido no TR (ou da mesma família, indicada na lista de características — ex.: MDP e MDF como painéis de madeira reconstituída). Amostra de outro material, mesmo tecnicamente equivalente ou superior (ex.: compensado ou madeira no lugar de MDP), só entra a partir da etapa 3 e só se não houver 3 amostras válidas do material do TR naquela etapa; nesse caso, isso fica registrado na observação do item.
- **Material inferior:** a lista indica quais materiais não são aceitos em nenhuma etapa. Na dúvida, o material fica como "não confirmado".
- **Tipo e função:** um bem de outro tipo ou com outra função não conta, mesmo que tenha dimensões e materiais compatíveis.
- **Contexto de uso (essencial):** antes de buscar, o Claude define para cada item a **classe de uso** que o contexto da compra exige — por exemplo doméstico, comercial ou profissional/industrial; uso eventual ou intensivo; posto de trabalho de longa permanência. A classe vem da finalidade descrita no TR/lista (ex.: lavanderia comunitária com operação diária) e entra na lista de características essenciais enviada ao usuário. Candidato de classe inferior é divergente, mesmo que cumpra a descrição literal.
- **Descrição ampla ou ambígua:** quando a descrição admite produtos de classes muito diferentes (ex.: "cadeira de estrutura plástica/metálica" serve tanto para cadeira monobloco quanto para cadeira de refeitório com estrutura metálica), a pesquisa não escolhe a classe mais barata por padrão: define a classe pelo contexto de uso e, se ainda houver dúvida, pergunta ao usuário na lista de características, antes de buscar.
- **Marcas:** marca ou modelo citado em orçamento de referência não é critério de correspondência. No máximo, ajuda a entender a classe de uso pretendida.

### Tolerância de dimensões

| Situação | Tolerância |
| --- | --- |
| Igual ao TR (etapas 1 e 2) | ±3%, com mínimo de 20 mm |
| Superior (etapa 3) | até +15%; nenhuma dimensão menor que a do TR |
| Similar (etapa 4) | de −20% a +30% em cada dimensão |

- Mais unidades de um componente (gavetas, portas, prateleiras) contam como superior; menos eliminam, inclusive na etapa 4.

## 5. Correspondência

### 5.0 Base própria de compras públicas (fonte principal)
Base com **todas as compras publicadas no PNCP desde 01/01/2026** (pregões, concorrências e dispensas; todas as esferas e UFs), com os itens de cada compra, atualizada todo dia. Repositório público, sem login: https://github.com/p3955/base-precos-publicos

Como usar, no ambiente do Claude (terminal):
1. Obter a base e as dependências:
   `git clone --depth 1 https://github.com/p3955/base-precos-publicos` e `pip install pyarrow duckdb` (com `--break-system-packages`, se o ambiente pedir). O clone pode levar alguns minutos: dar tempo de sobra ao comando, sem interromper.
2. Verificar a cobertura: `python coleta/cobertura.py`. Lista os dias que ainda faltam na base.
3. Buscar os itens: `python coleta/consultar.py --termos <termo1> <termo2> "<alt1>|<alt2>" --sem <palavras a excluir> --desde <AAAA-MM-DD> --tipo M --resultados --saida candidatos.csv`
   - `--termos`: todas as palavras precisam aparecer na descrição do item (sem acento, sem diferença de maiúsculas); `|` separa alternativas dentro de um termo. Usar radicais (ex.: `gavet` pega gaveta e gaveteiro).
   - `--sem`: descarta itens que contenham qualquer dessas palavras (ex.: infantil, escolar, residencial).
   - `--tipo M` para materiais, `S` para serviços. `--uf` restringe UFs.
   - `--desde`: data de publicação da compra; usar 14 meses antes da data da pesquisa (ou o início da base), porque o resultado costuma sair meses depois da publicação. O filtro de 180 dias / 12 meses da seção 3 é aplicado depois, sobre a coluna `data_resultado`.
   - `--resultados`: busca no PNCP o preço homologado (`valor_unit_homologado`), a quantidade homologada, o fornecedor e a data do resultado de cada item encontrado. Só os itens com resultado voltam. Os resultados ficam em cache na pasta `dados/resultados`.
   - Fazer várias buscas por item, com sinônimos e grafias diferentes, e juntar os resultados sem repetir (chave: `id_compra` + `n_item`).
4. A saída traz, por item: órgão, UF, município, esfera, modalidade, objeto da compra, número de controle PNCP (`id_compra`), número do item, descrição, complemento, unidade, quantidade, valor estimado pelo órgão, valor homologado, fornecedor e data do resultado. A verificação das características (seção 5.2) é feita sobre a descrição e o complemento e, quando preciso, sobre o edital/TR da compra (seção 5.1).

**Dias que faltam na base ou período anterior a 2026:** completar com a busca por texto do PNCP (seção 5.1) só para essas datas e registrar na aba Metodologia quais dias foram completados assim. Se o clone da base não for possível no ambiente, usar as fontes da seção 5.1 e registrar isso na aba Metodologia.

### 5.1 Busca complementar
- **Edital/TR da compra de origem:** `https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}/arquivos` (o `id_compra` da base tem o formato `{cnpj}-1-{seq}/{ano}`).
- **Por catálogo:** Painel de Preços/Compras.gov.br, pelos PDMs e códigos CATMAT/CATSER do item.
- **Por texto no PNCP** (só para dias fora da base), com os termos que distinguem o item, lendo a descrição, as informações complementares e, quando preciso, o TR/edital de cada compra. O item é localizado no documento da compra pelo seu número.

### 5.2 Classificação de cada candidato
- **Equivalente ou superior:** cumpre as dimensões e todas as características essenciais.
- **Similar:** cumpre as regras da etapa 4.
- **Divergente:** contraria alguma característica essencial. Fica fora.
- **Não confirmado:** a informação essencial não aparece na descrição nem no edital. Fica fora.

### 5.3 Etapas (em ordem; passa-se à seguinte só se a anterior não der 3 amostras válidas)
1. **Exato com certificação:** igual ao TR, com a certificação exigida confirmada no TR/edital da compra de origem.
2. **Exato sem certificação:** igual ao TR nas características físicas, sem certificação confirmada.
3. **Igual ou superior:** cada característica igual ou melhor, dimensões até +15%.
4. **Similar com alerta** (fontes públicas):
   - mesmo tipo e mesma função do bem;
   - material e espessuras iguais ou superiores, sem exceção;
   - todos os componentes essenciais presentes, em quantidade igual ou maior;
   - dimensões dentro da tolerância da etapa 4;
   - cada diferença descrita na amostra, com o valor do TR e o percentual (ex.: "profundidade 800 mm — TR 900 mm, −11%");
   - amostra destacada na planilha (seção 9) para o usuário decidir;
   - **alerta explícito obrigatório** no item (seção 9.1).

A etapa usada aparece na planilha.

### 5.4 Conjuntos e composição
Se não houver amostra do conjunto, pode-se decompor em componentes, cada um seguindo as mesmas etapas. No mapa de preços, cada componente vira uma sublinha (ex.: 9.1, 9.2) com a especificação, a unidade, a **quantidade por conjunto** (editável), o preço unitário estimado e a fonte; o preço do conjunto é a soma dos componentes, por fórmula, para que a quantidade possa ser alterada depois. Conjuntos de origem com peças a mais que o item não contam, porque o preço inclui o que não foi pedido.

### 5.5 Quando as fontes públicas não dão amostra suficiente (depois da etapa 4)
Vale como "sem amostra suficiente" também o caso em que o saneamento deixa menos de 3 preços válidos.

Para conjuntos, antes de sair das fontes públicas, tenta-se a composição só com componentes das fontes públicas (seção 5.4), cada componente pelas etapas 1 a 4. Depois:
1. **Sites especializados** com o item completo, nas etapas 1 a 4 (seção 6).
2. **Composição mista:** componentes que tiveram amostra suficiente nas fontes públicas ficam com elas; só os que faltam vêm dos sites (seção 5.4).
3. **Último recurso:** registrar "Sugere-se cotação direta com fornecedores (IN 65/2021, art. 5º, IV)" **ou** "Sugere-se revisar a especificação do TR", conforme o caso, com o registro da busca em PDF.
- Com 1 ou 2 amostras válidas: justificativa nos termos do art. 6º, § 4º, da IN 65/2021.
- Para item comum, antes de qualquer sugestão, o Claude revê a busca (termos, catálogo, etapas).

### 5.6 Alerta de desconto
Amostra com preço mais de 40% abaixo do valor estimado pelo próprio órgão de origem tem a especificação conferida antes de entrar no cálculo, e o alerta fica registrado na planilha.

## 6. Sites especializados (exceção)

- Usados só na situação da seção 5.5.
- Mesmas regras de correspondência (seções 4 e 5) e mesmo saneamento (seção 7).
- **Registro de cada preço:** URL, vendedor (e CNPJ, quando informado), preço à vista, data e hora da consulta e PDF da página.
- Se nenhum site acessível tiver o item, a busca é registrada em PDF (candidatos, preços, motivo da exclusão) no pacote.
- **Ressalva:** preço de varejo pode não refletir a escala e as condições de uma compra pública; isso é registrado na planilha.

## 7. Saneamento

Método do Manual de Pesquisa de Preços do STJ, corte único sobre o rol da etapa, período e região usados:
- acima de **130% da média** do rol = excessivamente elevado;
- abaixo de **70% da média** do rol = inexequível.

(IN 65/2021, art. 6º, § 3º.)

## 8. Estimativa

- **Média aritmética** das amostras válidas (depois do saneamento), sempre — qualquer que seja o coeficiente de variação. Mediana, menor e maior valor e coeficiente de variação continuam calculados e mostrados na planilha, só para informação.
- Coeficiente de variação acima de 25% é registrado na observação do item, com a provável causa (ex.: mistura de classes de produto), sem mudar o método.
- Mínimo de 3 amostras válidas; com menos, seção 5.5.

## 9. Planilha — modelo obrigatório

A entrega é **uma planilha com exatamente três abas, nesta ordem e com estes nomes: "Mapa de preços", "Amostras válidas" e "Metodologia"**. As colunas abaixo são obrigatórias, nesta ordem e com estes títulos, mesmo quando alguma ficar vazia. Não se resume a planilha a uma tabela única. (Se o ambiente oferecer planilha como artefato do tipo Sheets, ela é gerada como arquivo .xlsx com openpyxl e importada; se não, entrega-se o .xlsx.)

**Identificação dos itens:** só a numeração e as descrições do TR. Documentos de execução (ordem de fornecimento, ordem de serviço, contrato, empenho) não aparecem como referência — nem no título, nem em nomes de arquivos e pastas.

**Formatação geral:** cabeçalhos em negrito com fundo azul-claro (#DDE4EE); texto com quebra de linha e alinhado ao topo; valores em reais no formato `"R$" #,##0.00`; coeficiente de variação em `0.0%`; linhas e colunas de cabeçalho congeladas.

### Aba 1 — "Mapa de preços"
- Linha 1: título — "Pesquisa de preços — <objeto> (itens <nºs> do Termo de Referência)".
- Linha 2: referência e período — TR usado, data da consulta, janela de 180 dias / 12 meses, método de saneamento e estimativa.
- Linha 3: "Quantidade (em amarelo) é editável" + legenda da correspondência com o TR (1 = igual ao TR, com certificação; 2 = igual ao TR, sem certificação confirmada; 3 = igual ou superior; 4 = parecido com o TR, não idêntico).
- Linha 5: cabeçalho; dados a partir da linha 6, na ordem do TR. Congelar até a coluna C e a linha 5.

| Col. | Título | Conteúdo |
| --- | --- | --- |
| A | Item (TR) | número do item no TR (texto: "2", "9", "9.1") |
| B | Item | nome curto (ex.: "Gaveteiro volante") |
| C | Descrição (TR) | descrição resumida do TR |
| D | Unid. | unidade |
| E | Quantidade | editável, fundo amarelo (#FFF2CC) |
| F | Preço unitário estimado | valor; em conjunto composto, fórmula = soma (preço × quantidade) das sublinhas |
| G | Valor total estimado | fórmula `=IF(F<n>="","",E<n>*F<n>)` |
| H | Método | média ou composição |
| I | Etapa da busca | 1 a 4 |
| J | Amostras válidas | quantidade |
| K | Abrangência | região e período usados (ex.: "Brasil · 180 dias") |
| L | Média (válidas) | |
| M | Mediana (válidas) | |
| N | Menor (válidas) | |
| O | Maior (válidas) | |
| P | Coef. variação | |
| Q | Situação | "Estimado com base nas fontes públicas", alerta da seção 9.1, ou sugestão de cotação/revisão do TR |
| R | Observação | o que foi aceito, o que não foi confirmado, por que a região/período foi ampliado |

- **Conjuntos compostos:** logo abaixo do item, uma sublinha por componente (9.1, 9.2…), em itálico, com as mesmas colunas, quantidade por conjunto editável e a fonte na coluna K.
- **Linha final:** "TOTAL (itens com estimativa)" na coluna C e soma dos valores totais na coluna G, por fórmula (sem somar as sublinhas).

### Aba 2 — "Amostras válidas"
- Linha 1: título. Linha 2: o aviso da seção 9.1, se houver itens parecidos. Linha 3: cabeçalho; dados a partir da linha 4, ordenados pelo item do TR e pela amostra. Congelar até a coluna D e a linha 3.
- Só as amostras usadas no cálculo. Linhas de itens parecidos com fundo laranja-claro (#FCE4D6).

| Col. | Título |
| --- | --- |
| A | Item (TR) |
| B | Item (nome curto) |
| C | Amostra (nº) |
| D | Preço unitário (R$) — valor usado no cálculo |
| E | Etapa de correspondência |
| F | Diferenças em relação ao TR |
| G | Fonte |
| H | Dimensões |
| I | Certificação NBR exigida na compra? |
| J | Características verificadas |
| K | Alerta (desconto >40%, preço de varejo etc.) |
| L | UF |
| M | Município |
| N | Órgão |
| O | Esfera |
| P | Data do resultado / consulta |
| Q | Modalidade |
| R | Fornecedor |
| S | CNPJ/CPF |
| T | Quantidade |
| U | Unidade |
| V | Valor estimado pelo órgão (R$) |
| W | CATMAT |
| X | Nº de controle PNCP |
| Y | Item da compra |
| Z | Descrição do item |
| AA | Trecho do edital/TR da compra |
| AB | Página (PNCP ou site) |
| AC | Resultado homologado no PNCP (conferência) |
| AD | Conferência do preço |
| AE | Pasta no pacote |
| AF | Documentos comprobatórios |

### Aba 3 — "Metodologia"
Duas colunas (rótulo | texto), com blocos separados por uma linha em branco e títulos de bloco em negrito:
1. **Metodologia, fontes e base legal:** data da consulta; objeto.
2. **Características essenciais (do TR):** uma linha por item ("Item <nº> — <nome>": essenciais e secundárias); linha "Não aceitos".
3. **Ordem de busca:** Etapas 1 a 4; "Sem 3 amostras válidas"; Período; Abrangência; Saneamento; Estimativa; Alerta de desconto.
4. **Resumo por item:** candidatos verificados, equivalentes, etapa usada, abrangência, preços coletados, excluídos (elevados / inexequíveis), válidos; para itens sem amostra suficiente ou compostos, o caminho seguido.
5. **Verificação das amostras:** como foi feita; conferência dos preços; documentos (nome do pacote .zip).
6. **Fontes oficiais consultadas:** base própria (data da última atualização e dias completados por outra fonte), endpoints e termos de busca usados.
7. **Base legal:** Lei 14.133/2021, art. 23; IN 65/2021; Manual do STJ; TCU; ressalva sobre regulamento local.

### 9.1 Textos de alerta (itens parecidos)
Sempre que um item ou componente for estimado com itens parecidos (etapa 4), a planilha mostra, com fundo laranja e letra em destaque, textos curtos e didáticos, sem jargão interno (não citar "etapa 4"):
- **Mapa de preços, Situação do item:** "ATENÇÃO: não há amostras com as especificações exatas do TR. O preço foi calculado com itens parecidos. Confira as diferenças na aba Amostras válidas antes de usar este valor."
- **Sublinhas de componentes:** "ATENÇÃO: calculado com itens parecidos, não idênticos ao TR."
- **Aba Amostras válidas, acima da tabela:** "ATENÇÃO — linhas em laranja: não há amostras com as especificações exatas do TR para estes itens, então foram usados itens parecidos. Veja a coluna 'Diferenças em relação ao TR' e decida se cada um serve; os que não servirem saem do cálculo."
- **Etapa de cada amostra:** "Parecido com o TR, não idêntico (verificar)".
- O mesmo aviso, em linguagem simples, vai na mensagem de entrega ao usuário.

## 10. Documentos comprobatórios

- **Conferência:** antes da entrega, cada preço válido é conferido contra o resultado homologado do item no PNCP.
- **Pacote (.zip)**, com pastas `Item<nº do TR>_<nome curto>/Amostra<nº>_<UF>_R$<preço>` (componentes: `Item09.1_<nome>`), contendo para cada amostra a ata de registro de preços do fornecedor (localizada pelo CNPJ do fornecedor), quando publicada; o TR/edital da compra de origem; e um comprovante em PDF (fonte, link, data, fornecedor, preço, descrição).
- Preços de sites: PDF da página com data e hora da consulta.
- Itens sem amostra suficiente: PDF com o registro da busca.

## 11. Fontes

| Fonte | Endereço |
| --- | --- |
| Base própria (PNCP completo desde 2026) | https://github.com/p3955/base-precos-publicos |
| PNCP — busca | https://pncp.gov.br/api/search/ |
| PNCP — itens, resultados, arquivos, atas | https://pncp.gov.br/api/pncp/v1/orgaos/{cnpj}/compras/{ano}/{seq}/itens, /itens/{n}/resultados, /arquivos, /atas |
| PNCP — consulta | https://pncp.gov.br/api/consulta/v1/ |
| Painel de Preços / Compras.gov.br | https://dadosabertos.compras.gov.br/modulo-pesquisa-preco/1_consultarMaterial |
| Catálogo (PDM) | https://dadosabertos.compras.gov.br/modulo-material/3_consultarPdmMaterial |
| Contratações PNCP (14.133) | https://dadosabertos.compras.gov.br/modulo-contratacoes/1.1_consultarContratacoes_PNCP_14133_Id |
| Sites especializados (exceção) | os que estiverem acessíveis no ambiente (domínios liberados nas configurações do Claude) |

Observação técnica: a busca do PNCP exige cabeçalho User-Agent de navegador; o filtro de data do módulo de pesquisa de preço não é confiável, por isso a data do resultado é filtrada localmente.

## 12. Base legal

- **Lei nº 14.133/2021, art. 23:** valor estimado compatível com o mercado; § 1º, I (Painel de Preços), II (contratações similares, 1 ano), III (mídia especializada e sites), IV (fornecedores), V (notas fiscais).
- **IN SEGES/ME nº 65/2021:** art. 3º; art. 5º (§ 1º, prioridade aos incisos I e II); art. 6º (§ 3º, critérios de saneamento; § 4º, menos de 3 preços; § 6º, base única).
- **Manual de Pesquisa de Preços do STJ, 4ª edição:** saneamento (30% / 70% da média). A estimativa usa sempre a média das amostras válidas (IN 65/2021, art. 6º, caput, admite média, mediana ou menor valor).
- **TCU,** *Licitações e Contratos: Orientações e Jurisprudência*, itens 4.3.9.2 e 4.3.9.3.
- **Ressalva:** a IN 65/2021 é federal. Verificar se o órgão tem regulamento próprio (no Piauí, da SEPLAN-PI ou da CGE-PI); se tiver, ele prevalece e esta metodologia deve ser ajustada.

## 13. Histórico de versões

- **v1:** parâmetros iniciais (12 meses, estados próximos, mediana, saneamento 30% / 75%).
- **v2:** busca de item similar e composição de conjuntos; só amostras válidas, com documentos; sem comparação com preços anteriores; conferência no PNCP.
- **v3:** entrada pelo TR; características essenciais; busca por texto no PNCP; especificação acima da região; etapas exato → exato sem certificação → igual ou superior; alerta de desconto.
- **v4:** saneamento e estimativa pelo Manual do STJ; essenciais × secundárias; sites só como exceção; cotação só como último recurso.
- **v5:** prioridade para os últimos 180 dias, com ampliação para 12 meses; ordem especificação > período > região.
- **v6:** exceção em ordem: sites → composição mista → último recurso (cotação ou revisão do TR); registro da busca em PDF.
- **v7:** etapa 4, similar com alerta, nas fontes públicas, antes dos sites (tolerância de −20% a +30%, material igual ou superior, componentes completos, diferenças descritas, destaque em laranja e decisão do usuário); arquivo reescrito como metodologia genérica, sem especificidades de uma pesquisa.
- **v7.1:** textos de alerta curtos, didáticos e padronizados para itens estimados com itens parecidos (seção 9.1).
- **v7.2:** identificação só pelo TR (sem referência a ordem de fornecimento/contrato); nome curto do item nas primeiras colunas das abas; pastas do pacote pela numeração do TR.
- **v7.3:** modelo obrigatório da planilha, com as três abas e todas as colunas em ordem, formatação, fórmulas e congelamento (seção 9).
- **v8:** contexto de uso como característica essencial (classe doméstica/profissional, uso intensivo); descrição ambígua não cai na classe mais barata; marcas de orçamentos não são critério; prioridade para compras de quantidade comparável (até 10 vezes a quantidade a contratar, mínimo de 20 unidades).
- **v8.1:** estimativa sempre pela média das amostras válidas (sem troca para mediana quando o coeficiente de variação passa de 25%).
- **v8.2:** material do TR primeiro; outro material, mesmo equivalente, só a partir da etapa 3 e só na falta de amostras do material do TR.
- **v8.3:** correção monetária pelo IPCA (retirada na v9).
- **v9:** base própria com todas as compras do PNCP desde 2026 como fonte principal (seção 5.0), com busca nos itens e não só no título do edital; sem correção monetária.
