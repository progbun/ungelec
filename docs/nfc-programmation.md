# Carte NFC UNGÉLEC — programmation et recette physique

## Cible

- URL canonique écrite sur la carte : `https://ungelec.fr/carte/` (le sous-chemin `/nfc/` redirige en 301 vers `/carte/`).
- Longueur de l'URI : 27 octets, très inférieure aux 504 octets utiles d'un NTAG215.
- Aucun verrouillage définitif de la puce avant validation physique.

## Programmation (NFC Tools, Android/iOS)

1. Ouvrir NFC Tools → onglet **Écrire** → **Ajouter un enregistrement** → **URL / URI**.
2. Saisir `https://ungelec.fr/carte/` (https obligatoire, pas de paramètre ni de raccourcisseur).
3. **Écrire** → approcher la carte NTAG215 du téléphone jusqu'à confirmation.
4. Relire : onglet **Autres** → **Lire** → vérifier un seul enregistrement URI identique.
5. Ne pas utiliser « Verrouiller » (Verrouiller la balise) tant que la recette physique n'est pas PASS.

## QR de secours

- Le QR local est affiché sur `/carte/` (`carte/qr.svg`, même URL `https://ungelec.fr/carte/`).
- Il reste valable si la puce est perdue, abîmée ou illisible.

## Recette physique (EN ATTENTE — nécessite les cartes et les appareils réels)

| Contrôle | Android | iPhone |
| --- | --- | --- |
| Lecture de la carte, ouverture de `/carte/` | à faire | à faire |
| Bouton téléphone ouvre le composeur avec le bon numéro | à faire | à faire |
| « Enregistrer le contact » importe la vCard (nom, téléphone, e-mail, adresse) | à faire | à faire |
| Liens devis / services / avis Google / Facebook | à faire | à faire |
| QR de secours scanné avec l'appareil photo | à faire | à faire |

Tant que ces cases ne sont pas cochées avec les cartes réelles, le statut de la recette
physique reste **EN ATTENTE** (aucun PASS fictif).

## Retour arrière

La carte pointe vers une URL du site : modifier la page `carte/index.html` ou la règle
`.htaccess` suffit, sans reprogrammer les puces déjà écrites.
