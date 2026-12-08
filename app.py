# ============================================================
# APPLICATION STREAMLIT : ANALYSE DE LA CONSOMMATION ENERGETIQUE
# Fichier principal : app.py
# Placez owid_energy.csv dans le même dossier que ce fichier.
# ============================================================

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# -------------------- 1. Configuration --------------------
st.set_page_config(
    page_title="Analyse énergétique mondiale",
    page_icon="🌍",
    layout="wide"
)

st.title("🌍 Analyse de la consommation énergétique mondiale")
st.caption("Application interactive réalisée avec Python, Pandas, Plotly et Streamlit")

# -------------------- 2. Fonctions utiles --------------------
@st.cache_data
def charger_donnees(chemin):
    """Lire le fichier CSV et nettoyer les noms des colonnes."""
    donnees = pd.read_csv(chemin, low_memory=False)
    donnees.columns = (
        donnees.columns.astype(str)
        .str.replace("\\ufeff", "", regex=False)
        .str.strip()
    )
    return donnees


def trouver_colonne(df, noms_possibles):
    """Trouver une colonne sans tenir compte des majuscules/espaces."""
    colonnes_normalisees = {
        str(col).strip().lower(): col for col in df.columns
    }
    for nom in noms_possibles:
        cle = str(nom).strip().lower()
        if cle in colonnes_normalisees:
            return colonnes_normalisees[cle]
    return None


def afficher_message_colonne_absente(nom):
    st.warning(
        f"La colonne nécessaire pour « {nom} » n'existe pas dans ce CSV. "
        "Vérifiez le nom des colonnes de votre fichier."
    )


# -------------------- 3. Charger et préparer les données --------------------
# Le fichier original reste prioritaire. Le fichier nettoyé sert de secours.
DOSSIER_PROJET = Path(__file__).resolve().parent
FICHIER_ORIGINAL = DOSSIER_PROJET / "owid_energy.csv"
FICHIER_NETTOYE = DOSSIER_PROJET / "owid_energy_clean.csv"

if FICHIER_ORIGINAL.exists():
    FICHIER_CSV = FICHIER_ORIGINAL
elif FICHIER_NETTOYE.exists():
    FICHIER_CSV = FICHIER_NETTOYE
else:
    st.error(
        "Aucun fichier CSV trouvé. Placez owid_energy.csv ou "
        "owid_energy_clean.csv dans le même dossier que app.py."
    )
    st.stop()

try:
    df = charger_donnees(str(FICHIER_CSV))
except Exception as erreur:
    st.error(f"Impossible de lire le fichier CSV : {erreur}")
    st.stop()

# Identifier les colonnes principales, car leur nom peut varier selon la version du CSV.
col_pays = trouver_colonne(df, ["country", "entity", "Country", "Entity"])
col_annee = trouver_colonne(df, ["year", "Year", "annee", "Année"])
col_total = trouver_colonne(
    df, ["total_energy_twh", "primary_energy_consumption", "energy_consumption"]
)
col_renouvelable = trouver_colonne(
    df, ["renewables_energy_twh", "renewables_consumption", "renewables_energy"]
)
col_fossile = trouver_colonne(
    df, ["fossil_fuels_energy_twh", "fossil_fuel_consumption", "fossil_fuels_energy"]
)
col_population = trouver_colonne(df, ["population", "Population"])
col_pib = trouver_colonne(df, ["gdp", "GDP"])

if col_pays is None or col_annee is None:
    st.error(
        "Les colonnes du pays ou de l'année sont introuvables. "
        "Le fichier doit contenir une colonne country/entity et une colonne year."
    )
    st.write("Colonnes trouvées dans votre fichier :", list(df.columns))
    st.stop()

# Conversion des types pour éviter les problèmes de calcul.
df[col_annee] = pd.to_numeric(df[col_annee], errors="coerce")
if col_total:
    df[col_total] = pd.to_numeric(df[col_total], errors="coerce")
if col_renouvelable:
    df[col_renouvelable] = pd.to_numeric(df[col_renouvelable], errors="coerce")
if col_fossile:
    df[col_fossile] = pd.to_numeric(df[col_fossile], errors="coerce")
if col_population:
    df[col_population] = pd.to_numeric(df[col_population], errors="coerce")
if col_pib:
    df[col_pib] = pd.to_numeric(df[col_pib], errors="coerce")

df = df.dropna(subset=[col_pays, col_annee])
df[col_pays] = df[col_pays].astype(str)
df[col_annee] = df[col_annee].astype(int)

annees_disponibles = sorted(df[col_annee].unique())
annee_min = int(min(annees_disponibles))
annee_max = int(max(annees_disponibles))

