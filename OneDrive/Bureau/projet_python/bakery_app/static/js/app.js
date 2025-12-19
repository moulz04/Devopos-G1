// static/js/app.js - Calculs automatiques SUIVI (version finale 100% fonctionnelle)

document.addEventListener('DOMContentLoaded', function () {
    const form = document.getElementById('suiviForm');
    if (!form) return; // si on n'est pas sur la page suivi

    const inputs = [
        'pain500_matin', 'pain500_soir', 'retour500',
        'pain1k_matin', 'pain1k_soir', 'retour1k',
        'ration_amount', 'ration_source',
        'prix_unit500', 'prix_unit1k', 'avance'
    ];

    // Attache l'événement à tous les champs
    inputs.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            el.addEventListener('input', calculateAll);
            el.addEventListener('change', calculateAll); // pour les select
        }
    });

    // Calcul au chargement (au cas où des valeurs par défaut)
    calculateAll();
});

function calculateAll() {
    // === RÉCUPÉRATION DES VALEURS ===
    const m500 = parseFloat(document.getElementById('pain500_matin').value) || 0;
    const s500 = parseFloat(document.getElementById('pain500_soir').value) || 0;
    const r500 = parseFloat(document.getElementById('retour500').value) || 0;

    const m1k = parseFloat(document.getElementById('pain1k_matin').value) || 0;
    const s1k = parseFloat(document.getElementById('pain1k_soir').value) || 0;
    const r1k = parseFloat(document.getElementById('retour1k').value) || 0;

    const rationAmount = parseFloat(document.getElementById('ration_amount').value) || 0;
    const rationSource = document.getElementById('ration_source').value;

    const pu500 = parseFloat(document.getElementById('prix_unit500').value) || 0;
    const pu1k = parseFloat(document.getElementById('prix_unit1k').value) || 0;

    const avance = parseFloat(document.getElementById('avance').value) || 0;

    // === CALCUL TOTAL VENDU ===
    let total500 = m500 + s500 - r500;
    let total1k = m1k + s1k - r1k;

    if (rationSource === '500') {
        total500 = Math.max(0, total500 - rationAmount);
    } else if (rationSource === '1k') {
        total1k = Math.max(0, total1k - rationAmount);
    }

    // === CALCUL PRIX DE VENTE ===
    const vente500 = total500 * pu500;
    const vente1k = total1k * pu1k;
    const totalVente = vente500 + vente1k;

    // === RELICA ===
    const relica = Math.max(0, totalVente - avance);

    // === MISE À JOUR DES CHAMPS ===
    document.getElementById('total_vendu500').value = total500;
    document.getElementById('total_vendu1k').value = total1k;

    document.getElementById('prix_vente500').value = vente500.toFixed(2);
    document.getElementById('prix_vente1k').value = vente1k.toFixed(2);
    document.getElementById('prix_vente_total').value = totalVente.toFixed(2);

    document.getElementById('relica').value = relica.toFixed(2);

    // === VALIDATION AVANCE (ne doit pas dépasser le total) ===
    const avanceInput = document.getElementById('avance');
    if (avance > totalVente) {
        avanceInput.setCustomValidity('L\'avance ne peut pas dépasser le prix total de vente !');
    } else {
        avanceInput.setCustomValidity('');
    }
}