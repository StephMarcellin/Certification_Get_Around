import pandas as pd
import plotly.express as px
import streamlit as st
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from io import BytesIO
import requests
from pydantic import BaseModel
from typing import Literal, List, Union
import json

### Config
st.set_page_config(
    page_title="Get around project",
    page_icon="💸",
    layout="centered"
    # layout="wide"
)


# ================================================================================================================================= #
#                                               *** DEFINITION DES FONCTIONS ***
# ================================================================================================================================= #

# Use `st.cache` when loading data is extremly useful
# because it will cache your data so that your app 
# won't have to reload it each time you refresh your app
# @st.cache_resource
def load_data(fname):
    path = "/home/user/app/"
    # fname = "dataset_streamlit.csv"
    print(path+fname)
    data = pd.read_csv(path + fname)
    return data

figsize=(6, 4)

def plot_rentals_delay(dataset,colonne):
    # Comparaison des state en fonction des checkin_type
    fig, ax = plt.subplots(figsize=figsize)

    # Utilisation de stat='percent' pour afficher directement les pourcentages
    ax = sns.histplot(
        data=dataset,
        x=colonne,
        hue='state',
        multiple='fill', # Affiche les barres de chaque 'state' côte à côte
                        # Autres options: 'stack' (empile les barres), 'fill' (pourcentages empilés)
        shrink=0.8,       # Réduit légèrement la largeur des barres pour la visibilité
        palette='viridis',
        edgecolor='black'
    )

    for container in ax.containers:
        ax.bar_label(container, fmt='%.0f', label_type='edge', fontsize=9, padding=3)
        # fmt='%d': formate le label comme un entier
        # label_type='edge': place le label au-dessus de la barre
        # padding: ajoute un petit espacement entre la barre et le label


    # Personnalisation des axes et titre
    ax.set_title('Répartition des retours de location', fontsize=16)
    ax.set_xlabel('Type', fontsize=12)
    ax.set_ylabel('Nombre d\'occurrences', fontsize=12)
    ax.set_xticklabels(ax.get_xticklabels(),rotation=45, ha='right') # Rotation des labels X si nécessaire
    ax.grid(axis='y', linestyle='--', alpha=0.7) # Ajoute une grille horizontale

    plt.tight_layout() # Ajuste le layout pour éviter le chevauchement des labels
    buf = BytesIO()
    fig.savefig(buf, format="png")
    st.image(buf)

def plot_rentals_cancellation_by_checkin_type():
    # Comparaison des state en fonction des checkin_type
    fig, ax = plt.subplots(figsize=figsize)

    # Utilisation de stat='percent' pour afficher directement les pourcentages
    ax = sns.histplot(
        data=dataset,
        x='checkin_type',
        hue='state',
        multiple='fill', # Affiche les barres de chaque 'state' côte à côte
                        # Autres options: 'stack' (empile les barres), 'fill' (pourcentages empilés)
        shrink=0.8,       # Réduit légèrement la largeur des barres pour la visibilité
        palette='viridis',
        edgecolor='black'
    )

    for container in ax.containers:
        # container est un BarContainer, qui contient les Rectangles (barres) pour un groupe de 'hue' (ici, un 'state')
        ax.bar_label(container, fmt='%.2f', label_type='edge', fontsize=9, padding=3)
        # fmt='%d': formate le label comme un entier
        # label_type='edge': place le label au-dessus de la barre
        # padding: ajoute un petit espacement entre la barre et le label


    # Personnalisation des axes et titre
    ax.set_title('Distribution des Types par État', fontsize=16)
    ax.set_xlabel('Type', fontsize=12)
    ax.set_ylabel('Nombre d\'occurrences', fontsize=12)
    ax.set_xticklabels(ax.get_xticklabels(),rotation=45, ha='right') # Rotation des labels X si nécessaire
    ax.grid(axis='y', linestyle='--', alpha=0.7) # Ajoute une grille horizontale

    plt.tight_layout() # Ajuste le layout pour éviter le chevauchement des labels
    buf = BytesIO()
    fig.savefig(buf, format="png")
    st.image(buf)


