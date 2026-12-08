# ETAPE 1 : IMPORTATION DES BIBLIOTHEQUES

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style="whitegrid")

print("Les bibliotheques sont importees avec succes !")
# ETAPE 2 : CHARGEMENT DU DATASET

file_path = "owid_energy.csv"

df = pd.read_csv(file_path)

print("Dataset charge avec succes !")

print(df.head())
# ETAPE 3 : EXPLORATION DES DONNEES

# Dimensions du dataset
print("Dimensions du dataset :")
print(df.shape)

# Informations générales
print("\nInformations du dataset :")
df.info()

# Statistiques descriptives
print("\nStatistiques descriptives :")
print(df.describe())

# Afficher les colonnes
print("\nLes colonnes du dataset :")
print(df.columns)

# ETAPE 4 : VALEURS MANQUANTES

print("Valeurs manquantes par colonne :")

print(df.isnull().sum().sort_values(ascending=False).head(20))

print("Nombre total de valeurs manquantes :")
print(df.isnull().sum().sum())

# ETAPE 5 : DETECTION DES DOUBLONS

print("Nombre de doublons :")

print(df.duplicated().sum())

# ETAPE 6 : NETTOYAGE DES DONNEES

# Supprimer les doublons
df = df.drop_duplicates()

# Convertir year en numérique
df["year"] = pd.to_numeric(df["year"], errors="coerce")

# Supprimer les lignes sans pays ou année
df = df.dropna(subset=["country", "year"])

# Convertir year en entier
df["year"] = df["year"].astype(int)

print("Nettoyage termine !")

print(df.shape)

# ETAPE 7 : SEPARATION DES DONNEES

world_data = df[
    df["country"].astype(str).str.lower() == "world"
].copy()

countries_data = df[
    df["iso_code"].notna()
].copy()

print("Nombre de lignes mondiales :")
print(len(world_data))

print("Nombre de pays avec code ISO :")
print(countries_data["country"].nunique())

# ETAPE 8 : STATISTIQUES DESCRIPTIVES

print("Statistiques de la consommation energetique :")

print(df["total_energy_twh"].describe())

# ETAPE 9 : HISTOGRAMME

plt.figure(figsize=(10, 5))

sns.histplot(
    df["total_energy_twh"].dropna(),
    bins=25,
    color="skyblue"
)

plt.title("Distribution de la consommation energetique")
plt.xlabel("Consommation energetique (TWh)")
plt.ylabel("Frequence")

plt.show()

# ETAPE 10 : BOXPLOT

plt.figure(figsize=(10, 5))

sns.boxplot(
    x=df["total_energy_twh"].dropna(),
    color="lightblue"
)

plt.title("Boxplot de la consommation energetique")
plt.xlabel("Consommation energetique (TWh)")

plt.show()

# ETAPE 11 : EVOLUTION MONDIALE

world_energy = world_data.dropna(
    subset=["total_energy_twh"]
)

world_energy = world_energy[
    world_energy["year"] >= 2000
]

plt.figure(figsize=(12, 6))

sns.lineplot(
    data=world_energy,
    x="year",
    y="total_energy_twh",
    marker="o"
)

plt.title("Evolution de la consommation energetique mondiale")
plt.xlabel("Annee")
plt.ylabel("Consommation (TWh)")

plt.show()

# ETAPE 12 : TOP 10 DES PAYS

country_energy = countries_data.dropna(
    subset=["total_energy_twh"]
)

latest_year = country_energy["year"].max()

latest_countries = country_energy[
    country_energy["year"] == latest_year
]

top_countries = latest_countries.nlargest(
    10, "total_energy_twh"
)

print("Top 10 des pays consommateurs :")

print(
    top_countries[
        ["country", "total_energy_twh"]
    ]
)

plt.figure(figsize=(10, 6))

sns.barplot(
    data=top_countries,
    x="total_energy_twh",
    y="country"
)

plt.title("Top 10 des pays consommateurs d'energie")
plt.xlabel("Consommation (TWh)")
plt.ylabel("Pays")

plt.show()


# ETAPE 13 : REPARTITION DES SOURCES D'ELECTRICITE

# Selectionner les colonnes des sources d'electricite
electricity_columns = [
    "coal_electricity_twh",
    "gas_electricity_twh",
    "oil_electricity_twh",
    "nuclear_electricity_twh",
    "hydro_electricity_twh",
    "wind_electricity_twh",
    "solar_electricity_twh",
    "bioenergy_electricity_twh"
]

# Verifier les colonnes disponibles
electricity_columns = [
    col for col in electricity_columns if col in world_data.columns
]

# Recuperer les donnees mondiales
world_electricity = world_data[
    ["year"] + electricity_columns
].copy()

# Supprimer les lignes sans donnees energetiques
world_electricity = world_electricity.dropna(
    subset=electricity_columns,
    how="all"
)

# Recuperer la derniere annee disponible
latest_electricity_year = world_electricity["year"].max()

