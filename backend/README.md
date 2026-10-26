# Diagramme des modèles

ERDAlchemy est une dépendance du groupe `dev`. Depuis le dossier `backend` :

```sh
uv sync
uv run sqlalchemy-erd app.models:Base --format html --output erd.html
```

Ouvrir `erd.html` dans un navigateur pour consulter le diagramme interactif.
Cette commande lit les modèles SQLAlchemy sans se connecter à PostgreSQL.
L'image Docker du backend exclut les dépendances `dev` avec `UV_NO_DEV=1`.


---

# Architecture Complète du Projet Backend (Transcendance)

Ce document présente l'architecture globale, fonctionnelle et technique du backend de **Transcendance**, ainsi que la modélisation exhaustive de toutes les tables de la base de données PostgreSQL.

---

## Sommaire

1. [Vue d'Ensemble & Composants Système](#1-vue-densemble--composants-système)
2. [Schéma d'Architecture Système (Infrastructure & Flux)](#2-schéma-darchitecture-système-infrastructure--flux)
3. [Modèle Entité-Association Complet (ERD de toutes les tables)](#3-modèle-entité-association-complet-erd-de-toutes-les-tables)
4. [Dictionnaire des Données & Tables de la Base](#4-dictionnaire-des-données--tables-de-la-base)
   - 4.1. [Pôle Utilisateurs & Profils (`user`, `student_profile`)](#41-pôle-utilisateurs--profils-user-student_profile)
   - 4.2. [Pôle Entreprises & Offres (`company`, `job_role`, `contract_type`, `experience`, `job_offer`)](#42-pôle-entreprises--offres-company-job_role-contract_type-experience-job_offer)
   - 4.3. [Pôle Compétences (`skill`, `student_skill`, `job_skill`)](#43-pôle-compétences-skill-student_skill-job_skill)
   - 4.4. [Pôle Géographie & Localisation (`region`, `department`, `location`)](#44-pôle-géographie--localisation-region-department-location)
   - 4.5. [Pôle Interactions & Événements (`event`, `saved_job`)](#45-pôle-interactions--événements-event-saved_job)
   - 4.6. [Pôle Ingestion Externe (`source`, `job_offer_import`)](#46-pôle-ingestion-externe-source-job_offer_import)
5. [Fonctionnement des Modules & Cycles de Vie](#5-fonctionnement-des-modules--cycles-de-vie)
   - 5.1. [Authentification & Sécurité Hybride (OAuth2, Intra 42, 2FA, Secret Dynamique)](#51-authentification--sécurité-hybride-oauth2-intra-42-2fa-secret-dynamique)
   - 5.2. [Système de Recommandation & IA Vectorielle (pgvector)](#52-système-de-recommandation--ia-vectorielle-pgvector)
   - 5.3. [Alimentation Automatique des Données Géographiques](#53-alimentation-automatique-des-données-géographiques)
6. [Pipeline de Données de Bout en Bout](#6-pipeline-de-données-de-bout-en-bout)

---

## 1. Vue d'Ensemble & Composants Système

Le projet **Transcendance** est une plateforme web conçue pour connecter les étudiants (notamment de l'écosystème 42) avec des opportunités d'emploi (stages, alternances, CDI, CDD). 

Le backend repose sur 4 piliers technologiques :
- **FastAPI (Python 3.13 / uv)** : Framework asynchrone hautement performant fournissant l'ensemble des API REST.
- **PostgreSQL avec l'extension `pgvector`** : Base de données relationnelle enrichie pour le stockage et la recherche de similarité cosinus sur des embeddings de dimension 384.
- **HashiCorp Vault** : Gestion sécurisée des secrets, certificats TLS et rotation dynamique des identifiants PostgreSQL.
- **Nginx avec Coraza WAF & Squid Proxy** : Sécurisation du trafic entrant (chiffrement TLS, détection d'intrusions WAF) et contrôle strict du trafic sortant.

---

## 2. Schéma d'Architecture Système (Infrastructure & Flux)

```mermaid
flowchart TD
    ClientWeb["Client Web (Navigateur / Vite)"]

    subgraph IngressLayer["1. Couche d'Entrée & Sécurité Réseau"]
        NginxWAF["Nginx Reverse Proxy (Port 8443/2443)<br/>Moteur WAF Coraza (Paranoïa 1)"]
    end

    subgraph AppLayer["2. Backend FastAPI (Port 8000)"]
        direction TB
        AppLifecycle["FastAPI Lifespan<br/>Modèle ML: MiniLM-L12-v2"]
        
        subgraph Routers["Routeurs d'API (/api)"]
            R_Auth["auth.py : Inscription, Login, OAuth2 42"]
            R_Profile["users.py & password.py : Profil & Mot de passe"]
            R_2FA["a2f.py : TOTP, QR Code & Validation"]
            R_Offers["offers.py & items.py : Offres & CRUD"]
            R_Admin["admin.py : Administration"]
        end

        subgraph Modules["Moteurs Métier"]
            ML_Reco["reco/recommend.py : Recommandation Vectorielle"]
            Geo_Sync["api/geo/geo.py : Ingestion Géo Gouv"]
            Email_Svc["services/email.py : SMTP / Reset Password"]
        end
    end

    subgraph ExternalServices["3. Services Externes"]
        API42["API Intra 42 (OAuth2 & Profils)"]
        GeoGouv["API Découpage Administratif (geo.api.gouv.fr)"]
        SMTPServer["Serveur SMTP (Gmail / Relais)"]
    end

    subgraph SecurityInfra["4. Infrastructure de Secrets"]
        Vault["HashiCorp Vault (Port 8200)"]
        VaultInit["Vault-Init Container (Configuration Engine & Roles)"]
        Squid["Squid Proxy (Port 3128 - Filtrage Egress)"]
    end

    subgraph DataLayer["5. Persistance des Données"]
        Postgres[("PostgreSQL 16 + pgvector<br/>(Base: db_transcendance)")]
    end

    %% Connexions
    ClientWeb -->|HTTPS et WSS| NginxWAF
    NginxWAF -->|Proxy Pass HTTP| R_Auth
    NginxWAF -->|Proxy Pass HTTP| R_Profile
    NginxWAF -->|Proxy Pass HTTP| R_Offers
    NginxWAF -->|Proxy Pass HTTP| R_2FA

    R_Auth -->|Exchange Code et profil 42| Squid
    Squid -->|Sortie securisee| API42
    Geo_Sync -->|Telechargement communes| Squid
    Squid -->|Sortie securisee| GeoGouv
    Email_Svc -->|Envoi TLS 587| SMTPServer

    VaultInit -->|Configuration database secrets| Vault
    Vault -->|Generation identifiants dynamiques| Postgres
    AppLayer -->|Lecture secrets| Vault

    R_Auth --> Postgres
    R_Profile --> Postgres
    R_Offers --> Postgres
    R_2FA --> Postgres
    ML_Reco --> Postgres
    Geo_Sync --> Postgres
```

---

## 3. Modèle Entité-Association Complet (ERD de toutes les tables)

Le schéma ci-dessous détaille l'intégralité des **17 tables** du schéma relationnel, leurs relations et leurs clés.

```mermaid
erDiagram
    %% Pôle Utilisateurs & Profils
    USER ||--o| STUDENT_PROFILE : "possede (1:1)"
    USER ||--o{ JOB_OFFER : "a_soumis (1:N)"
    USER ||--o{ EVENT : "declenche (1:N)"

    STUDENT_PROFILE ||--o{ STUDENT_SKILL : "possede (1:N)"
    STUDENT_PROFILE ||--o{ SAVED_JOB : "sauvegarde (1:N)"

    %% Pôle Compétences
    SKILL ||--o{ STUDENT_SKILL : "associee_a (1:N)"
    SKILL ||--o{ JOB_SKILL : "demandee_dans (1:N)"

    %% Pôle Offres & Entreprises
    COMPANY ||--o{ JOB_OFFER : "publie (1:N)"
    JOB_ROLE ||--o{ JOB_OFFER : "qualifie (1:N)"
    CONTRACT_TYPE ||--o{ JOB_OFFER : "definit (1:N)"
    EXPERIENCE ||--o{ JOB_OFFER : "exige (1:N)"
    LOCATION ||--o{ JOB_OFFER : "situee_a (1:N)"

    JOB_OFFER ||--o{ JOB_SKILL : "requiert (1:N)"
    JOB_OFFER ||--o{ SAVED_JOB : "mise_en_favoris_par (1:N)"
    JOB_OFFER ||--o{ EVENT : "cible_de (1:N)"
    JOB_OFFER ||--o| JOB_OFFER_IMPORT : "origine_import (1:1)"

    %% Pôle Ingestion Externe
    SOURCE ||--o{ JOB_OFFER_IMPORT : "fournit (1:N)"

    %% Pôle Géographie
    REGION ||--o{ DEPARTMENT : "englobe (1:N)"
    DEPARTMENT ||--o{ LOCATION : "contient (1:N)"

    %% Attributs USER
    USER {
        bigint id PK
        string login UK
        string email UK
        string role
        string password_hash
        string a2f
        boolean is_a2f_enabled
        string status
        vector_384 embedding
        datetime created_at
        datetime updated_at
    }

    %% Attributs STUDENT_PROFILE
    STUDENT_PROFILE {
        bigint id PK
        bigint user_id FK,UK
        string first_name
        string last_name
        string cv_file
        string phone
        string bio
        boolean cursus
        numeric level
        string campus
        datetime created_at
        datetime updated_at
    }

    %% Attributs COMPANY
    COMPANY {
        bigint id PK
        string name
        string siren UK
        string url_website
    }

    %% Attributs JOB_ROLE
    JOB_ROLE {
        bigint id PK
        string code UK
        string name
    }

    %% Attributs CONTRACT_TYPE
    CONTRACT_TYPE {
        bigint id PK
        string name UK
    }

    %% Attributs EXPERIENCE
    EXPERIENCE {
        bigint id PK
        string name UK
        int min_years
        int max_years
    }

    %% Attributs JOB_OFFER
    JOB_OFFER {
        bigint id PK
        bigint company_id FK
        bigint submitted_by_user_id FK
        bigint location_id FK
        bigint job_role_id FK
        bigint contract_type_id FK
        bigint experience_id FK
        string title
        string description
        int remote_level
        string application_url
        date start_date
        int salary_min
        int salary_max
        boolean active
        vector_384 embedding
        datetime published_at
        datetime expires_at
        datetime closed_at
        datetime created_at
        datetime updated_at
    }

    %% Attributs SKILL
    SKILL {
        bigint id PK
        string name
        string slug UK
    }

    %% Attributs STUDENT_SKILL
    STUDENT_SKILL {
        bigint student_id PK,FK
        bigint skill_id PK,FK
    }

    %% Attributs JOB_SKILL
    JOB_SKILL {
        bigint job_offer_id PK,FK
        bigint skill_id PK,FK
        boolean is_necessary
    }

    %% Attributs SAVED_JOB
    SAVED_JOB {
        bigint job_offer_id PK,FK
        bigint student_id PK,FK
        datetime saved_at
    }

    %% Attributs EVENT
    EVENT {
        bigint id PK
        bigint user_id FK
        bigint job_offer_id FK
        string event_type
        int dwell_time_seconds
        datetime created_at
    }

    %% Attributs REGION
    REGION {
        string code PK
        string name
    }

    %% Attributs DEPARTMENT
    DEPARTMENT {
        string code PK
        string name
        string region_code FK
    }

    %% Attributs LOCATION
    LOCATION {
        bigint id PK
        string code_insee UK
        string code_postal
        string name
        string department_code FK
        numeric latitude
        numeric longitude
        datetime created_at
        datetime updated_at
    }

    %% Attributs SOURCE
    SOURCE {
        bigint id PK
        string code UK
        string name
        string sync_status
        string sync_scope_hash
        string last_sync_error
        datetime last_sync_attempt_at
        datetime last_synced_at
        datetime last_export_at
    }

    %% Attributs JOB_OFFER_IMPORT
    JOB_OFFER_IMPORT {
        bigint job_offer_id PK,FK
        bigint source_id FK
        string external_id
        string source_url
        datetime last_seen_at
        datetime last_synced_at
    }
```

---

## 4. Dictionnaire des Données & Tables de la Base

### 4.1. Pôle Utilisateurs & Profils (`user`, `student_profile`)

#### Table `user`
Représente les comptes applicatifs (étudiants, administration, entreprises/staff).
- `id` (BigInteger, PK) : Identifiant unique auto-incrémenté.
- `login` (String, Unique, Index) : Identifiant de connexion unique.
- `email` (String, Unique, Index) : Adresse email unique normalisée.
- `role` (String, Index) : Rôle de l'utilisateur (`student`, `staff`, etc.).
- `password_hash` (String) : Empreinte sécurisée du mot de passe (hachée avec Argon2id).
- `a2f` (String, Nullable) : Clé secrète Base32 pour la 2FA / TOTP.
- `is_a2f_enabled` (Boolean, Défaut `False`) : Indicateur d'activation de la 2FA.
- `status` (String, Défaut `'offline'`) : Statut de présence de l'utilisateur.
- `embedding` (Vector 384, Nullable) : Vecteur d'embedding représentant les préférences de l'utilisateur pour le matching ML.
- `created_at` / `updated_at` (DateTime avec fuseau horaire).
- **Contrainte SQL** : `ck_a2f` : `CHECK ((a2f IS NOT NULL) = is_a2f_enabled)`.

#### Table `student_profile`
Informations étendues spécifiques aux étudiants (en relation 1:1 avec `user`).
- `id` (BigInteger, PK) : Identifiant du profil.
- `user_id` (BigInteger, FK `user.id`, Unique) : Lien vers le compte utilisateur.
- `first_name` / `last_name` (String) : Prénom et nom de famille.
- `cv_file` (String, Nullable) : Chemin ou nom du fichier CV téléversé.
- `phone` / `bio` (String, Nullable) : Numéro de téléphone et biographie.
- `cursus` (Boolean) : Indicateur d'inscription à un cursus certifiant (ex: Cursus 42).
- `level` (Numeric 4,2) : Niveau actuel de l'étudiant (ex: `12.45`).
- `campus` (String, Index) : Nom du campus d'appartenance (ex: `Paris`, `Nice`).

---

### 4.2. Pôle Entreprises & Offres (`company`, `job_role`, `contract_type`, `experience`, `job_offer`)

#### Table `company`
Répertoire des entreprises déposant ou référencées dans les offres.
- `id` (BigInteger, PK).
- `name` (String, Index) : Raison sociale de l'entreprise.
- `siren` (String 9 caractères, Unique, Nullable) : Numéro SIREN français.
- `url_website` (String, Nullable) : Site internet institutionnel.
- **Contrainte SQL** : `ck_company_siren_format` : `CHECK (siren ~ '^[0-9]{9}$')`.

#### Table `job_role`
Catégorisation standardisée des métiers (ex: Développeur Backend, DevOps, Data Analyst).
- `id` (BigInteger, PK).
- `code` (String, Unique) : Code court unique (ex: `DEV_BACK`).
- `name` (String) : Intitulé complet du métier.

#### Table `contract_type`
Types de contrats de travail proposés.
- `id` (BigInteger, PK).
- `name` (String, Unique, Index) : Ex: `CDI`, `CDD`, `Stage`, `Alternance`.

#### Table `experience`
Paliers d'expérience professionnelle requis.
- `id` (BigInteger, PK).
- `name` (String, Unique) : Ex: `Junior`, `Intermédiaire`, `Senior`.
- `min_years` / `max_years` (Integer, Nullable).
- **Contraintes SQL** : `min_years >= 0`, `max_years >= 0`, `min_years <= max_years`.

#### Table `job_offer`
Table centrale des annonces d'emploi.
- `id` (BigInteger, PK).
- Clés Étrangères : `company_id` (FK), `submitted_by_user_id` (FK `user.id`), `location_id` (FK `location.id`), `job_role_id` (FK), `contract_type_id` (FK), `experience_id` (FK).
- `title` (String) : Titre de l'annonce.
- `description` (String, Nullable) : Contenu descriptif du poste.
- `remote_level` (Integer, Nullable) : Niveau de télétravail (ex: 0 = sur site, 1 = partiel, 2 = full remote).
- `application_url` (String, Nullable) : Lien direct pour postuler.
- `start_date` (Date, Nullable) : Date prévisionnelle de début.
- `salary_min` / `salary_max` (Integer, Nullable) : Fourchette de rémunération brute.
- `active` (Boolean, Défaut `True`, Index) : Offre active et visible.
- `embedding` (Vector 384, Nullable) : Vecteur d'embedding sémantique de l'offre calculé par Sentence Transformers.
- `published_at`, `expires_at`, `closed_at`, `created_at`, `updated_at` (DateTime avec timezone).
- **Contraintes SQL** :
  - `ck_job_offer_active_closed_at` : `CHECK (active = (closed_at IS NULL))`.
  - `salary_min >= 0`, `salary_max >= 0`, `salary_min <= salary_max`.
  - Index composite : `(active, expires_at)`.

---

### 4.3. Pôle Compétences (`skill`, `student_skill`, `job_skill`)

- **`skill`** : Dictionnaire des compétences techniques et fonctionnelles (`id`, `name`, `slug` unique indexé).
- **`student_skill`** : Table de jointure Many-to-Many entre `student_profile` et `skill`.
  - Clé primaire composite : `(student_id, skill_id)`.
- **`job_skill`** : Table de jointure Many-to-Many entre `job_offer` et `skill`.
  - Clé primaire composite : `(job_offer_id, skill_id)`.
  - `is_necessary` (Boolean, Défaut `False`) : Indique si la compétence est obligatoire (préréquis strict) ou optionnelle (atout).

---

### 4.4. Pôle Géographie & Localisation (`region`, `department`, `location`)

Modélisation hiérarchique du territoire français conforme aux données officielles de l'INSEE :

```
REGION (code, name)
  └── DEPARTMENT (code, name, region_code)
        └── LOCATION (code_insee, code_postal, name, department_code, latitude, longitude)
```

- **`region`** : Code officiel région (PK, ex: `'11'` pour Île-de-France).
- **`department`** : Code département (PK, ex: `'75'`, `'92'`), lié à `region.code`.
- **`location`** : Commune / Arrondissement.
  - `code_insee` (String, Unique) : Code officiel de la commune.
  - `code_postal` (String, Index).
  - `department_code` (FK `department.code`, Index).
  - `latitude` / `longitude` (Numeric avec contraintes : latitude entre -90 et 90, longitude entre -180 et 180).
  - Contrainte SQL de cohérence : `(latitude IS NULL) = (longitude IS NULL)`.

---

### 4.5. Pôle Interactions & Événements (`event`, `saved_job`)

Ce pôle alimente les signaux implicites et explicites utilisés par l'algorithme d'apprentissage du système de recommandation.

#### Table `saved_job`
Favoris explicites ajoutés par un étudiant.
- Clé primaire composite : `(job_offer_id, student_id)`.
- `saved_at` (DateTime timezone).

#### Table `event`
Télémétrie et traçabilité détaillée des actions utilisateurs.
- `id` (BigInteger, PK).
- `user_id` (BigInteger, FK `user.id`, Index).
- `job_offer_id` (BigInteger, FK `job_offer.id`, Index).
- `event_type` (String) : Type d'action réalisée.
- `dwell_time_seconds` (Integer, Nullable) : Durée passée à consulter l'offre en secondes.
- **Contraintes SQL** :
  - `ck_event_type` : `event_type IN ('click_job', 'view_job', 'save_job', 'unsave_job', 'click_apply', 'mask_job')`.
  - `dwell_time_seconds >= 0`.
  - `ck_event_view_dwell_time` : Le temps de consultation (`dwell_time_seconds`) est obligatoire si `event_type = 'view_job'`, et doit être `NULL` pour les autres types d'actions instantanées.

---

### 4.6. Pôle Ingestion Externe (`source`, `job_offer_import`)

Permet l'intégration d'agrégateurs et de flux externes d'offres d'emploi.

#### Table `source`
Définition des flux partenaires (ex: France Travail, Indeed, Welcome to the Jungle).
- `id` (BigInteger, PK).
- `code` (String, Unique) : Code identifiant de la source.
- `name` (String) : Nom commercial.
- `sync_status` (String, Défaut `'idle'`) : Statut courant (`'idle'`, `'running'`, `'success'`, `'failed'`).
- `sync_scope_hash` (String 64) : Empreinte de l'état du filtre de synchronisation.
- `last_sync_error` (Text, Nullable).
- Horodatages : `last_sync_attempt_at`, `last_synced_at`, `last_export_at`.

#### Table `job_offer_import`
Lien de rattachement entre une offre externe et son instance locale `job_offer`.
- `job_offer_id` (BigInteger, PK, FK `job_offer.id` avec `ON DELETE CASCADE`).
- `source_id` (BigInteger, FK `source.id`).
- `external_id` (String) : ID unique au sein du système externe.
- `source_url` (String, Nullable) : URL originale de l'offre chez le partenaire.
- `last_seen_at` / `last_synced_at` (DateTime timezone).
- Contrainte SQL : `UNIQUE(source_id, external_id)`.

---

## 5. Fonctionnement des Modules & Cycles de Vie

### 5.1. Authentification & Sécurité Hybride
Le backend implémente 4 modes d'authentification complémentaires :
1. **Connexion Locale Formulaire OAuth2** : Validation Argon2id avec protection anti-timing attacks (`DUMMY_HASH`), émission d'un token JWT de session (durée configurable, standard 30 minutes).
2. **OAuth2 Intra 42** : Échange de code asynchrone via `httpx` passant par le proxy Squid, récupération du profil `/v2/me`, synchronisation automatique du niveau, du cursus 42 et du campus (Provisionnement Just-in-Time).
3. **Double Authentification (2FA / TOTP)** : Intégration de `pyotp` (RFC 6238) et `qrcode`. Lors de la connexion, si `is_a2f_enabled = True`, un JWT temporaire à droits restreints (`type: 2fa_pending`) est délivré en attendant la validation du code à 6 chiffres.
4. **Réinitialisation de Mot de Passe sans État (Stateless)** : Signature du token de réinitialisation avec un secret composite dynamique :
   $$\text{dynamic\_secret} = \text{settings.secret\_key} + \text{user.password\_hash}$$
   Dès que le mot de passe est réinitialisé, son hash change, rendant le token instantanément inutilisable sans nécessiter de table de révocation en base.

---

### 5.2. Système de Recommandation & IA Vectorielle (pgvector)

Le système de recommandation repose sur un modèle d'embedding sémantique multilingue :
- **Modèle de référence** : `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`.
- **Espace vectoriel** : Vecteurs denses de dimension 384 stockés via l'extension PostgreSQL `pgvector`.
- **Calcul des similarités** :
  - **Représentation des offres** : Titre, description, compétences requises et niveau d'expérience sont encodés en un vecteur $v_{\text{offer}} \in \mathbb{R}^{384}$.
  - **Représentation des utilisateurs** : Vecteur hybride $u_e$ combinant les préférences déclarées ($u_{\text{pref}}$) et l'historique pondéré des interactions ($u_{\text{inter}}$) :
    $$u_e = \alpha \cdot u_{\text{pref}} + (1 - \alpha) \cdot u_{\text{inter}}$$
  - **Recherche par similarité cosinus** :
    $$\text{score}(u, \text{offer}) = \frac{u_e \cdot v_{\text{offer}}}{\|u_e\| \|v_{\text{offer}}\|}$$
- **Hooks d'événements** : Tout événement dans la table `event` (`click_job`, `save_job`, `view_job`) déclenche la mise à jour asynchrone du vecteur utilisateur.

---

### 5.3. Alimentation Automatique des Données Géographiques

Au démarrage de l'application (dans `app.main:generate_locations`), si les tables géographiques sont vides, le backend effectue une initialisation automatique :
1. Appel à l'API publique `https://geo.api.gouv.fr/regions` -> Insertion des régions.
2. Appel à `https://geo.api.gouv.fr/departements` -> Insertion des départements liés à leur région.
3. Appel paginé à `https://geo.api.gouv.fr/communes` -> Insertion des communes avec extraction des coordonnées GPS (`latitude`, `longitude`) et codes postaux.
4. Les offres d'emploi peuvent ensuite être filtrées géographiquement avec précision (rayon kilométrique, commune, département ou région).

---

## 6. Pipeline de Données de Bout en Bout

Ce schéma résume le flux d'une requête utilisateur complète : de l'authentification jusqu'à la recommandation d'offres.

```mermaid
flowchart TD
    User(["Étudiant / Utilisateur"])
    
    %% Authentification
    User -->|1. Authentification locale ou 42| AuthEngine["FastAPI Auth Engine"]
    AuthEngine -->|Validation mot de passe ou code| DB_User[("user et student_profile")]
    AuthEngine -->|Émission JWT| User

    %% Navigation & Interactions
    User -->|2. Consultation d'une offre| BrowseOffers["GET /api/offers"]
    BrowseOffers -->|Enregistrement télémétrie| EventTracker["Log Event : view_job, dwell_time"]
    EventTracker --> DB_Events[("event et saved_job")]

    %% Cycle IA
    DB_Events --> Hook["Reco Hook : on_user_updated"]
    Hook --> ML["Calcul Embedding Utilisateur (384D)"]
    ML -->|Mise à jour vecteur| DB_User

    %% Recommandation
    User -->|3. Demande de recommandations| RecoQuery["GET /api/recommendations"]
    RecoQuery --> PgVector[("PostgreSQL pgvector : Distance Cosinus")]
    DB_Offers[("job_offer : Embedding 384D")] -.-> PgVector
    DB_User -.->|Vecteur utilisateur| PgVector
    PgVector --> TopK["Top-K Offres les plus pertinentes"]
    TopK --> User
```
