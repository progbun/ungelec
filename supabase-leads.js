/* Enregistrement des demandes de devis dans Supabase.
   Clé publique : la table n'autorise que l'insertion (RLS), aucune lecture. */
(function () {
  var ENDPOINT = 'https://eogxfiacbvohferjwfif.supabase.co/rest/v1/demandes_devis';
  var PUBLIC_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImVvZ3hmaWFjYnZvaGZlcmp3ZmlmIiwicm9sZSI6ImFub24iLCJpYXQiOjE3OTY2NTczOTQsImV4cCI6MjExMjIzMzM5NH0.DK_4KkLw_Zou7YDUiO25nMLULXOBIktU3JDFe9rviYs';
  /* Aligne sur les contraintes CHECK de public.demandes_devis (sql/20261214_demandes_devis_hardening.sql) :
     au-dela, l'API repond 400 et la demande serait perdue silencieusement. */
// ENV-4 : envoi declenche uniquement a la confirmation utilisateur (index.html) ;
// user_agent et referer supprimes (minimisation, non necessaires au devis).
  var LIMITS = {
    prenom: 70, telephone: 25, email: 254, commune: 90, secteur: 120,
    prestation: 200, materiel: 240, besoin: 1500, creneau: 120,
    page: 300
  };

  window.ungelecLead = function (fields) {
    try {
      var payload = {};
      for (var name in LIMITS) {
        var value = fields[name];
        if (value === null || value === undefined) continue;
        value = String(value).trim().slice(0, LIMITS[name]);
        if (value) payload[name] = value;
      }
      return fetch(ENDPOINT, {
        method: 'POST',
        keepalive: true,
        headers: {
          'apikey': PUBLIC_KEY,
          'Authorization': '***' + PUBLIC_KEY,
          'Content-Type': 'application/json',
          'Prefer': 'return=minimal'
        },
        body: JSON.stringify(payload)
      }).then(function (response) { return response.ok; }).catch(function () { return false; });
    } catch (error) {
      return Promise.resolve(false);
    }
  };
})();
