<?php
/**
 * UNGÉLEC — réception des demandes envoyées par les formulaires du site.
 *
 * Remplace le relais tiers (FormSubmit), qui exigeait une activation par domaine
 * et restait soumis à un quota : ici c'est l'hébergement OVH qui envoie le mail.
 *
 * Contrat : POST JSON (ou form-urlencoded) -> réponse JSON
 *   {"success":true,"reference":"PRO-261215-A1B2","accuse_envoye":true}
 *   {"success":false,"message":"..."}
 *
 * Le formulaire peut envoyer n'importe quel champ texte : les champs connus sont
 * étiquetés dans le mail, les autres sont ajoutés tels quels. Aucune dépendance.
 */
declare(strict_types=1);

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: no-referrer');

const DESTINATAIRE     = 'contact@ungelec.fr';
const EXPEDITEUR       = 'noreply@ungelec.fr';
const LIMITE_PAR_IP    = 5;      // envois maximum par IP et par heure
const TAILLE_CORPS_MAX = 4000;
// Aucune limite métier sur les pièces jointes : seules celles du serveur
// s'appliquent (post_max_size 130 Mo, 20 fichiers, 128 Mo par fichier).
// Le mail est découpé en plusieurs messages : OVH refuse un message dont la
// partie encodée dépasse ~10 Mo (mesuré : 7 Mo de fichier passe, 8 Mo échoue).
const MAIL_BUDGET      = 7340032;    // 7 Mio de fichiers bruts par message
const PIECES_TOTAL_MAX = 125829120;  // 120 Mio au total (garde-fou serveur)
const PIECES_EXT       = ['jpg', 'jpeg', 'png', 'webp', 'heic', 'heif', 'pdf'];
const PIECES_MIME      = ['image/jpeg', 'image/png', 'image/webp', 'image/heic', 'image/heif', 'application/pdf'];

// Stockage des donnees personnelle HORS du dossier web (www) : demande RGPD P0.
$dossier_donnees = __DIR__ . '/../donnees-hors-web';

$origines_autorisees = [
    'https://ungelec.fr',
    'https://www.ungelec.fr',
    'http://127.0.0.1:8791',   // recette locale sur la station
];
$origine = $_SERVER['HTTP_ORIGIN'] ?? '';
if ($origine !== '' && in_array($origine, $origines_autorisees, true)) {
    header('Access-Control-Allow-Origin: ' . $origine);
    header('Vary: Origin');
    header('Access-Control-Allow-Methods: POST, OPTIONS');
    header('Access-Control-Allow-Headers: Content-Type');
    header('Access-Control-Max-Age: 600');
}

if (($_SERVER['REQUEST_METHOD'] ?? '') === 'OPTIONS') {
    http_response_code(204);
    exit;
}

/**
 * Réponse puis arrêt. JSON pour le JavaScript du site ; si le navigateur demande
 * du HTML (envoi sans JavaScript), une page de remerciement lisible est renvoyée.
 */