class Voiture(BaseModel):
    mileage: Union[int, float]
    engine_power: int
    private_parking_available: bool
    has_gps: bool
    has_air_conditioning: bool
    automatic_car: bool
    has_getaround_connect: bool
    has_speed_regulator: bool
    model_key: str
    paint_color: str
    car_type: str
    # fuel:str
    # winter_tires:bool
    mileage_log:float

# ================================================================================================================================= #
#                                       *** MISE EN PLACE DU STREAMLIT ***
# ================================================================================================================================= #

data_load_state = st.text('Loading data...')
fname = "dataset_streamlit.csv"
dataset = load_data(fname)
fname = "get_around_pricing_project.csv"
dataset_financial = load_data(fname)
data_load_state.text("") # change text from "Loading data..." to "" once the the load_data function has run
# ==================================================================================== #
# --- Title ---
st.title("Analyse des retards sur Get Around")

#---- intro---
st.markdown("""
            Lorsqu’ils utilisent Getaround, les conducteurs réservent des voitures pour une période de temps spécifique, d’une heure à quelques jours.
            Ils sont censés ramener la voiture à l’heure, mais il arrive de temps en temps que les conducteurs soient en retard au rdv.\n
            Les retours tardifs peuvent générer de fortes frictions pour le conducteur suivant si la voiture devait être louée à nouveau le même jour :
            le service client signale souvent des utilisateurs insatisfaits parce qu’ils ont dû attendre que la voiture revienne de la location précédente
            ou des utilisateurs qui ont même dû annuler leur location parce que la voiture n’a pas été rendue à temps.\n
            Afin d’atténuer ces problèmes, nous avons décidé de mettre en place un délai minimum entre deux locations.\n
            Une voiture ne s’affichera pas dans les résultats de recherche si les heures d’arrivée ou de départ demandées sont trop proches de celles d’une location déjà réservée.
            L'objectif est donc de définir la valeur optimiale concernant ce délai, tout en prenant en compte les questions suivantes:\n
            - Quelle part des revenus de notre propriétaire serait potentiellement affectée par la fonctionnalité ?
            - À quelle fréquence les conducteurs sont-ils en retard pour le prochain enregistrement ? 
            - Quel impact cela a-t-il sur le prochain conducteur ?
            - Combien de locations seraient affectées par la fonctionnalité en fonction du seuil et de la portée que nous choisissons ?
""")

st.markdown("---")
# ==================================================================================== #
#                                   *** PRESENTATION ***
st.subheader(f"PRESENTATION DES DONNEES")
st.markdown(f"Le jeu de données se base sur {len(dataset)} demandes de locations.")
st.text(f"Les demandes annulées sont toutes liées à un retard.")


dataset_counts = dataset["checkin_type"].value_counts()
labels = [f"{label} ({value})" for label, value in zip(dataset_counts.index, dataset_counts.values)]

fig, ax = plt.subplots(figsize=figsize)
ax.pie(dataset_counts.values,
    labels = labels,
    autopct='%1.1f%%')
ax.set_title("Répartition des locations selon le checkin_type")
buf = BytesIO()
fig.savefig(buf, format="png")
st.image(buf)


# ==================================================================================== #
#                                   *** ANNULATION ***

# 1. Visualisation du taux d'annulation des locations en global
st.subheader(f"1. Annulation des locations")

state_counts = dataset["state"].value_counts()
labels = [f"{label} ({value})" for label, value in zip(state_counts.index, state_counts.values)]

fig, ax = plt.subplots(figsize=figsize)
ax.pie(state_counts,
        labels = labels,
        autopct='%1.1f%%')
ax.set_title("Taux d'annulation des locations")
buf = BytesIO()
fig.savefig(buf, format="png")
st.image(buf)
# st.pyplot(fig, clear_figure=True)

# 2. Répartition des annulations en fonction du check_in
st.markdown(f"**Répartition des annulations des locations selon le type de check_in.**")
# st.subheader(f"2. Répartition des annulations des locations selon le check_in")
plot_rentals_cancellation_by_checkin_type()


#  ==================================================================================== #
#                                   *** RETARD ***

# Analyse des retards en fonction du checkin

