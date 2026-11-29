from model.model_partie_normale import *
from model.model_pg import *
from datetime import datetime
from model.model_equipe import *
from model.model_morpion import *
from model.model_mod2_morpion import *
import random

def affichage_boucle_mode2():
    connexion = SESSION['CONNEXION']
    all_equipes = get_all_equipes(connexion)

    SESSION['mode2_tout_equipe'] = {
        "equipes": [
            {
                "id_equipe": equipe[0],
                "nom": equipe[1],
                "couleur": equipe[2]
            }
            for equipe in all_equipes
        ]
    }
    

def formulaire_conf_mode2(connexion):
    if not POST or "nb_tours" not in POST or "taille_grille" not in POST:
         return {'error': 'Données manquantes'}
    try:
        date = datetime.now().strftime('%Y-%m-%d')
        max_t = int(POST['nb_tours'][0])
        taille_g = int(POST['taille_grille'][0])

        SESSION["mode2_date_debut"] = date
        SESSION["mode2_max_tours"] = max_t
        SESSION["mode2_tour_actuel"] = 1
        SESSION["mode2_taille_grille"] = taille_g

        SESSION["mode2_equipe_j1"] = int(POST['equipe_id_j1'][0])
        print(f"[MODE2] equipe_j1: {SESSION['mode2_equipe_j1']}")

        SESSION["mode2_equipe_j2"] = int(POST['equipe_id_j2'][0])
        print(f"[MODE2] equipe_j2: {SESSION['mode2_equipe_j2']}")

        SESSION["mode2_tours_j1"] = True

        SESSION["id_conf"]=ajouter_config(connexion, date, taille_g, max_t)
        SESSION['mode2_etape'] = 2

    except Exception as e:
        print(f"[MODE2 EXCEPTION] {str(e)}")
        import traceback
        traceback.print_exc()
        return {'error': f'Erreur: {str(e)}'}

class morpion_mode2:
    def __init__(self, id_equipe, id_morpion, nom, image, couleur, pv, attaque, mana, reussite, disponible=True):
        self.id_equipe = id_equipe
        self.id_morpion = id_morpion
        self.nom = nom
        self.image = image
        self.couleur = couleur
        self.pv = pv
        self.attaque = attaque
        self.mana = mana
        self.reussite = reussite
        self.disponible = disponible

    def reussite2(self):
        proba_win = min(10 * self.reussite, 100)  # Max 100%
        val=random.randint(0, 100)
        if val<proba_win:
            self.reussite+=0.5
            print("attaque réussie")
            return True
        print("attaque raté")
        return False

    def est_mort(self,i,j):
        if self.pv<=0:
            print(f"pion en ({i},{j}) mort")
            return True
        return False


