import dash
from dash import dcc
from dash import html
from dash.dependencies import Input, Output
import pandas as pd
import plotly.express as px
import json
import os

# --- Configuration et Données ---
# REMPLACER le chemin par le chemin réel de votre fichier de données JSON
FILE_PATH = 'data/fr.sputniknews.africa-france-macron.json' 

def load_and_structure_data():
    """Charge le fichier JSON et structure les mots clés (kws) par année."""
    if not os.path.exists(FILE_PATH):
        print(f"Erreur: Le fichier {FILE_PATH} est introuvable. Veuillez vérifier le chemin.")
        return {}, []

    try:
        with open(FILE_PATH, 'r', encoding='utf-8') as f:
            full_data = json.load(f)
    except json.JSONDecodeError:
        print("Erreur: Le fichier n'est pas un JSON valide.")
        return {}, []
        
    keywords_by_year = {}
    years_list = []
    
    # Accès aux données agrégées par année: metadata -> year
    year_data = full_data.get('metadata', {}).get('year', {})
    
    for year, aggregates in year_data.items():
        # Assurez-vous que l'agrégat contient des mots clés et que ce n'est pas une clé vide
        if 'kws' in aggregates and isinstance(aggregates['kws'], dict):
            
            # 1. Ajout de l'année à la liste des options
            years_list.append(year)
            
            # 2. Conversion des données {mot: frequence} en DataFrame
            df_kws_year = pd.DataFrame(
                list(aggregates['kws'].items()),
                columns=['Mot_Cle', 'Frequence']
            )
            
            # 3. Stocker le Top 10 trié pour cette année
            df_top_10 = df_kws_year.sort_values(by='Frequence', ascending=False).head(10)
            keywords_by_year[year] = df_top_10
            
    return keywords_by_year, sorted(years_list, reverse=True)


# Chargement des données au démarrage de l'application
YEARLY_KWS_DATA, AVAILABLE_YEARS = load_and_structure_data()


# --- Initialisation de l'Application Dash ---
app = dash.Dash(__name__)

# --- Mise en Page (Layout) ---
app.layout = html.Div(children=[
    html.H1(children='Analyse du Corpus - Top 10 des Mots Clés', style={'textAlign': 'center'}),

    # Menu Déroulant pour la sélection de l'année
    html.Div([
        html.Label("Sélectionnez l'Année:", style={'marginRight': 10}),
        dcc.Dropdown(
            id='year-dropdown',
            options=[{'label': year, 'value': year} for year in AVAILABLE_YEARS],
            value=AVAILABLE_YEARS[0] if AVAILABLE_YEARS else None, # Sélectionne l'année la plus récente par défaut
            placeholder="Sélectionnez l'année",
            style={'width': '200px', 'display': 'inline-block'}
        ),
    ], style={'textAlign': 'center', 'padding': '20px'}),

    # Emplacement du Graphique Interactif
    dcc.Graph(id='top-kws-barchart')
])


# --- Callback Interactif ---
@app.callback(
    Output('top-kws-barchart', 'figure'),
    [Input('year-dropdown', 'value')]
)
def update_barchart(selected_year):
    """Met à jour le graphique lorsque l'année sélectionnée change."""
    if not selected_year or selected_year not in YEARLY_KWS_DATA:
        # Retourne un graphique vide ou un message d'erreur si la sélection est invalide
        return {
            'data': [], 
            'layout': {'title': 'Aucune donnée disponible pour cette sélection.'}
        }

    # Récupère le DataFrame du Top 10 pour l'année sélectionnée
    df_current_year = YEARLY_KWS_DATA[selected_year]

    # Création du graphique Plotly
    fig = px.bar(
        df_current_year,
        x='Mot_Cle',
        y='Frequence',
        title=f'Top 10 des Mots Clés - Année {selected_year}',
        labels={'Mot_Cle': 'Mot Clé', 'Frequence': 'Occurrences'}
    )
    
    # Assurer une lecture facile (barres triées)
    fig.update_layout(xaxis={'categoryorder':'total ascending'}) 
    
    return fig


# --- Lancement de l'Application ---
if __name__ == '__main__':
    # Utilise la méthode moderne pour lancer l'application Dash
    # Le serveur web démarrera sur http://127.0.0.1:8050/
    app.run(debug=True)