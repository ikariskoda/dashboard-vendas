#!/usr/bin/env python3
"""Teste automatizado do dashboard de vendas.

Não abre o navegador: importa as funções de app.py, carrega os dados,
aplica os filtros, confere os KPIs contra os valores reais calculados
diretamente do CSV e gera os gráficos com matplotlib para provar que os
dados dos gráficos são válidos.

Uso:
    python testes/teste_dashboard.py
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # sem janela gráfica
import matplotlib.pyplot as plt
import pandas as pd

BASE = Path(__file__).parent.parent
sys.path.insert(0, str(BASE))

from app import (  # noqa: E402
    aplicar_filtros,
    carregar_dados,
    periodo_filtrado,
    receita_por_dia_semana,
)

# Valores reais, calculados diretamente do CSV (fonte independente de app.py)
CSV = BASE / "dados" / "vendas_exemplo.csv"
df_bruto = pd.read_csv(CSV, parse_dates=["data"])
df_bruto["receita"] = df_bruto["quantidade"] * df_bruto["preco_unitario"]

RECEITA_TOTAL_ESPERADA = 347452.77
TICKET_MEDIO_ESPERADO = 1930.29
VENDAS_ESPERADAS = 180

# Receita por dia da semana, calculada do CSV (ordem segunda a domingo)
RECEITA_DIA_SEMANA_ESPERADA = {
    "segunda": 57437.49,
    "terça": 75300.41,
    "quarta": 40236.85,
    "quinta": 61774.25,
    "sexta": 50368.77,
    "sábado": 20361.35,
    "domingo": 41973.65,
}


def checar(nome, obtido, esperado, tolerancia=0.01):
    ok = abs(obtido - esperado) <= tolerancia
    print(f"[{'OK ' if ok else 'FALHOU'}] {nome}: {obtido:.2f} (esperado {esperado:.2f})")
    return ok


def main() -> None:
    tudo_ok = True

    # 1. Carregamento dos dados
    df = carregar_dados()
    print(f"Vendas carregadas: {len(df)}")
    tudo_ok &= len(df) == VENDAS_ESPERADAS
    tudo_ok &= checar("Receita total", df["receita"].sum(), RECEITA_TOTAL_ESPERADA)
    tudo_ok &= checar("Ticket médio", df["receita"].mean(), TICKET_MEDIO_ESPERADO)
    assert set(df["categoria"]) == {"Eletrônicos", "Informática", "Acessórios"}
    assert set(df["regiao"]) == {"Sudeste", "Sul", "Nordeste", "Centro-Oeste", "Norte"}
    assert set(df["produto"]) == {
        "Cabo HDMI", "Fone de ouvido", "Mochila", "Monitor", "Mouse",
        "Notebook", "Suporte de notebook", "Teclado mecânico", "Webcam",
    }
    print("[OK ] Categorias, regiões e produtos conferem com o CSV original")

    # 2. Filtros: só Eletrônicos no Sudeste em fev/2026
    filtrado = aplicar_filtros(
        df, meses=["2026-02"], categorias=["Eletrônicos"], regioes=["Sudeste"]
    )
    esperado = df_bruto[
        (df_bruto["data"].dt.strftime("%Y-%m") == "2026-02")
        & (df_bruto["categoria"] == "Eletrônicos")
        & (df_bruto["regiao"] == "Sudeste")
    ]
    tudo_ok &= len(filtrado) == len(esperado) and len(filtrado) > 0
    tudo_ok &= checar(
        "Receita filtrada (fev/2026, Eletrônicos, Sudeste)",
        filtrado["receita"].sum(),
        esperado["receita"].sum(),
    )
    print(f"[OK ] Filtro devolveu {len(filtrado)} vendas (filtro vazio devolve 0: "
          f"{len(aplicar_filtros(df, [], ['Eletrônicos'], ['Sudeste'])) == 0})")

    # 3. Filtro por produto: só Notebook
    so_notebook = aplicar_filtros(
        df,
        meses=sorted(df["mes"].unique()),
        categorias=sorted(df["categoria"].unique()),
        regioes=sorted(df["regiao"].unique()),
        produtos=["Notebook"],
    )
    esperado_notebook = df_bruto[df_bruto["produto"] == "Notebook"]
    tudo_ok &= len(so_notebook) == len(esperado_notebook) and len(so_notebook) > 0
    tudo_ok &= checar(
        "Receita filtrada (só Notebook)",
        so_notebook["receita"].sum(),
        esperado_notebook["receita"].sum(),
    )
    print(f"[OK ] Filtro por produto devolveu {len(so_notebook)} vendas de Notebook "
          f"(lista vazia devolve 0: "
          f"{len(aplicar_filtros(df, sorted(df['mes'].unique()), sorted(df['categoria'].unique()), sorted(df['regiao'].unique()), [])) == 0})")

    # 3b. Filtro combinado com produto: Notebook no Sudeste em fev/2026
    combinado = aplicar_filtros(
        df, meses=["2026-02"], categorias=["Eletrônicos"],
        regioes=["Sudeste"], produtos=["Notebook"],
    )
    esperado_comb = df_bruto[
        (df_bruto["data"].dt.strftime("%Y-%m") == "2026-02")
        & (df_bruto["categoria"] == "Eletrônicos")
        & (df_bruto["regiao"] == "Sudeste")
        & (df_bruto["produto"] == "Notebook")
    ]
    tudo_ok &= len(combinado) == len(esperado_comb)
    tudo_ok &= checar(
        "Receita filtrada (fev/2026, Eletrônicos, Sudeste, Notebook)",
        combinado["receita"].sum(),
        esperado_comb["receita"].sum(),
    )
    print(f"[OK ] Filtro combinado com produto devolveu {len(combinado)} vendas")

    # 4. Período do recorte (KPI novo)
    primeira, ultima = periodo_filtrado(df)
    tudo_ok &= str(primeira.date()) == "2026-01-02" and str(ultima.date()) == "2026-11-29"
    print(f"[OK ] Período sem filtro: {primeira.date()} a {ultima.date()}")
    primeira_f, ultima_f = periodo_filtrado(filtrado)
    tudo_ok &= str(primeira_f.date()) == "2026-02-02" and str(ultima_f.date()) == "2026-02-26"
    print(f"[OK ] Período do filtro fev/2026: {primeira_f.date()} a {ultima_f.date()}")
    tudo_ok &= periodo_filtrado(df.iloc[0:0]) == (None, None)
    print("[OK ] Período de recorte vazio devolve (None, None)")

    # 5. Receita por dia da semana (gráfico novo)
    por_dia = receita_por_dia_semana(df)
    tudo_ok &= list(por_dia.index) == list(RECEITA_DIA_SEMANA_ESPERADA)
    print("[OK ] Dias da semana na ordem segunda a domingo")
    for dia, esperado_valor in RECEITA_DIA_SEMANA_ESPERADA.items():
        tudo_ok &= checar(f"Receita de {dia}", por_dia[dia], esperado_valor)
    tudo_ok &= checar("Soma por dia da semana", por_dia.sum(), RECEITA_TOTAL_ESPERADA)
    # O gráfico respeita os filtros: só Notebook soma o mesmo que o filtro
    por_dia_notebook = receita_por_dia_semana(so_notebook)
    tudo_ok &= checar(
        "Soma por dia da semana (só Notebook)",
        por_dia_notebook.sum(),
        so_notebook["receita"].sum(),
    )
    print("[OK ] Receita por dia da semana respeita o filtro por produto")

    # 6. Geração dos gráficos (mesmos dados que o app plota)
    graficos = {
        "receita_mensal": df.groupby("mes")["receita"].sum(),
        "receita_categoria": df.groupby("categoria")["receita"].sum(),
        "top_produtos": df.groupby("produto")["receita"].sum().sort_values(ascending=False).head(5),
        "receita_regiao": df.groupby("regiao")["receita"].sum(),
        "receita_dia_semana": receita_por_dia_semana(df),
    }
    pasta = BASE / "testes" / "graficos_teste"
    pasta.mkdir(exist_ok=True)
    for nome, serie in graficos.items():
        assert not serie.empty and (serie >= 0).all(), f"série vazia ou inválida: {nome}"
        plt.figure(figsize=(9, 5))
        serie.plot(kind="bar")
        plt.title(nome)
        plt.tight_layout()
        plt.savefig(pasta / f"{nome}.png")
        plt.close()
        print(f"[OK ] Gráfico '{nome}' gerado com {len(serie)} barras "
              f"(maior valor: R$ {serie.max():,.2f})")

    # 7. Top produto confere com o projeto 1
    top = df.groupby("produto")["receita"].sum().sort_values(ascending=False)
    assert top.index[0] == "Notebook" and abs(top.iloc[0] - 206476.44) < 0.01
    print(f"[OK ] Top produto: Notebook, R$ {top.iloc[0]:,.2f}")

    print()
    print("RESULTADO:", "TODOS OS TESTES PASSARAM" if tudo_ok else "HOUVE FALHAS")
    sys.exit(0 if tudo_ok else 1)


if __name__ == "__main__":
    main()
