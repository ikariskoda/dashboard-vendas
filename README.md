# Dashboard Interativo de Vendas

Painel web interativo que transforma uma análise de vendas em gráficos e indicadores
que qualquer pessoa do time pode explorar com o mouse — sem precisar saber programar.

## Contexto

Uma loja fictícia de produtos de tecnologia já tinha uma análise de vendas em Python
(gerando gráficos fixos): para ver outro recorte — outro mês, outra região — era
preciso editar o código e rodar tudo de novo. Este projeto transforma essa mesma
análise em um painel interativo na web, onde qualquer pessoa do time filtra os dados
com o mouse e os números e gráficos se atualizam na hora.

## O problema

Criar um dashboard em que o usuário escolha mês, categoria e região e veja
imediatamente: receita total, ticket médio, número de vendas, receita mensal, receita
por categoria e por região e os produtos que mais faturam — sem precisar saber
programar.

## Tecnologias

- **Python 3.12**
- **Streamlit** — transforma o script em um app web interativo
- **Pandas** — carrega o CSV, calcula a receita e agrega os dados
- **Matplotlib** — usado nos testes para gerar os gráficos de verificação

## Pré-requisitos

- Python 3.12 ou superior
- pip

## Instalação

```bash
# 1. Clone o repositório
git clone https://github.com/ikariskoda/dashboard-vendas.git
cd dashboard-vendas

# 2. (recomendado) crie um ambiente virtual
python -m venv .venv
source .venv/bin/activate   # no Windows: .venv\Scripts\activate

# 3. Instale as dependências
pip install -r requirements.txt
```

## Como rodar

```bash
streamlit run app.py
```

Depois abra no navegador o endereço que aparece no terminal (geralmente
`http://localhost:8501`).

## Como funciona (explicação simples)

Pense no dashboard como uma planilha que se redesenha sozinha:

1. **Ler os dados** — o app lê o arquivo `dados/vendas_exemplo.csv` (180 vendas
   fictícias, de 02/01/2026 a 29/11/2026).
2. **Calcular a receita** — para cada venda, receita = quantidade × preço unitário.
   Também é criado o campo `mes` a partir da data.
3. **Filtrar** — a barra lateral tem três filtros (mês, categoria e região). Tudo o
   que é mostrado na tela usa só as vendas que passam nesses filtros.
4. **Resumir** — com as vendas filtradas, o app soma a receita total, tira a média
   (ticket médio) e conta quantas vendas são, e agrupa a receita por mês, por
   categoria, por região e por produto para desenhar os gráficos.
5. **Mostrar** — os três números principais aparecem no topo (KPIs) e os quatro
   gráficos abaixo; no fim há a tabela com as vendas filtradas e um botão para
   baixar esse recorte em CSV.

O `@st.cache_data` na função `carregar_dados()` faz o Streamlit ler o CSV uma única
vez e guardar o resultado em memória — os filtros depois só recortam essa tabela,
sem reler o arquivo.

### Estrutura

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

## Resultados (com os dados de exemplo, sem nenhum filtro)

- **180 vendas** analisadas, **receita total de R$ 347.452,77** e **ticket médio de
  R$ 1.930,29** por venda
- Maior mês: **fevereiro/2026 (R$ 54.731,84)**; menor mês: **julho/2026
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

## Testes

Teste automatizado (`testes/teste_dashboard.py`) — carrega os dados com as funções
do próprio `app.py`, confere os KPIs contra os valores calculados diretamente do
CSV, testa um filtro combinado e gera os 4 gráficos:

```bash
python testes/teste_dashboard.py
```

Resultado (18/12/2026): **todos os testes passaram** — receita total R$ 347.452,77,
ticket médio R$ 1.930,29, 180 vendas, filtro (fev/2026 + Eletrônicos + Sudeste)
devolvendo 4 vendas e R$ 37.622,01, e os 4 gráficos gerados com sucesso.

Teste de ponta a ponta (18/12/2026): o app foi subido com
`streamlit run app.py --server.headless true --server.port 8501` — **HTTP 200** na
página principal (`/`) e no health check (`/_stcore/health`), sem nenhum erro no log
do servidor.

## Minha participação

Projeto desenvolvido por mim, do zero: construí o dashboard com Streamlit (filtros,
KPIs, gráficos e tabela com download), escrevi o teste automatizado e validei o app
rodando de ponta a ponta.

## Autor

**Erik Luan Rodrigues Florêncio** — estudante de Ciência da Computação (UFCG) e de
Análise e Desenvolvimento de Sistemas (IF Goiano EaD). Projeto de portfólio em Python
e visualização de dados.
