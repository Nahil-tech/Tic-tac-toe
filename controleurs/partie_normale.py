from model.model_partie_normale import *
from model.model_pg import *
from datetime import datetime
from model.model_equipe import *
from model.model_morpion import *

def affichage_boucle():
    connexion = SESSION['CONNEXION']
    all_equipes = get_all_equipes(connexion)

    SESSION['tout_equipe'] = {
        "equipes": [
            {
                "id_equipe": equipe[0],
                "nom": equipe[1],
                "couleur": equipe[2]
            }
            for equipe in all_equipes
        ]
    }
    print(f"jjjjjjjjjjjjjjjjjj    tout_equipe:{SESSION['tout_equipe']}.")

def formulaire_conf(connexion):
    if not POST or "nb_tours" not in POST or "taille_grille" not in POST:
         return {'error': 'Données manquantes'}
    try:
        date = datetime.now().strftime('%Y-%m-%d')
        max_t = int(POST['nb_tours'][0])
        taille_g = int(POST['taille_grille'][0])

        SESSION["max_tours"] = max_t
        SESSION["tour_actuel"] = 1
        SESSION["taille_grille"] = taille_g

        SESSION["equipe_j1"] = int(POST['equipe_id_j1'][0])
        

        SESSION["equipe_j2"] = int(POST['equipe_id_j2'][0])
        SESSION["date_debut"] = date
              
        SESSION["tours_j1"] = True

        SESSION["id_conf"]=ajouter_config(connexion, date, taille_g, max_t)
        SESSION["etape"] = 2

    except Exception as e:
        print(f"[EXCEPTION] {str(e)}")
        import traceback
        traceback.print_exc()
        return {'error': f'Erreur: {str(e)}'}

class morpion:
    def __init__(self, id_equipe, id_morpion, image, couleur, disponible=True):
        self.id_equipe = id_equipe
        self.id_morpion = id_morpion
        self.image = image
        self.couleur = couleur
        self.disponible = disponible

class game:
    def __init__(self):
        self.taille = int(SESSION["taille_grille"])
        self.max_tours = int(SESSION["max_tours"])
        if "grille" not in SESSION or SESSION["grille"] is None:
            self.initialiser_grille()

    def initialiser_grille(self):
        SESSION["grille"] = [[None for _ in range(self.taille)] for _ in range(self.taille)]

    def choisir_morpion(self):
        SESSION["morpions_j1"] = get_morpions_by_equipe(SESSION['CONNEXION'], SESSION['equipe_j1'])
        print(f"voici les mmmmmmmmmmmm{SESSION["morpions_j1"]}")
        SESSION["morpions_j2"] = get_morpions_by_equipe(SESSION['CONNEXION'], SESSION['equipe_j2'])
        print(f"voici les mmmmmmmmmmmm{SESSION["morpions_j2"]}")

    def recup_post_choix_case(self):
        if 'case_choisie' in POST and 'id_morpion' in POST:
            case = POST['case_choisie'][0]
            i, j = map(int, case.split('_'))
            id_morpion = int(POST['id_morpion'][0])
            return i, j, id_morpion
        return None, None, None

    def jouer_coup(self):
        i, j, id_morpion = self.recup_post_choix_case()
        
        if i is None or j is None or id_morpion is None:
            return False

        # Vérifier que la case est vide
        if SESSION["grille"][i][j] is not None:
            return False

        # Déterminer l'équipe qui joue
        id_equipe = SESSION["equipe_j1"] if SESSION["tours_j1"] else SESSION["equipe_j2"]

        # Récupérer les infos du morpion
        morpion_info = get_morpion_by_id(SESSION['CONNEXION'], id_morpion)
        
        if not morpion_info:
            return False

        # Récupérer la couleur de l'équipe
        equipe_info = get_equipe_by_id(SESSION['CONNEXION'], id_equipe)
        couleur = equipe_info[2] if equipe_info else "#000000"

        # Placer le morpion sur la grille
        SESSION["grille"][i][j] = morpion(
            id_equipe=id_equipe,
            id_morpion=id_morpion,
            image=morpion_info[2],  # image
            couleur=couleur
        )

        # Changer de joueur
        SESSION["tours_j1"] = not SESSION["tours_j1"]
        
        # Incrémenter le tour seulement après que les 2 joueurs ont joué
        if SESSION["tours_j1"]:
            SESSION["tour_actuel"] = SESSION.get("tour_actuel", 1) + 1

        return True

    def verifier_victoire(self):
        grille = SESSION["grille"]
        n = self.taille

        # Vérifier lignes
        for i in range(n):
            if all(grille[i][j] is not None for j in range(n)):
                if len(set(grille[i][j].id_equipe for j in range(n))) == 1:
                    return True, grille[i][0].id_equipe

        # Vérifier colonnes
        for j in range(n):
            if all(grille[i][j] is not None for i in range(n)):
                if len(set(grille[i][j].id_equipe for i in range(n))) == 1:
                    return True, grille[0][j].id_equipe

        # Vérifier diagonale principale
        if all(grille[i][i] is not None for i in range(n)):
            if len(set(grille[i][i].id_equipe for i in range(n))) == 1:
                return True, grille[0][0].id_equipe

        # Vérifier diagonale secondaire
        if all(grille[i][n-1-i] is not None for i in range(n)):
            if len(set(grille[i][n-1-i].id_equipe for i in range(n))) == 1:
                return True, grille[0][n-1].id_equipe

        # Pour grille 4x4, vérifier alignements de 3
        if n == 4:
            # Lignes
            for i in range(n):
                for j in range(n - 2):
                    if (grille[i][j] is not None and 
                        grille[i][j+1] is not None and 
                        grille[i][j+2] is not None):
                        if (grille[i][j].id_equipe == grille[i][j+1].id_equipe == grille[i][j+2].id_equipe):
                            return True, grille[i][j].id_equipe

            # Colonnes
            for i in range(n - 2):
                for j in range(n):
                    if (grille[i][j] is not None and 
                        grille[i+1][j] is not None and 
                        grille[i+2][j] is not None):
                        if (grille[i][j].id_equipe == grille[i+1][j].id_equipe == grille[i+2][j].id_equipe):
                            return True, grille[i][j].id_equipe

            # Diagonales descendantes
            for i in range(n - 2):
                for j in range(n - 2):
                    if (grille[i][j] is not None and 
                        grille[i+1][j+1] is not None and 
                        grille[i+2][j+2] is not None):
                        if (grille[i][j].id_equipe == grille[i+1][j+1].id_equipe == grille[i+2][j+2].id_equipe):
                            return True, grille[i][j].id_equipe

            # Diagonales montantes
            for i in range(2, n):
                for j in range(n - 2):
                    if (grille[i][j] is not None and 
                        grille[i-1][j+1] is not None and 
                        grille[i-2][j+2] is not None):
                        if (grille[i][j].id_equipe == grille[i-1][j+1].id_equipe == grille[i-2][j+2].id_equipe):
                            return True, grille[i][j].id_equipe

        return False, None

    def match_nul(self):
        # Vérifier si on a dépassé le nombre de tours max
        if SESSION.get("tour_actuel", 1) > SESSION["max_tours"]:
            return True

        # Vérifier si la grille est pleine
        for row in SESSION["grille"]:
            for cell in row:
                if cell is None:
                    return False

        return True

