from model.model_pg import *
from model.model_partie_normale import *
from datetime import datetime
import psycopg


def ma_page_configuration(connexion):
    
    if 'nb_tours' in POST:
        
        # 3. APPEL DE LA FONCTION
        # On passe la connexion et le dictionnaire POST complet
        succes = ajoute_config(connexion, POST)
        
        if succes:
            message = "Configuration enregistrée avec succès !"
        else:
            message = "Erreur : informations manquantes."

    # 4. Affichage de la page (Rendu du template)
    # On renvoie le template HTML, potentiellement avec le message de confirmation
    return render_template('config.html', message=message)

def ajouter_config(connexion,date_config , taille_grille,max_tours):
    query = """
        INSERT INTO CONFIGURATION (date_config,taille_grille,max_tours) 
        VALUES (%s, %s, %s)
        RETURNING id_config;
    """
    return execute_other_query(connexion, query, [date_config, taille_grille,max_tours])


def ajoute_partie(connexion, date_deb,date_fin,gagnant,id_config):
    query = """
        INSERT INTO PARTIE (date_debut, date_fin, gagnante,id_config)
        VALUES (%s, %s, %s, %s)
        RETURNING id_partie;
    """
    return execute_other_query(connexion, query, [date_deb, date_fin, gagnant,id_config])