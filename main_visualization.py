import json
import pandas as pd
import plotly.express as px
import os
from collections import defaultdict # Utile pour le décompte

# Le fichier de données est 'data/fr.sputniknews.africa-france-macron.json'
FILE_NAME = 'data/fr.sputniknews.africa-france-macron.json' 

def load_data(file_path):
    """Charge le fichier JSON."""
    if not os.path.exists(file_path):
        print(f"Erreur: Le fichier {file_path} est introuvable. Veuillez vérifier le chemin.")
        return None

    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

# NOTE : La variable 'data' que nous chargeons est le dictionnaire racine (contenant 'metadata' et 'data')
def generate_articles_per_month(full_data):
    """Calcule le nombre d'articles par mois et crée le barchart."""
    
    # Structure pour stocker le compte total par 'YYYY-MM'
    monthly_counts = defaultdict(int)
    
    # Parcourir la hiérarchie: data -> Année -> Mois -> Jour
    data_by_date = full_data.get('data', {})
    
    for year, months_data in data_by_date.items():
        for month, days_data in months_data.items():
            # Créer la clé de temps pour le graphique (ex: '2025-10')
            month_key = f"{year}-{month:0>2}" 
            
            # Parcourir les jours. Chaque jour contient une liste d'articles.
            for day, articles_list in days_data.items():
                # Le nombre d'articles pour ce jour est la taille de la liste
                if isinstance(articles_list, list):
                    monthly_counts[month_key] += len(articles_list)
                # NOTE: Certains jours sont des dicts (comme dans 2025/7 et 2025/6), 
                # ce qui pourrait indiquer une structure irrégulière.
                # Pour simplifier l'objectif 2, nous allons nous concentrer sur la structure liste finale.

    # 3. Créer le DataFrame pour Plotly
    df_counts = pd.DataFrame(
        list(monthly_counts.items()), 
        columns=['Mois', 'Nombre_Articles']
    )
    
    # Assurer un ordre chronologique correct pour le graphique
    df_counts = df_counts.sort_values(by='Mois')

    # 4. Créer le Barchart avec Plotly Express
    fig = px.bar(
        df_counts, 
        x='Mois', 
        y='Nombre_Articles',
        title='Nombre d\'articles publiés par mois dans le corpus',
        labels={'Mois': 'Mois de publication', 'Nombre_Articles': 'Articles'}
    )
    
    fig.write_html("barchart_articles_par_mois.html")
    return fig





def get_top_keywords(full_data, top_n=10):
    """
    Extrait les mots clés de la section metadata -> all -> kws,
    et retourne les N mots clés les plus fréquents.
    """
    # Accéder au dictionnaire des mots clés agrégés
    # La structure est: metadata -> all -> kws
    try:
        keywords_data = full_data['metadata']['all']['kws']
    except KeyError:
        print("Erreur: Clé 'kws' introuvable dans metadata/all.")
        return pd.DataFrame()

    # Créer un DataFrame à partir du dictionnaire des mots clés
    df_kws = pd.DataFrame(
        list(keywords_data.items()), 
        columns=['Mot_Cle', 'Frequence']
    )

    # Trier par fréquence et prendre les Top N
    df_kws = df_kws.sort_values(by='Frequence', ascending=False).head(top_n)
    
    return df_kws

def generate_top_kws_barchart(df_kws):
    """Crée un barchart des 10 mots clés les plus fréquents."""
    fig = px.bar(
        df_kws,
        x='Mot_Cle',
        y='Frequence',
        title='Top 10 des mots clés les plus fréquents dans le corpus',
        labels={'Mot_Cle': 'Mot Clé', 'Frequence': 'Nombre d\'occurrences'}
    )
    # Sauvegarder ce graphique en HTML pour le rapport
    fig.write_html("barchart_top_10_mots_cles.html")
    return fig

# --- Ajoutez ce bloc dans votre if __name__ == '__main__': ---
if __name__ == '__main__':
    # ... (code précédent pour le barchart par mois) ...

    full_data = load_data(FILE_NAME)

    if full_data:
        # Générer le DataFrame des top mots clés
        df_top_kws = get_top_keywords(full_data, top_n=10)
        
        if not df_top_kws.empty:
            # Générer et afficher le barchart des top 10
            fig_top_kws = generate_top_kws_barchart(df_top_kws)
            print("Le graphique des top 10 mots clés a été généré et sauvegardé.")
            fig_top_kws.show()
        else:
            print("Impossible de générer le graphique des mots clés.")




if __name__ == '__main__':
    full_data = load_data(FILE_NAME)
    
    if full_data:
        try:
            fig_monthly = generate_articles_per_month(full_data)
            if fig_monthly:
                print("Le graphique a été généré et sauvegardé sous 'barchart_articles_par_mois.html'")
                fig_monthly.show()
        except Exception as e:
            print(f"Erreur lors de la génération du graphique: {e}")
    if full_data:
        # Générer le DataFrame des top mots clés
        df_top_kws = get_top_keywords(full_data, top_n=10)
        
        if not df_top_kws.empty:
            # Générer et afficher le barchart des top 10
            fig_top_kws = generate_top_kws_barchart(df_top_kws)
            print("Le graphique des top 10 mots clés a été généré et sauvegardé.")
            fig_top_kws.show()
        else:
            print("Impossible de générer le graphique des mots clés.")