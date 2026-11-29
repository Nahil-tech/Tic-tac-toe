from model.model_equipe import *
from model.model_pg import *
from datetime import datetime

REQUEST_VARS["morpion"] = get_all_morpions(SESSION['CONNEXION'])
REQUEST_VARS['all_morpions'] = get_all_morpions(SESSION['CONNEXION'])
REQUEST_VARS['etape'] = 1

def liste(env):
    les_equipes = get_all_equipes(SESSION['CONNEXION'])
    return {'equipes': les_equipes}

def formulaire_equipe():
    if REQUEST_VARS['etape'] == 1:
        if not POST or 'nom' not in POST or 'couleur' not in POST:
            return {'error': 'Données manquantes'}

        try:
            nom = POST['nom'][0]
            couleur = POST['couleur'][0]
            date_creation = datetime.now().strftime('%Y-%m-%d')
            
            
            REQUEST_VARS['nbre_morpion'] = int(POST['nbre_morpions'][0])  

            print(f"[DEBUG] Ajout équipe: {nom}, {couleur}, {date_creation}")
            print(f"[DEBUG] Nombre de morpions: {REQUEST_VARS['nbre_morpion']}")

            ajouter_equipe(SESSION['CONNEXION'], nom, couleur, date_creation)
            

            id_equipe= recup_id_equipe_by_nom(SESSION['CONNEXION'], nom)
            SESSION['id_equipe_equipe'] = id_equipe

            if SESSION['id_equipe_equipe']:
                print(f"[SUCCESS] Équipe créée avec ID: {id_equipe}")
                REQUEST_VARS['etape'] = 2
                return {'success': f'Équipe "{nom}" ajoutée (ID: {id_equipe})'}
            else:
                return {'error': f'Échec de l\'ajout : la couleur "{couleur}" est peut-être déjà utilisée par une autre équipe.'}

        except Exception as e:
            print(f"[EXCEPTION] {str(e)}")
            import traceback
            traceback.print_exc()
            return {'error': f'Erreur: {str(e)}'}

def formulaire_choix_morpion():
    
    try:
        nbre_morpion = int(POST['nbre_morpion_hidden'][0]) 
        
        print(nbre_morpion)
        id_equipe_equipe = SESSION['id_equipe_equipe']
        for i in range(1, nbre_morpion + 1):
            choix_key = f'choix_{i}'
            print(choix_key)

            if choix_key not in POST:
                return {'error': f'Choix {i} manquant'}

            id_morpion = int(POST[choix_key][0])
            
            ajouter_relation_morpion_equipe(
                SESSION['CONNEXION'],
                id_equipe_equipe,
                id_morpion
            )
            print(f"choix: {choix_key}")
            print(f"id_morpion en traitement: {id_morpion}")
            print(f"id_equipe_equipe en traitement: {id_equipe_equipe}")

        REQUEST_VARS['etape'] = 1

    except Exception as e:
        print(f"[EXCEPTION] {str(e)}")
        import traceback
        traceback.print_exc()
        return {'error': f'Erreur: {str(e)}'}
        


"""
def formulaire_choix_morpion():
    if REQUEST_VARS['etape'] == 2:
        print("[DEBUG] Étape 2: Choix des morpions")
        try:
            nbre_morpion = int(REQUEST_VARS['nbre_morpion'])
            id_equipe_equipe = REQUEST_VARS['id_equipe_equipe']
            
            print(f"[DEBUG] ID Équipe: {id_equipe_equipe}, Nb morpions: {nbre_morpion}")

            for i in range(1, nbre_morpion + 1):
                choix_key = f'choix_{i}'
                
                if choix_key not in POST:
                    return {'error': f'Choix {i} manquant'}

                id_morpion = int(POST[choix_key][0])
                print(f"[DEBUG] Traitement morpion {i}: ID={id_morpion}")

                resultat = ajouter_relation_morpion_equipe(
                    SESSION['CONNEXION'],
                    id_equipe_equipe,
                    id_morpion
                )
                
                if resultat is None:
                    return {'error': f'Erreur ajout morpion {i}'}

            print("[SUCCESS] Tous les morpions ajoutés")
            REQUEST_VARS['etape'] = 1
            return {'success': 'Équipe créée avec succès !'}

        except Exception as e:
            print(f"[EXCEPTION] {str(e)}")
            import traceback
            traceback.print_exc()
            return {'error': f'Erreur: {str(e)}'}
"""



def main():
    # Formulaire 1 : Création équipe
    if POST and 'ajout-equipe' in POST:
        print("[DEBUG] → Traitement formulaire équipe")
        resultat = formulaire_equipe()
        if resultat:
            REQUEST_VARS['message'] = resultat.get('error') or resultat.get('success')

    # Formulaire 2 : Choix morpions (détecté par la présence de choix_1)
    elif POST and 'choix_1' in POST and 'valider-morpions' in POST:
        print("[DEBUG] → Traitement formulaire morpions")
        formulaire_choix_morpion()

    elif POST:
        print(f"[WARNING] POST non traité")
        print(f"[DEBUG] Contenu: {list(POST.keys())}")

    print(f"[DEBUG] État final: etape={REQUEST_VARS['etape']}")

main()