def main():
    # Réinitialiser la session si demandé
    if POST and 'nouvelle_partie' in POST:
        for key in ['etape', 'grille', 'tour_actuel', 'tours_j1', 'max_tours', 'taille_grille', 'equipe_j1', 'equipe_j2', 'morpions_j1', 'morpions_j2', 'gagnant', 'message_fin']:
            if key in SESSION:
                del SESSION[key]
        SESSION['etape'] = 1
    
    # Initialisation de l'étape 
    if 'etape' not in SESSION:
        SESSION['etape'] = 1
    
    # Initialisation des équipes pour le formulaire
    affichage_boucle()

    # ÉTAPE 1 : Configuration initiale
    if POST and SESSION.get('etape', 1) == 1 and 'nb_tours' in POST and 'taille_grille' in POST:
        formulaire_conf(SESSION['CONNEXION'])
        

    # ÉTAPE 2 : Jeu en cours
    if SESSION.get("etape") == 2:
        jeu = game()
        
        # Charger les morpions disponibles
        jeu.choisir_morpion()
        
        if SESSION.get("tour_actuel", 1) > SESSION["max_tours"]:
            print(f"[DEBUG] Match nul - Tours dépassés: {SESSION['tour_actuel']} > {SESSION['max_tours']}")
            SESSION["etape"] = 3
            SESSION["gagnant"] = None
            SESSION["message_fin"] = "⚖️ Match nul ! Nombre de tours maximum atteint."


        # Si un coup est joué (POST avec case_choisie et id_morpion)
        if POST and 'case_choisie' in POST and 'id_morpion' in POST:
            coup_valide = jeu.jouer_coup()
            
            if coup_valide:
                # Vérifier victoire
                victoire, id_equipe_gagnante = jeu.verifier_victoire()
                
                if victoire:
                    SESSION["etape"] = 3
                    SESSION["gagnant"] = id_equipe_gagnante
                    nom_equipe = get_equipe_by_id(SESSION['CONNEXION'], id_equipe_gagnante)[1]
                    SESSION["message_fin"] = f"🎉 Victoire de l'équipe {nom_equipe} !"
                
                # Vérifier match nul
                elif jeu.match_nul():
                    SESSION["etape"] = 3
                    SESSION["gagnant"] = None
                    SESSION["message_fin"] = "⚖️ Match nul !"

    # ÉTAPE 3 : Fin de partie
    if SESSION.get("etape") == 3:
        date_fin = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        gagnant = SESSION.get("gagnant")
        ajoute_partie(SESSION['CONNEXION'], SESSION.get("date_debut"), date_fin, gagnant,SESSION.get("id_conf"))
        print(f"[DEBUG] Partie terminée. Gagnant: {gagnant}, Date fin: {date_fin}")

# On lance le main
main()