st.subheader(f"2. Analyse des retards de location")
st.text("À quelle fréquence les conducteurs sont-ils en retard pour le prochain enregistrement ?")
# --- segmented_control: checkin_type selection ---
checkin_type_list = dataset['checkin_type'].unique().tolist()
checkin_type_list.append("All")
selected_checkin_type = st.segmented_control("Checkin_type", checkin_type_list, selection_mode="single", default = "All")

# --- segmented_control: checkout_delay selection ---
checkout_delay_list = [str(i) for i in range(0, 200, 10)]
selected_checkout_delay = int(st.select_slider("Retard considéré", checkout_delay_list))

# --- Filtering by checkin_type ---

# Affichage des trois graphes si pas de sélection
# colors = ['#1f77b4', '#ff7f0e']
color_mapping = {
    "A l'heure" : '#1f77b4',
    "En retard" : '#ff7f0e'
}

if selected_checkin_type == None:
    col = st.columns(3)
    for index_col in range(0,2):
        with col[index_col]:
            # Reduction du dataset
            checkin_type_df = dataset[dataset['checkin_type'] == checkin_type_list[index_col]]
            rentals_delay_df = checkin_type_df["delay_at_checkout_in_minutes"]> selected_checkout_delay
            checkin_type_df["Status"] = "A l'heure"
            checkin_type_df.loc[rentals_delay_df, "Status"] = "En retard"

            checkin_type_counts = checkin_type_df["Status"].value_counts()
            
            # labels = [f"{label} ({value})" for label, value in zip(checkin_type_counts.index, checkin_type_counts.values)]
            labels = [f"{label}" for label, value in zip(checkin_type_counts.index, checkin_type_counts.values)]
            colors = [color_mapping[label] for label in labels]

            #  Affichage du graphe
            fig, ax = plt.subplots(figsize=figsize)
            ax.pie(checkin_type_counts.values,
            labels = labels,
            colors = colors,
            autopct='%1.1f%%')
            ax.set_title(f"Répartition des retours de location pour {checkin_type_list[index_col]}")

            buf = BytesIO()
            fig.savefig(buf, format="png")
            st.image(buf)

    with col[-1]:
        checkin_type_df = dataset.copy()
        rentals_delay_df = checkin_type_df["delay_at_checkout_in_minutes"]> selected_checkout_delay
        checkin_type_df["Status"] = "A l'heure"
        checkin_type_df.loc[rentals_delay_df, "Status"] = "En retard"

        checkin_type_counts = checkin_type_df["Status"].value_counts()
        # labels = [f"{label} ({value})" for label, value in zip(checkin_type_counts.index, checkin_type_counts.values)]
        labels = [f"{label}" for label, value in zip(checkin_type_counts.index, checkin_type_counts.values)]
        colors = [color_mapping[label] for label in labels]


        fig, ax = plt.subplots(figsize=figsize)
        ax.pie(checkin_type_counts.values,
            labels = labels,
            colors = colors,
            autopct='%1.1f%%')
        ax.set_title("Répartition des retours de location, tout checkin")

        buf = BytesIO()
        fig.savefig(buf, format="png")
        st.image(buf)
        

# Affichage d'un seul graphe si selection
else:
    if selected_checkin_type == "All":
        checkin_type_df = dataset.copy()
    else:
        checkin_type_df = dataset[dataset['checkin_type'] == selected_checkin_type].copy()

    rentals_delay_df = checkin_type_df["delay_at_checkout_in_minutes"]> selected_checkout_delay
    checkin_type_df["Status"] = "A l'heure"
    checkin_type_df.loc[rentals_delay_df, "Status"] = "En retard"

    checkin_type_counts = checkin_type_df["Status"].value_counts()
    labels = [f"{label}" for label, value in zip(checkin_type_counts.index, checkin_type_counts.values)]
    colors = [color_mapping[label] for label in labels]


    fig, ax = plt.subplots(figsize=figsize)
    ax.pie(checkin_type_counts.values,
        labels = labels,
        colors = colors,
        autopct='%1.1f%%')
    ax.set_title("Répartition des retours de location")

    buf = BytesIO()
    fig.savefig(buf, format="png")
    st.image(buf)


#  ==================================================================================== #
#                                   *** IMPACT ***
st.subheader(f"3. Impact des retards sur les locations suivantes")

