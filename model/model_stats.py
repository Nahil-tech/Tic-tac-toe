from model.model_pg import *

def get_partie_plus_rapide(connexion):
    """
    Récupère la partie la plus rapide (avec le moins de tours)
    Retourne: (id_partie, date_partie, taille_grille, nb_tours, id_equipe_gagnante)
    """
    query = """
        SELECT 
        id_partie,
        date_debut,
        date_fin,
        gagnante,
        (date_fin - date_debut) AS duree
        FROM PARTIE
        WHERE date_fin IS NOT NULL
        ORDER BY (date_fin - date_debut) ASC
        LIMIT 1;

    """
    result = execute_select_query(connexion, query)
    return result[0] if result else None



def get_partie_plus_longue(connexion):
    """
    Récupère la partie la plus rapide (avec le moins de tours)
    Retourne: (id_partie, date_partie, taille_grille, nb_tours, id_equipe_gagnante)
    """
    query = """
        SELECT 
    id_partie,
    date_debut,
    date_fin,
    gagnante,
    (date_fin - date_debut) AS duree
    FROM PARTIE
    WHERE date_fin IS NOT NULL
    ORDER BY (date_fin - date_debut) DESC
    LIMIT 1;

    """
    result = execute_select_query(connexion, query)
    return result[0] if result else None

def get_row_journale_moy(connexion):
    """
    Récupère la partie la plus rapide (avec le moins de tours)
    Retourne: (id_partie, date_partie, taille_grille, nb_tours, id_equipe_gagnante)
    """
    query = """
        SELECT 
    EXTRACT(YEAR FROM j.date_action) AS annee,
    EXTRACT(MONTH FROM j.date_action) AS mois,
    COUNT(*) AS total_lignes,
    COUNT(DISTINCT j.id_partie) AS nombre_parties,
    ROUND(COUNT(*)::NUMERIC / COUNT(DISTINCT j.id_partie), 2) AS moyenne_lignes_par_partie
    FROM JOURNAL j
    GROUP BY EXTRACT(YEAR FROM j.date_action), EXTRACT(MONTH FROM j.date_action)
    ORDER BY annee, mois;

    """
    result = execute_select_query(connexion, query)
    return result[0] if result else None