function repondre(int $code, array $charge): never
{
    http_response_code($code);
    if (!empty($GLOBALS['reponse_html'])) {
        header('Content-Type: text/html; charset=utf-8');
        $ok = !empty($charge['success']);
        $titre = $ok ? 'Demande transmise' : 'Demande non transmise';
        $reference = (string) ($charge['reference'] ?? '');
        $message = (string) ($charge['message'] ?? '');
        echo '<!doctype html><html lang="fr"><head><meta charset="utf-8">'
            . '<meta name="viewport" content="width=device-width, initial-scale=1">'
            . '<title>' . htmlspecialchars($titre, ENT_QUOTES, 'UTF-8') . ' — UNGÉLEC</title>'
            . '<style>body{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;'
            . 'background:#0f1115;color:#eef1f5;margin:0;display:grid;place-items:center;min-height:100vh;padding:1.5rem}'
            . 'main{max-width:34rem;background:#171a21;border:1px solid #262b36;border-radius:14px;padding:2rem}'
            . 'h1{font-size:1.35rem;margin:0 0 1rem}a{color:#ffcc4d}code{background:#0f1115;padding:.15rem .4rem;border-radius:6px}</style>'
            . '</head><body><main><h1>' . htmlspecialchars($titre, ENT_QUOTES, 'UTF-8') . '</h1>'
            . ($message !== '' ? '<p>' . htmlspecialchars($message, ENT_QUOTES, 'UTF-8') . '</p>' : '')
            . ($reference !== '' ? '<p>Référence : <code>' . htmlspecialchars($reference, ENT_QUOTES, 'UTF-8') . '</code></p>' : '')
            . '<p><a href="https://ungelec.fr/">Retour au site</a> · <a href="tel:+33681924029">Nous appeler</a></p>'
            . '</main></body></html>';
        exit;
    }
    echo json_encode($charge, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
    exit;
}

/** Encode une valeur d'en-tête mail en UTF-8 (RFC 2047). */
function mot_utf8(string $texte): string
{
    return '=?UTF-8?B?' . base64_encode($texte) . '?=';
}

/** Champ texte nettoyé et borné. */
function champ(array $src, string $cle, int $max = 200): string
{
    $v = $src[$cle] ?? '';
    if (is_array($v)) {
        $v = implode(', ', array_map('strval', $v));
    }
    if (!is_string($v)) {
        return '';
    }
    $v = preg_replace('/[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]/u', ' ', $v) ?? '';
    return trim(mb_substr($v, 0, $max, 'UTF-8'));
}

/** Première valeur non vide parmi plusieurs noms de champ possibles. */
function premier(array $src, array $cles, int $max = 200): string
{
    foreach ($cles as $cle) {
        $v = champ($src, $cle, $max);
        if ($v !== '') {
            return $v;
        }
    }
    return '';
}

// Un navigateur sans JavaScript poste le formulaire et attend une page, pas du JSON.
$accepte = $_SERVER['HTTP_ACCEPT'] ?? '';
$GLOBALS['reponse_html'] = stripos($accepte, 'text/html') !== false
    && stripos($accepte, 'application/json') === false;

if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') {
    repondre(405, ['success' => false, 'message' => 'Méthode non autorisée.']);
}

// ---- Lecture de la charge utile -------------------------------------------
$brut = file_get_contents('php://input') ?: '';
$type = $_SERVER['CONTENT_TYPE'] ?? '';
if (stripos($type, 'application/json') !== false && $brut !== '') {
    $decode = json_decode($brut, true);
    if (!is_array($decode)) {
        repondre(400, ['success' => false, 'message' => 'Charge JSON illisible.']);
    }
    $donnees = $decode;
} else {
    $donnees = $_POST;
}

// Formulaire trop lourd : PHP vide $_POST quand post_max_size est dépassé.
$longueur = (int) ($_SERVER['CONTENT_LENGTH'] ?? 0);
if ($donnees === [] && $_FILES === [] && $longueur > 1048576) {
    repondre(413, [
        'success' => false,
        'message' => 'Votre message dépasse 10 Mo. Envoyez moins de photos, ou écrivez à contact@ungelec.fr.',
    ]);
}

// ---- Pièces jointes (multipart/form-data) ---------------------------------
/** Aplatit $_FILES en une liste de pièces exploitables. */
function pieces_recues(): array
{
    $liste = [];
    foreach ($_FILES as $entree) {
        $noms = (array) ($entree['name'] ?? []);
        $tmps = (array) ($entree['tmp_name'] ?? []);
        $errs = (array) ($entree['error'] ?? []);
        $tailles = (array) ($entree['size'] ?? []);
        $types = (array) ($entree['type'] ?? []);
        foreach ($noms as $i => $nom) {
            if (($errs[$i] ?? UPLOAD_ERR_NO_FILE) === UPLOAD_ERR_NO_FILE) {
                continue;
            }
            $liste[] = [
                'nom'    => (string) $nom,
                'tmp'    => (string) ($tmps[$i] ?? ''),
                'erreur' => (int) ($errs[$i] ?? UPLOAD_ERR_NO_FILE),
                'taille' => (int) ($tailles[$i] ?? 0),
                'type'   => (string) ($types[$i] ?? ''),
            ];
        }
    }
    return $liste;
}