mask = dataset["previous_ended_rental_id"].isna() # Location sans suite
rental_with_previous_one_df = dataset[~mask].copy()

dataset["Impacted"] = "On time"
retard_sans_suite = (dataset["previous_ended_rental_id"].isna()) & (dataset["delay_at_checkout_in_minutes"]>0)
dataset.loc[retard_sans_suite,"Impacted"] = "Retard sans location suivante"

no_impact_location = dataset["delay_of_previous_rental"]>0
dataset.loc[no_impact_location,"Impacted"] = "Sans conséquence"

impacted_location = dataset["delay_bigger_than_delta"]<0 # Critère d'impact dans le dataset
dataset.loc[impacted_location,"Impacted"] = "Retardée"

canceled_location = dataset["state"] == "canceled"
dataset.loc[canceled_location,"Impacted"] = "Annulée"

mask = (dataset["Impacted"] == "Sans conséquence") | (dataset["Impacted"] == "Retardée") | (dataset["Impacted"] == "Annulée")
rental_with_previous_one_df = dataset[mask].copy()

st.markdown(f"Les graphes suivants se basent sur les {len(rental_with_previous_one_df)} locations \
            dont le véhicule est réservé par une nouvelle personne ensuite et revient en retard.")

col1, col2 = st.columns(2)
category_order = {
    "Impacted": ["Sans conséquence","Retardée","Annulée"]
}
with col1:
    fig = px.histogram(rental_with_previous_one_df,
                    x="Impacted",
                    title="Répartition de l'impact sur les locations en %",
                    histnorm= 'percent',
                    category_orders=category_order,
                    text_auto='.1f')
    st.plotly_chart(fig)


with col2:
    fig = px.histogram(rental_with_previous_one_df,
                    x="Impacted",
                    title="Répartition de l'impact sur les locations",
                    category_orders=category_order,
                    text_auto=True)
    st.plotly_chart(fig)




#  ==================================================================================== #
#                                   *** ANALYSE ***
st.subheader(f"4. Analyse des retards")
st.markdown(f"Afin de proposer une amélioration du système, nous allons analyser le retard moyen dans l'objectif d'appliquer un temps limite entre deux\
            réservations successives")

impacted_list = ["Sans conséquence","Retardée","Annulée"]

selected_impacted = st.segmented_control("Impact", impacted_list, selection_mode="single", default = "Sans conséquence")

# st.markdown(f"Le graphe suivant se base sur les {len(df_delay_filtered)} locations ayant du retard au checkout")
df = dataset[dataset["Impacted"] == selected_impacted].copy()

if selected_impacted == "Sans conséquence":
    # Pas de location suivante, donc on regarde le retard directement
    col = "delay_at_checkout_in_minutes"
    df = df[df[col]>0]
    df = df[df[col]<4*60] 
    rental_delay_sans_cons_mean = df[col].mean()
    st.markdown(f"Le temps de retard moyen est: {rental_delay_sans_cons_mean:.0f} min.")
    

else:
    # Le retard qui importe est celui de la location précédente
    col = "delay_of_previous_rental"
    df = df[df[col]>0]
    df = df[df[col]<4*60] 
    rental_delay_mean = df[col].mean()
    st.markdown(f"Le temps de retard moyen est: {rental_delay_mean:.0f} min.")
    
fig = px.box(df,
            x = col,
            range_x= [0, 5*60])

fig.update_layout(title_text='Répartition des retards')
fig.update_xaxes(title_text='Retard en minutes')
st.plotly_chart(fig)



fig = px.histogram(df,
                   x=col, 
                   title = "Distribution des retards",
                   nbins = 20,
                   range_x=[0, 5*60],
                   text_auto=True)
st.plotly_chart(fig)

#  ==================================================================================== #
#                                   *** AMELIORATION ***
st.subheader(f"5. Définition d'un temps d'attente entre deux locations successives")
st.markdown(f"Le seuil minimal entre deux locations successives peut être définit comme la somme de:")
st.markdown(f"- Le temps moyen déjà en place entre deux locations successives.")
st.markdown(f"- Le temps supplémentaire d'attente sur les locations impactées par un retard.")
st.markdown(f"- Une marge de sécurité: l'écart-type des temps d'attente supplémentaire pondéré d'un coefficient multiplicateur.")