# Détecter les lignes des pays et éviter de mélanger les agrégats (World, continents...).
col_iso = trouver_colonne(df, ["iso_code", "ISO_code", "iso"])
if col_iso is not None:
    codes = df[col_iso].astype(str).str.strip()
    df_pays = df[codes.str.fullmatch(r"[A-Z]{3}", na=False)].copy()
else:
    noms_agregats = [
        "World", "Africa", "Asia", "Europe", "North America",
        "South America", "Oceania", "European Union"
    ]
    df_pays = df[~df[col_pays].isin(noms_agregats)].copy()

# -------------------- 4. Menu de navigation --------------------
st.sidebar.header("Navigation")
page = st.sidebar.radio(
    "Choisir une section",
    [
        "Accueil",
        "Vue générale",
        "Analyse mondiale",
        "Sources d'électricité",
        "Comparaison",
        "Analyse des pays",
        "Classification",
        "Corrélation"
    ]
)

st.sidebar.markdown("---")
st.sidebar.write("**Période disponible :**")
st.sidebar.write(f"{annee_min} à {annee_max}")

# Un choix d'année utilisé dans plusieurs pages.
annee_choisie = st.sidebar.selectbox(
    "Choisir une année",
    annees_disponibles,
    index=len(annees_disponibles) - 1
)

# -------------------- PAGE 1 : ACCUEIL --------------------
if page == "Accueil":
    st.header("Bienvenue dans notre tableau de bord")
    st.subheader("Présentation du projet")
    st.write(
        "Ce projet analyse la consommation énergétique mondiale à partir "
        "des données d'Our World in Data. Il permet d'observer l'évolution "
        "de la consommation, de comparer les pays et d'étudier les différentes "
        "sources d'énergie."
    )

    st.subheader("Problématique")
    st.info(
        "Comment la consommation énergétique mondiale a-t-elle évolué au fil "
        "des années ? Quels pays consomment le plus et quelle est la place "
        "des énergies fossiles et renouvelables ?"
    )

    st.subheader("Objectifs")
    st.markdown(
        """
        - Étudier l'évolution de la consommation énergétique mondiale.
        - Identifier les pays les plus consommateurs.
        - Visualiser la répartition des sources d'électricité.
        - Comparer les énergies fossiles et renouvelables.
        - Étudier les relations entre population, PIB et énergie.
        """
    )

    st.subheader("Technologies utilisées")
    st.write("Python • Pandas • Streamlit • Plotly")

# -------------------- PAGE 2 : VUE GENERALE --------------------
elif page == "Vue générale":
    st.header("📊 Vue générale")

    donnees_annee = df[df[col_annee] == annee_choisie]

    # Utiliser la ligne World si elle existe, sinon calculer les pays disponibles.
    ligne_monde = donnees_annee[donnees_annee[col_pays].str.lower() == "world"]

    if col_total:
        if not ligne_monde.empty:
            valeur_totale = ligne_monde[col_total].iloc[0]
        else:
            valeur_totale = df_pays[df_pays[col_annee] == annee_choisie][col_total].sum()
        st.metric("Consommation énergétique totale", f"{valeur_totale:,.0f} TWh")
    else:
        afficher_message_colonne_absente("consommation totale")

    c1, c2, c3 = st.columns(3)
    c1.metric("Année sélectionnée", annee_choisie)
    c2.metric("Nombre de pays / entités", donnees_annee[col_pays].nunique())
    c3.metric("Nombre de lignes du dataset", f"{len(df):,}")

    st.subheader("Aperçu du dataset")
    st.dataframe(df.head(15), use_container_width=True)

    st.subheader("Informations générales")
    st.write(f"Nombre de lignes : **{df.shape[0]:,}**")
    st.write(f"Nombre de colonnes : **{df.shape[1]}**")
    st.write("Colonnes disponibles :", ", ".join(df.columns.astype(str)))

# -------------------- PAGE 3 : ANALYSE MONDIALE --------------------
elif page == "Analyse mondiale":
    st.header("🌍 Évolution de la consommation énergétique mondiale")

    if col_total is None:
        afficher_message_colonne_absente("consommation énergétique mondiale")
    else:
        monde = df[df[col_pays].str.lower() == "world"].copy()

        if monde.empty:
            st.warning(
                "Aucune ligne 'World' n'a été trouvée. "
                "Le graphique sera calculé en additionnant les pays disponibles."
            )
            monde = df_pays.groupby(col_annee, as_index=False)[col_total].sum()

        evolution = monde.groupby(col_annee, as_index=False)[col_total].sum()
        evolution = evolution.sort_values(col_annee)

        fig = px.line(
            evolution,
            x=col_annee,
            y=col_total,
            markers=True,
            title="Évolution de la consommation énergétique mondiale",
            labels={col_annee: "Année", col_total: "Consommation (TWh)"}
        )
        st.plotly_chart(fig, use_container_width=True)

        st.write(
            "Interprétation : ce graphique permet de voir si la consommation "
            "mondiale augmente ou diminue au fil des années."
        )

