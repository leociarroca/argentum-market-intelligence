import matplotlib.pyplot as plt
from config import OUTPUT_DIR


def generar_grafico_ranking(silver):
    if silver.empty:
        raise ValueError("No hay datos disponibles para generar el gráfico.")

    ranking = silver.sort_values("Variacion_%", ascending=True)

    fig, ax = plt.subplots(figsize=(14, 9))
    ax.barh(ranking["Empresa"], ranking["Variacion_%"])

    ax.axvline(0, linewidth=1)
    ax.set_title(
        "ARGENTUM MARKET INTELLIGENCE\n"
        "Rendimiento diario del Panel Líder argentino",
        fontsize=18,
        fontweight="bold",
        pad=18
    )
    ax.set_xlabel("Variación diaria (%)")
    ax.set_ylabel("Empresa")
    ax.grid(axis="x", alpha=0.25)

    for i, valor in enumerate(ranking["Variacion_%"]):
        desplazamiento = 0.08 if valor >= 0 else -0.08
        alineacion = "left" if valor >= 0 else "right"
        ax.text(
            valor + desplazamiento,
            i,
            f"{valor:+.2f}%",
            va="center",
            ha=alineacion,
            fontsize=9
        )

    fecha = ranking["Fecha"].iloc[0] if "Fecha" in ranking.columns else ""
    fig.text(
        0.99,
        0.01,
        f"Fuente: Yahoo Finance | Fecha: {fecha}",
        ha="right",
        fontsize=9
    )

    fig.tight_layout(rect=[0, 0.03, 1, 1])

    ruta = OUTPUT_DIR / "ranking_mercado.png"
    fig.savefig(ruta, dpi=220, bbox_inches="tight")
    plt.close(fig)

    print(f"Gráfico generado: {ruta}")
    return ruta
