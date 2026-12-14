"""Validation serveur d'une demande de devis UNGELEC.

Miroir des contraintes SQL de sql/20261214_demandes_devis_hardening.sql.
Utilisable par un endpoint (PHP/Python) avant l'insertion Supabase :
le navigateur ne doit jamais ecrire directement en base a terme.

Regles :
- champs obligatoires : telephone, besoin, commune ;
- aucun champ obligatoire vide ou fait uniquement d'espaces ;
- longueurs maximales identiques a supabase-leads.js ;
- telephone et e-mail a forme plausible ;
- honeypot : un champ piege rempli = robot, demande rejetee silencieusement.
"""

import re

LIMITS = {
    "prenom": 120,
    "telephone": 40,
    "email": 200,
    "commune": 200,
    "secteur": 200,
    "prestation": 200,
    "materiel": 200,
    "besoin": 5000,
    "creneau": 200,
    "page": 300,
    "referer": 500,
    "user_agent": 500,
}

REQUIRED = ("telephone", "besoin", "commune")
HONEYPOT = "site_web"

_TEL = re.compile(r"^[0-9+(][0-9 +./()-]{7,24}$")
_MAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


class LeadRejected(Exception):
    """Demande refusee : le message porte le code raison, jamais la valeur."""

    def __init__(self, reason: str):
        super().__init__(reason)
        self.reason = reason


def validate_lead(fields: dict) -> dict:
    """Retourne un payload propre, ou leve LeadRejected."""
    if not isinstance(fields, dict):
        raise LeadRejected("not_a_dict")

    # Honeypot : un humain ne remplit jamais ce champ.
    if str(fields.get(HONEYPOT) or "").strip():
        raise LeadRejected("honeypot")

    clean = {}
    for name, limit in LIMITS.items():
        value = fields.get(name)
        if value is None:
            continue
        if not isinstance(value, (str, int, float)):
            raise LeadRejected("bad_type:%s" % name)
        value = str(value).strip()
        if not value:
            continue
        if len(value) > limit:
            raise LeadRejected("too_long:%s" % name)
        clean[name] = value

    for name in REQUIRED:
        if not clean.get(name):
            raise LeadRejected("missing:%s" % name)

    if not _TEL.match(clean["telephone"]):
        raise LeadRejected("bad_phone")
    if "email" in clean and not _MAIL.match(clean["email"]):
        raise LeadRejected("bad_email")

    return clean