# -------------------- PAGE 4 : SOURCES D'ELECTRICITE --------------------
elif page == "Sources d'électricité":
    st.header("⚡ Répartition des sources d'électricité")
    st.write(
        f"Répartition de la production mondiale d'électricité "
        f"par source pour l'année {annee_choisie}."
    )

    # Noms des colonnes utilisés dans les différentes versions OWID.
    sources = {
        "Charbon": [
            "coal_electricity", "coal_electricity_twh",
            "coal_electricity_generation", "coal_electricity_generation_twh",
            "coal_generation"
        ],
        "Gaz": [
            "gas_electricity", "gas_electricity_twh",
            "gas_electricity_generation", "gas_electricity_generation_twh",
            "gas_generation"
        ],
        "Pétrole": [
            "oil_electricity", "oil_electricity_twh",
            "oil_electricity_generation", "oil_electricity_generation_twh",
            "oil_generation"
        ],
        "Nucléaire": [
            "nuclear_electricity", "nuclear_electricity_twh",
            "nuclear_electricity_generation", "nuclear_electricity_generation_twh",
            "nuclear_generation"
        ],
        "Hydroélectricité": [
            "hydro_electricity", "hydro_electricity_twh",
            "hydro_electricity_generation", "hydro_electricity_generation_twh",
            "hydro_generation"
        ],
        "Éolien": [
            "wind_electricity", "wind_electricity_twh",
            "wind_electricity_generation", "wind_electricity_generation_twh",
            "wind_generation"
        ],
        "Solaire": [
            "solar_electricity", "solar_electricity_twh",
            "solar_electricity_generation", "solar_electricity_generation_twh",
            "solar_generation"
        ],
        "Bioénergie": [
            "biofuel_electricity", "bioenergy_electricity",
            "biofuel_electricity_twh", "bioenergy_electricity_twh",
            "biofuel_electricity_generation", "bioenergy_electricity_generation",
            "biofuel_generation"
        ]
    }

    # Détection réelle des colonnes dans le CSV.
    colonnes_sources = {}
    for nom_source, candidats in sources.items():
        colonne = trouver_colonne(df, candidats)
        if colonne is not None:
            colonnes_sources[nom_source] = colonne

    donnees_annee = df[df[col_annee] == annee_choisie].copy()

    # Priorité à la ligne mondiale déjà calculée par OWID.
    ligne_monde = donnees_annee[
        donnees_annee[col_pays].astype(str).str.strip().str.lower().isin(
            ["world", "monde"]
        )
    ]

    valeurs = {}
    for nom_source, colonne in colonnes_sources.items():
        if not ligne_monde.empty:
            serie = pd.to_numeric(ligne_monde[colonne], errors="coerce")
            valeur = serie.sum(min_count=1)
        else:
            # Repli sur les pays si la ligne World n'existe pas.
            pays_annee = df_pays[df_pays[col_annee] == annee_choisie]
            serie = pd.to_numeric(pays_annee[colonne], errors="coerce")
            valeur = serie.sum(min_count=1)

        if pd.notna(valeur) and valeur > 0:
            valeurs[nom_source] = float(valeur)

    if valeurs:
        tableau_sources = pd.DataFrame({
            "Source": list(valeurs.keys()),
            "Production": list(valeurs.values())
        })

        # Diagramme original conservé : pie avec trou central.
        fig = px.pie(
            tableau_sources,
            names="Source",
            values="Production",
            title=f"Répartition des sources d'électricité en {annee_choisie}",
            hole=0.25
        )
        fig.update_traces(
            textposition="inside",
            textinfo="percent+label",
            hovertemplate=(
                "<b>%{label}</b><br>"
                "Production : %{value:.2f} TWh<br>"
                "Part : %{percent}<extra></extra>"
            )
        )
        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            tableau_sources.sort_values("Production", ascending=False),
            use_container_width=True
        )
    else:
        st.warning(
            "Aucune valeur de production électrique n'a été trouvée "
            f"pour l'année {annee_choisie}."
        )
        st.write("Colonnes de sources reconnues :", colonnes_sources)
        st.write("Colonnes disponibles dans le CSV :", list(df.columns))
        st.info(
            "Si les colonnes de production électrique ne figurent pas dans "
            "la liste ci-dessus, le fichier CSV utilisé ne contient pas ces "
            "indicateurs. Il faudra utiliser le fichier OWID qui les contient."
        )