# Selectionner les donnees de cette annee
last_electricity = world_electricity[
    world_electricity["year"] == latest_electricity_year
]

# Calculer la production totale par source
electricity_sources = last_electricity[
    electricity_columns
].sum()

# Supprimer les sources sans production positive
electricity_sources = electricity_sources[
    electricity_sources > 0
]

# Renommer les sources pour l'affichage
electricity_sources.index = [
    "Charbon",
    "Gaz",
    "Petrole",
    "Nucleaire",
    "Hydroelectricite",
    "Eolien",
    "Solaire",
    "Bioenergie"
]

# Afficher les resultats
print("Repartition des sources d'electricite en",
      latest_electricity_year)

print(electricity_sources)

# Calculer les pourcentages
percentages = (
    electricity_sources / electricity_sources.sum()
) * 100

print("\nPourcentage de chaque source :")
print(percentages.round(2))

# Creer le diagramme circulaire
plt.figure(figsize=(9, 8))

plt.pie(
    electricity_sources,
    labels=electricity_sources.index,
    autopct="%1.1f%%",
    startangle=90,
    shadow=False
)

plt.title(
    "Repartition des sources d'electricite dans le monde en "
    + str(int(latest_electricity_year))
)

plt.axis("equal")

plt.show()


# ETAPE 14 : COMPARAISON DES ENERGIES FOSSILES ET RENOUVELABLES

# Selectionner les colonnes necessaires
energy_comparison = world_data[
    ["year", "renewables_energy_twh", "fossil_fuels_energy_twh"]
].copy()

# Supprimer les valeurs manquantes
energy_comparison = energy_comparison.dropna()

# Garder les annees depuis 2000
energy_comparison = energy_comparison[
    energy_comparison["year"] >= 2000
]

# Afficher les premieres lignes
print("Comparaison des energies fossiles et renouvelables :")
print(energy_comparison.head())

# Transformer les donnees pour faciliter la visualisation
energy_comparison = energy_comparison.melt(
    id_vars="year",
    var_name="source",
    value_name="consumption_twh"
)

# Creer le graphique
plt.figure(figsize=(12, 6))

sns.lineplot(
    data=energy_comparison,
    x="year",
    y="consumption_twh",
    hue="source",
    marker="o"
)

plt.title("Evolution des energies fossiles et renouvelables")
plt.xlabel("Annee")
plt.ylabel("Consommation energetique (TWh)")
plt.legend(title="Type d'energie")

plt.show()


# ETAPE 15 : ANALYSE DES NIVEAUX DE CONSOMMATION

# Recuperer les donnees de la derniere annee disponible
country_energy = countries_data.dropna(
    subset=["total_energy_twh"]
).copy()

latest_year = country_energy["year"].max()

latest_countries = country_energy[
    country_energy["year"] == latest_year
].copy()

# Creer trois categories de consommation
latest_countries["niveau_consommation"] = pd.cut(
    latest_countries["total_energy_twh"],
    bins=3,
    labels=["Faible", "Moyenne", "Elevee"]
)

# Afficher les pays et leur niveau de consommation
print("Niveaux de consommation energetique en", latest_year)

print(
    latest_countries[
        ["country", "total_energy_twh", "niveau_consommation"]
    ].head(20)
)

# Calculer le nombre de pays dans chaque categorie
print("\nNombre de pays par niveau de consommation :")

print(
    latest_countries["niveau_consommation"].value_counts()
)

# Visualiser la repartition des categories
plt.figure(figsize=(9, 5))

sns.countplot(
    data=latest_countries,
    x="niveau_consommation",
    order=["Faible", "Moyenne", "Elevee"],
    hue="niveau_consommation",
    palette="Set2",
    legend=False
)

plt.title("Repartition des pays selon leur niveau de consommation")
plt.xlabel("Niveau de consommation")
plt.ylabel("Nombre de pays")

plt.show()

# ETAPE 16 : MATRICE DE CORRELATION

correlation_matrix = df[
    [
        "population",
        "gdp",
        "total_energy_twh",
        "renewables_energy_twh",
        "fossil_fuels_energy_twh"
    ]
].corr()

plt.figure(figsize=(10, 7))

sns.heatmap(
    correlation_matrix,
    annot=True,
    cmap="coolwarm",
    linewidths=0.5
)

plt.title("Matrice de correlation energetique")

plt.show()

# ETAPE 17 : DETECTION DES OUTLIERS

Q1 = df["total_energy_twh"].quantile(0.25)

Q3 = df["total_energy_twh"].quantile(0.75)

IQR = Q3 - Q1

outliers = df[
    (df["total_energy_twh"] < Q1 - 1.5 * IQR) |
    (df["total_energy_twh"] > Q3 + 1.5 * IQR)
]

print("Nombre de valeurs aberrantes :")
print(len(outliers))

# ETAPE 18 : EXPORTATION

df.to_csv("owid_energy_clean.csv", index=False)

print("Dataset nettoye exporte avec succes !")


