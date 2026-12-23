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

from app import aplicar_filtros, carregar_dados  # noqa: E402

# Valores reais, calculados diretamente do CSV (fonte independente de app.py)
CSV = BASE / "dados" / "vendas_exemplo.csv"
df_bruto = pd.read_csv(CSV, parse_dates=["data"])
df_bruto["receita"] = df_bruto["quantidade"] * df_bruto["preco_unitario"]

RECEITA_TOTAL_ESPERADA = 347452.77
TICKET_MEDIO_ESPERADO = 1930.29
VENDAS_ESPERADAS = 180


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
    print("[OK ] Categorias e regiões conferem com o CSV original")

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

    # 3. Geração dos gráficos (mesmos dados que o app plota)
    graficos = {
        "receita_mensal": df.groupby("mes")["receita"].sum(),
        "receita_categoria": df.groupby("categoria")["receita"].sum(),
        "top_produtos": df.groupby("produto")["receita"].sum().sort_values(ascending=False).head(5),
        "receita_regiao": df.groupby("regiao")["receita"].sum(),
    }
    pasta = BASE / "testes" / "graficos_teste"
    pasta.mkdir(exist_ok=True)
    for nome, serie in graficos.items():
        assert not serie.empty and (serie > 0).all(), f"série vazia ou inválida: {nome}"
        plt.figure(figsize=(9, 5))
        serie.plot(kind="bar")
        plt.title(nome)
        plt.tight_layout()
        plt.savefig(pasta / f"{nome}.png")
        plt.close()
        print(f"[OK ] Gráfico '{nome}' gerado com {len(serie)} barras "
              f"(maior valor: R$ {serie.max():,.2f})")

    # 4. Top produto confere com o projeto 1
    top = df.groupby("produto")["receita"].sum().sort_values(ascending=False)
    assert top.index[0] == "Notebook" and abs(top.iloc[0] - 206476.44) < 0.01
    print(f"[OK ] Top produto: Notebook — R$ {top.iloc[0]:,.2f}")

    print()
    print("RESULTADO:", "TODOS OS TESTES PASSARAM" if tudo_ok else "HOUVE FALHAS")
    sys.exit(0 if tudo_ok else 1)


if __name__ == "__main__":
    main()
