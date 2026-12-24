/* UNGÉLEC — révélation douce au défilement sur les pages prestations. */
(function () {
  var items = document.querySelectorAll('.svc-reveal');
  if (!items.length) return;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (reduce || !('IntersectionObserver' in window)) {
    Array.prototype.forEach.call(items, function (el) { el.classList.add('is-in'); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.12 });
  Array.prototype.forEach.call(items, function (el) { io.observe(el); });
})();

/* UNGÉLEC — démos de scénarios (une par prestation). Aucune dépendance, aucune photo.
   Contrat : <div class="demo" data-demo="tableau" data-state="…"> … </div>
   Boutons  : [data-scene="clé"]
   Sorties  : [data-readout] (valeur), [data-readout-unit], [data-scene-text], [data-scene-list]
   Visuel   : les états sont pilotés en CSS par [data-state="clé"]. */
(function () {
  var defs = {
    /* --- domotique : scènes de la maison --- */
    scenes: {
      depart: { readout: '17°', text: 'Tout s’éteint derrière vous, volets fermés, chauffage en économie.',
                list: ['Éclairage : éteint', 'Volets : fermés', 'Chauffage : 17°'] },
      retour: { readout: '20°', text: 'Entrée et salon allumés, volets ouverts, consigne de confort.',
                list: ['Éclairage : entrée et salon', 'Volets : ouverts', 'Chauffage : 20°'] },
      nuit:   { readout: '18°', text: 'Extinction générale, volets fermés, veilleuse si besoin.',
                list: ['Éclairage : veilleuse', 'Volets : fermés', 'Chauffage : 18°'] }
    },

    /* --- électricité générale : un circuit qui déclenche --- */
    tableau: {
      normal:   { readout: '230 V', text: 'Les trois circuits sont alimentés : éclairage, prises, chauffe-eau.',
                  list: ['Éclairage : alimenté', 'Prises : alimentées', 'Chauffe-eau : alimenté'] },
      surcharge:{ readout: '0 V', text: 'Trop d’appareils sur les prises : le disjoncteur du circuit coupe avant tout échauffement.',
                  list: ['Éclairage : alimenté', 'Prises : coupées', 'Chauffe-eau : alimenté'] },
      defaut:   { readout: '30 mA', text: 'Le différentiel détecte un défaut d’isolement et coupe l’ensemble de l’installation.',
                  list: ['Éclairage : coupé', 'Prises : coupées', 'Chauffe-eau : coupé'] },
      remise:   { readout: '230 V', text: 'Après recherche de l’origine du défaut, les circuits sont remis en service un par un.',
                  list: ['Cause identifiée', 'Circuits remis un par un', 'Contrôle final'] }
    },

    /* --- tableau / rénovation : avant – après --- */
    diff: {
      avant: { readout: '0 DDR', text: 'Tableau d’origine : porte-fusibles, pas de différentiel 30 mA, pas de barrette de terre.',
               list: ['Aucune protection différentielle', 'Pas de repérage des circuits', 'Terre absente ou incomplète'] },
      apres: { readout: '2 DDR', text: 'Tableau remplacé : différentiels 30 mA, circuits repérés, terre raccordée, réserve pour la suite.',
               list: ['Différentiels 30 mA par rangée', 'Circuits repérés et identifiés', 'Terre et liaisons vérifiées'] }
    },

    /* --- recharge : 3,7 kW en monophasé --- */
    charge: {
      demarrage: { readout: '3,7', unit: 'kW', badge: '30 %', text: 'La charge démarre à pleine puissance du circuit 16 A : environ 22 km gagnés par heure.',
                   list: ['Circuit dédié 16 A', 'Puissance ≈ 3,7 kW', '+22 km / h'] },
      creuses:   { readout: '3,7', unit: 'kW', badge: '62 %', text: 'Départ programmé en heures creuses : la voiture charge la nuit, l’abonnement reste maîtrisé.',
                   list: ['Départ différé', 'Heures creuses', 'Délestage possible'] },
      pleine:    { readout: '100', unit: '%', badge: '100 %', text: 'Charge terminée : la protection différentielle type A adaptée au véhicule a veillé pendant toute la séquence.',
                   list: ['Protection type A dédiée', 'Câble 3G2,5 mm²', 'Essai de charge concluant'] }
    },

    /* --- éclairage : températures de couleur --- */
    lumiere: {
      chaud:     { readout: '2700 K', text: 'Lumière chaude dans le séjour : rendu proche de l’incandescence, ambiance du soir.',
                   list: ['Séjour : 2700 K', 'Ambiance chaleureuse', 'Gradable possible'] },
      neutre:    { readout: '4000 K', text: 'Lumière neutre au-dessus du plan de travail : couleurs justes et contraste net.',
                   list: ['Cuisine : 4000 K', 'Bon rendu des couleurs', 'Spots orientés'] },
      exterieur: { readout: '3000 K', text: 'Éclairage extérieur commandé par détection : la lumière s’allume au passage, pas toute la nuit.',
                   list: ['Détection de passage', 'Allumage temporisé', 'Applique de façade'] }
    },

    /* --- dépannage : recherche de panne --- */
    diag: {
      totale:  { readout: '0 V', text: 'Aucune tension à l’arrivée : le défaut est en amont, côté disjoncteur de branchement ou alimentation.',
                 list: ['Mesure au tableau : 0 V', 'Vérifier l’amont', 'Ne pas réenclencher à l’aveugle'] },
      diff:    { readout: '230 V', text: 'Tension présente mais le différentiel déclenche : un défaut d’isolement reste à localiser circuit par circuit.',
                 list: ['Tension : 230 V', 'DDR en défaut', 'Isolement à mesurer'] },
      prise:   { readout: '230 V', text: 'La prise est alimentée en amont mais pas en aval : le défaut est sur le circuit ou le point lui-même.',
                 list: ['Amont : 230 V', 'Aval : 0 V', 'Circuit à reprendre'] }
    }
  };

  var boxes = document.querySelectorAll('[data-demo],[data-scenes]');
  Array.prototype.forEach.call(boxes, function (box) {
    var key = box.getAttribute('data-demo') || box.getAttribute('data-scenes');
    var def = defs[key];
    if (!def) return;
    var readout = box.querySelector('[data-readout],[data-temp-readout]');
    var unitEl = box.querySelector('[data-readout-unit]');
    var text = box.querySelector('[data-scene-text]');
    var list = box.querySelector('[data-scene-list]');
    var badge = box.querySelector('svg [data-badge],svg [data-temp]');

    function apply(name) {
      var s = def[name];
      if (!s) return;
      box.setAttribute('data-state', name);
      if (readout) readout.textContent = s.readout;
      if (unitEl && s.unit !== undefined) unitEl.textContent = s.unit;
      if (badge) badge.textContent = s.badge || s.readout;
      if (text) text.textContent = s.text;
      if (list) list.innerHTML = s.list.map(function (i) { return '<li>' + i + '</li>'; }).join('');
      Array.prototype.forEach.call(box.querySelectorAll('[data-scene]'), function (b) {
        b.setAttribute('aria-pressed', String(b.getAttribute('data-scene') === name));
      });
    }

    box.addEventListener('click', function (e) {
      var b = e.target.closest('[data-scene]');
      if (b && box.contains(b)) apply(b.getAttribute('data-scene'));
    });
    apply(box.getAttribute('data-initial') || Object.keys(def)[0]);
  });
})();