class game_mode2:
    def __init__(self):
        self.taille = int(SESSION["mode2_taille_grille"])
        self.max_tours = int(SESSION["mode2_max_tours"])
        if "mode2_grille" not in SESSION or SESSION["mode2_grille"] is None:
            self.initialiser_grille()

    def initialiser_grille(self):
        SESSION["mode2_grille"] = [[None for _ in range(self.taille)] for _ in range(self.taille)]

    def choisir_morpion(self):
        SESSION["mode2_morpions_j1"] = get_morpions_by_equipe(SESSION['CONNEXION'], SESSION['mode2_equipe_j1'])
        print(f"[MODE2] morpions_j1: {SESSION['mode2_morpions_j1']}")

        SESSION["mode2_morpions_j2"] = get_morpions_by_equipe(SESSION['CONNEXION'], SESSION['mode2_equipe_j2'])
        print(f"[MODE2] morpions_j2: {SESSION['mode2_morpions_j2']}")

    def recup_post_choix_case(self):
        if 'case_choisie' not in POST or 'id_morpion' not in POST:
            return None, None, None

        case = POST['case_choisie'][0]
        i, j = map(int, case.split('_'))
        id_morpion = int(POST['id_morpion'][0])

        return i, j, id_morpion

    def jouer_coup(self):
        i, j, id_morpion = self.recup_post_choix_case()

        if i is None or j is None or id_morpion is None:
            print("[MODE2] Données POST incomplètes")
            return False

        # Vérifier que la case est vide
        if SESSION["mode2_grille"][i][j] is not None:
            print(f"[MODE2] Case [{i}][{j}] déjà occupée")
            return False

        # Récupérer les infos complètes du morpion depuis la BDD
        morpion_info = mod2_get_morpion_by_id(SESSION['CONNEXION'], id_morpion)

        
        if not morpion_info or len(morpion_info) < 8:
            print(f"[MODE2] Morpion {id_morpion} introuvable ou incomplet")
            return False

        # Extraire toutes les données : (id_morpion, nom, image, pv, attaque, mana, reussite, id_equipe)
        id_m, nom, image, pv, attaque, mana, reussite, id_equipe = morpion_info

        # Récupérer la couleur de l'équipe
        equipe_info = get_equipe_by_id(SESSION['CONNEXION'], id_equipe)
        couleur = equipe_info[2] if equipe_info else "#000000"

        # Créer l'objet morpion avec TOUTES les stats
        pion = morpion_mode2(
            id_equipe=id_equipe,
            id_morpion=id_m,
            nom=nom,
            image=image,
            couleur=couleur,
            pv=pv,
            attaque=attaque,
            mana=mana,
            reussite=reussite,
            disponible=True
        )

        # Placer le pion sur la grille
        SESSION["mode2_grille"][i][j] = pion
        print(f"[MODE2] Pion placé: {nom} (PV:{pv}, ATK:{attaque}, Mana:{mana}, Réus:{reussite}) à [{i}][{j}]")

        # Changer de joueur et incrémenter le tour
        SESSION["mode2_tours_j1"] = not SESSION["mode2_tours_j1"]
        SESSION["mode2_tour_actuel"] = SESSION.get("mode2_tour_actuel", 1) + 1

        return True

    def verifier_victoire(self):
        grille = SESSION["mode2_grille"]
        taille = self.taille

        # Vérifier lignes
        for i in range(taille):
            if all(grille[i][j] is not None for j in range(taille)):
                if all(grille[i][j].id_equipe == grille[i][0].id_equipe for j in range(taille)):
                    return True, grille[i][0].id_equipe

        # Vérifier colonnes
        for j in range(taille):
            if all(grille[i][j] is not None for i in range(taille)):
                if all(grille[i][j].id_equipe == grille[0][j].id_equipe for i in range(taille)):
                    return True, grille[0][j].id_equipe

        # Vérifier diagonale principale
        if all(grille[i][i] is not None for i in range(taille)):
            if all(grille[i][i].id_equipe == grille[0][0].id_equipe for i in range(taille)):
                return True, grille[0][0].id_equipe

        # Vérifier diagonale secondaire
        if all(grille[i][taille-1-i] is not None for i in range(taille)):
            if all(grille[i][taille-1-i].id_equipe == grille[0][taille-1].id_equipe for i in range(taille)):
                return True, grille[0][taille-1].id_equipe

        # Vérifier diagonales de 3 pour grille 4x4
        if taille == 4:
            # Diagonales montantes
            for i in range(2):
                for j in range(2):
                    if (grille[i][j] is not None and 
                        grille[i+1][j+1] is not None and 
                        grille[i+2][j+2] is not None):
                        if (grille[i][j].id_equipe == grille[i+1][j+1].id_equipe == grille[i+2][j+2].id_equipe):
                            return True, grille[i][j].id_equipe

            # Diagonales descendantes
            for i in range(2, 4):
                for j in range(2):
                    if (grille[i][j] is not None and 
                        grille[i-1][j+1] is not None and 
                        grille[i-2][j+2] is not None):
                        if (grille[i][j].id_equipe == grille[i-1][j+1].id_equipe == grille[i-2][j+2].id_equipe):
                            return True, grille[i][j].id_equipe

        return False, None

    def match_nul(self):
        # Vérifier si on a dépassé le nombre de tours max
        if SESSION.get("mode2_tour_actuel", 1) > SESSION["mode2_max_tours"]:
            return True

        # Vérifier si la grille est pleine
        for row in SESSION["mode2_grille"]:
            for cell in row:
                if cell is None:
                    return False

        return True




    def morpion_grille(self, equipe_id):
        resultat = []
        for i in range(self.taille):
            for j in range(self.taille):
                case = SESSION["mode2_grille"][i][j]
                
                # Si la case contient un morpion de cette équipe
                if case != None and case.id_equipe == equipe_id:
                    resultat.append({
                        "position": (i, j),
                        "id_equipe": case.id_equipe,
                        "id_morpion": case.id_morpion,
                        "nom": case.nom,
                        "image": case.image,
                        "couleur": case.couleur,
                        "pv": case.pv,
                        "attaque": case.attaque,
                        "mana": case.mana,
                        "reussite": case.reussite
                    })
        
        # Stocker dans SESSION
        SESSION[f"mode2_morpion_grille_{equipe_id}"] = resultat

        


    def sort_heal(self,Morpion_healer, Morpion_allie_heal):
        if Morpion_healer.mana>=1:
            if Morpion_healer.reussite2():
                Morpion_allie_heal.pv+=2
                Morpion_healer.mana-=1
                print(f"le morpion {Morpion_allie_heal.nom} a été soigné de 2 pv par {Morpion_healer.nom}")
                # Changer de joueur et incrémenter le tour
                SESSION["mode2_tours_j1"] = not SESSION["mode2_tours_j1"]
                SESSION["mode2_tour_actuel"] = SESSION.get("mode2_tour_actuel", 1) + 1
                return True
        
        # Changer de joueur et incrémenter le tour
        SESSION["mode2_tours_j1"] = not SESSION["mode2_tours_j1"]
        SESSION["mode2_tour_actuel"] = SESSION.get("mode2_tour_actuel", 1) + 1
        return False

    def sort_fire_balle(self,Morpion_sorcier, Morpion_adv):
        if Morpion_sorcier.mana>=2:
            if Morpion_sorcier.reussite2():
                Morpion_adv.pv-=3
                Morpion_sorcier.mana-=2
                print(f"le morpion {Morpion_adv.nom} a été brulé de 2 pv par {Morpion_sorcier.nom}")
                # Changer de joueur et incrémenter le tour
                SESSION["mode2_tours_j1"] = not SESSION["mode2_tours_j1"]
                SESSION["mode2_tour_actuel"] = SESSION.get("mode2_tour_actuel", 1) + 1
                return True
        
        # Changer de joueur et incrémenter le tour
        SESSION["mode2_tours_j1"] = not SESSION["mode2_tours_j1"]
        SESSION["mode2_tour_actuel"] = SESSION.get("mode2_tour_actuel", 1) + 1
        return False
                    
    def sort_armagedon(self,Morpion,cell_detruit_i,cell_detruit_j):
        if Morpion.mana<=5:
            if Morpion.reussite2():
                Morpion.mana-=5
                SESSION["mode2_grille"][cell_detruit_i][cell_detruit_j]=None
                print(f"la case {cell_detruit_i} , {cell_detruit_j} a été bdétruite par {Morpion.nom}")

                # Changer de joueur et incrémenter le tour
                SESSION["mode2_tours_j1"] = not SESSION["mode2_tours_j1"]
                SESSION["mode2_tour_actuel"] = SESSION.get("mode2_tour_actuel", 1) + 1
                return True
        # Changer de joueur et incrémenter le tour
        SESSION["mode2_tours_j1"] = not SESSION["mode2_tours_j1"]
        SESSION["mode2_tour_actuel"] = SESSION.get("mode2_tour_actuel", 1) + 1
        return False

    def attaque(self,morpion_attaquant,morpion_attaqué):
        if morpion_attaquant.reussite2():
            morpion_attaqué.pv-=morpion_attaquant.attaque
            print(f"le morpion {morpion_attaquant.nom} a été attaqué de 2 pv par {morpion_attaqué.nom}")
                # Changer de joueur et incrémenter le tour
            SESSION["mode2_tours_j1"] = not SESSION["mode2_tours_j1"]
            SESSION["mode2_tour_actuel"] = SESSION.get("mode2_tour_actuel", 1) + 1
            return True
        # Changer de joueur et incrémenter le tour
        SESSION["mode2_tours_j1"] = not SESSION["mode2_tours_j1"]
        SESSION["mode2_tour_actuel"] = SESSION.get("mode2_tour_actuel", 1) + 1
        return False

