from model.model_pg import *

def get_morpions_by_equipe(connexion, id_equipe):
    """
    Récupère tous les morpions d'une équipe via la table COMPOSER
    Retourne: [(id_morpion, nom, image, pv, attaque, mana, reussite), ...]
    """
    query = """
        SELECT
            m.id_morpion,
            m.nom,
            m.image,
            m.pv,
            m.attaque,
            m.mana,
            m.reussite
        FROM composer c
        INNER JOIN morpion m ON c.id_morpion = m.id_morpion
        WHERE c.id_equipe = %s
        ORDER BY m.id_morpion;
    """
    return execute_select_query(connexion, query, [id_equipe])

def get_morpion_by_id(connexion, id_morpion):
    """
    Récupère un morpion spécifique par son ID
    """
    query = """
        SELECT id_morpion, nom,image,pv,attaque,mana,reussite
        FROM morpion
        WHERE id_morpion = %s;
    """
    result = execute_select_query(connexion, query, [id_morpion])
    return result[0] if result else None



def get_all_morpions(connexion):
    """
    Récupère tous les morpions
    """
    query = "SELECT * FROM morpion ORDER BY id_morpion;"
    return execute_select_query(connexion, query)
        