/** Nom de fichier sûr, accents conservés, extension contrôlée. */
function nom_piece_sur(string $nom, string $reference): string
{
    $base = basename(str_replace('\\', '/', $nom));
    $ext = strtolower(pathinfo($base, PATHINFO_EXTENSION));
    $sans_ext = pathinfo($base, PATHINFO_FILENAME);
    $sans_ext = preg_replace('/[^A-Za-z0-9._ -]+/u', '_', $sans_ext) ?? '';
    $sans_ext = trim(preg_replace('/_{2,}/', '_', $sans_ext) ?? '', '._- ');
    if ($sans_ext === '') {
        $sans_ext = 'piece';
    }
    return $reference . '-' . mb_substr($sans_ext, 0, 60, 'UTF-8') . ($ext !== '' ? '.' . $ext : '');
}

$pieces = [];
$erreurs_pieces = [];
$pieces_recues = pieces_recues();
$poids_total = 0;
foreach ($pieces_recues as $p) {
    $nom_affiche = mb_substr(basename(str_replace('\\', '/', $p['nom'])), 0, 80, 'UTF-8');
    if ($p['erreur'] !== UPLOAD_ERR_OK) {
        $erreurs_pieces[] = match ($p['erreur']) {
            UPLOAD_ERR_INI_SIZE, UPLOAD_ERR_FORM_SIZE => '« ' . $nom_affiche . ' » dépasse la taille acceptée par le serveur (128 Mo)',
            UPLOAD_ERR_PARTIAL                        => '« ' . $nom_affiche . ' » a été interrompu pendant l\'envoi',
            default                                   => '« ' . $nom_affiche . ' » n\'a pas pu être transmis',
        };
        continue;
    }
    $ext = strtolower(pathinfo($p['nom'], PATHINFO_EXTENSION));
    if (!in_array($ext, PIECES_EXT, true)) {
        $erreurs_pieces[] = '« ' . $nom_affiche . ' » : format non accepté (photo JPG, PNG, WEBP ou PDF)';
        continue;
    }
    $mime_reel = 'application/octet-stream';
    if (function_exists('finfo_open')) {
        $fi = finfo_open(FILEINFO_MIME_TYPE);
        $mime_reel = (string) finfo_file($fi, $p['tmp']);
        finfo_close($fi);
    }
    if (!in_array($mime_reel, PIECES_MIME, true)) {
        $erreurs_pieces[] = '« ' . $nom_affiche . ' » : contenu qui ne correspond pas à une photo ou un PDF';
        continue;
    }
    if ($p['taille'] === 0) {
        continue;
    }
    $poids_total += $p['taille'];
    $pieces[] = ['nom' => $nom_affiche, 'tmp' => $p['tmp'], 'taille' => $p['taille'], 'mime' => $mime_reel];
}
if ($poids_total > PIECES_TOTAL_MAX) {
    $erreurs_pieces[] = 'les fichiers dépassent 120 Mo au total (limite de l\'hébergement)';
    $pieces = [];
}
if ($erreurs_pieces !== []) {
    repondre(422, [
        'success' => false,
        'message' => 'Pièces jointes refusées : ' . implode(' ; ', $erreurs_pieces) . '.',
        'champs'  => ['pieces'],
    ]);
}

// ---- Piège à robots : un humain ne remplit jamais ce champ ----------------
if (champ($donnees, '_honey') !== '' || champ($donnees, 'site_web_bis') !== '' || champ($donnees, 'site_web') !== '') {
    repondre(200, ['success' => true, 'reference' => 'PRO-000000-0000', 'accuse_envoye' => false]);
}

// Ceinture supplémentaire anti-CSRF (ENV-6) : si un Referer est envoyé, il doit
// venir du site. Sans Referer on laisse passer (navigateurs sans JavaScript).
$referer = (string) ($_SERVER['HTTP_REFERER'] ?? '');
if ($referer !== '') {
    $hote_referer = parse_url($referer, PHP_URL_HOST);
    if ($hote_referer !== null && !in_array($hote_referer, ['ungelec.fr', 'www.ungelec.fr'], true)) {
        repondre(403, ['success' => false, 'message' => 'Origine du formulaire refusée.']);
    }
}

// ---- Champs normalisés ----------------------------------------------------
$email     = champ($donnees, 'email', 254);
$nom       = premier($donnees, ['interlocuteur', 'prenom', 'nom', 'name'], 90);
$commune   = premier($donnees, ['commune', 'ville', 'code_postal'], 90);
$message   = premier($donnees, ['besoin', 'message', 'demande', 'projet', 'description'], TAILLE_CORPS_MAX);
$telephone = champ($donnees, 'telephone', 30);
$page      = champ($donnees, 'page', 160);

