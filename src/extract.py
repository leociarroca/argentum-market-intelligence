import pandas as pd
import yfinance as yf

# Panel Líder (puede actualizarse cuando cambie la composición)

TICKERS = {

    "ALUA.BA": "Aluar",
    "BBAR.BA": "BBVA Argentina",
    "BMA.BA": "Banco Macro",
    "BYMA.BA": "BYMA",
    "CEPU.BA": "Central Puerto",
    "COME.BA": "Sociedad Comercial del Plata",
    "CRES.BA": "Cresud",
    "CVH.BA": "Cablevisión Holding",
    "EDN.BA": "Edenor",
    "GGAL.BA": "Grupo Galicia",
    "IRSA.BA": "IRSA",
    "LOMA.BA": "Loma Negra",
    "METR.BA": "Metrogas",
    "PAMP.BA": "Pampa Energía",
    "SUPV.BA": "Grupo Supervielle",
    "TGNO4.BA": "TGN",
    "TGSU2.BA": "TGS",
    "TRAN.BA": "Transener",
    "TXAR.BA": "Ternium Argentina",
    "VALO.BA": "Banco de Valores",
    "YPFD.BA": "YPF"

}


def obtener_cotizaciones():

    print("\nDescargando cotizaciones del Panel Líder...\n")

    registros = []

    for ticker, empresa in TICKERS.items():

        try:

            datos = yf.Ticker(ticker).history(period="5d")

            if datos.empty:
                continue

            ultima = datos.iloc[-1]

            registros.append({

                "Fecha": datos.index[-1].date(),

                "Ticker": ticker,

                "Empresa": empresa,

                "Open": round(ultima["Open"],2),

                "High": round(ultima["High"],2),

                "Low": round(ultima["Low"],2),

                "Close": round(ultima["Close"],2),

                "Volume": int(ultima["Volume"])

            })

        except Exception as e:

            print(f"Error con {ticker}: {e}")

    df = pd.DataFrame(registros)

    print(f"Se descargaron {len(df)} acciones.")

    return df