# -------------------- PAGE 5 : COMPARAISON --------------------
elif page == "Comparaison":
    st.header("♻️ Comparaison des énergies fossiles et renouvelables")

    if col_renouvelable is None or col_fossile is None:
        st.warning(
            "Les colonnes des énergies fossiles ou renouvelables sont introuvables. "
            "Vérifiez les noms dans le fichier CSV."
        )
    else:
        monde = df[df[col_pays].str.lower() == "world"].copy()
        if monde.empty:
            monde = df_pays.groupby(col_annee, as_index=False)[
                [col_renouvelable, col_fossile]
            ].sum()

        comparaison = monde.groupby(col_annee, as_index=False)[
            [col_renouvelable, col_fossile]
        ].sum().sort_values(col_annee)

        comparaison_longue = comparaison.melt(
            id_vars=col_annee,
            value_vars=[col_renouvelable, col_fossile],
            var_name="Type d'énergie",
            value_name="Consommation (TWh)"
        )

        fig = px.line(
            comparaison_longue,
            x=col_annee,
            y="Consommation (TWh)",
            color="Type d'énergie",
            markers=True,
            title="Évolution des énergies fossiles et renouvelables",
            labels={col_annee: "Année"}
        )
        st.plotly_chart(fig, use_container_width=True)

        st.write(
            "Interprétation : on compare les tendances des énergies fossiles "
            "et renouvelables pour voir lesquelles sont les plus utilisées."
        )

# -------------------- PAGE 6 : ANALYSE DES PAYS --------------------
elif page == "Analyse des pays":
    st.header("🏆 Top 10 des pays consommateurs")

    if col_total is None:
        afficher_message_colonne_absente("classement des pays")
    else:
        pays_annee = df_pays[df_pays[col_annee] == annee_choisie].copy()
        top10 = (
            pays_annee.groupby(col_pays, as_index=False)[col_total]
            .sum()
            .sort_values(col_total, ascending=False)
            .head(10)
        )

        fig = px.bar(
            top10.sort_values(col_total),
            x=col_total,
            y=col_pays,
            orientation="h",
            title=f"Top 10 des pays consommateurs en {annee_choisie}",
            labels={col_total: "Consommation (TWh)", col_pays: "Pays"}
        )
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(top10, use_container_width=True)

# -------------------- PAGE 7 : CLASSIFICATION --------------------
elif page == "Classification":
    st.header("📌 Classification des pays selon leur consommation")

    if col_total is None:
        afficher_message_colonne_absente("classification des pays")
    else:
        pays_annee = df_pays[df_pays[col_annee] == annee_choisie].copy()
        consommation = (
            pays_annee.groupby(col_pays, as_index=False)[col_total]
            .sum()
            .dropna()
        )

        if len(consommation) < 3:
            st.warning("Il n'y a pas assez de pays pour créer trois groupes.")
        else:
            # Les quantiles répartissent les pays en trois groupes selon leur consommation.
            consommation["Classe"] = pd.qcut(
                consommation[col_total].rank(method="first"),
                q=3,
                labels=["Faible", "Moyenne", "Forte"]
            )

            compte = consommation["Classe"].value_counts().reindex(
                ["Faible", "Moyenne", "Forte"]
            ).reset_index()
            compte.columns = ["Classe", "Nombre de pays"]

            fig = px.bar(
                compte,
                x="Classe",
                y="Nombre de pays",
                color="Classe",
                title=f"Nombre de pays par niveau de consommation en {annee_choisie}"
            )
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Pays classés")
            st.dataframe(
                consommation.sort_values(col_total, ascending=False),
                use_container_width=True
            )
            st.caption(
                "Les groupes sont construits à partir des tiers de la distribution "
                "des consommations de l'année choisie."
            )

# -------------------- PAGE 8 : CORRELATION --------------------
elif page == "Corrélation":
    st.header("🔗 Corrélation entre population, PIB et énergie")

    colonnes_correlation = [
        c for c in [col_population, col_pib, col_total, col_renouvelable, col_fossile]
        if c is not None
    ]

    if len(colonnes_correlation) < 2:
        st.warning("Il faut au moins deux variables numériques pour calculer la corrélation.")
    else:
        donnees_corr = df[df[col_annee] == annee_choisie][colonnes_correlation].copy()
        donnees_corr = donnees_corr.apply(pd.to_numeric, errors="coerce")
        matrice = donnees_corr.corr()

        fig = px.imshow(
            matrice,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            title=f"Matrice de corrélation en {annee_choisie}"
        )
        st.plotly_chart(fig, use_container_width=True)

        st.write(
            "Lecture : une valeur proche de +1 indique une relation positive forte ; "
            "une valeur proche de -1 indique une relation négative forte ; "
            "une valeur proche de 0 indique une relation linéaire faible."
        )
        st.caption("Une corrélation ne signifie pas nécessairement une relation de cause à effet.")

# -------------------- Pied de page --------------------
st.sidebar.markdown("---")
st.sidebar.caption("Projet étudiant — Analyse énergétique mondiale")
