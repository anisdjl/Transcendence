#3. Le dossier models/ : La structure des tables BDD (SQLAlchemy)

# Ce dossier représente ce qui est stocké physiquement sur le disque dur dans PostgreSQL.

#     Dans models.py, tu définis des classes Python qui héritent de la base SQLAlchemy.

#     Chaque classe correspond à une table en base (ex. : class JobOffer(Base) -> table job_offers).

#     Chaque attribut correspond à une colonne en base avec son type SQL strict (id: Mapped[int], title: Mapped[str], is_validated: Mapped[bool]).

#     C'est ici qu'on configure les clés primaires, les index et les clés étrangères (liaisons entre tables).