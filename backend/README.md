# Diagramme des modèles

ERDAlchemy est une dépendance du groupe `dev`. Depuis le dossier `backend` :

```sh
uv sync
uv run sqlalchemy-erd app.models:Base --format html --output erd.html
```

Ouvrir `erd.html` dans un navigateur pour consulter le diagramme interactif.
Cette commande lit les modèles SQLAlchemy sans se connecter à PostgreSQL.
L'image Docker du backend exclut les dépendances `dev` avec `UV_NO_DEV=1`.