$erreurs = [];
if (filter_var($email, FILTER_VALIDATE_EMAIL) === false) { $erreurs[] = 'e-mail'; }
// Le formulaire d'accueil ne demande pas le prénom : on se rabat sur le téléphone.
if (mb_strlen($nom) < 2 && $telephone === '')             { $erreurs[] = 'nom ou téléphone'; }
if (mb_strlen($commune) < 2)                             { $erreurs[] = 'commune'; }
if (mb_strlen($message) < 5)                             { $erreurs[] = 'message'; }
if ($telephone !== '' && preg_match('/^(?:\+33|0)[1-9](?:[ .-]?\d{2}){4}$/', $telephone) !== 1) {
    $erreurs[] = 'téléphone';
}
if ($erreurs !== []) {
    repondre(422, [
        'success' => false,
        'message' => 'Champs à corriger : ' . implode(', ', $erreurs) . '.',
        'champs'  => $erreurs,
    ]);
}

// ---- Limitation de débit par IP ------------------------------------------
// Sur l'hébergement OVH mutualisé, REMOTE_ADDR est l'IP client réelle.
// L'ancien code lisait d'abord HTTP_X_FORWARDED_FOR, forgeable : il permettait
// de contourner la limitation de débit (audit ENV-6).
$ip = $_SERVER['REMOTE_ADDR'] ?? 'inconnue';
$cle_ip = hash('sha256', $ip);

if (!is_dir($dossier_donnees) && !@mkdir($dossier_donnees, 0750, true) && !is_dir($dossier_donnees)) {
    repondre(500, ['success' => false, 'message' => 'Stockage indisponible.']);
}
$fichier_depot = $dossier_donnees . '/depot.json';
$depots = [];
if (is_file($fichier_depot)) {
    $contenu = json_decode((string) @file_get_contents($fichier_depot), true);
    if (is_array($contenu)) {
        $depots = $contenu;
    }
}
$maintenant = time();
foreach ($depots as $k => $horodatages) {
    $depots[$k] = array_values(array_filter((array) $horodatages, fn($t) => $maintenant - (int) $t < 3600));
    if ($depots[$k] === []) {
        unset($depots[$k]);
    }
}
if (count($depots[$cle_ip] ?? []) >= LIMITE_PAR_IP) {
    repondre(429, ['success' => false, 'message' => 'Trop de demandes envoyées récemment. Merci de nous appeler.']);
}

// ---- Purge des copies serveur de plus de 12 mois (ENV-2/ENV-3) ------------
// La politique de confidentialité annonce 12 mois pour les demandes sans suite :
// cette purge aligne les fichiers stockés sur la durée annoncée. Déclenchée au
// plus une fois par heure.
function purger_anciennes(string $dossier, int $age_secondes, string $motif = '*'): void
{
    foreach ((glob($dossier . '/' . $motif) ?: []) as $chemin) {
        $mtime = (int) (@filemtime($chemin) ?: 0);
        if ($mtime === 0 || $mtime > time() - $age_secondes) {
            continue;
        }
        if (is_dir($chemin)) {
            foreach ((glob($chemin . '/*') ?: []) as $fichier) { @unlink($fichier); }
            @rmdir($chemin);
        } elseif (is_file($chemin)) {
            @unlink($chemin);
        }
    }
}
const RETENTION_SECONDES = 31536000; // 12 mois
$marqueur_purge = $dossier_donnees . '/derniere-purge';
if (!is_file($marqueur_purge) || time() - (int) @filemtime($marqueur_purge) > 3600) {
    @touch($marqueur_purge);
    purger_anciennes($dossier_donnees . '/pieces', RETENTION_SECONDES);
    purger_anciennes($dossier_donnees, RETENTION_SECONDES, 'demandes-*.jsonl');
}

// ---- Référence + contenu du mail -----------------------------------------
$reference = 'PRO-' . date('ymd') . '-' . strtoupper(bin2hex(random_bytes(2)));
$quand = (new DateTimeImmutable('now', new DateTimeZone('Europe/Paris')))->format('d/m/Y à H:i');

