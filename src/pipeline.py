from extract import obtener_cotizaciones
from transform import transformar_silver
from gold import generar_gold
from graficos import generar_grafico_ranking
from load import guardar_bronze, guardar_silver, guardar_gold


def main():
    print("=" * 60)
    print(" ARGENTUM MARKET INTELLIGENCE ")
    print("=" * 60)

    bronze = obtener_cotizaciones()

    if bronze.empty:
        raise RuntimeError(
            "No se descargaron cotizaciones. Revisá la conexión a internet."
        )

    guardar_bronze(bronze)

    silver = transformar_silver(bronze)
    guardar_silver(silver)

    gold = generar_gold(silver)
    guardar_gold(gold)

    generar_grafico_ranking(silver)

    print("\nProyecto generado correctamente.")
    print("Revisá la carpeta output.")
    print("=" * 60)


if __name__ == "__main__":
    main()
