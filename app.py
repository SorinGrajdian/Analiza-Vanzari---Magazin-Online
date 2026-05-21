import pandas as pd
from flask import Flask, render_template, request


app = Flask(__name__)


CSV_PATH = "date/vanzari.csv"


def incarca_date():

    df = pd.read_csv(CSV_PATH, encoding="latin1")
    df.columns = [coloana.strip().upper() for coloana in df.columns]

    coloana_cantitate = None
    for nume_coloana in df.columns:
        if "QUANTITY" in nume_coloana:
            coloana_cantitate = nume_coloana
            break  # am gasit-o, ne oprim


    coloana_pret = None
    for nume_coloana in df.columns:
        if "PRICE" in nume_coloana:
            coloana_pret = nume_coloana
            break

    if coloana_cantitate and coloana_pret:
        df["TOTAL_COMANDA"] = df[coloana_cantitate] * df[coloana_pret]
    else:
        df["TOTAL_COMANDA"] = 0.0

    return df, coloana_cantitate, coloana_pret



@app.route("/", methods=["GET", "POST"])
def pagina_principala():

    df, coloana_cantitate, coloana_pret = incarca_date()
    total_comenzi = len(df)

    venit_total = round(df["TOTAL_COMANDA"].sum(), 2)
    coloana_produs = None
    for nume_coloana in df.columns:
        if "PRODUCTCODE" in nume_coloana:
            coloana_produs = nume_coloana
            break

    if coloana_produs and coloana_cantitate:
        produs_top = df.groupby(coloana_produs)[coloana_cantitate].sum().idxmax()
    else:
        produs_top = "N/A"


    coloana_categorie = None
    for nume_coloana in df.columns:
        if nume_coloana in ("PRODUCTLINE", "CATEGORY"):
            coloana_categorie = nume_coloana
            break

    if coloana_categorie:
        # Grupeaza dupa categorie, aduna TOTAL_COMANDA, gaseste maximul
        categorie_top = df.groupby(coloana_categorie)["TOTAL_COMANDA"].sum().idxmax()
    else:
        categorie_top = "N/A"


    coloana_oras = None
    for nume_coloana in df.columns:
        if "CITY" in nume_coloana:
            coloana_oras = nume_coloana
            break

    if coloana_oras:
        oras_top = df[coloana_oras].value_counts().idxmax()
    else:
        oras_top = "N/A"


    if coloana_oras:
        lista_orase = sorted(df[coloana_oras].dropna().unique().tolist())
    else:
        lista_orase = []


    oras_selectat = request.form.get("city", "")

    if oras_selectat:
        df_filtrat = df[df[coloana_oras] == oras_selectat]
    else:
        df_filtrat = df

    coloane_dorite = [
        "ORDERNUMBER",       
        coloana_cantitate,   
        coloana_pret,         
        "PRODUCTLINE",        
        coloana_oras,         
        "STATUS",             
        "TOTAL_COMANDA",      
    ]

    coloane_afisate = []
    for coloana in coloane_dorite:
        if coloana and coloana in df_filtrat.columns and coloana not in coloane_afisate:
            coloane_afisate.append(coloana)

    tabel_comenzi = df_filtrat[coloane_afisate].copy()

    tabel_comenzi["TOTAL_COMANDA"] = tabel_comenzi["TOTAL_COMANDA"].map("{:,.2f}".format)


    lista_comenzi = tabel_comenzi.head(500).to_dict(orient="records")


    if coloana_categorie:
        sumar = df.groupby(coloana_categorie).agg(
            NR_COMENZI       = (coloana_cantitate, "count"),
            CANTITATE_TOTALA = (coloana_cantitate, "sum"),
            VANZARI_TOTALE   = ("TOTAL_COMANDA",   "sum")
        ).reset_index()  

        sumar["VANZARI_TOTALE"] = sumar["VANZARI_TOTALE"].map("{:,.2f}".format)

        lista_sumar   = sumar.to_dict(orient="records")
        coloane_sumar = sumar.columns.tolist()
    else:
        lista_sumar   = []
        coloane_sumar = []

    return render_template(
        "index.html",

        total_comenzi  = total_comenzi,
        venit_total    = f"{venit_total:,.2f}",   
        produs_top     = produs_top,
        categorie_top  = categorie_top,
        oras_top       = oras_top,

        lista_orase    = lista_orase,
        oras_selectat  = oras_selectat,

        lista_comenzi  = lista_comenzi,
        coloane_afisate = coloane_afisate,
        total_filtrat  = len(df_filtrat),

        lista_sumar    = lista_sumar,
        coloane_sumar  = coloane_sumar,
    )



if __name__ == "__main__":
    app.run(debug=True)