def main_mode2():
    # Réinitialiser la session si demandé
    if POST and 'nouvelle_partie' in POST:
        for key in ['mode2_etape', 'mode2_grille', 'mode2_tour_actuel', 'mode2_tours_j1', 'mode2_max_tours', 'mode2_taille_grille', 'mode2_equipe_j1', 'mode2_equipe_j2', 'mode2_morpions_j1', 'mode2_morpions_j2', 'mode2_gagnant', 'mode2_message_fin']:
            if key in SESSION:
                del SESSION[key]
        SESSION['mode2_etape'] = 1

    # Initialisation de l'étape 
    if 'mode2_etape' not in SESSION:
        SESSION['mode2_etape'] = 1

    # Initialisation des équipes pour le formulaire
    affichage_boucle_mode2()

    # ÉTAPE 1 : Configuration initiale
    if POST and SESSION.get('mode2_etape', 1) == 1 and 'nb_tours' in POST and 'taille_grille' in POST:
        formulaire_conf_mode2(SESSION['CONNEXION'])

    # ÉTAPE 2 : Jeu en cours
    if SESSION.get("mode2_etape") == 2:
        jeu = game_mode2()

        # Charger les morpions disponibles
        jeu.choisir_morpion()

        # Vérification match nul AVANT tout coup
        if SESSION.get("mode2_tour_actuel", 1) > SESSION["mode2_max_tours"]:
            print(f"[MODE2] Match nul - Tours dépassés: {SESSION['mode2_tour_actuel']} > {SESSION['mode2_max_tours']}")
            SESSION['mode2_etape'] = 3
            SESSION["mode2_gagnant"] = None
            SESSION["mode2_message_fin"] = "⚖️ Match nul ! Nombre de tours maximum atteint."

        # Si un coup est joué (POST avec case_choisie et id_morpion)
        elif POST and 'case_choisie' in POST and 'id_morpion' in POST:
            coup_valide = jeu.jouer_coup()
            REQUEST_VARS["message"]="Morpion posé avec succès"
            if coup_valide:
                print(f"Coup joué - Tour actuel: {SESSION.get('mode2_tour_actuel')}/{SESSION['mode2_max_tours']}")

                #charge les morpion dansla grille
                jeu.morpion_grille(SESSION["mode2_equipe_j1"])
                jeu.morpion_grille(SESSION["mode2_equipe_j2"])
                # Vérifier victoire
                victoire, id_equipe_gagnante = jeu.verifier_victoire()

                if victoire:
                    print(f"[MODE2] Victoire détectée pour l'équipe {id_equipe_gagnante}")
                    SESSION['mode2_etape'] = 3
                    SESSION["mode2_gagnant"] = id_equipe_gagnante
                    nom_equipe = get_equipe_by_id(SESSION['CONNEXION'], id_equipe_gagnante)[1]
                    SESSION["mode2_message_fin"] = f"🎉 Victoire de l'équipe {nom_equipe} !"

                # Vérifier match nul
                elif jeu.match_nul():
                    print(f"[MODE2] Match nul détecté")
                    SESSION['mode2_etape'] = 3
                    SESSION["mode2_gagnant"] = None
                    SESSION["mode2_message_fin"] = " Match nul !"
                    
        #si un sort est joué
        elif POST and 'valider-sort' in POST:
            print("[MODE2] Sort demandé")
            valide = True  #  VARIABLE DE VALIDATION
            
            # Récupérer les données du formulaire
            sort_type = POST.get('choix_sort')[0]
            print(f"[MODE2] Type de sort: {sort_type}")
            
            #sort heal
            if sort_type == 'heal':
                allie_heal_pos = POST.get('allie_heal')[0]
                morpion_healer_pos = POST.get('morpion_healer')[0]

                # Vérifications de format
                if ',' not in allie_heal_pos or ',' not in morpion_healer_pos:
                    valide = False
                    REQUEST_VARS["message"] = "Format invalide ! Utilisez: ligne,colonne (ex: 0,1)"
                    print(f"[MODE2] Format de position invalide pour le sort Heal - pas de virgule")
                    
                elif len(allie_heal_pos) != 3 or len(morpion_healer_pos) != 3:
                    valide = False
                    REQUEST_VARS["message"] = "Format invalide ! Format attendu: X,Y"
                    print(f"[MODE2] Format de position invalide pour le sort Heal - mauvaise longueur")

                elif not allie_heal_pos[0].isdigit() or not allie_heal_pos[2].isdigit():
                    valide = False
                    REQUEST_VARS["message"] = "Position allié invalide ! Utilisez des chiffres"
                    print(f"[MODE2] Format de position invalide pour le sort Heal - allié non numérique")
                    
                elif not morpion_healer_pos[0].isdigit() or not morpion_healer_pos[2].isdigit():
                    valide = False
                    REQUEST_VARS["message"] = "Position healer invalide ! Utilisez des chiffres"
                    print(f"[MODE2] Format de position invalide pour le sort Heal - healer non numérique")

                # Si valide, exécuter le sort
                if valide:
                    allie_i, allie_j = map(int, allie_heal_pos.split(','))
                    healer_i, healer_j = map(int, morpion_healer_pos.split(','))

                    Morpion_allie_heal = SESSION["mode2_grille"][allie_i][allie_j]
                    Morpion_healer = SESSION["mode2_grille"][healer_i][healer_j]

                    if Morpion_allie_heal and Morpion_healer:
                        success = jeu.sort_heal(Morpion_healer, Morpion_allie_heal)
                        if success:
                            print(f"[MODE2] Sort Heal réussi")
                            REQUEST_VARS["message"]=f"Le sort a réussi et a soigné {Morpion_allie_heal.nom} de 2pv. Il a maintenant {Morpion_allie_heal.pv}pv et le sorcier a {Morpion_healer.mana} de mana"
                        else:
                            print(f"[MODE2] Sort Heal échoué")
                            REQUEST_VARS["message"]="Le sort a raté"
                    else:
                        valide = False
                        print(f"[MODE2] Morpions introuvables pour le sort Heal")
                        REQUEST_VARS["message"]="Morpion introuvable à cette position"
                        
            #sort fireball
            elif sort_type=='fireball':
                morpion_adv_pos = POST.get('adv_fire')[0]
                morpion_sorcier_pos = POST.get('allie_fire')[0]


                # Vérifications de format
                if ',' not in morpion_adv_pos or ',' not in morpion_sorcier_pos:
                    valide = False
                    REQUEST_VARS["message"] = "Format invalide ! Utilisez: ligne,colonne (ex: 0,1)"
                    print(f"[MODE2] Format de position invalide pour le sort Heal - pas de virgule")
                    
                elif len(morpion_adv_pos) != 3 or len(morpion_sorcier_pos) != 3:
                    valide = False
                    REQUEST_VARS["message"] = "Format invalide ! Format attendu: X,Y"
                    print(f"[MODE2] Format de position invalide pour le sort Heal - mauvaise longueur")

                elif not morpion_adv_pos[0].isdigit() or not morpion_adv_pos[2].isdigit():
                    valide = False
                    REQUEST_VARS["message"] = "Position allié invalide ! Utilisez des chiffres"
                    print(f"[MODE2] Format de position invalide pour le sort Heal - allié non numérique")
                    
                elif not morpion_sorcier_pos[0].isdigit() or not morpion_sorcier_pos[2].isdigit():
                    valide = False
                    REQUEST_VARS["message"] = "Position healer invalide ! Utilisez des chiffres"
                    print(f"[MODE2] Format de position invalide pour le sort Heal - healer non numérique")

                if valide:
                    adv_i, adv_j = map(int, morpion_adv_pos.split(','))
                    sorcier_i, sorcier_j = map(int, morpion_sorcier_pos.split(','))

                    morpion_adv_pos= SESSION["mode2_grille"][adv_i][adv_j]
                    morpion_sorcier_pos= SESSION["mode2_grille"][sorcier_i][sorcier_j]

                    if morpion_adv_pos and morpion_sorcier_pos:
                        success = jeu.sort_fire_balle(morpion_adv_pos, morpion_sorcier_pos)
                        if success:
                            print(f"[MODE2] Sort fireballe réussi")
                            REQUEST_VARS["message"]=f"Le morpion {morpion_adv_pos} en position {adv_i} , {adv_j} a été brûlé et a perdu 2pv. Il a maintenant {morpion_adv_pos.pv}pv et le sorcier en {sorcier_i} , {sorcier_j} a {morpion_sorcier_pos.mana} de mana"
                        else:
                            print(f"[MODE2] Sort fireballe échoué")
                            REQUEST_VARS["message"]=f"Le sort a raté. Le sorcier {morpion_sorcier_pos.nom} a maintenant {morpion_sorcier_pos.reussite} de pr "

                    else:
                        valide = False
                        print(f"[MODE2] Morpions introuvables pour le sort Fireball")
                        
                    if morpion_adv_pos and morpion_adv_pos.est_mort(adv_i,adv_j):
                        SESSION["mode2_grille"][adv_i][adv_j]=None
                        REQUEST_VARS["message"]=f"Le morpion {morpion_adv_pos} a perdu 2 pv et est mort"
            #armagedon
            elif sort_type=='armagedon':
                cell_detruit = POST.get('cell_detruit')[0]
                Morpion_destructeur_pos = POST.get('cell_destructeur')[1]
                

                # Vérifications de format
                if ',' not in cell_detruit or ',' not in Morpion_destructeur_pos:
                    valide = False
                    REQUEST_VARS["message"] = "Format invalide ! Utilisez: ligne,colonne (ex: 0,1)"
                    print(f"[MODE2] Format de position invalide pour le sort Armageddon - pas de virgule")
                    
                elif len(cell_detruit) != 3 or len(Morpion_destructeur_pos) != 3:
                    valide = False
                    REQUEST_VARS["message"] = "Format invalide ! Format attendu: X,Y"
                    print(f"[MODE2] Format de position invalide pour le sort Armageddon - mauvaise longueur")

                elif not cell_detruit[0].isdigit() or not cell_detruit[2].isdigit():
                    valide = False
                    REQUEST_VARS["message"] = "Position invalide ! Utilisez des chiffres"
                    print(f"[MODE2] Format de position invalide pour le sort Armageddon - non numérique")

                elif not Morpion_destructeur_pos[0].isdigit() or not Morpion_destructeur_pos[2].isdigit():
                    valide = False
                    REQUEST_VARS["message"] = "Position healer invalide ! Utilisez des chiffres"
                    print(f"[MODE2] Format de position invalide pour le sort Armageddon - healer non numérique")
                print(f"[MODE2] Validité après vérifications: {valide}")
                print(f"[MODE2] cell_detruit: {cell_detruit}, Morpion_destructeur_pos: {Morpion_destructeur_pos}")
                if valide:
                    detruit_i, detruit_j = map(int, cell_detruit.split(','))
                    destructeur_i, destructeur_j = map(int, Morpion_destructeur_pos.split(','))

                    Morpion_destructeur = SESSION["mode2_grille"][destructeur_i][destructeur_j]

                    if Morpion_destructeur:
                        print("entrer fonction armageddon")
                        success = jeu.sort_armagedon(Morpion_destructeur, detruit_i, detruit_j)
                        SESSION['mode2_grille'][detruit_i][detruit_j]=None
                        if success:
                            print(f"[MODE2] Sort Armageddon réussi")
                            REQUEST_VARS["message"]=f"La cellule en {detruit_i} , {detruit_j} a été détruite par Armageddon. Le morpion {Morpion_destructeur.nom} a maintenant {Morpion_destructeur.mana} de mana"
                        else:
                            print(f"[MODE2] Sort Armageddon échoué")
                            REQUEST_VARS["message"]=f"Le sort a raté. Le morpion {Morpion_destructeur.nom} a maintenant {Morpion_destructeur.reussite} de réussite"
                    else:
                        valide = False
                        print(f"[MODE2] Morpion introuvable pour le sort Armageddon")

                        
                    print(f"[MODE2] Cellule {detruit_i},{detruit_j} détruite par Armageddon")
                    REQUEST_VARS["message"]=f"La cellule en {detruit_i} , {detruit_j} a été détruite par Armageddon"

                    # Changer de joueur et incrémenter le tour
                    SESSION["mode2_tours_j1"] = not SESSION["mode2_tours_j1"]
                    SESSION["mode2_tour_actuel"] = SESSION.get("mode2_tour_actuel", 1) + 1

            #  SEULEMENT SI VALIDE : vérifier victoire/match nul
            if valide:
                #charge les morpion dans la grille
                jeu.morpion_grille(SESSION["mode2_equipe_j1"])
                jeu.morpion_grille(SESSION["mode2_equipe_j2"])
                
                # Vérifier victoire
                victoire, id_equipe_gagnante = jeu.verifier_victoire()

                if victoire:
                    print(f"[MODE2] Victoire détectée pour l'équipe {id_equipe_gagnante}")
                    SESSION['mode2_etape'] = 3
                    SESSION["mode2_gagnant"] = id_equipe_gagnante
                    nom_equipe = get_equipe_by_id(SESSION['CONNEXION'], id_equipe_gagnante)[1]
                    SESSION["mode2_message_fin"] = f"🎉 Victoire de l'équipe {nom_equipe} !"

                # Vérifier match nul
                elif jeu.match_nul():
                    print(f"[MODE2] Match nul détecté")
                    SESSION['mode2_etape'] = 3
                    SESSION["mode2_gagnant"] = None
                    SESSION["mode2_message_fin"] = " Match nul !"

            

        #une attaque
        elif POST and 'valider-attaque' in POST:
            print("Attaque demandée")
            morpion_attaqué = POST.get('adv_att')[0]
            morpion_attaquant = POST.get('morpion_att')[0]

            if ',' not in morpion_attaqué or ',' not in morpion_attaquant:
                valide = False
                REQUEST_VARS["message"] = "Format invalide ! Utilisez: ligne,colonne (ex: 0,1)"
                print(f"[MODE2] Format de position invalide pour le sort Heal - pas de virgule")
                    
            elif len(morpion_attaqué) != 3 or len(morpion_attaquant) != 3:
                valide = False
                REQUEST_VARS["message"] = "Format invalide ! Format attendu: X,Y"
                print(f"[MODE2] Format de position invalide pour le sort Heal - mauvaise longueur")

            elif not morpion_attaqué[0].isdigit() or not morpion_attaqué[2].isdigit():
                valide = False
                REQUEST_VARS["message"] = "Position allié invalide ! Utilisez des chiffres"
                print(f"[MODE2] Format de position invalide pour le sort Heal - allié non numérique")
                    
            elif not morpion_attaquant[0].isdigit() or not morpion_attaquant[2].isdigit():
                valide = False
                REQUEST_VARS["message"] = "Position healer invalide ! Utilisez des chiffres"
                print(f"[MODE2] Format de position invalide pour le sort Heal - healer non numérique")

            else:
                valide = True
            if valide:
                adv_i, adv_j = map(int, morpion_attaqué.split(','))
                att_i, att_j = map(int, morpion_attaquant.split(','))

                morpion_attaqué= SESSION["mode2_grille"][adv_i][adv_j]
                morpion_attaquant= SESSION["mode2_grille"][att_i][att_j]

                if morpion_attaqué and morpion_attaquant:
                        success = jeu.attaque(morpion_attaquant, morpion_attaqué)
                        if success:
                            print(f"[MODE2] attaque réussie")
                            REQUEST_VARS["message"]=f"Le morpion {morpion_attaqué.nom} a été attaqué et perdu {morpion_attaquant.attaque} pv. Il a maintenant {morpion_attaqué.pv} pv. Le morpion {morpion_attaquant.nom} a maintenant {morpion_attaquant.reussite} de réussite"
                        else:
                            print(f"[MODE2] Attaque échouée")
                            REQUEST_VARS["message"]=f"L'attaque a raté. Le morpion attaquant a maintenant {morpion_attaquant.reussite} de réussite"

                else:
                    print(f"[MODE2] Morpions introuvables pour l'attaque")
                    
                if morpion_attaqué and morpion_attaqué.est_mort(adv_i,adv_j):
                    SESSION["mode2_grille"][adv_i][adv_j]=None
                    REQUEST_VARS["message"]=f"Le morpion a perdu {morpion_attaquant.attaque} pv et est mort"

            #charge les morpion dans la grille
            jeu.morpion_grille(SESSION["mode2_equipe_j1"])
            jeu.morpion_grille(SESSION["mode2_equipe_j2"])
            
            # Vérifier victoire
            victoire, id_equipe_gagnante = jeu.verifier_victoire()

            if victoire:
                print(f"[MODE2] Victoire détectée pour l'équipe {id_equipe_gagnante}")
                SESSION['mode2_etape'] = 3
                SESSION["mode2_gagnant"] = id_equipe_gagnante
                nom_equipe = get_equipe_by_id(SESSION['CONNEXION'], id_equipe_gagnante)[1]
                SESSION["mode2_message_fin"] = f"🎉 Victoire de l'équipe {nom_equipe} !"

            # Vérifier match nul
            elif jeu.match_nul():
                print(f"[MODE2] Match nul détecté")
                SESSION['mode2_etape'] = 3
                SESSION["mode2_gagnant"] = None
                SESSION["mode2_message_fin"] = " Match nul !"

        

    # ÉTAPE 3 : Fin de partie
    if SESSION.get("mode2_etape") == 3:
        print(f"[MODE2] Fin de partie - Message: {SESSION.get('mode2_message_fin')}")
        date_fin = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        gagnant = SESSION.get("gagnant")
        ajoute_partie(SESSION['CONNEXION'], SESSION.get("mode2_date_debut"), date_fin, gagnant,SESSION.get("id_conf"))
        print(f"[DEBUG] Partie terminée. Gagnant: {gagnant}, Date fin: {date_fin}")
        pass  # Le message est géré dans le template

# On lance le main
main_mode2()























