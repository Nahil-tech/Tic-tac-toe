from model.model_equipe import *
from model.model_pg import *
from model.model_stats import *
import psycopg2
import psycopg2.extras

def index():
    """
    Affiche la page des statistiques avec le top 3 des équipes gagnantes.

    Args:
        env: Environnement contenant les données de la requête

    Returns:
        tuple: (template, contexte) pour le rendu de la page
    """
    connexion = SESSION['CONNEXION']

    top_equipes = get_top3_victoires(connexion)

    # Préparation des données pour le template
    REQUEST_VARS['contexte'] = {
        "equipes": [
            {
                "id_equipe": equipe[0],
                "nom": equipe[1],
                "nb_victoires": equipe[2]
            }
            for equipe in top_equipes
        ]
    }
    return

REQUEST_VARS['nb_inst_morpion'] = count_instances(SESSION['CONNEXION'],'morpion')
REQUEST_VARS['nb_inst_equipe'] = count_instances(SESSION['CONNEXION'],'equipe')
REQUEST_VARS['nb_inst_partie'] = count_instances(SESSION['CONNEXION'],'partie')
REQUEST_VARS['partie_plus_courte'] = get_partie_plus_rapide(SESSION['CONNEXION'])
REQUEST_VARS['partie_plus_longue'] = get_partie_plus_longue(SESSION['CONNEXION'])
REQUEST_VARS['row_journale_moy'] = get_row_journale_moy(SESSION['CONNEXION'])
index()

