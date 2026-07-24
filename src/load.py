from config import BRONZE_DIR, SILVER_DIR, GOLD_DIR


def guardar_bronze(df):

    df.to_csv(
        BRONZE_DIR / "cotizaciones_hoy.csv",
        index=False
    )


def guardar_silver(df):

    df.to_csv(
        SILVER_DIR / "mercado_limpio.csv",
        index=False
    )


def guardar_gold(gold):

    gold["resumen"].to_csv(
        GOLD_DIR / "resumen_mercado.csv",
        index=False
    )

    gold["ranking"].to_csv(
        GOLD_DIR / "ranking_acciones.csv",
        index=False
    )

    gold["top5"].to_csv(
        GOLD_DIR / "top5_ganadoras.csv",
        index=False
    )

    gold["bottom5"].to_csv(
        GOLD_DIR / "top5_perdedoras.csv",
        index=False
    )

    gold["volumen"].to_csv(
        GOLD_DIR / "ranking_volumen.csv",
        index=False
    )

    gold["volatilidad"].to_csv(
        GOLD_DIR / "ranking_volatilidad.csv",
        index=False
    )

    gold["sectores"].to_csv(
        GOLD_DIR / "sectores.csv",
        index=False
    )

    print("Gold generado correctamente.")