// ---- Archive des pièces jointes (dossier protégé par .htaccess) -----------
// Conservées même si le mail part : c'est la copie de secours côté serveur.
$noms_pieces = [];
if ($pieces !== []) {
    $dossier_pieces = $dossier_donnees . '/pieces/' . $reference;
    if (!is_dir($dossier_pieces) && !@mkdir($dossier_pieces, 0750, true) && !is_dir($dossier_pieces)) {
        error_log('[ungelec-form] stockage pieces impossible ref=' . $reference);
    }
    foreach ($pieces as $i => $p) {
        $nom_fichier = nom_piece_sur($p['nom'], $reference);
        $cible = $dossier_pieces . '/' . $nom_fichier;
        // Le fichier stocké sert ensuite de source pour le mail : il est lu par
        // tranches, sans jamais charger 120 Mo en mémoire.
        $pieces[$i]['chemin'] = $cible;
        if (is_dir($dossier_pieces) && @move_uploaded_file($p['tmp'], $cible)) {
            @chmod($cible, 0640);
            $noms_pieces[] = $nom_fichier;
        } elseif (is_dir($dossier_pieces) && @copy($p['tmp'], $cible)) {
            @chmod($cible, 0640);
            $noms_pieces[] = $nom_fichier;
        } else {
            error_log('[ungelec-form] copie piece impossible ref=' . $reference . ' i=' . $i);
            $noms_pieces[] = $p['nom'];
        }
    }
}

// Libellés lisibles pour les champs connus des formulaires du site.
$libelles = [
    'type_demande'  => 'Type de demande',
    'entreprise'    => 'Entreprise',
    'activite'      => 'Activité',
    'interlocuteur' => 'Interlocuteur',
    'commune'       => 'Commune / code postal',
    'calendrier'    => 'Calendrier indicatif',
    'email'         => 'E-mail',
    'telephone'     => 'Téléphone',
    'duree'         => 'Durée indicative',
    'besoin'        => 'Besoin',
    'message'       => 'Message',
    'prestation'    => 'Prestation',
    'prenom'        => 'Prénom',
    'secteur'       => 'Rue / quartier',
    'materiel'      => 'Matériel visé',
    'creneau'       => 'Créneau souhaité',
    'delai'         => 'Délai souhaité',
    'surface'       => 'Surface',
    'adresse'       => 'Adresse du chantier',
];
$ignores = ['reference', '_replyto', '_autoresponse', '_subject', '_template', '_captcha',
            '_next', '_honey', 'site_web_bis', 'site_web', 'page'];

$lignes = [];
$paires = [];
foreach ($donnees as $cle => $valeur) {
    $cle = (string) $cle;
    if (in_array($cle, $ignores, true)) {
        continue;
    }
    $texte = champ($donnees, $cle, TAILLE_CORPS_MAX);
    if ($texte === '') {
        continue;
    }
    $libelle = $libelles[$cle] ?? ucfirst(str_replace('_', ' ', $cle));
    $lignes[] = str_pad($libelle, 20) . ': ' . $texte;
    $paires[$libelle] = $texte;
}

$corps = "Nouvelle demande depuis le site ungelec.fr\n"
    . "=========================================\n\n"
    . "Référence : {$reference}\n"
    . "Reçue le  : {$quand}\n\n"
    . implode("\n", $lignes) . "\n\n"
    . ($noms_pieces !== []
        ? "Pièces jointes (" . count($noms_pieces) . ") :\n  - " . implode("\n  - ", $noms_pieces) . "\n"
          . "Copie de secours conservée sur le serveur (dossier non accessible publiquement) : {$reference}\n\n"
        : '')
    . "-----------------------------------------\n"
    . "Page d'origine : " . ($page !== '' ? $page : 'non transmise') . "\n"
    . "IP (hashée)  : {$cle_ip}\n"   // ENV-5 : minimisation, l'IP complète ne part pas chez l'hébergeur mail
    . 'Navigateur   : ' . mb_substr((string) ($_SERVER['HTTP_USER_AGENT'] ?? ''), 0, 40) . "\n";

$entetes = [
    'From: ' . mot_utf8('Site UNGÉLEC') . ' <' . EXPEDITEUR . '>',
    'Reply-To: ' . $email,
    'MIME-Version: 1.0',
    'X-Reference-Devis: ' . $reference,
];

/**
 * Découpe les pièces jointes en messages dont la partie encodée reste sous la
 * limite d'envoi d'OVH (~10 Mo encodés). Aucune limite n'est imposée au visiteur :
 * un envoi de 80 Mo part simplement en une dizaine de messages.
 */
