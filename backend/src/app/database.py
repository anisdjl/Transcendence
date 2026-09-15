# 2. database.py : La passerelle vers PostgreSQL

# Ce fichier gère la plomberie de connexion à la base de données via SQLAlchemy.

#     Il définit l'URL de connexion (hôte, port, utilisateur, mot de passe de la base).

#     Il crée l'Engine (le pool de connexions réseau vers PostgreSQL).

#     Il fournit la fonction get_db() : un générateur qui ouvre une session SQL pour traiter une requête entrante et la referme proprement une fois la réponse envoyée.