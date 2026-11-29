from model.model_pg import *
import psycopg



def get_all_equipes(connexion):
    cursor = connexion.cursor()
    query = "SELECT * FROM equipe;"
    equipes = execute_select_query(connexion,query)
    return equipes

def get_top3_victoires(connexion):
    query = """
    SELECT
        e.id_equipe,
        e.nom,
        COUNT(p.id_partie) AS nb_victoires
    FROM EQUIPE e
    LEFT JOIN PARTIE p
        ON p.gagnante = e.id_equipe
    GROUP BY e.id_equipe
    ORDER BY nb_victoires DESC, e.nom ASC
    LIMIT 3;
    """
    print("Requête SQL exécutée:", query)
    return execute_select_query(connexion, query)


def get_equipe_by_nom(connexion, nom_equipe):
    query = "SELECT * FROM equipe WHERE Nom = %s"
    return execute_select_query(connexion, query, [nom_equipe])


"""
def create_equipe(connexion, nom, couleur):
    cursor = connexion.cursor()
    with connexion.cursor() as curr:
        try:
            date_creation_str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            query = "INSERT INTO equipe * VALUES (%s,%s,%s);"
            curr.execute(query, (nom, couleur, date_creation_str))
            return True, f"L'équipe '{nom}' a été créée avec succès."
        except psycopg.Error as e:
            return False, f"Une erreur inattendue est survenue : {e}"
        return True
 """   
def ajouter_equipe(connexion, nom, couleur, date_creation):
    query = """
        INSERT INTO equipe (nom, couleur, date_creation)
        VALUES (%s, %s, %s)
        RETURNING id_equipe;
    """
    return execute_other_query(connexion, query, [nom, couleur, date_creation])

def recup_id_equipe_by_nom(connexion, nom):
    query = """
        SELECT id_equipe
        FROM equipe
        WHERE nom = %s;
    """
    result = execute_select_query(connexion, query, [nom])
    return result[0][0] if result else None


def ajouter_morpion_dans_composer(connexion, id_equipe, id_morpion):
    query = """
        INSERT INTO composer (id_equipe, id_morpion)  
        VALUES (%s, %s)
        RETURNING id_equipe;
    """
    print(f"[DEBUG] Ajout dans COMPOSER: equipe={id_equipe}, morpion={id_morpion}")
    return execute_other_query(connexion, query, [id_equipe, id_morpion])


def get_all_morpions(connexion):
    return get_instances(connexion, "morpion")

def morpion_exists(connexion, id_morpion):
    query = """
    SELECT EXISTS(
        SELECT 1
        FROM morpion
        WHERE id_morpion = %s
    );
    """
    return execute_select_query(connexion, query,[id_morpion])[0][0]

def ajouter_relation_morpion_equipe(connexion, id_equipe, id_morpion):
    query = """
        INSERT INTO composer (id_equipe, id_morpion)
        VALUES (%s, %s);
    """
    print(f"[DEBUG] Ajout relation morpion-équipe: equipe={id_equipe}, morpion={id_morpion}")
    return execute_other_query(connexion, query, [id_equipe, id_morpion])

def get_equipe_by_id(connexion, id_equipe):
    """
    Récupère une équipe spécifique par son ID
    """
    query = """
        SELECT id_equipe, nom, couleur
        FROM equipe
        WHERE id_equipe = %s;
    """
    result = execute_select_query(connexion, query, [id_equipe])
    return result[0] if result else None
