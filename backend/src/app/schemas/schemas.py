# 4. Le dossier schemas/ : Les contrats de données (Pydantic)

# Ce dossier sert de douane de sécurité pour filtrer ce qui entre et sort de l'API HTTP.

#     models.py gère le stockage BDD ; schemas.py gère le format JSON échangé avec le frontend.

#     Validation des entrées : Si un utilisateur envoie un formulaire pour créer une offre, Pydantic vérifie automatiquement que le titre fait au moins 3 caractères et que le salaire est un nombre positif avant même d'exécuter la moindre ligne de code. Si c'est invalide, l'API renvoie une erreur 422 standardisée.

#     Filtrage des sorties : Quand tu renvoies un profil utilisateur au frontend, le schéma garantit que le mot de passe hashé ou le secret 2FA ne fuite jamais dans la réponse JSON.
