# 5. Le dossier routers/ : Les routes et endpoints de l'API

# Ce dossier regroupe les fonctions déclenchées par les URLs du site, classées par domaine métier.

#     Chaque fichier contient un APIRouter().

#     admin.py (ton fichier) : Contient la logique d'administration (GET /api/admin/stats, PATCH /api/admin/jobs/{id}/validate, suppression RGPD).

#     Plus tard, vous y ajouterez auth.py pour la connexion ou jobs.py pour le catalogue public.

#     Une route typique dans ce dossier suit toujours le même schéma : elle reçoit des données validées par un schéma, interroge la base via un modèle, et renvoie un résultat propre.