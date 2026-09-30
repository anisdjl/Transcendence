from datetime import datetime
from decimal import Decimal

from sqlalchemy import func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql.sqltypes import BigInteger, Numeric

from src.app.database import Base


class User(Base):
    __tablename__: str ="users"

    id:             Mapped[int]      = mapped_column(BigInteger, primary_key = True)
    login:          Mapped[str]      = mapped_column(unique= True, index = True)
    email:          Mapped[str]      = mapped_column(unique= True, index = True)
    # password_hash : Mapped[str]    = mapped_column() #faculatif, a voir la methode de connection, si utilisation du mdp stockage en hash et pas en clair
    status:         Mapped[str]      = mapped_column(default= "offline") #falcultatif (online etc)
    created_at:     Mapped[datetime] = mapped_column(server_default=func.now())
    update_at:      Mapped[datetime] = mapped_column(server_default=func.now(),
                                                    onupdate=func.now())

class student_profiles(Base):
    __tablename__: str = "student_profiles"

    user_id:    Mapped[int]        = mapped_column(BigInteger, primary_key = True)
    first_name: Mapped[str]        = mapped_column()
    last_name:  Mapped[str]        = mapped_column()
    phone :     Mapped[str | None] = mapped_column()
    bio:        Mapped[str | None] = mapped_column()
    cursus :    Mapped[bool]       = mapped_column()
    level:      Mapped[Decimal]    = mapped_column(Numeric(4, 2))
    campus:     Mapped[str]        = mapped_column(index = True) #Facultatif, a voir si c'est sur tout le reseaux 42
    created_at: Mapped[datetime]   = mapped_column(server_default=func.now())
    update_at:  Mapped[datetime]   = mapped_column(server_default=func.now(),
                                                    onupdate=func.now())

class offers(Base):
    __tablename__: str = "offers"

    offers_id: Mapped[int]  = mapped_column(BigInteger, primary_key = True)
    


class companies(Base):
    __tablename__: str = "companies"

    companies_id: Mapped[int]        = mapped_column(BigInteger, primary_key = True)
    name:         Mapped[str]        = mapped_column(index = True)
    url_website:  Mapped[str | None] = mapped_column()
    
class skills(Base):
    __tablename__: str = "skills"

    skill_id : Mapped[int] = mapped_column(BigInteger, primary_key = True)
    name:      Mapped[str] = mapped_column()
    slug:      Mapped[str] = mapped_column(index = True)


#3. Le dossier models/ : La structure des tables BDD (SQLAlchemy)

# Ce dossier représente ce qui est stocké physiquement sur le disque dur dans PostgreSQL.

#     Dans models.py, tu définis des classes Python qui héritent de la base SQLAlchemy.

#     Chaque classe correspond à une table en base (ex. : class JobOffer(Base) -> table job_offers).

#     Chaque attribut correspond à une colonne en base avec son type SQL strict (id: Mapped[int], title: Mapped[str], is_validated: Mapped[bool]).

#     C'est ici qu'on configure les clés primaires, les index et les clés étrangères (liaisons entre tables).