st.markdown(f"Deux coefficients peuvent être considérés:")
st.markdown(f"- Coefficient de rentabilité filtrant 68% des retards: 1 écart-type.")
st.markdown(f"- Coefficient de satisfaction client filtrant 95% des retards: 2 écarts-type.")


#  ETAPE 1
st.markdown(f"**Etape n°1: Analyse du temps d'attente supplémentaire.**")
st.text(f"Nous avons considéré qu'un retard de plus de 4h est hors catégorie dans cette analyse (4h correspond à un tiers de journée, ce qui est très important dans le cadre de location de voiture)")
# On ne prend que les locations retardées ou annulées 

mask = (dataset["Impacted"] == "Retardée")
# mask = (dataset["Impacted"] == "Retardée") | (dataset["Impacted"] == "Annulée")
extra_delay_df = dataset[mask].copy()
st.text(f"Ce calcul se base sur les {len(extra_delay_df)} locations retardées.")

# mask = (extra_delay_df["delay_bigger_than_delta"]< 0)
# extra_delay_df = extra_delay_df[mask]
extra_delay_df = extra_delay_df["delay_bigger_than_delta"].abs()
extra_delay_df = extra_delay_df[extra_delay_df<4*60]

fig = px.box(extra_delay_df)

fig.update_layout(title_text='Répartition du temps d\'attente supplémentaire')
fig.update_xaxes(title_text='Temps en minutes')

st.plotly_chart(fig)

fig = px.histogram(extra_delay_df,
                   x = "delay_bigger_than_delta")
fig.update_layout(title_text='Distribution du temps d\'attente supplémentaire')
fig.update_xaxes(title_text='Temps en minutes')
st.plotly_chart(fig)

extra_delay_mean = int(extra_delay_df.mean())
extra_delay_std = int(extra_delay_df.std())
st.markdown(f"L'attente supplémentaire est en moyenne de {extra_delay_mean:.0f} min, avec un écart-type de {extra_delay_std:.0f} min.")


# ETAPE 2
st.markdown(f"**Etape n°2: Analyse du temps moyen entre deux locations successives.**")
col1, col2 = st.columns(2)


with col1:
    # On se limite aux locations retardées ou annulées
    # mask = (dataset["Impacted"] == "Retardée") | (dataset["Impacted"] == "Annulée")
    mask = (dataset["Impacted"] == "Retardée")
    rental_timing_delayed_df = dataset[mask].copy()
    rental_timing_delayed_df = rental_timing_delayed_df["time_delta_with_previous_rental_in_minutes"]

    st.text(f"Ce calcul se base sur les {len(rental_timing_delayed_df)} locations ayant une location à la suite, où le retard a eu un impact.")

    fig = px.box(rental_timing_delayed_df)
    fig.update_layout(title_text='Répartition du temps entre deux locations successives')
    fig.update_xaxes(title_text='Temps en minutes')

    st.plotly_chart(fig)

    time_mean_ret_canc = int(abs(rental_timing_delayed_df.mean()))
    std_ret_canc = int(abs(rental_timing_delayed_df.std()))

    st.markdown(f"Le temps moyen entre deux locations est de {time_mean_ret_canc:.0f} min, avec un écart-type de {std_ret_canc:.0f} min.")

with col2:
    # On prend les locations qui ont un retard sans conséquence
    mask = (dataset["Impacted"] == "Sans conséquence")
    rental_timing_no_delayed_df = dataset[mask].copy()
    rental_timing_no_delayed_df = rental_timing_no_delayed_df[mask].copy()

    rental_timing_no_delayed_df = rental_timing_no_delayed_df["time_delta_with_previous_rental_in_minutes"]

    st.text(f"Ce calcul se base sur les {len(rental_timing_no_delayed_df)} locations ayant une location à la suite, où le retard n'a pas d'impact.")

    fig = px.box(rental_timing_no_delayed_df)
    fig.update_layout(title_text='Répartition du temps entre deux locations successives')
    fig.update_xaxes(title_text='Temps en minutes')

    st.plotly_chart(fig)

    time_mean_sans_cons = int(abs(rental_timing_no_delayed_df.mean()))
    std_sans_cons = int(abs(rental_timing_delayed_df.std()))

    st.markdown(f"Le temps moyen entre deux locations est de {time_mean_sans_cons:.0f} min, avec un écart-type de {std_sans_cons:.0f} min.")

