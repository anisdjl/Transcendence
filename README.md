*This project has been created as part of the 42 curriculum by adjelili, arouland, eprieur, hbrunet and ymoumene.*

# 42 Job Board (ft_transcendence)

[![React 19](https://img.shields.io/badge/Frontend-React%2019%20%2F%20Vite-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI%20%2F%20Python%203.13-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL%2017%20%2B%20pgvector-336791?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![HashiCorp Vault](https://img.shields.io/badge/Security-HashiCorp%20Vault-000000?logo=vault&logoColor=white)](https://www.vaultproject.io/)
[![Coraza WAF](https://img.shields.io/badge/WAF-Coraza%20%2F%20Nginx-009639?logo=nginx&logoColor=white)](https://coraza.io/)
[![Docker / Podman](https://img.shields.io/badge/Container-Podman%20%2F%20Docker-892CA0?logo=docker&logoColor=white)](https://podman.io/)

---

## Table of Contents

1. [Description](#description)
2. [Team Information](#team-information)
3. [Project Management](#project-management)
4. [Technical Stack & Justifications](#technical-stack--justifications)
5. [Modules & Point Calculation (22 Points)](#modules--point-calculation-22-points)
6. [Features List](#features-list)
7. [Database Schema](#database-schema)
8. [Individual Contributions & Challenges](#individual-contributions--challenges)
9. [Instructions & Setup](#instructions--setup)
10. [Resources & AI Usage](#resources--ai-usage)

---

## Description

**42 Job Board** is a secure, full-stack recruitment and career acceleration platform specifically built for the **42 network ecosystem**. It bridges the gap between 42 students seeking internships, apprenticeships (*alternance*), and full-time employment, and partnering enterprises looking for specialized software engineering talent.

### Core Goals
- **Personalized Job Matching**: An AI-powered vector recommendation engine (`pgvector` + `all-MiniLM-L12-v2` embeddings) that matches student skill sets, campus location preferences, and contract expectations with available job offers.
- **Enterprise-Grade Security**: A hardened multi-layer infrastructure featuring a Web Application Firewall (**Coraza WAF** with paranoia rules), **HashiCorp Vault** for dynamic PostgreSQL credentials rotation and encrypted secret storage, and **Squid Proxy** for outbound network isolation.
- **Community & Gamification**: Persistent activity tracking, daily login streaks, achievement badges (e.g., first job application, first saved offer), and real-time friend presence using secure WebSockets.
- **Data Governance & GDPR**: Complete user sovereignty with data export (JSON/CSV), account deletion with cascading cleanup, and email verification.

---

## Team Information

All five team members contributed actively as full-stack software engineers while assuming specific organizational and technical ownership:

| Name | 42 Login | Assigned Role(s) | Primary Responsibilities |
| :--- | :--- | :--- | :--- |
| **Anis DJELILI** | `adjelili` | **Project Manager (PM) & Developer** | Project planning, sprint synchronization, authentication & authorization architecture (OAuth2 42, passwords, Argon2id), 2FA TOTP system, password recovery flow, GDPR data export & deletion pipeline, persistent gamification backend engine & badges, admin back-office UI. |
| **Yanis MOUMENE** | `ymoumene` | **Tech Lead & Developer** | Relational database modeling, SQLAlchemy ORM mappings, Alembic migration strategy, Advanced Analytics Dashboard with interactive multi-chart visualizations, real-time metrics aggregation, and data export endpoints. |
| **Adrien ROULAND** | `arouland` | **Product Owner (PO) & Developer** | UX/UI design system, React 19 single-page architecture, comprehensive notification system, internationalization (i18n in French, English, and Spanish), responsive layout, and client-side route security. |
| **Hugo BRUNET** | `hbrunet` | **Developer** | Machine Learning recommendation system (`pgvector` cosine similarity embeddings, scoring hooks), real-time WebSocket connection manager & presence broadcasting, job offers CRUD endpoints, user profiles & friendship interactions. |
| **Evan PRIEUR** | `eprieur` | **Developer / Cybersecurity Specialist** | Infrastructure hardening, HashiCorp Vault setup and automated unsealing, dynamic database credentials generation, Nginx reverse proxy with Coraza WAF rules integration, Squid forward proxy, and container orchestration. |

---

## Project Management

### Work Organization & Methodology
The team implemented an **Agile / Scrum-inspired workflow** adapted for collaborative software engineering:
- **Bi-weekly Sprint Planning & Syncs**: Regular alignment meetings to define sprint deliverables, agree on cross-service API contracts, and resolve blockers.
- **API-First Design Contracts**: Pydantic schemas and TypeScript type declarations were drafted before endpoint logic to prevent frontend/backend integration mismatches.
- **Code Reviews & Branching Strategy**: Feature branches were isolated and merged via Pull Requests requiring peer review and linting/formatting validation (`ruff`, `mypy`, TypeScript checks).

### Tools Used
- **Task Tracking & Kanban**: GitHub Projects & GitHub Issues for task assignment, bug tracking, and release milestone management.
- **Communication Channels**: Dedicated **Discord** workspace with categorized technical channels (`#backend`, `#frontend`, `#devops`, `#general`) for daily discussions, audio stand-ups, and live pair-programming sessions.
- **Documentation**: Markdown guides and architecture documentation maintained directly inside the repository.

---

## Technical Stack & Justifications

### 1. Frontend
- **React 19**: Modern UI library utilizing concurrent features, functional components, hooks, and clean state distribution.
- **Vite 8**: Ultra-fast build tool providing instant Hot Module Replacement (HMR) and optimized production bundles.
- **Tailwind CSS 4**: Utility-first CSS framework enabling a cohesive, accessible design system supporting both Light and Dark modes.
- **Recharts**: Modular SVG charting library for interactive analytics (Line, Bar, and Pie charts).
- **i18next / react-i18next**: Robust internationalization framework for runtime language switching across French, English, and Spanish.
- **Lucide Icons**: Consistent, lightweight vector iconography.

### 2. Backend
- **FastAPI (Python 3.13 / uv)**: High-performance, asynchronous REST framework with automatic OpenAPI documentation, dependency injection, and native type hinting.
- **Pydantic v2**: High-speed data parsing and validation ensuring strict schema enforcement on all incoming payloads.
- **SQLAlchemy 2.0**: Enterprise-grade Object-Relational Mapper utilizing the latest `Mapped` typing style and query constructs.
- **Alembic**: Database migration environment for deterministic, version-controlled schema evolution.
- **PyOTP & QRCode**: RFC 6238-compliant Time-Based One-Time Password (TOTP) generation and validation.
- **Argon2id (via passlib)**: State-of-the-art password hashing resistant to GPU-based brute-force attacks.
- **PyJWT**: Secure JSON Web Token handling with strict expiry and HTTP-only cookie delivery.

### 3. Database & Machine Learning
- **PostgreSQL 17**: Robust, ACID-compliant relational database engine.
- **pgvector**: Open-source PostgreSQL extension for vector similarity search, enabling cosine distance calculations directly within SQL queries.
- **Sentence-Transformers (`all-MiniLM-L12-v2`)**: Compact 384-dimensional embedding model generating semantic representations of student profiles and job offers.

### 4. Infrastructure, DevOps & Security
- **Podman / Docker Compose**: Containerized multi-service architecture guaranteeing identical runtime environments.
- **HashiCorp Vault**: Centralized secrets vault providing dynamic database credentials rotation, transit encryption, and TLS management.
- **Nginx with Coraza WAF**: Hardened reverse proxy implementing the Coraza Web Application Firewall with paranoia level 1 inspection against OWASP Top 10 exploits.
- **Squid Proxy**: Forward proxy restricting and auditing external egress traffic.

---

## Modules & Point Calculation (22 Points)

The project exceeds the curriculum requirements by implementing **7 Major Modules (14 points)** and **8 Minor Modules (8 points)**, achieving a total of **22 points**.

### Summary Matrix

| # | Type | Module Name | Pts | Primary Owner |
| :-: | :---: | :--- | :-: | :--- |
| **1** | **Major** | Use a Framework for both Frontend and Backend | **2** | Adrien ROULAND & Hugo BRUNET |
| **2** | **Major** | Real-Time Features using WebSockets | **2** | Hugo BRUNET |
| **3** | **Major** | Standard User Management & Authentication | **2** | Hugo BRUNET & Anis DJELILI |
| **4** | **Major** | Advanced Permissions & Role Management | **2** | Anis DJELILI |
| **5** | **Major** | Machine Learning Recommendation System | **2** | Hugo BRUNET |
| **6** | **Major** | Hardened WAF (Coraza/ModSecurity) + HashiCorp Vault | **2** | Evan PRIEUR |
| **7** | **Major** | Advanced Analytics Dashboard with Data Visualization | **2** | Yanis MOUMENE |
| **8** | **Minor** | Use an ORM for the Database | **1** | Yanis MOUMENE |
| **9** | **Minor** | Complete Notification System for CRUD Actions | **1** | Adrien ROULAND |
| **10** | **Minor** | Advanced Search with Filters, Sorting, and Pagination | **1** | Adrien ROULAND |
| **11** | **Minor** | Multi-Language Support (i18n with 3 Languages) | **1** | Adrien ROULAND |
| **12** | **Minor** | Remote Authentication with OAuth 2.0 (42 Intra API) | **1** | Anis DJELILI |
| **13** | **Minor** | Complete Two-Factor Authentication (2FA / TOTP) | **1** | Anis DJELILI |
| **14** | **Minor** | Gamification System (Badges, Daily Streaks, XP) | **1** | Anis DJELILI |
| **15** | **Minor** | GDPR Compliance Features (Data Export, Deletion, Emails) | **1** | Anis DJELILI |
| **Total** | | **7 Major Modules + 8 Minor Modules** | **22** | **Full Team** |

---

### Detailed Module Implementation

#### 1. Major: Web Framework for Frontend and Backend (2 pts)
- **Implementation**: The frontend is built on **React 19** with Vite, React Router, and Tailwind CSS. The backend uses **FastAPI (Python 3.13)** with Uvicorn. Both leverage strictly typed data contracts (TypeScript interfaces on the client, Pydantic v2 schemas on the server).
- **Owners**: Adrien ROULAND & Hugo BRUNET.

#### 2. Major: Real-Time Features via WebSockets (2 pts)
- **Implementation**: Built with FastAPI's `WebSocket` endpoints and an in-memory connection manager (`manager` in `presence.py`). Manages bi-directional heartbeat pings (`ping`/`pong`), broadcasts online/offline state changes to mutual friends in real time, and delivers instant connection snapshots.
- **Owner**: Hugo BRUNET.

#### 3. Major: Standard User Management & Authentication (2 pts)
- **Implementation**: Full account lifecycle supporting student and staff roles. Profiles feature editable bios, phone numbers, CV attachment, campus affiliation, and avatar image uploads (supporting 42 Intra sync with default initials fallback). Includes a friendship system allowing students to send, accept, and reject connection requests.
- **Owners**: Hugo BRUNET & Anis DJELILI.

#### 4. Major: Advanced Permissions & Role Management (2 pts)
- **Implementation**: Hierarchical Role-Based Access Control (**RBAC**) dividing access between `student`, `staff`, and `admin`. Admin users can create staff credentials, monitor offer submissions, and inspect platform activity. Dedicated dependencies (`get_current_user`, `get_current_admin_staff_user`) guard sensitive API routes.
- **Owner**: Anis DJELILI.

#### 5. Major: Recommendation System using Machine Learning (2 pts)
- **Implementation**: Content-based recommendation engine utilizing the `all-MiniLM-L12-v2` transformer model. Generates 384-dimensional dense vectors for both student profiles (skills, roles, bio) and job offers. Utilizes **PostgreSQL `pgvector`** for ultra-fast cosine similarity lookups, dynamically updated by user interaction scoring (clicks, 10s views, saves, applications).
- **Owner**: Hugo BRUNET.

#### 6. Major: Hardened WAF + HashiCorp Vault for Secrets (2 pts)
- **Implementation**: Production-ready security perimeter. **Nginx** is integrated with the **Coraza WAF** engine enforcing strict Paranoia Level 1 rules against SQLi, XSS, and HTTP protocol violations. **HashiCorp Vault** manages environment secrets, TLS certificates, and issues short-lived, dynamically rotated PostgreSQL credentials to the backend.
- **Owner**: Evan PRIEUR.

#### 7. Major: Advanced Analytics Dashboard (2 pts)
- **Implementation**: Comprehensive data intelligence center for staff and administrators. Features interactive charts (Line charts for daily active users, Bar charts for applications, Pie charts for contract breakdowns) rendered via Recharts. Includes custom date-range pickers and one-click data exports (CSV and JSON).
- **Owner**: Yanis MOUMENE.

#### 8. Minor: Object-Relational Mapping (ORM) (1 pt)
- **Implementation**: **SQLAlchemy 2.0** ORM manages all database interactions with strictly typed models, declarative mappings, composite foreign keys, and cascading relationships. Migration tracking is fully automated using **Alembic**.
- **Owner**: Yanis MOUMENE.

#### 9. Minor: Complete Notification System (1 pt)
- **Implementation**: User-facing visual feedback alerts on all CRUD operations (offer publication, profile updates, CV uploads, password changes, bookmarking, friend requests). Includes non-blocking toast notifications and contextual status indicators.
- **Owner**: Adrien ROULAND.

#### 10. Minor: Advanced Search & Filtering (1 pt)
- **Implementation**: Multi-criteria search engine on job offers supporting full-text keyword search, contract type filters (CDI, CDD, Stage, Alternance), remote working level toggles (On-site, Hybrid, Full remote), location/department selection, and server-side pagination with ordering.
- **Owner**: Adrien ROULAND.

#### 11. Minor: Multi-Language Support (i18n) (1 pt)
- **Implementation**: Full internationalization using `react-i18next`. All client-side text, forms, errors, and badges are translated across **3 languages: French (FR), English (EN), and Spanish (ES)**, with an accessible navbar language switcher and local storage persistence.
- **Owner**: Adrien ROULAND.

#### 12. Minor: Remote Authentication with OAuth 2.0 (1 pt)
- **Implementation**: Native integration with the **42 Intra API OAuth 2.0** protocol. Handles authorization code exchanges, user profile synchronization (login, email, campus, cursus level), and profile photo retrieval.
- **Owner**: Anis DJELILI.

#### 13. Minor: Two-Factor Authentication (2FA) (1 pt)
- **Implementation**: TOTP-based 2FA compliant with Google Authenticator and FreeOTP. Features dynamic QR code generation (`/api/2fa/setup`), verification challenge on login with temporary scoped tokens (`2fa_pending`), and password-verified deactivation.
- **Owner**: Anis DJELILI.

#### 14. Minor: Gamification System (1 pt)
- **Implementation**: Persistent student gamification engine tracking:
  - **Daily Streaks**: Consecutive login monitoring with streak tracking (`update_daily_presence`).
  - **Experience Points (XP)**: Daily login (+20 XP), offer application (+50 XP), offer bookmarking (+10 XP).
  - **Achievements & Badges**: Persistent `StudentBadge` awards for milestones like `FIRST_APPLY` and `FIRST_SAVE`, visualized in the user profile using theme-aware SVGs (light & dark mode).
- **Owner**: Anis DJELILI.

#### 15. Minor: GDPR Compliance Features (1 pt)
- **Implementation**: Dedicated RGPD router allowing students to download an exhaustive machine-readable export of all their personal data (`/api/gdpr/export`), trigger account deletion with cascade cleanup (`/api/gdpr/delete`), and automated email confirmation notifications.
- **Owner**: Anis DJELILI.

---

## Features List

### Authentication & Account Security
- [x] Standard email/login registration and login with Argon2id password hashing (`adjelili`)
- [x] 42 Intra API OAuth 2.0 single sign-on (`adjelili`)
- [x] Two-Factor Authentication (2FA) setup with QR code, validation, and login challenge (`adjelili`)
- [x] Password recovery workflow via secure email reset tokens (`adjelili`)
- [x] Session management via secure, SameSite, HTTP-only JWT cookies (`adjelili`)

### Student Profiles & Social Networking
- [x] Detailed student profiles: bio, campus, phone, skills, education, work experience, desired roles (`hbrunet`, `arouland`)
- [x] CV file upload, download, and replacement (`arouland`)
- [x] Custom avatar upload with fallback to 42 profile picture or generated initials (`hbrunet`)
- [x] Real-time friendship system with connection requests and mutual friend listings (`hbrunet`)
- [x] WebSocket live status indicator (online / offline) for friends (`hbrunet`)

### Job Offers & Machine Learning Matching
- [x] Job offers creation, editing, closing, and administrative approval workflow (`hbrunet`, `adjelili`)
- [x] Multi-criteria search with real-time filtering, keyword search, remote tags, and sorting (`arouland`)
- [x] Content-based vector recommendation engine powered by `pgvector` (`hbrunet`)
- [x] Dynamic student interaction tracking: clicks, 10s views, bookmarks, site visits, and applications (`hbrunet`, `adjelili`)

### Gamification & Community
- [x] XP reward mechanics for daily engagement, bookmarks, and applications (`adjelili`)
- [x] Milestone badge unlock system with persistent database records (`adjelili`)
- [x] Theme-aware badge presentation in the user profile supporting dark mode (`adjelili`)
- [x] Daily login streak counter with automatic consecutive day calculation (`adjelili`)

### Analytics & Administration
- [x] Advanced interactive analytics dashboard for staff and administrators (`ymoumene`)
- [x] Real-time visual charts: user registration growth, application trends, and contract breakdowns (`ymoumene`)
- [x] Data export utilities in CSV and JSON formats (`ymoumene`)
- [x] Admin interface for staff account provisioning and enterprise management (`adjelili`, `arouland`)

### Data Privacy (GDPR) & System Hardening
- [x] Self-service personal data export archive in JSON/CSV format (`adjelili`)
- [x] Account deletion request with confirmation and cascading removal (`adjelili`)
- [x] Coraza WAF integration for continuous HTTP traffic inspection (`eprieur`)
- [x] HashiCorp Vault dynamic credentials rotation and secret leasing (`eprieur`)
- [x] Outbound egress traffic filtering via Squid Forward Proxy (`eprieur`)

---

## Database Schema

The database runs on **PostgreSQL 17** with the **`pgvector`** extension, mapped through **SQLAlchemy 2.0**.

```mermaid
erDiagram
    USER ||--o| STUDENT_PROFILE : "has"
    USER {
        bigint id PK
        varchar login UK
        varchar email UK
        varchar password_hash
        varchar role
        boolean is_a2f_enabled
        varchar a2f
        varchar profile_picture_url
        timestamp created_at
        timestamp updated_at
    }

    STUDENT_PROFILE ||--o| STUDENT_GAMIFICATION : "owns"
    STUDENT_PROFILE ||--o{ STUDENT_BADGE : "earns"
    STUDENT_PROFILE ||--o{ STUDENT_OFFER_INTERACTION : "interacts"
    STUDENT_PROFILE ||--o{ STUDENT_SKILL : "has"
    STUDENT_PROFILE ||--o{ FRIENDSHIP : "participates"
    STUDENT_PROFILE {
        bigint id PK
        bigint user_id FK
        varchar first_name
        varchar last_name
        varchar phone
        text bio
        numeric level
        varchar campus
        varchar cv_file
        vector embedding_384
    }

    STUDENT_GAMIFICATION {
        bigint student_id PK, FK
        int xp
        int level
        int current_streak
        int longest_streak
        date last_activity
    }

    STUDENT_BADGE {
        bigint id PK
        bigint student_id FK
        varchar badge_code
        timestamp earned_at
    }

    JOB_OFFER ||--o{ STUDENT_OFFER_INTERACTION : "receives"
    JOB_OFFER }o--|| COMPANY : "posted_by"
    JOB_OFFER {
        bigint id PK
        bigint company_id FK
        varchar title
        text description
        int salary_min
        int salary_max
        int remote_level
        vector embedding_384
        timestamp created_at
        timestamp expires_at
    }

    STUDENT_OFFER_INTERACTION {
        bigint student_id PK, FK
        bigint job_offer_id PK, FK
        float score
        timestamp clicked_at
        timestamp viewed_10s_at
        timestamp saved_at
        timestamp applied_at
        timestamp masked_at
        timestamp updated_at
    }

    COMPANY {
        bigint id PK
        varchar name UK
        text description
        varchar website
        varchar logo_url
    }

    SKILL ||--o{ STUDENT_SKILL : "referenced"
    SKILL ||--o{ JOB_SKILL : "required"
    SKILL {
        bigint id PK
        varchar name UK
        varchar slug UK
    }

    FRIENDSHIP {
        bigint sender_id PK, FK
        bigint receiver_id PK, FK
        varchar status
        timestamp created_at
    }
```

---

## Individual Contributions & Challenges

### 1. Anis DJELILI (`adjelili`) — Project Manager & Developer
- **Contributions**: Architected the entire authentication and session layer (Argon2id, JWT cookies, 42 OAuth 2.0 callback). Implemented the end-to-end 2FA system using PyOTP and QR code generation. Built the password reset mechanism with SMTP email tokens. Authored the GDPR router (data exports, cascading deletions, confirmation emails). Implemented the gamification engine (persistent DB models, daily streaks, XP rules, badge unlock handlers, and profile UI integration). Developed front-office admin views (`CreateAdmin.tsx`, `CreateOffer.tsx`).
- **Challenges & Solutions**: Designing an airtight gamification interaction hook that prevents duplicate XP exploits on repeated PATCH requests required implementing atomic state transitions (`was_applied`, `was_saved`) and transactional locks (`with_for_update`) to eliminate race conditions.

### 2. Yanis MOUMENE (`ymoumene`) — Tech Lead & Developer
- **Contributions**: Designed the complete relational schema and SQLAlchemy model hierarchy across 20+ tables. Implemented Alembic migrations for continuous database evolution. Built the Advanced Analytics Dashboard backend and frontend, creating aggregated queries for real-time statistical metrics and integrating Recharts visualizations.
- **Challenges & Solutions**: Aggregating time-series data efficiently across user actions without degrading database performance was solved by writing optimized SQL grouping queries and indexing composite foreign keys.

### 3. Hugo BRUNET (`hbrunet`) — Developer
- **Contributions**: Implemented the Machine Learning recommendation system by integrating `SentenceTransformers` and `pgvector` for 384-dimensional cosine distance matching. Created the real-time WebSocket connection manager handling live friend presence and heartbeat signals. Built the job offer endpoints and student friendship logic.
- **Challenges & Solutions**: Managing vector updates in real-time without blocking FastAPI’s event loop was overcome by executing CPU-intensive embedding generation in thread pools and storing pre-computed vectors directly in PostgreSQL.

### 4. Adrien ROULAND (`arouland`) — Product Owner & Developer
- **Contributions**: Built the single-page application using React 19, Vite, and Tailwind CSS. Implemented multi-language internationalization (French, English, Spanish) with dynamic language switching. Created the CRUD notification system and responsive UI layouts for offer browsing, saved jobs, and profile management.
- **Challenges & Solutions**: Ensuring seamless theme synchronization (Light and Dark modes) across custom SVG badge assets and dynamic UI components was solved by developing an adaptive CSS-pair component (`ThemeIcon`) triggered by root data attributes.

### 5. Evan PRIEUR (`eprieur`) — Developer / Cybersecurity Specialist
- **Contributions**: Designed and deployed the perimeter security architecture. Configured Nginx with the Coraza WAF engine under strict Paranoia Level 1 rules. Deployed HashiCorp Vault with an automated unsealing script, dynamic database credentials leasing, and TLS encryption. Integrated the Squid forward proxy for egress traffic containment.
- **Challenges & Solutions**: Orchestrating HashiCorp Vault’s lifecycle within container startup dependencies was solved by crafting a dedicated unsealing shell script (`unseal.sh`) that initializes keys, unseals the vault, and dynamically injects rotated PostgreSQL credentials into FastAPI.

### Shared Team Challenge
> **The Ultimate Challenge**: Coordinating five independent developers across disparate specialized modules (Machine Learning, Cybersecurity, Real-time WebSockets, Analytics, Authentication). The primary challenge was aligning on strictly typed API contracts, harmonizing database migrations, preventing regressions, and orchestrating smooth service-to-service communication. This was overcome through rigorous API schema definitions, modular service boundaries, and frequent integration testing.

---

## Instructions & Setup

### Prerequisites
Ensure your host machine has the following tools installed:
- **Podman** (recommended) or **Docker** (version 24.0+)
- **Docker Compose** or **Podman Compose**
- **OpenSSL** (for secrets and TLS certificate generation)
- **Make**
- Active **systemd socket** (if using Podman on Linux): `systemctl --user start podman.socket`

---

### Step-by-Step Installation

#### 1. Clone the Repository
```bash
git clone <repository-url> transcendance
cd transcendance
```

#### 2. Initialize Environment & Secrets
Create the `.env` file and generate the required cryptographically secure secrets:

```bash
# Copy example configuration
cp .env.example .env

# Create secrets directory
mkdir -p secrets

# Setup SMTP credentials template
cp smtp.env.example secrets/smtp.env
chmod 644 secrets/smtp.env

# Generate secure random secrets
openssl rand -hex 32 > secrets/postgres_password.txt
chmod 644 secrets/postgres_password.txt

openssl rand -hex 32 > secrets/vault_token.txt
chmod 644 secrets/vault_token.txt

openssl rand -hex 32 > secrets/vault_admin.txt
chmod 644 secrets/vault_admin.txt

openssl rand -hex 32 > secrets/init_role_id.txt
chmod 644 secrets/init_role_id.txt
```

> **Note**: Update `.env` and `secrets/smtp.env` with your actual OAuth2 42 API keys (`UID_API_42`, `SECRETS_KEY_42`) and SMTP email credentials if live email verification is desired.

#### 3. Build & Launch Containers
Run the automated Makefile target to generate TLS certificates, start services, and run the automated Vault unseal procedure:

```bash
make
```

The Makefile will automatically:
1. Generate internal TLS certificates (`hashicorp/tls_cert.sh`, `nginx/tools/secrets.sh`).
2. Trigger the automated Vault unsealing script (`unseal.sh`).
3. Build and launch all container services in detached mode (`podman compose up --build -d`).

#### 4. Access the Application
Once the containers are running, navigate to:
- **Application URL**: [https://localhost:2443](https://localhost:2443)
- **Adminer (Database UI)**: Available via internal proxy if configured.

*(Accept the self-signed TLS development certificate in your browser).*

---

### Useful Management Commands

| Command | Description |
| :--- | :--- |
| `make` | Build, initialize secrets, unseal Vault, and start all services |
| `make logs` | Follow live container logs across all microservices |
| `make down` | Stop and remove running containers |
| `make re` | Restart and rebuild all services (resolves IP/network changes) |
| `make clean` | Remove all Python build and test caches (`__pycache__`, `.pytest_cache`) |
| `make fclean` | Complete teardown including container volumes (`--volumes --remove-orphans`) |
| `make reset` | Deep wipe and clean rebuild from scratch (`fclean` + `make`) |
| `make test` | Run backend test suite inside an isolated in-memory test database |

---

## Resources & AI Usage

### Documentation & References
- **FastAPI Documentation**: [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/)
- **React 19 Documentation**: [https://react.dev/](https://react.dev/)
- **PostgreSQL pgvector Extension**: [https://github.com/pgvector/pgvector](https://github.com/pgvector/pgvector)
- **HashiCorp Vault Documentation**: [https://developer.hashicorp.com/vault](https://developer.hashicorp.com/vault)
- **OWASP Coraza Web Application Firewall**: [https://coraza.io/](https://coraza.io/)
- **RFC 6238 (TOTP Specification)**: [https://datatracker.ietf.org/doc/html/rfc6238](https://datatracker.ietf.org/doc/html/rfc6238)
- **Sentence-Transformers Documentation**: [https://www.sbert.net/](https://www.sbert.net/)
- **General Data Protection Regulation (GDPR / RGPD)**: [https://gdpr.eu/](https://gdpr.eu/)

### Description of AI Usage
In accordance with 42 curriculum standards, artificial intelligence tools (**Claude**, **Codex**, and **Google Antigravity**) were utilized during development under strict human oversight:
- **Unit & Integration Testing**: Accelerating the drafting of pytest fixtures, edge-case test suites (concurrent requests, interaction state transitions, 2FA challenge flows), and mock objects.
- **Boilerplate & Schema Generation**: Assisting with initial TypeScript interface generation mirroring backend Pydantic models to ensure frontend/backend contract fidelity.
- **Concept Comprehension**: Deepening understanding of advanced web topics, including pgvector cosine similarity index optimization, TOTP window tolerance algorithms, and Coraza WAF rule profiling.
- **Debugging & Code Optimization**: Analyzing complex error traces during Vault unseal scripts, verifying regular expressions for input sanitization, and hunting race conditions in asynchronous database sessions.
- **Strict Boundaries**: All core architectural designs, database schemas, security flows, business algorithms, and frontend layouts were conceived, implemented, validated, and verified directly by the team members.