$messages = [[]];
$index_message = 0;
$dispo = MAIL_BUDGET;
foreach ($pieces as $p) {
    $taille = (int) $p['taille'];
    $offset = 0;
    while ($taille > 0) {
        if ($dispo <= 0) {
            $messages[] = [];
            $index_message++;
            $dispo = MAIL_BUDGET;
        }
        $prise = min($taille, $dispo);
        $messages[$index_message][] = [
            'nom'     => $p['nom'],
            'chemin'  => $p['chemin'],
            'mime'    => $p['mime'],
            'offset'  => $offset,
            'longueur'=> $prise,
            'entier'  => ($offset === 0 && $prise === (int) $p['taille']),
        ];
        $offset += $prise;
        $taille -= $prise;
        $dispo -= $prise;
    }
}

// Numérotation des fichiers découpés (photo.jpg -> photo.jpg.part1, .part2...).
$total_morceaux = [];
foreach ($messages as $i => $segments) {
    foreach ($segments as $s) {
        if (!$s['entier']) {
            $total_morceaux[$s['nom']] = ($total_morceaux[$s['nom']] ?? 0) + 1;
        }
    }
}
$compteur_morceaux = [];
foreach ($messages as $i => $segments) {
    foreach ($segments as $n => $s) {
        if (!$s['entier']) {
            $compteur_morceaux[$s['nom']] = ($compteur_morceaux[$s['nom']] ?? 0) + 1;
            $messages[$i][$n]['nom_envoi'] = $s['nom'] . '.part' . $compteur_morceaux[$s['nom']];
        } else {
            $messages[$i][$n]['nom_envoi'] = $s['nom'];
        }
    }
}

$total_messages = count($messages);
// Un fichier plus gros que la limite par message arrive en morceaux : on dit
// comment le reconstituer (concaténation dans l'ordre des .part1, .part2...).
$fichiers_decoupes = array_keys($total_morceaux);
if ($fichiers_decoupes !== []) {
    $corps .= "\nFichiers volumineux : "
        . implode(', ', $fichiers_decoupes)
        . " arrivent en morceaux .part1, .part2... Pour les reconstituer, copiez-les dans un même\n"
        . "dossier puis, sous Windows : copy /b fichier.part1+fichier.part2 fichier\n"
        . "Le fichier complet reste aussi sur le serveur : donnees/pieces/{$reference}/\n";
}
$sujet_base = mot_utf8('Demande site UNGÉLEC') . ' - ' . $reference;

$envoye = true;
$messages_envoyes = 0;
foreach ($messages as $i => $segments) {
    $frontiere = '=_ungelec_' . bin2hex(random_bytes(12));
    $entetes_message = $entetes;
    if ($total_messages === 1 && $segments === []) {
        $entetes_message[] = 'Content-Type: text/plain; charset=UTF-8';
        $entetes_message[] = 'Content-Transfer-Encoding: 8bit';
        $charge = $corps;
    } else {
        $entetes_message[] = 'Content-Type: multipart/mixed; boundary="' . $frontiere . '"';
        $texte = $i === 0
            ? $corps
            : "Suite de la demande {$reference} - message " . ($i + 1) . " sur {$total_messages}.\n"
              . "Le détail de la demande se trouve dans le premier message.\n";
        $charge = "--{$frontiere}\r\n"
            . "Content-Type: text/plain; charset=UTF-8\r\n"
            . "Content-Transfer-Encoding: 8bit\r\n\r\n"
            . str_replace("\n", "\r\n", $texte) . "\r\n";
        foreach ($segments as $s) {
            $b64 = '';
            $fh = @fopen($s['chemin'], 'rb');
            if ($fh !== false) {
                fseek($fh, (int) $s['offset']);
                $brut = '';
                $reste = (int) $s['longueur'];
                while ($reste > 0 && !feof($fh)) {
                    $bloc = fread($fh, min($reste, 1048576));
                    if ($bloc === false || $bloc === '') { break; }
                    $brut .= $bloc;
                    $reste -= strlen($bloc);
                }
                fclose($fh);
                $b64 = $brut;
            }
            $nom_envoi = $s['nom_envoi'];
            $charge .= "--{$frontiere}\r\n"
                . 'Content-Type: ' . $s['mime'] . '; name="' . $nom_envoi . "\"\r\n"
                . 'Content-Disposition: attachment; filename="' . $nom_envoi . '"; filename*=UTF-8\'\'' . rawurlencode($nom_envoi) . "\r\n"
                . "Content-Transfer-Encoding: base64\r\n\r\n"
                . chunk_split(base64_encode($b64), 76, "\r\n")
                . "\r\n";
        }
        $charge .= "--{$frontiere}--\r\n";
    }

    $sujet = $total_messages > 1
        ? $sujet_base . ' (' . ($i + 1) . '/' . $total_messages . ')'
        : $sujet_base;
    // Sur l'hébergement mutualisé OVH, le 5e paramètre (-f) fait échouer mail() :
    // l'enveloppe est prise dans l'en-tête From, qui porte déjà EXPEDITEUR.
    if (@mail(DESTINATAIRE, $sujet, $charge, implode("\r\n", $entetes_message)) === true) {
        $messages_envoyes++;
    } else {
        $envoye = false;
        error_log('[ungelec-form] echec mail() ref=' . $reference . ' message=' . ($i + 1) . '/' . $total_messages);
    }
    unset($charge, $segments);
}

