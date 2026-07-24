import pandas as pd

# Sectores de las empresas

SECTORES = {

    "ALUA.BA": "Industria",
    "BBAR.BA": "Bancos",
    "BMA.BA": "Bancos",
    "BYMA.BA": "Finanzas",
    "CEPU.BA": "Energía",
    "COME.BA": "Holding",
    "CRES.BA": "Agro",
    "CVH.BA": "Telecom",
    "EDN.BA": "Energía",
    "GGAL.BA": "Bancos",
    "IRSA.BA": "Real Estate",
    "LOMA.BA": "Construcción",
    "METR.BA": "Energía",
    "PAMP.BA": "Energía",
    "SUPV.BA": "Bancos",
    "TGNO4.BA": "Energía",
    "TGSU2.BA": "Energía",
    "TRAN.BA": "Energía",
    "TXAR.BA": "Industria",
    "VALO.BA": "Bancos",
    "YPFD.BA": "Energía"

}


def transformar_silver(df):

    silver = df.copy()

    silver["Variacion_%"] = (
        (silver["Close"] - silver["Open"])
        / silver["Open"] * 100
    ).round(2)

    silver["Cambio_$"] = (
        silver["Close"] - silver["Open"]
    ).round(2)

    silver["Rango"] = (
        silver["High"] - silver["Low"]
    ).round(2)

    silver["Sector"] = silver["Ticker"].map(SECTORES)

    silver = silver.sort_values(
        by="Variacion_%",
        ascending=False
    )

    return silver