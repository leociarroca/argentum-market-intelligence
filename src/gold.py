import pandas as pd


def generar_gold(silver):

    resumen = pd.DataFrame({

        "KPI": [

            "Cantidad de acciones",
            "Variación promedio (%)",
            "Mayor suba",
            "Mayor baja",
            "Mayor volumen"

        ],

        "Valor": [

            len(silver),
            round(silver["Variacion_%"].mean(),2),
            silver.loc[silver["Variacion_%"].idxmax(),"Empresa"],
            silver.loc[silver["Variacion_%"].idxmin(),"Empresa"],
            silver.loc[silver["Volume"].idxmax(),"Empresa"]

        ]

    })

    ranking = silver.sort_values(
        by="Variacion_%",
        ascending=False
    )

    top5 = ranking.head(5)

    bottom5 = ranking.tail(5)

    volumen = silver.sort_values(
        by="Volume",
        ascending=False
    )

    volatilidad = silver.sort_values(
        by="Rango",
        ascending=False
    )

    sectores = (
        silver
        .groupby("Sector",as_index=False)
        .agg({
            "Variacion_%":"mean",
            "Volume":"sum"
        })
    )

    return {
        "resumen": resumen,
        "ranking": ranking,
        "top5": top5,
        "bottom5": bottom5,
        "volumen": volumen,
        "volatilidad": volatilidad,
        "sectores": sectores
    }