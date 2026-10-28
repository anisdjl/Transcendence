# Documentation de l'Authentification & Sécurité

Ce document détaille l'architecture et l'implémentation du système d'authentification, d'autorisation et de gestion des identités du projet **Transcendance**, tel qu'implémenté dans les modules du dossier [`routers`](file:///Users/anis/Transcendance/backend/src/app/routers) ([`auth.py`](file:///Users/anis/Transcendance/backend/src/app/routers/auth.py), [`users.py`](file:///Users/anis/Transcendance/backend/src/app/routers/users.py), [`password.py`](file:///Users/anis/Transcendance/backend/src/app/routers/password.py) et [`a2f.py`](file:///Users/anis/Transcendance/backend/src/app/routers/a2f.py)).

---

## Sommaire

1. [Vue d'Ensemble & Stack Technique](#1-vue-densemble--stack-technique)
2. [Architecture Globale](#2-architecture-globale)
3. [Gestion des Mots de Passe & Chiffrement](#3-gestion-des-mots-de-passe--chiffrement)
4. [Authentification Locale & Tokens JWT](#4-authentification-locale--tokens-jwt)
5. [Authentification OAuth2 (API 42)](#5-authentification-oauth2-api-42)
6. [Réinitialisation du Mot de Passe & Secret Dynamique](#6-réinitialisation-du-mot-de-passe--secret-dynamique)
7. [Double Authentification (2FA / TOTP)](#7-double-authentification-2fa--totp)
8. [Profils Utilisateurs & Contrôle d'Accès](#8-profils-utilisateurs--contrôle-daccès)
9. [Référence des Endpoints API](#9-référence-des-endpoints-api)

---

## 1. Vue d'Ensemble & Stack Technique

Le système d'authentification combine plusieurs mécanismes modernes pour garantir la sécurité des données et des flux utilisateurs :

| Composant | Technologie / Librairie | Rôle |
| :--- | :--- | :--- |
| **Hachage Mot de Passe** | `pwdlib[argon2]` | Algorithme Argon2id résistant aux attaques par GPU et rainbow tables |
| **Tokens de Session** | `pyjwt` | JWT (JSON Web Tokens) signés en `HS256` avec expiration configurable |
| **OAuth2 Local** | `FastAPI OAuth2PasswordRequestForm` | Spécification standard pour l'authentification par formulaire |
| **OAuth2 Tiers** | `httpx` (requêtes asynchrones) | Intégration de l'Intra 42 via Authorization Code Flow |
| **2FA / TOTP** | `pyotp` + `qrcode` | Algorithme TOTP (Time-based One-Time Password, RFC 6238) |
| **Notifications** | `smtplib` + `BackgroundTasks` | Envoi asynchrone des emails de réinitialisation de mot de passe |
| **Validation des Données** | `pydantic` + `email-validator` | Validation stricte des formats, emails et structures de requêtes |

---

## 2. Architecture Globale

```mermaid
flowchart TD
    API["API Backend FastAPI (/api)"]

    API --> Auth["Module Authentification<br/>(auth.py)"]
    API --> Profile["Module Profil & Mots de Passe<br/>(users.py & password.py)"]
    API --> TwoFA["Module 2FA / TOTP<br/>(a2f.py)"]

    Auth --> Reg["Inscription Étudiant / Staff"]
    Auth --> Log["Connexion Formulaire OAuth2"]
    Auth --> O42["Connexion OAuth2 Intra 42"]

    Profile --> UserData["Consultation & Édition Profil"]
    Profile --> PwdUpdate["Changement Mot de Passe"]
    Profile --> PwdReset["Réinitialisation (Secret Dynamique)"]

    TwoFA --> Setup2FA["Génération Secret Base32 & QR Code"]
    TwoFA --> Verify2FA["Vérification Code à 6 Chiffres"]

    Log --> SecArgon["Hachage Argon2id"]
    Reg --> SecJWT["Émission JWT (HS256)"]
    Log --> SecJWT
    O42 --> SecJWT
    PwdReset --> SecJWT

    SecArgon --> DB[("Base de Données PostgreSQL")]
    SecJWT --> Client(["Client Web"])
```

---

## 3. Gestion des Mots de Passe & Chiffrement

### 3.1. Politique de Complexité
La fonction [`validate_password(password: str) -> bool`](file:///Users/anis/Transcendance/backend/src/app/routers/auth.py#L73-L83) applique des règles strictes :
- **Longueur minimale** : 8 caractères.
- **Majuscule** : au moins 1 lettre majuscule (`c.isupper()`).
- **Minuscule** : au moins 1 lettre minuscule (`c.islower()`).
- **Chiffre** : au moins 1 chiffre (`c.isdigit()`).
- **Caractère spécial** : au moins 1 caractère de ponctuation (`c in string.punctuation`).

### 3.2. Hachage Argon2 & Protection Anti-Timing Attacks
L'authentification utilise la bibliothèque `pwdlib` configurée sur les recommandations actuelles (Argon2id) :
```python
password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummypassword")
```

> [!IMPORTANT]
> **Protection contre les attaques temporelles (Timing Attacks) :**
> Dans [`authentificate_user()`](file:///Users/anis/Transcendance/backend/src/app/routers/auth.py#L217-L229), lorsqu'un utilisateur n'est pas trouvé dans la base de données, la fonction exécute tout de même `password_hash.verify(password, DUMMY_HASH)`.
> Cela garantit que le temps de réponse du serveur reste rigoureusement identique, qu'un compte existe ou non, empêchant ainsi l'énumération d'utilisateurs par analyse temporelle.

---

## 4. Authentification Locale & Tokens JWT

### 4.1. Structure du JWT
Le token d'accès généré par [`create_access_token()`](file:///Users/anis/Transcendance/backend/src/app/routers/auth.py#L85-L101) comprend :
- `sub` : ID de l'utilisateur (converti en chaîne de caractères).
- `role` : Rôle applicatif (`student` ou `staff`).
- `exp` : Date d'expiration en UTC (`datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)`).

Il est signé avec l'algorithme `HS256` en utilisant `settings.secret_key`.

### 4.2. Inscription (`/register/student` et `/register/staff`)
1. Validation du mot de passe avec `validate_password()`.
2. Vérification d'unicité de l'email et du login (`check_email()`, `check_login()`).
3. Création de l'utilisateur avec son rôle spécifique.
4. Pour les étudiants, instanciation automatique d'un `StudentProfile` lié (campus, niveau, cursus).
5. Initialisation d'un vecteur d'embedding par défaut (dimension 384) pour le système de recommandation.
6. Émission immédiate d'un JWT d'accès en retour (code `201 CREATED`).

### 4.3. Connexion Standard (`POST /auth/login`)
L'utilisateur s'authentifie via le formulaire conforme OAuth2 (`OAuth2PasswordRequestForm`). Le champ `username` accepte indistinctement le **login** ou **l'adresse email** via [`get_user_by_login_or_email()`](file:///Users/anis/Transcendance/backend/src/app/routers/auth.py#L210-L215).

```mermaid
flowchart TD
    A(["1. Saisie des identifiants (Login ou Email + Mot de passe)"])
    --> B["2. Requête POST /api/auth/login"]
    --> C[("3. Recherche utilisateur dans PostgreSQL")]
    --> D{"Utilisateur trouvé ?"}

    D -- Non --> E["Vérification DUMMY_HASH (Protection Anti-Timing Attack)"]
    --> F(["Erreur 401: Incorrect login or password"])

    D -- Oui --> G{"Vérification mot de passe (Argon2id)"}
    G -- Invalide --> F
    G -- Valide --> H["4. Création Access Token JWT (HS256)"]
    --> I(["5. Réponse 200 OK { access_token, token_type: 'bearer', user_id, role, login }"])
```

### 4.4. Vérification du Token (`get_current_user`)
La dépendance [`get_current_user`](file:///Users/anis/Transcendance/backend/src/app/routers/users.py#L67-L91) sécurise les routes protégées :
- Extrait le Bearer token via `OAuth2PasswordBearer(tokenUrl="/api/auth/login")`.
- Décode le token avec la clé secrète et valide sa signature ainsi que son expiration.
- Récupère l'utilisateur en base de données via son `id` (`sub`).
- Lève une exception `HTTP 401 Unauthorized` si le token est invalide ou l'utilisateur introuvable.

---

## 5. Authentification OAuth2 (API 42)

Le endpoint [`POST /api/auth/42/login`](file:///Users/anis/Transcendance/backend/src/app/routers/auth.py#L255-L336) permet la connexion et l'inscription transparente des étudiants via leur compte Intra 42.

### 5.1. Déroulement du Flux

```mermaid
flowchart TD
    O1(["1. Clic sur 'Se connecter avec 42'"])
    --> O2["2. Redirection vers oauth.intra.42.fr/oauth/authorize"]
    --> O3["3. Autorisation par l'utilisateur"]
    --> O4["4. Redirection vers Frontend /auth/callback?code=CODE"]
    --> O5["5. POST /api/auth/42/login avec le code"]
    --> O6["6. Échange du code contre token 42 (POST /oauth/token)"]
    --> O7["7. Récupération des informations étudiant (GET /v2/me)"]
    --> O8[("8. Recherche utilisateur par email dans PostgreSQL")]
    --> O9{"Utilisateur existant ?"}

    O9 -- Non --> O10["Extraction cursus 42, niveau et campus"]
    --> O11["Création User + StudentProfile (Provisionnement automatique)"]
    --> O12["9. Génération Access Token JWT (HS256)"]

    O9 -- Oui --> O12
    O12 --> O13(["10. Réponse 200 OK { access_token, token_type: 'bearer' }"])
```

### 5.2. Particularités d'Implémentation
1. **Extraction intelligente du cursus** : Le backend parcourt `cursus_users` pour identifier prioritairement le cursus principal 42 (`cursus_id == 21` ou `slug == "42cursus"`) afin d'enregistrer le niveau exact (`level`).
2. **Gestion des collisions de login** : Si un login existe déjà avec une autre adresse email, un suffixe `_42` est automatiquement ajouté pour prévenir les conflits d'unicité en base de données.
3. **Provisionnement Just-in-Time (JIT)** : L'étudiant n'a pas besoin de créer manuellement son compte ; son profil complet (`first_name`, `last_name`, `campus`, `level`, `cursus=True`) est directement synchronisé.

---

## 6. Réinitialisation du Mot de Passe & Secret Dynamique

Le système implémente un mécanisme cryptographique élégant dans [`password.py`](file:///Users/anis/Transcendance/backend/src/app/routers/password.py) pour la réinitialisation de mot de passe par email.

### 6.1. Le concept du Secret Dynamique (Single-Use Token)
Pour éviter de maintenir une table en base de données des tokens révoqués ou utilisés, le token JWT de réinitialisation est signé avec une clé secrète composite :
$$\text{dynamic\_secret} = \text{settings.secret\_key} + \text{user.password\_hash}$$

> [!TIP]
> **Pourquoi cette approche est robuste :**
> 1. **Usage unique automatique** : Dès que l'utilisateur définit un nouveau mot de passe, `user.password_hash` change. L'ancien token devient mathématiquement impossible à valider car la signature ne correspond plus.
> 2. **Révocation instantanée** : Si l'utilisateur change son mot de passe par une autre méthode, tous les liens de réinitialisation envoyés par email deviennent immédiatement caducs.
> 3. **Sans état (Stateless)** : Aucune table de blacklist ni de stockage temporaire en cache n'est requise.

### 6.2. Diagramme de Réinitialisation

```mermaid
flowchart TD
    subgraph P1["Étape 1 : Demande de réinitialisation"]
        R1(["1. Saisie de l'adresse email"])
        --> R2["2. POST /api/profile/forget-password"]
        --> R3[("3. Recherche email dans PostgreSQL")]
        --> R4{"Email existant ?"}

        R4 -- Oui --> R5["Génération JWT signé avec : secret_key + user.password_hash"]
        --> R6["Envoi email asynchrone (BackgroundTasks / SMTP)"]
        --> R7(["4. Réponse générique 200 OK (Protection anti-énumération)"])

        R4 -- Non --> R7
    end

    subgraph P2["Étape 2 : Réinitialisation effective"]
        R8(["5. Clic sur le lien email /reset-password?token=..."])
        --> R9["6. Saisie du nouveau mot de passe"]
        --> R10["7. POST /api/profile/reset-password"]
        --> R11["Extraction user_id (sub) sans valider la signature"]
        --> R12[("Récupération de l'utilisateur par ID dans PostgreSQL")]
        --> R13{"Validation signature avec : secret_key + user.password_hash ?"}

        R13 -- Invalide ou Expiré --> R14(["Erreur 400: Invalid or expired token"])
        R13 -- Valide --> R15["Vérification complexité et différence avec l'ancien MDP"]
        --> R16["Mise à jour password_hash avec Argon2id"]
        --> R17["db.commit() -> Invalidation instantanée du token utilisé"]
        --> R18(["8. Succès 200 OK: Mot de passe mis à jour"])
    end

    P1 --> P2
```

---

## 7. Double Authentification (2FA / TOTP)

La branche `feature/2fa` prépare et intègre l'infrastructure pour l'authentification à deux facteurs basée sur le temps (TOTP, RFC 6238).

### 7.1. Modèle de Données (`User`)
Le modèle [`User`](file:///Users/anis/Transcendance/backend/src/app/models/user.py#L24-L43) comporte les attributs suivants :
- `a2f`: Clé secrète encodée en Base32 (ou `None` si désactivé).
- `is_a2f_enabled`: Booléen indiquant si la 2FA est active.
- **Contrainte d'intégrité en base** :
  ```sql
  CONSTRAINT ck_a2f CHECK ((a2f IS NOT NULL) = is_a2f_enabled)
  ```
  Cette contrainte SQL garantit qu'un secret ne peut exister sans être activé, et inversement qu'un compte ne peut avoir le flag activé sans clé secrète.

### 7.2. Architecture Globale et Détaillée du Module 2FA

Le schéma ci-dessous représente l'architecture complète du module 2FA, depuis les interfaces utilisateurs jusqu'au stockage et aux moteurs cryptographiques :

```mermaid
flowchart TD
    subgraph ClientSpace["1. Couche Présentation & Périphériques"]
        Browser["Navigateur Client (Frontend Vite)"]
        AuthApp["Application Authenticator (Google Auth, Authy, FreeOTP)"]
    end

    subgraph FastAPIRouter["2. Couche Routeur FastAPI (a2f.py - /api/2fa)"]
        EP_Setup["POST /api/2fa/setup<br/>(Génération Secret & QR Code)"]
        EP_Verify["POST /api/2fa/verify-setup<br/>(Validation de l'enrôlement initial)"]
        EP_Challenge["POST /api/2fa/validate-login<br/>(Résolution du challenge 2FA de connexion)"]
        EP_Disable["POST /api/2fa/disable<br/>(Désactivation sécurisée avec mot de passe)"]
    end

    subgraph SecurityCore["3. Couche Logique Métier & Sécurité"]
        subgraph KeyManagement["Gestion des Clés & QR"]
            PyOTP_Gen["pyotp.random_base32()<br/>Secret 160-bit Base32"]
            URI_Gen["Formatage URI RFC 6238<br/>otpauth://totp/Transcendance:email?secret=..."]
            QR_Gen["Moteur QR Code (qrcode)<br/>Génération Image Data URI PNG Base64"]
        end

        subgraph VerificationEngine["Moteur de Vérification TOTP"]
            TOTP_Verify["pyotp.TOTP(secret).verify(code)<br/>Algorithme HMAC-SHA1 (intervalle 30s)<br/>Tolérance d'horloge: valid_window=1"]
            ReplayProtection["Protection Anti-Replay<br/>Vérification de l'horodatage"]
        end

        subgraph SessionControl["Contrôle de Session & Tokens"]
            TempToken["JWT Provisoire (2fa_pending)<br/>TTL: 5 min - Scope: Challenge 2FA uniquement"]
            FinalToken["JWT de Session Final (bearer)<br/>TTL: 30 min - Accès complet aux endpoints"]
            Argon2Check["Vérification Mot de Passe<br/>pwdlib (Argon2id)"]
        end
    end

    subgraph PersistenceLayer["4. Couche Persistance & Intégrité (PostgreSQL)"]
        DB_User[("Table user<br/>- a2f: VARCHAR (Secret Base32)<br/>- is_a2f_enabled: BOOLEAN")]
        SQL_Constraint{{"Contrainte SQL ck_a2f :<br/>CHECK ((a2f IS NOT NULL) = is_a2f_enabled)"}}
    end

    %% Flux d'enrolement
    Browser -->|1. Demande activation avec Bearer JWT| EP_Setup
    EP_Setup --> PyOTP_Gen
    PyOTP_Gen --> URI_Gen
    URI_Gen --> QR_Gen
    QR_Gen -->|Retourne secret et image QR| Browser

    Browser -.->|Affichage du QR Code a l ecran| AuthApp
    AuthApp -->|Scan de l URI et synchronisation| AuthApp
    AuthApp -.->|Generation code TOTP a 6 chiffres| Browser

    Browser -->|2. Envoi du code et du secret| EP_Verify
    EP_Verify --> TOTP_Verify
    TOTP_Verify --> ReplayProtection
    ReplayProtection -->|Code valide : activation en base| DB_User
    DB_User --- SQL_Constraint

    %% Flux de connexion
    Browser -->|3. Envoi du code lors du login| EP_Challenge
    EP_Challenge --> TempToken
    TempToken --> TOTP_Verify
    TOTP_Verify -->|Challenge reussi| FinalToken
    FinalToken -->|Retourne JWT d acces complet| Browser

    %% Flux de desactivation
    Browser -->|4. Desactivation avec mot de passe| EP_Disable
    EP_Disable --> Argon2Check
    Argon2Check -->|Mot de passe valide : suppression| DB_User
```

---

### 7.3. Pipelines d'Exécution Détaillés

#### 7.3.1. Enrôlement & Activation Initiale
```mermaid
flowchart TD
    E1(["1. Utilisateur connecté sur son profil"])
    --> E2["2. Clic sur 'Activer la double authentification'"]
    --> E3["3. POST /api/2fa/setup (Authorization: Bearer JWT)"]
    --> E4["4. pyotp.random_base32() -> Clé secrète temporaire"]
    --> E5["5. Génération URI otpauth:// et image QR Code Base64"]
    --> E6["6. Réponse 200 OK avec le secret et l'image QR"]
    --> E7["7. Scan du QR Code dans l'application TOTP mobile"]
    --> E8["8. Saisie du premier code à 6 chiffres affiché sur l'application"]
    --> E9["9. POST /api/2fa/verify-setup"]
    --> E10{"Code TOTP valide ?"}

    E10 -- Non : Code invalide ou expire --> E11(["Erreur 400 Bad Request: Code TOTP invalide"])
    E10 -- Oui : Code valide --> E12["Affectation : user.a2f = secret, user.is_a2f_enabled = True"]
    --> E13[("db.commit() : Validation contrainte SQL ck_a2f")]
    --> E14(["10. Réponse 200 OK: 2FA activé avec succès"])
```

#### 7.3.2. Connexion avec Challenge 2FA (Two-Step Authentication)
```mermaid
flowchart TD
    L1(["1. Soumission du formulaire sur /api/auth/login"])
    --> L2[("Vérification du compte et du mot de passe dans PostgreSQL")]
    --> L3{"is_a2f_enabled == True ?"}

    L3 -- Non --> L4["Création immédiate de l'Access Token JWT (Session standard)"]
    --> L5(["200 OK : Connexion directe"])

    L3 -- Oui --> L6["Génération JWT temporaire : type='2fa_pending' (TTL: 5 min)"]
    --> L7(["200 OK : { requires_2fa: true, temp_token: '...' }"])
    --> L8["2. Affichage de la mire de saisie du code TOTP sur le Frontend"]
    --> L9["3. L'utilisateur consulte son application mobile TOTP"]
    --> L10["4. POST /api/2fa/validate-login { code: '123456', temp_token: '...' }"]
    --> L11["Vérification du temp_token (Signature, expiration, type='2fa_pending')"]
    --> L12[("Récupération de la clé user.a2f depuis PostgreSQL")]
    --> L13{"pyotp.TOTP(user.a2f).verify(code) ?"}

    L13 -- Code invalide --> L14(["Erreur 401 Unauthorized: Code 2FA incorrect"])
    L13 -- Code valide --> L15["Création du JWT de session complet (role, sub, permissions)"]
    --> L16(["200 OK : { access_token: '...', token_type: 'bearer' }"])
```

#### 7.3.3. Désactivation Sécurisée du 2FA
```mermaid
flowchart TD
    D1(["1. Utilisateur connecté sur ses paramètres de sécurité"])
    --> D2["2. Clic sur 'Désactiver le 2FA'"]
    --> D3["3. Saisie du mot de passe actuel du compte"]
    --> D4["4. POST /api/2fa/disable { current_password: '...' }"]
    --> D5{"Vérification mot de passe avec Argon2id ?"}

    D5 -- Invalide --> D6(["Erreur 400 Bad Request: Mot de passe incorrect"])
    D5 -- Valide --> D7["Affectation : user.a2f = None, user.is_a2f_enabled = False"]
    --> D8[("db.commit() : Validation contrainte SQL ck_a2f (Les deux sont None/False)")]
    --> D9(["200 OK: Double authentification désactivée"])
```

---

## 8. Profils Utilisateurs & Contrôle d'Accès

Le router [`users.py`](file:///Users/anis/Transcendance/backend/src/app/routers/users.py) gère la consultation et la modification des données de compte :

- **`GET /api/profile`** : Retourne les informations de l'utilisateur courant (`id`, `login`, `email`, `role`, `status`, et `student_profile` le cas échéant).
- **`PATCH /api/profile/edit`** : Permet la mise à jour sélective :
  - Modification de l'adresse email (avec contrôle d'unicité et refus des valeurs `NULL`).
  - Modification du profil étudiant (`campus`, `bio`, `phone`).
  - Blocage des comptes `staff` s'ils tentent de modifier un profil étudiant.
  - Déclenchement automatique d'un hook ML : [`hooks.on_user_updated(user)`](file:///Users/anis/Transcendance/backend/src/app/routers/users.py#L145) pour ré-encoder le profil de l'utilisateur dans l'espace vectoriel de matching d'offres.

---

## 9. Référence des Endpoints API

| Méthode | Endpoint | Auth Requise | Description | Statut Succès |
| :--- | :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register/student` | Aucune | Inscription d'un nouvel étudiant avec profil | `201 Created` |
| `POST` | `/api/auth/register/staff` | Aucune | Inscription d'un membre du personnel | `201 Created` |
| `POST` | `/api/auth/login` | Aucune | Connexion par formulaire (login/email + MDP) -> délivre JWT ou challenge 2FA | `200 OK` |
| `POST` | `/api/auth/42/login` | Aucune | Échange du code OAuth2 42 -> synchronisation profil et JWT | `200 OK` |
| `GET` | `/api/profile` | Bearer JWT | Récupération du profil complet de l'utilisateur connecté | `200 OK` |
| `PATCH` | `/api/profile/edit` | Bearer JWT | Modification des coordonnées et profil étudiant | `200 OK` |
| `PATCH` | `/api/profile/password` | Bearer JWT | Changement du mot de passe en cours de session | `200 OK` |
| `POST` | `/api/profile/forget-password` | Aucune | Demande de lien de réinitialisation par email | `200 OK` |
| `POST` | `/api/profile/reset-password` | Token JWT | Validation du nouveau mot de passe via le token reçu | `200 OK` |
| `POST` | `/api/2fa/setup` | Bearer JWT | Génération de la clé secrète Base32 et du QR Code PNG | `200 OK` |
| `POST` | `/api/2fa/verify-setup` | Bearer JWT | Validation du premier code TOTP pour activer définitivement le 2FA | `200 OK` |
| `POST` | `/api/2fa/validate-login` | Token 2FA | Résolution du challenge TOTP de connexion pour obtenir le JWT final | `200 OK` |
| `POST` | `/api/2fa/disable` | Bearer JWT | Désactivation du 2FA protégée par confirmation du mot de passe | `200 OK` |

