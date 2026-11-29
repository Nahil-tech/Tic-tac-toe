/**
 * Gestion de l'affichage dynamique des actions dans le mode 2
 */

function afficherSelection() {
    // Cacher toutes les sections
    document.getElementById('section-poser').style.display = 'none';
    document.getElementById('section-attaquer').style.display = 'none';
    document.getElementById('section-sort').style.display = 'none';

    // Afficher la section correspondante
    if (document.getElementById('action-poser').checked) {
        document.getElementById('section-poser').style.display = 'block';
    } else if (document.getElementById('action-attaquer').checked) {
        document.getElementById('section-attaquer').style.display = 'block';
    } else if (document.getElementById('action-sort').checked) {
        document.getElementById('section-sort').style.display = 'block';
    }
}

function afficherSousActionSort() {
    // Cacher toutes les sous-sections de sorts
    document.getElementById('section-fireball').style.display = 'none';
    document.getElementById('section-heal').style.display = 'none';
    document.getElementById('section-armagedon').style.display = 'none';

    // Afficher la sous-section correspondant au sort choisi
    if (document.getElementById('sort-fireball').checked) {
        document.getElementById('section-fireball').style.display = 'block';
    } else if (document.getElementById('sort-heal').checked) {
        document.getElementById('section-heal').style.display = 'block';
    } else if (document.getElementById('sort-armagedon').checked) {
        document.getElementById('section-armagedon').style.display = 'block';
    }
}

// Initialisation au chargement de la page
document.addEventListener('DOMContentLoaded', function() {
    // Ajouter les événements sur les boutons radio d'actions principales
    const radioActions = document.querySelectorAll('input[name="action"]');
    radioActions.forEach(radio => {
        radio.addEventListener('change', afficherSelection);
    });

    // Ajouter les événements sur les boutons radio de choix de sorts
    const radioSorts = document.querySelectorAll('input[name="choix_sort"]');
    radioSorts.forEach(radio => {
        radio.addEventListener('change', afficherSousActionSort);
    });
});