# ETAPE 3
st.markdown(f"**Etape n°3: Définition du seuil.**")
time_mean = time_mean_ret_canc
seuil_rentabilite = time_mean + extra_delay_mean + 1*extra_delay_std
seuil_satisfaction = time_mean + extra_delay_mean + 2*extra_delay_std

st.markdown(f"D'après les calculs précédents, on peut définir les valeurs des seuils:")
st.markdown(f"- Seuil de rentabilité: {seuil_rentabilite} min.")
st.markdown(f"- Seuil de satisfaction client: {seuil_satisfaction} min.")

st.text(f"*** Quel impact cela a-t-il sur le prochain conducteur ? ***")
st.text(f"Le prochain conducteur devra attendre le temps seuil avant de pouvoir louer la voiture choisie")

#  ETAPE 4
st.markdown(f"**Etape n°4: Quel impact ?**")
st.markdown(f"***Combien de locations seraient affectées par la fonctionnalité en fonction du seuil et de la portée que nous choisissons ?***")

# Deux types de seuil: rentabilité ou satisfaction
seuil_list = ["Rentabilité","Satisfaction client","Autre"]

selected_impacted = st.segmented_control("Type de seuil", seuil_list, selection_mode="single", default = seuil_list[0] )
if selected_impacted == "Rentabilité":
    threshold = seuil_rentabilite
elif selected_impacted == "Satisfaction client":
    threshold = seuil_satisfaction
else:
    # --- segmented_control: checkout_delay selection ---
    threshold_delay_list = [str(i) for i in range(0, 400, 10)]
    threshold = int(st.select_slider("Seuil manuel", threshold_delay_list))


# On se limite aux locations retardées ou annulées
mask = (dataset["Impacted"] == "Retardée")
df = dataset[mask].copy()

# On crée une nouvelle colonne dans dataset qui correspond au seuil minimal.
df["Temps seuil"] = threshold
# On applique le retard du checkout au seuil
df["Delai après seuil"] = df["Temps seuil"] - df["delay_of_previous_rental"]

# On regarde si la précédente location est toujours en retard après l'application du seuil
mask = (df["Delai après seuil"]<0)
df_removed = df[mask]
# df = df[mask]
df["Visualisation"] = np.where(mask, 'Car delayed', 'Car deleted')

# On regarde les locations qui ont été retirées
nb_rentals_removed = len(df_removed)

mask = (df["Impacted"] == "Retardée")
extra_delay_df = df[mask].copy()
nb_rental_delayed = len(extra_delay_df)
amelioration = 100 - nb_rentals_removed*100/nb_rental_delayed

st.text(f"En appliquant un seuil de {threshold} min, {nb_rentals_removed} locations serait rendu en retard, contre {nb_rental_delayed} initialement.")
st.text(f"Cela correspond à une diminution de {amelioration:.2f}% des retards.")
st.text(f"Ce seuil supprimerait {nb_rental_delayed - nb_rentals_removed} demandes de location.")

df_connect = df[df["checkin_type"] == "connect"]
df_mobile = df[df["checkin_type"] == "mobile"]

col1,col2 = st.columns(2)
color_mapping = {
    "Car deleted" : '#1f77b4',
    "Car delayed" : '#ff7f0e'
}


with col1:
    fig, ax = plt.subplots(figsize=figsize)
    df_connect_counts = df_connect["Visualisation"].value_counts()
    labels = [f"{label}" for label, value in zip(df_connect_counts.index, df_connect_counts.values)]
    colors = [color_mapping[label] for label in labels]

    ax.pie(df_connect_counts.values,
        labels = labels,
        colors=colors,
        autopct='%1.3f%%')
    ax.set_title("Proportion de demandes de locations supprimées en CONNECT")
    buf = BytesIO()
    fig.savefig(buf, format="png")
    st.image(buf)