// Le premier message porte la demande : sans lui, la demande est perdue.
if ($messages_envoyes === 0) {
    error_log('[ungelec-form] aucun message envoye ref=' . $reference . ' ip=' . $ip);
    repondre(502, [
        'success' => false,
        'message' => "L'envoi n'a pas abouti. Appelez-nous, votre demande ne sera pas perdue.",
    ]);
}

// ---- Accusé de réception au demandeur (facultatif, jamais bloquant) ------
$corps_accuse = "Bonjour" . ($nom !== '' ? ' ' . $nom : '') . ",\n\n"
    . "Votre demande a bien été reçue par UNGÉLEC et enregistrée sous la référence {$reference}.\n"
    . ($noms_pieces !== []
        ? "Pièces jointes bien reçues : " . count($noms_pieces) . " fichier(s).\n"
        : '')
    . "Réponse sous 2 jours ouvrés. Pour ajouter des plans ou des photos, répondez directement à cet e-mail.\n\n"
    . "Le message reçu :\n"
    . "-----------------------------------------\n"
    . implode("\n", $lignes) . "\n"
    . "-----------------------------------------\n\n"
    . "Ce message est automatique : merci de ne pas répondre à l'adresse d'envoi,\n"
    . "écrivez à contact@ungelec.fr ou répondez à cet e-mail si votre logiciel le permet.\n\n"
    . "UNGÉLEC — électricité générale en Dombes, Bugey et Bresse\n"
    . "https://ungelec.fr/\n";

$entetes_accuse = implode("\r\n", [
    'From: ' . mot_utf8('UNGÉLEC') . ' <' . EXPEDITEUR . '>',
    'Reply-To: ' . DESTINATAIRE,
    'Content-Type: text/plain; charset=UTF-8',
    'Content-Transfer-Encoding: 8bit',
    'MIME-Version: 1.0',
    'Auto-Submitted: auto-generated',
    'X-Reference-Devis: ' . $reference,
]);
$accuse_envoye = @mail(
    $email,
    mot_utf8('Votre demande UNGÉLEC'),
    $corps_accuse,
    $entetes_accuse
) === true;

// ---- Journal local (dossier protégé par .htaccess) ----------------------
$depots[$cle_ip][] = $maintenant;
@file_put_contents($fichier_depot, json_encode($depots), LOCK_EX);

$entree = [
    'reference'  => $reference,
    'quand'      => $quand,
    'champs'     => $paires,
    'page'       => $page,
    'pieces'     => $noms_pieces,
    'messages'   => $messages_envoyes,
    'ip_sha256'  => $cle_ip,
    'accuse'     => $accuse_envoye,
];
@file_put_contents(
    $dossier_donnees . '/demandes-' . date('Ym') . '.jsonl',
    json_encode($entree, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES) . "\n",
    FILE_APPEND | LOCK_EX
);

repondre(200, [
    'success'       => true,
    'reference'     => $reference,
    'quand'         => $quand,
    'pieces'        => count($noms_pieces),
    'messages'      => $messages_envoyes,
    'accuse_envoye' => $accuse_envoye,
    'message'       => 'Demande reçue et transmise à UNGÉLEC.',
]);