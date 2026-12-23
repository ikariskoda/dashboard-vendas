# Dashboard Interativo de Vendas

Painel em Streamlit com as vendas de uma loja fictícia de tecnologia. São 180
vendas, de 02/01/2026 a 29/11/2026, e dá para filtrar tudo com o mouse e ver os
números e os gráficos mudarem na hora. A ideia era pegar uma análise que só gerava
gráficos fixos e transformar num painel que qualquer pessoa do time consegue usar
sem tocar no código.

## O que aparece na tela

No topo ficam quatro indicadores: receita total, ticket médio por venda, número de
vendas e o período das vendas do recorte (primeira e última data depois dos
filtros). Abaixo vêm cinco gráficos: receita mensal, receita por categoria, receita
por região, top 5 produtos por receita e receita por dia da semana. No fim tem a
tabela com as vendas filtradas e um botão para baixar esse recorte em CSV.

## Filtros

A barra lateral tem quatro filtros, e eles se combinam:

- **Mês**: de 2026-01 a 2026-11
- **Categoria**: Eletrônicos, Informática e Acessórios
- **Região**: Sudeste, Sul, Nordeste, Centro-Oeste e Norte
- **Produto**: os 9 produtos da loja (Notebook, Monitor, Fone de ouvido, Teclado
  mecânico, Webcam, Mouse, Mochila, Cabo HDMI e Suporte de notebook)

Tudo na tela respeita os filtros ativos: KPIs, gráficos, tabela e o download. Se o
recorte não tiver nenhuma venda, o painel avisa e pede para ajustar os filtros.

## Como rodar

Precisa de Python 3.12 ou superior e pip.

```bash
git clone https://github.com/ikariskoda/dashboard-vendas.git
cd dashboard-vendas

python -m venv .venv
source .venv/bin/activate   # no Windows: .venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

Depois abre no navegador o endereço que aparece no terminal, geralmente
http://localhost:8501.

## Os gráficos

A receita de cada venda é quantidade vezes preço unitário, e o mês sai da data da
venda. O gráfico de receita por dia da semana soma a receita de segunda a domingo
na ordem certa, e dias sem venda no recorte aparecem com zero para as 7 barras não
mudarem de lugar. Com os dados completos, terça é o dia que mais fatura
(R$ 75.300,41) e sábado o que menos fatura (R$ 20.361,35):

| Dia | Receita |
|---|---|
| segunda | R$ 57.437,49 |
| terça | R$ 75.300,41 |
| quarta | R$ 40.236,85 |
| quinta | R$ 61.774,25 |
| sexta | R$ 50.368,77 |
| sábado | R$ 20.361,35 |
| domingo | R$ 41.973,65 |

O `@st.cache_data` na função que carrega os dados faz o Streamlit ler o CSV uma
única vez e guardar o resultado em memória. Os filtros depois só recortam essa
tabela, sem reler o arquivo.

## Os números, sem nenhum filtro

- **180 vendas**, **receita total de R$ 347.452,77** e **ticket médio de
  R$ 1.930,29** por venda
- Maior mês: **fevereiro/2026 (R$ 54.731,84)**. Menor mês: **julho/2026
  (R$ 2.349,13)**
- A categoria de **Eletrônicos** concentra a maior parte da receita
  (R$ 282.526,77), seguida por Informática (R$ 39.848,31) e Acessórios
  (R$ 25.077,69)
- O **Sudeste** é a região que mais fatura (R$ 189.084,87), seguida pelo Nordeste
  (R$ 69.254,18), Sul (R$ 46.492,00), Centro-Oeste (R$ 34.835,46) e Norte
  (R$ 7.786,26)
- O **Notebook** é o produto de maior receita (R$ 206.476,44), seguido por Monitor
  (R$ 57.881,99), Fone de ouvido (R$ 18.168,34), Teclado mecânico (R$ 17.445,92)
  e Webcam (R$ 12.260,59)

## De onde vêm os dados

O arquivo `dados/vendas_exemplo.csv` tem 180 vendas fictícias, geradas com semente
fixa. As colunas são id da venda, data, produto, categoria, região, quantidade e
preço unitário. A receita é calculada no carregamento, não vem pronta no CSV.

## Testes

O teste automatizado (`testes/teste_dashboard.py`) não abre o navegador: importa
as funções do `app.py`, carrega os dados, aplica os filtros, confere os KPIs contra
os valores calculados direto do CSV e gera os 5 gráficos com matplotlib para provar
que os dados são válidos.

```bash
python testes/teste_dashboard.py
```

Última rodada (23/12/2026): **todos os testes passaram**. Receita total
R$ 347.452,77, ticket médio R$ 1.930,29, 180 vendas. O filtro (fev/2026 +
Eletrônicos + Sudeste) devolve 4 vendas e R$ 37.622,01, no período de 02/02/2026 a
26/02/2026. O filtro só por Notebook devolve 18 vendas e R$ 206.476,44. A soma da
receita por dia da semana bate com o total, R$ 347.452,77, e os 5 gráficos foram
gerados.

O app também foi validado rodando de ponta a ponta com
`streamlit run app.py --server.headless true --server.port 8501`: **HTTP 200** na
página principal (`/`) e no health check (`/_stcore/health`), sem erro no log do
servidor.

## Estrutura

```
dashboard-vendas/
├── app.py                    # o dashboard (Streamlit)
├── requirements.txt          # dependências
├── dados/
│   └── vendas_exemplo.csv    # dados de exemplo (180 vendas)
└── testes/
    ├── teste_dashboard.py    # teste automatizado (dados, filtros e gráficos)
    └── graficos_teste/       # gráficos gerados pelo teste
```

## Tecnologias

Python 3.12, Streamlit, Pandas e Matplotlib (o Matplotlib só entra nos testes,
para gerar os gráficos de verificação).

## Autor

**Erik Luan Rodrigues Florêncio**. Estudante de Ciência da Computação (UFCG) e de
Análise e Desenvolvimento de Sistemas (IF Goiano EaD). Projeto de portfólio em
Python e visualização de dados.