with col2:
    fig, ax = plt.subplots(figsize=figsize)
    df_mobile_counts = df_mobile["Visualisation"].value_counts()
    labels = [f"{label}" for label, value in zip(df_mobile_counts.index, df_mobile_counts.values)]
    colors = [color_mapping[label] for label in labels]

    ax.pie(df_mobile_counts.values,
        labels = labels,
        colors=colors,
        autopct='%1.3f%%')
    ax.set_title("Proportion de demandes de locations supprimées en MOBILE")
    buf = BytesIO()
    fig.savefig(buf, format="png")
    st.image(buf)

#  ==================================================================================== #
#                                   *** Impact financier ***
st.subheader(f"6. Impact financier")

mean_price = int(dataset_financial["rental_price_per_day"].mean())

st.markdown(f"Les graphes ci-dessous permettent de montrer que le prix journalier moyen d'une location est de {mean_price}€.")
st.text(f"En variant le slider ci-dessous qui estime le nombre moyen de jour de location par voiture,\
il est possible d'estimer la perte financière globale, ainsi que la perte financière côté Get_around en fonction du seuil appliqué")
st.text(f"On suppose ici que Get_around prend une commission de 10% sur chaque location.")

nb_day_list = [str(i) for i in range(0, 10, 1)]
nb_day_selected = int(st.select_slider("Nb jours de locations", nb_day_list))
perte_financiere = mean_price * nb_day_selected * (nb_rental_delayed - nb_rentals_removed)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Locations supprimées", str(nb_rental_delayed - nb_rentals_removed))
col2.metric("Satisfaction client", f"{amelioration:.2f}%")
col3.metric("Pertes globales", f"{perte_financiere}€")
col4.metric("Pertes Get_around", f"{perte_financiere*10/100}€")

fig = px.histogram(dataset_financial, x="rental_price_per_day", text_auto=True)
fig.update_layout(title_text='Distribution des prix de location par jour')
fig.update_xaxes(title_text='Prix de location par jour')
fig.update_yaxes(title_text='Nombre de locations')
st.plotly_chart(fig)

fig = px.box(dataset_financial,x="rental_price_per_day")
fig.update_layout(title_text='Répartition du prix de location journalier')
fig.update_xaxes(title_text='Euros')

st.plotly_chart(fig)

# st.subheader(f"6. Modèle de prédiction du prix")
# st.markdown(f"Ci-dessous, en remplissant les différents critères, le bouton Predict permet d'obtenir une prédiction sur le meilleur prix d'une location journalière, en utilisant un modèle xgboost")

# # ***
# car = Voiture()

# col = st.columns(4)
# with col[0]:
#     car.private_parking_available = st.checkbox("private_parking_available")
# with col[1]:
#     car.has_gps = st.checkbox("has_gps")
# with col[2]:
#     car.has_air_conditionning = st.checkbox("has_air_conditionning")
# with col[3]:
#     car.automatic_car = st.checkbox("automatic_car")

# col = st.columns(3)
# with col[0]:
#     car.has_getaround_connect = st.checkbox("has_getaround_connect")
# with col[1]:
#     car.has_speed_regulator = st.checkbox("has_speed_regulator")
# with col[2]:
#     winter_tires = st.checkbox("winter_tires")


# col = st.columns(4)
# with col[0]:
#     car.model_key = st.selectbox("Car model",
#                                  ('Citroën', 'Renault', 'BMW', 'Peugeot','Audi','Nissan','other','Mitsubishi','Mercedes','Volkswagen'))
    
# with col[1]:
#     fuel = st.selectbox("Car fuel",
#                         ('diesel', 'petrol', 'hybrid_petrol', 'electro'))
    
# with col[2]:
#     car.paint_color = st.selectbox("Car paint color",
#                                    ('black', 'grey', 'blue', 'white', 'brown', 'silver','other'))
       
# with col[3]:
#     car.car_type = st.selectbox("Car type",
#                         ('estate', 'sedan','suv','hatchback','subcompact','coupe', 'other'))

# car.mileage = st.number_input("Kilometrage",value = 1000, placeholder="Type a number...",min_value=0)
# car.engine_power = st.number_input("Puissance du moteur",value = 90, placeholder="Type a number...",min_value=0)

# if st.button("Predict price"):
#     # FASTAPI_URL = "http://localhost:7860/predict"
#     FASTAPI_URL = "https://stephm93-gafastapi.hf.space/predict"

#     # Envoi de la requête POST à l'API
#     try:
#         car_data = car.model_dump()
#         response = requests.post(FASTAPI_URL, json=car_data)
#         response.raise_for_status() # Lève une exception si la requête a échoué

#         # Récupération de la prédiction
#         prediction = response.json()["prediction"]
#         st.success(f"Le prix de location estimé par jour est de : **{prediction:.2f} €**")

#     except requests.exceptions.RequestException as e:
#         st.error(f"Une erreur s'est produite lors de la connexion à l'API : {e}")

st.subheader(f"7. Modèle de prédiction du prix")
st.markdown(f"Ci-dessous, en remplissant les différents critères, le bouton 'Estimer le prix' permet d'obtenir une prédiction sur le prix d'une location journalière, en utilisant un modèle XGBoost.")

# Création des widgets de saisie utilisateur
col1, col2, col3, col4 = st.columns(4)
with col1:
    private_parking_available = st.checkbox("private_parking_available")
    has_gps = st.checkbox("has_gps")
    
with col2:
    has_air_conditioning = st.checkbox("has_air_conditioning")
    automatic_car = st.checkbox("automatic_car")
    
with col3:
    has_getaround_connect = st.checkbox("has_getaround_connect")
    has_speed_regulator = st.checkbox("has_speed_regulator")

col5, col6, col7 = st.columns(3)
with col5:
    model_key = st.selectbox("Modèle de voiture",
                            ('Citroën', 'Renault', 'BMW', 'Peugeot', 'Audi', 'Nissan', 'other', 'Mitsubishi', 'Mercedes', 'Volkswagen'))
    fuel = st.selectbox("Carburant",
                        ('diesel', 'petrol', 'hybrid_petrol', 'electro'))
with col6:
    paint_color = st.selectbox("Couleur",
                            ('black', 'grey', 'blue', 'white', 'brown', 'silver', 'other'))
with col7:
    car_type = st.selectbox("Type de voiture",
                            ('estate', 'sedan', 'suv', 'hatchback', 'subcompact', 'coupe', 'other'))
    winter_tires = st.checkbox("Pneus hiver")


mileage = st.number_input("Kilométrage", value=1000, min_value=0)
mileage_log = np.log(mileage)
engine_power = st.number_input("Puissance du moteur", value=90, min_value=0)

if st.button("Estimer le prix"):
    # URL de l'API FastAPI
    FASTAPI_URL = "https://stephm93-gafastapi.hf.space/predict"

    # Construction du dictionnaire de données pour l'API
    # C'est la partie la plus importante, les clés doivent correspondre aux champs Pydantic
    car_data = {
        "mileage": mileage,
        "engine_power": engine_power,
        "private_parking_available": private_parking_available,
        "has_gps": has_gps,
        "has_air_conditioning": has_air_conditioning,
        "automatic_car": automatic_car,
        "has_getaround_connect": has_getaround_connect,
        "has_speed_regulator": has_speed_regulator,
        "model_key": model_key,
        "paint_color": paint_color,
        "car_type": car_type,
        "mileage_log": mileage_log
        # "fuel": fuel,
        # "winter_tires": winter_tires
    }

    # Debugging: Afficher les données envoyées
    st.write("Données envoyées à l'API:")
    st.json(car_data)

    try:
        # Envoi de la requête POST à l'API
        response = requests.post(FASTAPI_URL, json=car_data)
        
        # Lève une exception si la requête a échoué (4xx ou 5xx)
        response.raise_for_status()

        # Affichage de la prédiction
        prediction = response.json().get("prediction", "N/A")
        if prediction != "N/A":
            st.success(f"Le prix de location estimé par jour est de : **{prediction:.2f} €**")
        else:
            st.error("La prédiction n'a pas pu être récupérée de la réponse de l'API.")

    except requests.exceptions.HTTPError as err:
        st.error(f"Une erreur s'est produite lors de la connexion à l'API : {err}")
        st.error(f"Message d'erreur détaillé de l'API : {response.text}")
    except Exception as e:
        st.error(f"Une erreur inattendue est survenue : {e}")


#  *** 

