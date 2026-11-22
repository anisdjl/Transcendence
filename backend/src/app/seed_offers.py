"""
Script de seed pour peupler la base de données avec des offres d'emploi fictives réalistes,
ainsi que les types de contrats, niveaux d'expérience, rôles et compétences associés.
"""

from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from typing import Any

from fastapi import FastAPI
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import session_local
from app.models.company import Company, JobRole
from app.models.experience import Experience
from app.models.job import ContractType, JobOffer
from app.models.location import Location
from app.models.skill import JobSkill, Skill
from app.reco.hooks import create_offer_embedding


# ---------------------------------------------------------------------------
# 1. Données de référence
# ---------------------------------------------------------------------------

CONTRACT_TYPES = [
    "Stage",
    "Alternance",
    "CDI",
    "CDD",
    "Freelance",
]

EXPERIENCES = [
    {"name": "Stage / Débutant (0-1 an)", "min_years": 0, "max_years": 1},
    {"name": "Junior (1-3 ans)", "min_years": 1, "max_years": 3},
    {"name": "Intermédiaire (3-5 ans)", "min_years": 3, "max_years": 5},
    {"name": "Senior (5-8 ans)", "min_years": 5, "max_years": 8},
    {"name": "Lead / Expert (8+ ans)", "min_years": 8, "max_years": 15},
]

JOB_ROLES = [
    {"code": "backend-developer", "name": "Développement backend"},
    {"code": "frontend-developer", "name": "Développement frontend"},
    {"code": "fullstack-developer", "name": "Développement fullstack"},
    {"code": "devops-engineer", "name": "Ingénierie DevOps & Cloud"},
    {"code": "data-scientist", "name": "Data Science & IA"},
    {"code": "data-engineer", "name": "Data Engineering"},
    {"code": "cybersecurity-analyst", "name": "Cybersécurité"},
    {"code": "mobile-developer", "name": "Développement mobile"},
    {"code": "qa-engineer", "name": "Assurance qualité & Test"},
    {"code": "product-manager", "name": "Product Management"},
    {"code": "marketing-specialist", "name": "Marketing"},
    {"code": "communication-officer", "name": "Communication"},
    {"code": "sales-representative", "name": "Commercial & Business Development"},
    {"code": "carpenter", "name": "Menuiserie & Agencement"},
    {"code": "hr-specialist", "name": "Ressources humaines"},
    {"code": "finance-accountant", "name": "Finance & Comptabilité"},
    {"code": "supply-chain", "name": "Logistique & Supply Chain"},
    {"code": "ux-designer", "name": "Design UX/UI"},
]

SKILLS = [
    {"name": "Python", "slug": "python"},
    {"name": "TypeScript", "slug": "typescript"},
    {"name": "JavaScript", "slug": "javascript"},
    {"name": "React", "slug": "react"},
    {"name": "Vue.js", "slug": "vuejs"},
    {"name": "Next.js", "slug": "nextjs"},
    {"name": "Node.js", "slug": "nodejs"},
    {"name": "FastAPI", "slug": "fastapi"},
    {"name": "Django", "slug": "django"},
    {"name": "C++", "slug": "cpp"},
    {"name": "C", "slug": "c"},
    {"name": "Rust", "slug": "rust"},
    {"name": "Go", "slug": "go"},
    {"name": "Java", "slug": "java"},
    {"name": "Spring Boot", "slug": "spring-boot"},
    {"name": "Docker", "slug": "docker"},
    {"name": "Kubernetes", "slug": "kubernetes"},
    {"name": "PostgreSQL", "slug": "postgresql"},
    {"name": "Redis", "slug": "redis"},
    {"name": "Linux", "slug": "linux"},
    {"name": "Git", "slug": "git"},
    {"name": "CI/CD", "slug": "cicd"},
    {"name": "AWS", "slug": "aws"},
    {"name": "GCP", "slug": "gcp"},
    {"name": "Terraform", "slug": "terraform"},
    {"name": "PyTorch", "slug": "pytorch"},
    {"name": "Machine Learning", "slug": "machine-learning"},
    {"name": "NLP", "slug": "nlp"},
    {"name": "GraphQL", "slug": "graphql"},
    {"name": "Tailwind CSS", "slug": "tailwind-css"},
    {"name": "Cybersécurité", "slug": "cybersecurite"},
    {"name": "Swift", "slug": "swift"},
    {"name": "Flutter", "slug": "flutter"},
    {"name": "SQL", "slug": "sql"},
    {"name": "PHP", "slug": "php"},
    {"name": "Symfony", "slug": "symfony"},
    {"name": "Apache Spark", "slug": "apache-spark"},
    {"name": "C#", "slug": "csharp"},
    {"name": "Unity", "slug": "unity"},
    # Marketing & communication
    {"name": "SEO", "slug": "seo"},
    {"name": "SEA / Google Ads", "slug": "sea-google-ads"},
    {"name": "Google Analytics", "slug": "google-analytics"},
    {"name": "Marketing digital", "slug": "marketing-digital"},
    {"name": "Réseaux sociaux", "slug": "reseaux-sociaux"},
    {"name": "Content marketing", "slug": "content-marketing"},
    {"name": "Emailing", "slug": "emailing"},
    {"name": "Relations presse", "slug": "relations-presse"},
    {"name": "Rédaction", "slug": "redaction"},
    {"name": "Adobe Creative Suite", "slug": "adobe-creative-suite"},
    {"name": "Figma", "slug": "figma"},
    {"name": "Événementiel", "slug": "evenementiel"},
    {"name": "Gestion de projet", "slug": "gestion-de-projet"},
    # Commercial
    {"name": "CRM", "slug": "crm"},
    {"name": "HubSpot", "slug": "hubspot"},
    {"name": "Salesforce", "slug": "salesforce"},
    {"name": "Prospection commerciale", "slug": "prospection-commerciale"},
    {"name": "Négociation", "slug": "negociation"},
    {"name": "Gestion grands comptes", "slug": "gestion-grands-comptes"},
    {"name": "Anglais professionnel", "slug": "anglais-professionnel"},
    {"name": "Permis B", "slug": "permis-b"},
    # Menuiserie
    {"name": "Lecture de plans", "slug": "lecture-de-plans"},
    {"name": "Usinage bois", "slug": "usinage-bois"},
    {"name": "Machines CNC", "slug": "machines-cnc"},
    {"name": "Pose et agencement", "slug": "pose-et-agencement"},
    {"name": "AutoCAD", "slug": "autocad"},
    {"name": "Finition bois", "slug": "finition-bois"},
    # RH, finance, logistique, design
    {"name": "Recrutement", "slug": "recrutement"},
    {"name": "SIRH", "slug": "sirh"},
    {"name": "Droit social", "slug": "droit-social"},
    {"name": "Paie", "slug": "paie"},
    {"name": "Comptabilité", "slug": "comptabilite"},
    {"name": "Excel", "slug": "excel"},
    {"name": "Contrôle de gestion", "slug": "controle-de-gestion"},
    {"name": "SAP", "slug": "sap"},
    {"name": "Gestion de stocks", "slug": "gestion-de-stocks"},
    {"name": "WMS", "slug": "wms"},
    {"name": "UX Research", "slug": "ux-research"},
]

# ---------------------------------------------------------------------------
# 2. Liste des offres fictives
# ---------------------------------------------------------------------------

OFFERS_SEED_DATA = [
    {
        "title": "Alternance - Développeur Backend Python / FastAPI",
        "company": "Doctolib",
        "city": "Paris",
        "contract": "Alternance",
        "role": "backend-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,  # Hybride
        "salary_min": 18000,
        "salary_max": 24000,
        "days_ago": 2,
        "skills": [
            ("Python", True),
            ("FastAPI", True),
            ("PostgreSQL", False),
            ("Docker", False),
            ("Git", False),
        ],
        "description": (
            "Au sein de notre équipe Core Services, vous participerez à l'évolution de nos microservices critiques en Python/FastAPI. "
            "Vos missions :\n"
            "- Concevoir et développer de nouvelles fonctionnalités pour la prise de rendez-vous en ligne.\n"
            "- Optimiser les requêtes SQL et la mise en cache Redis.\n"
            "- Rédiger les tests unitaires et d'intégration (Pytest).\n"
            "- Collaborer en méthodologie Agile avec les équipes Produit et Design.\n\n"
            "Profil recherché : Étudiant(e) en école d'informatique, curieux(se) et motivé(e), avec de bonnes bases en Python et bases de données relationnelles."
        ),
        "application_url": "https://careers.doctolib.fr/jobs/backend-alternance-2026",
    },
    {
        "title": "Stage - Développeur Fullstack React & Node.js",
        "company": "Qonto",
        "city": "Paris",
        "contract": "Stage",
        "role": "fullstack-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 16000,
        "salary_max": 20000,
        "days_ago": 4,
        "skills": [
            ("React", True),
            ("TypeScript", True),
            ("Node.js", True),
            ("Tailwind CSS", False),
            ("PostgreSQL", False),
        ],
        "description": (
            "Rejoignez l'équipe FinTech de Qonto pour concevoir l'interface bancaire de demain pour les PME et indépendants.\n"
            "Missions principales :\n"
            "- Développement d'interfaces réactives et modernes avec React, Next.js et TypeScript.\n"
            "- Intégration d'APIs RESTful et WebSocket en Node.js.\n"
            "- Participation aux revues de code et amélioration continue de l'expérience utilisateur.\n"
            "- Veille technologique et participation aux rituels Agile de la squad."
        ),
        "application_url": "https://jobs.qonto.com/stage-fullstack-2026",
    },
    {
        "title": "Stage Fin d'Études - Ingénieur Machine Learning / LLM",
        "company": "Mistral AI",
        "city": "Paris",
        "contract": "Stage",
        "role": "data-scientist",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 24000,
        "salary_max": 30000,
        "days_ago": 1,
        "skills": [
            ("Python", True),
            ("PyTorch", True),
            ("Machine Learning", True),
            ("NLP", True),
            ("Linux", False),
        ],
        "description": (
            "Mistral AI recrute des stagiaires passionnés par l'apprentissage profond et les modèles de langage ouverts.\n"
            "Vos responsabilités :\n"
            "- Explorer de nouvelles architectures d'attention et d'optimisation de mémoire pour l'inférence.\n"
            "- Implémenter des pipelines de fine-tuning (LoRA, DPO, RLHF) à grande échelle.\n"
            "- Contribuer aux benchmarks d'évaluation multilingues et aux outils open-source.\n\n"
            "Pré-requis : Solides compétences en mathématiques appliquées, maîtrise de Python et PyTorch."
        ),
        "application_url": "https://mistral.ai/careers/intern-ml-research",
    },
    {
        "title": "Ingénieur DevOps / SRE Junior (CDI)",
        "company": "BlaBlaCar",
        "city": "Paris",
        "contract": "CDI",
        "role": "devops-engineer",
        "experience": "Junior (1-3 ans)",
        "remote_level": 1,
        "salary_min": 44000,
        "salary_max": 52000,
        "days_ago": 5,
        "skills": [
            ("Kubernetes", True),
            ("Docker", True),
            ("Terraform", True),
            ("AWS", False),
            ("Linux", False),
            ("CI/CD", False),
        ],
        "description": (
            "L'équipe Platform Engineering de BlaBlaCar gère l'infrastructure qui supporte des millions de covoitureurs dans le monde entier.\n"
            "Missions :\n"
            "- Automatiser le déploiement de clusters Kubernetes sur le cloud.\n"
            "- Maintenir et faire évoluer les pipelines CI/CD GitLab et GitHub Actions.\n"
            "- Assurer la haute disponibilité, le monitoring (Prometheus, Grafana) et la résilience des architectures.\n"
            "- Travailler en étroite collaboration avec les équipes de développement pour évangéliser les bonnes pratiques DevOps."
        ),
        "application_url": "https://careers.blablacar.com/jobs/devops-junior",
    },
    {
        "title": "Développeur C++ / Systèmes Embarqués (Stage)",
        "company": "Airbus",
        "city": "Toulouse",
        "contract": "Stage",
        "role": "backend-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 0,  # Sur site
        "salary_min": 14000,
        "salary_max": 18000,
        "days_ago": 7,
        "skills": [
            ("C++", True),
            ("C", True),
            ("Linux", True),
            ("Git", False),
        ],
        "description": (
            "Intégré(e) au bureau d'études avionique d'Airbus à Toulouse, vous travaillerez sur le logiciel de communication bord-sol.\n"
            "Missions :\n"
            "- Implémentation de protocoles réseau temps réel en C++ moderne (C++17/20).\n"
            "- Validation sur banc d'essai et simulateurs de vol.\n"
            "- Analyse de performance, gestion bas niveau de la mémoire et respect des normes aéronautiques DO-178C.\n"
            "- Documentation technique rigoureuse."
        ),
        "application_url": "https://airbus.com/careers/avionics-cpp-intern",
    },
    {
        "title": "Alternance - Développeur Rust & Sécurité Logicielle",
        "company": "Ledger",
        "city": "Paris",
        "contract": "Alternance",
        "role": "cybersecurity-analyst",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 20000,
        "salary_max": 26000,
        "days_ago": 3,
        "skills": [
            ("Rust", True),
            ("Cybersécurité", True),
            ("C", False),
            ("Linux", False),
            ("Git", False),
        ],
        "description": (
            "Ledger est le leader mondial de la sécurité des actifs numériques.\n"
            "Au sein de notre équipe Firmware, vous participerez au développement d'applications sécurisées sur Ledger OS (BOLOS).\n"
            "- Développement d'applications de signature cryptographique en Rust.\n"
            "- Audits de sécurité de code, détection de vulnérabilités et fuzzing.\n"
            "- Intégration sur puces sécurisées (Secure Element).\n"
            "- Participation à la communauté open-source Ledger."
        ),
        "application_url": "https://ledger.com/jobs/alternance-rust-security",
    },
    {
        "title": "Développeur Frontend Vue.js / TypeScript (CDI)",
        "company": "Back Market",
        "city": "Bordeaux",
        "contract": "CDI",
        "role": "frontend-developer",
        "experience": "Junior (1-3 ans)",
        "remote_level": 1,
        "salary_min": 42000,
        "salary_max": 48000,
        "days_ago": 6,
        "skills": [
            ("Vue.js", True),
            ("TypeScript", True),
            ("JavaScript", True),
            ("Tailwind CSS", False),
            ("Git", False),
        ],
        "description": (
            "Chez Back Market, nous combattons le gaspillage électronique avec élégance !\n"
            "Vous rejoindrez une feature squad dédiée au tunnel d'achat et au paiement.\n"
            "Ce que vous ferez :\n"
            "- Construire des composants réutilisables ultra-performants sous Vue 3 et Nuxt.\n"
            "- Améliorer l'accessibilité (WCAG) et les Web Vitals de notre plateforme e-commerce.\n"
            "- Collaborer avec les Product Managers et UI/UX Designers pour concevoir des parcours d'achat fluides."
        ),
        "application_url": "https://jobs.backmarket.com/frontend-vue-bordeaux",
    },
    {
        "title": "Alternance - Data Engineer Python / Spark / Cloud",
        "company": "Deezer",
        "city": "Paris",
        "contract": "Alternance",
        "role": "data-engineer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 19000,
        "salary_max": 23000,
        "days_ago": 4,
        "skills": [
            ("Python", True),
            ("SQL", True),
            ("PostgreSQL", True),
            ("Docker", False),
            ("GCP", False),
        ],
        "description": (
            "Vous intégrerez l'équipe Data Platform de Deezer en charge de traiter les milliards de streams musicaux journaliers.\n"
            "Missions :\n"
            "- Développer et maintenir des pipelines de données batch et streaming.\n"
            "- Structurer les tables BigQuery et PostgreSQL pour les analystes et modèles de recommandation musicale.\n"
            "- Automatiser la qualité des données (Great Expectations) et la documentation des métadonnées."
        ),
        "application_url": "https://jobs.deezer.com/data-engineer-alternance",
    },
    {
        "title": "Ingénieur Cloud & Systèmes Linux (CDI)",
        "company": "OVHcloud",
        "city": "Lille",
        "contract": "CDI",
        "role": "devops-engineer",
        "experience": "Intermédiaire (3-5 ans)",
        "remote_level": 2,  # Full remote
        "salary_min": 50000,
        "salary_max": 62000,
        "days_ago": 8,
        "skills": [
            ("Linux", True),
            ("Go", True),
            ("Docker", True),
            ("Kubernetes", False),
            ("CI/CD", False),
        ],
        "description": (
            "OVHcloud recherche un(e) Ingénieur Cloud / Systèmes pour renforcer les équipes d'infrastructure bare-metal et hyperviseurs.\n"
            "- Développement d'outils d'automatisation et d'orchestration en Go et Python.\n"
            "- Administration avancée des kernels Linux et gestion réseau (BGP, SDN).\n"
            "- Résolution d'incidents complexes et monitoring distribué sur des dizaines de datacenters à l'international."
        ),
        "application_url": "https://careers.ovhcloud.com/jobs/cloud-systems-engineer",
    },
    {
        "title": "Stage - Développeur Mobile Flutter / Dart",
        "company": "Alan",
        "city": "Paris",
        "contract": "Stage",
        "role": "mobile-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 2,  # Full remote
        "salary_min": 18000,
        "salary_max": 22000,
        "days_ago": 2,
        "skills": [
            ("Flutter", True),
            ("TypeScript", False),
            ("Git", False),
        ],
        "description": (
            "Alan révolutionne l'assurance santé avec une application mobile claire, rapide et agréable.\n"
            "En tant que stagiaire développeur mobile :\n"
            "- Vous participerez à la création de nouveaux modules de téléconsultation et de prévention bien-être.\n"
            "- Vous écrirez du code Flutter soigné avec des tests automatisés rigoureux.\n"
            "- Vous contribuerez aux discussions d'architecture mobile et aux sessions de pair-programming quotidiennes."
        ),
        "application_url": "https://alan.com/careers/mobile-intern",
    },
    {
        "title": "Développeur Backend Go / Microservices (CDI)",
        "company": "Scaleway",
        "city": "Paris",
        "contract": "CDI",
        "role": "backend-developer",
        "experience": "Junior (1-3 ans)",
        "remote_level": 1,
        "salary_min": 46000,
        "salary_max": 54000,
        "days_ago": 3,
        "skills": [
            ("Go", True),
            ("PostgreSQL", True),
            ("Docker", True),
            ("Kubernetes", False),
            ("Git", False),
        ],
        "description": (
            "Scaleway conçoit l'alternative cloud européenne avec des produits innovants (Instances, Serverless, Kapsule).\n"
            "Vous développerez les API et moteurs de provisioning en Go haute performance :\n"
            "- Conception d'API gRPC et REST résilientes et fortement scalables.\n"
            "- Interaction directe avec les API hyperviseurs et bases PostgreSQL répliquées.\n"
            "- Culture de code review exigeante et déploiement continu."
        ),
        "application_url": "https://careers.scaleway.com/backend-go-engineer",
    },
    {
        "title": "Alternance - Analyste SOC & Cybersécurité",
        "company": "Thales",
        "city": "Rennes",
        "contract": "Alternance",
        "role": "cybersecurity-analyst",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 0,
        "salary_min": 17000,
        "salary_max": 22000,
        "days_ago": 9,
        "skills": [
            ("Cybersécurité", True),
            ("Linux", True),
            ("Python", False),
            ("Git", False),
        ],
        "description": (
            "Au sein du Cyber Defense Center de Thales à Rennes, vous intégrerez l'équipe de détection et réponse aux incidents.\n"
            "Missions :\n"
            "- Analyse des alertes de sécurité remontées par le SIEM / EDR.\n"
            "- Investigation numérique (forensics) et qualification des cyberattaques.\n"
            "- Développement de scripts d'automatisation Python pour l'enrichissement des alertes.\n"
            "- Participation à des exercices de simulation de crise (Red Team / Blue Team)."
        ),
        "application_url": "https://thalesgroup.com/careers/cyber-soc-alternance",
    },
    {
        "title": "Développeur Fullstack React / Django (CDI)",
        "company": "Zenika",
        "city": "Lyon",
        "contract": "CDI",
        "role": "fullstack-developer",
        "experience": "Intermédiaire (3-5 ans)",
        "remote_level": 1,
        "salary_min": 45000,
        "salary_max": 55000,
        "days_ago": 5,
        "skills": [
            ("Python", True),
            ("Django", True),
            ("React", True),
            ("TypeScript", True),
            ("Docker", False),
            ("PostgreSQL", False),
        ],
        "description": (
            "Cabinet de conseil tech à taille humaine, Zenika accompagne ses clients dans la transformation technologique.\n"
            "Vos missions en mission client & au sein de l'agence de Lyon :\n"
            "- Concevoir et développer des applications web modernes en React / Django.\n"
            "- Animer des ateliers techniques, former les équipes clientes et partager votre passion (talks, articles).\n"
            "- Participer aux open-labs et journées R&D de Zenika."
        ),
        "application_url": "https://zenika.com/careers/fullstack-lyon",
    },
    {
        "title": "Stage - Ingénieur Data Science & Traitement d'Images",
        "company": "Sanofi",
        "city": "Paris",
        "contract": "Stage",
        "role": "data-scientist",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 17000,
        "salary_max": 21000,
        "days_ago": 6,
        "skills": [
            ("Python", True),
            ("PyTorch", True),
            ("Machine Learning", True),
            ("SQL", False),
        ],
        "description": (
            "Au sein de notre centre de R&D digital en santé, vous explorerez l'application du deep learning à l'analyse d'images médicales.\n"
            "Objectifs du stage :\n"
            "- Prétraitement et augmentation de jeux de données d'imagerie cellulaire.\n"
            "- Entraînement et benchmark de réseaux convolutionnels et Vision Transformers (ViT).\n"
            "- Restitution des résultats auprès des chercheurs en biologie et publication interne."
        ),
        "application_url": "https://sanofi.com/jobs/data-science-intern",
    },
    {
        "title": "Développeur Fullstack TypeScript / Next.js (CDI)",
        "company": "Theodo",
        "city": "Paris",
        "contract": "CDI",
        "role": "fullstack-developer",
        "experience": "Junior (1-3 ans)",
        "remote_level": 1,
        "salary_min": 46000,
        "salary_max": 52000,
        "days_ago": 2,
        "skills": [
            ("TypeScript", True),
            ("Next.js", True),
            ("React", True),
            ("Node.js", True),
            ("Tailwind CSS", False),
            ("PostgreSQL", False),
        ],
        "description": (
            "Theodo bâtit des applications web et mobiles sur mesure pour des startups prestigieuses et grands groupes.\n"
            "- Développement en méthodologie Lean & Scrum avec livraisons en production hebdomadaires.\n"
            "- Architecture Serverless (AWS Lambda), Next.js et bases de données managées.\n"
            "- Programme d'accélération de carrière avec coaching technique personnalisé et formations continues."
        ),
        "application_url": "https://theodo.com/jobs/fullstack-developer",
    },
    {
        "title": "Alternance - Développeur Java / Spring Boot",
        "company": "BNP Paribas",
        "city": "Nantes",
        "contract": "Alternance",
        "role": "backend-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 16000,
        "salary_max": 21000,
        "days_ago": 8,
        "skills": [
            ("Java", True),
            ("Spring Boot", True),
            ("PostgreSQL", False),
            ("Git", False),
            ("CI/CD", False),
        ],
        "description": (
            "Rejoignez les équipes IT de BNP Paribas à Nantes pour maintenir et faire évoluer les services d'authentification bancaire.\n"
            "- Développement d'API sécurisées sous Spring Boot 3 et Java 21.\n"
            "- Écriture de tests d'intégration avec Testcontainers et JUnit 5.\n"
            "- Prise en main des problématiques de haute sécurité, conformité RGPD et résilience financière."
        ),
        "application_url": "https://group.bnpparibas/emploi/alternance-java-nantes",
    },
    {
        "title": "Software Engineer Frontend - Design System (CDI)",
        "company": "Spotify",
        "city": "Paris",
        "contract": "CDI",
        "role": "frontend-developer",
        "experience": "Intermédiaire (3-5 ans)",
        "remote_level": 2,  # Full remote
        "salary_min": 65000,
        "salary_max": 80000,
        "days_ago": 1,
        "skills": [
            ("TypeScript", True),
            ("React", True),
            ("Tailwind CSS", False),
            ("GraphQL", False),
            ("Git", False),
        ],
        "description": (
            "Spotify cherche un développeur Frontend chevronné pour façonner notre Design System cross-platform (Web & Desktop).\n"
            "- Conception de composants accessibles, fluides et esthétiques utilisés par des centaines d'ingénieurs.\n"
            "- Optimisation des animations et rendu WebGL/Canvas pour l'expérience audio interactive.\n"
            "- Travail quotidien avec les designers produits à Stockholm, New York et Paris."
        ),
        "application_url": "https://lifeatspotify.com/jobs/frontend-design-system",
    },
    {
        "title": "Alternance - Administrateur Systèmes & Réseaux Linux",
        "company": "Octo Technology",
        "city": "Paris",
        "contract": "Alternance",
        "role": "devops-engineer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 18000,
        "salary_max": 23000,
        "days_ago": 4,
        "skills": [
            ("Linux", True),
            ("Docker", True),
            ("Python", False),
            ("Git", False),
            ("CI/CD", False),
        ],
        "description": (
            "OCTO Technology (groupe Accenture) recherche un(e) alternant(e) passionné(e) par l'open-source et l'infrastructure.\n"
            "- Automatisation de serveurs Linux (Debian / Ubuntu / Rocky Linux).\n"
            "- Configuration des services réseaux internes (DNS, VPN, reverse proxies Nginx).\n"
            "- Accompagnement des consultants sur les environnements de démo et d'expérimentation."
        ),
        "application_url": "https://octo.com/recrutement/alternance-sysadmin",
    },
    {
        "title": "Stage - Développeur iOS Swift / SwiftUI",
        "company": "Deezer",
        "city": "Paris",
        "contract": "Stage",
        "role": "mobile-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 16000,
        "salary_max": 20000,
        "days_ago": 3,
        "skills": [
            ("Swift", True),
            ("Git", False),
            ("CI/CD", False),
        ],
        "description": (
            "Participez à la refonte du lecteur musical de l'application Deezer iOS utilisée par des millions d'abonnés !\n"
            "- Développement d'interfaces natives en SwiftUI et Combine.\n"
            "- Travail sur la synchronisation hors-ligne et la lecture audio haute fidélité (FLAC).\n"
            "- Implication dans le process de beta-testing TestFlight et release management."
        ),
        "application_url": "https://jobs.deezer.com/stage-ios-swift",
    },
    {
        "title": "Développeur Backend Python / Microservices (CDI)",
        "company": "Swile",
        "city": "Montpellier",
        "contract": "CDI",
        "role": "backend-developer",
        "experience": "Junior (1-3 ans)",
        "remote_level": 1,
        "salary_min": 42000,
        "salary_max": 49000,
        "days_ago": 5,
        "skills": [
            ("Python", True),
            ("FastAPI", True),
            ("Docker", True),
            ("PostgreSQL", False),
            ("Redis", False),
        ],
        "description": (
            "Swile regroupe tous les avantages salariés (titres-resto, mobilité, cadeaux) sur une carte unique et une super-app.\n"
            "- Conception d'architectures orientées événements (Kafka, microservices FastAPI).\n"
            "- Gestion des flux financiers en temps réel et réconciliation bancaire.\n"
            "- Environnement stimulant au soleil de Montpellier avec politiques de télétravail flexibles."
        ),
        "application_url": "https://swile.co/fr-FR/careers/backend-python-montpellier",
    },
    {
        "title": "Alternance - Assistant Product Manager Tech",
        "company": "Spendesk",
        "city": "Paris",
        "contract": "Alternance",
        "role": "product-manager",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 18000,
        "salary_max": 22000,
        "days_ago": 6,
        "skills": [
            ("Git", False),
            ("SQL", False),
        ],
        "description": (
            "Spendesk simplifie la gestion des dépenses d'entreprise pour les directions financières européennes.\n"
            "Aux côtés d'un Senior Product Manager :\n"
            "- Rédaction des user stories et spécifications fonctionnelles détaillées.\n"
            "- Analyse des retours clients et animation des sessions de discovery utilisateur.\n"
            "- Suivi des KPIs d'adoption produit et priorisation du backlog sprint par sprint."
        ),
        "application_url": "https://spendesk.com/careers/alternance-product-manager",
    },
    {
        "title": "QA Automation Engineer Python / Playwright (CDI)",
        "company": "PayFit",
        "city": "Paris",
        "contract": "CDI",
        "role": "qa-engineer",
        "experience": "Junior (1-3 ans)",
        "remote_level": 2,  # Full remote
        "salary_min": 43000,
        "salary_max": 50000,
        "days_ago": 7,
        "skills": [
            ("Python", True),
            ("TypeScript", False),
            ("CI/CD", True),
            ("Docker", False),
            ("Git", False),
        ],
        "description": (
            "Chez PayFit, la paie de milliers d'entreprises ne tolère aucune erreur.\n"
            "Votre rôle sera de garantir la fiabilité irréprochable de notre application web :\n"
            "- Mise en place et maintenance de tests end-to-end automatisés avec Playwright.\n"
            "- Intégration des suites de tests dans les pipelines CI/CD.\n"
            "- Formation des développeurs aux stratégies de test et analyse des régressions."
        ),
        "application_url": "https://payfit.com/jobs/qa-automation-engineer",
    },
    {
        "title": "Stage - Développeur Rust / Systèmes Distribués",
        "company": "Octo Technology",
        "city": "Paris",
        "contract": "Stage",
        "role": "backend-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 17000,
        "salary_max": 22000,
        "days_ago": 2,
        "skills": [
            ("Rust", True),
            ("Linux", True),
            ("Git", False),
            ("Docker", False),
        ],
        "description": (
            "Au sein du pôle R&D d'OCTO Technology, explorez les capacités de Rust pour concevoir des systèmes de messagerie distribuée ultra-rapides.\n"
            "- Implémentation d'algorithmes de consensus distribué (Raft).\n"
            "- Mesures de performances (latence p99, débit mémoire).\n"
            "- Rédaction d'un livre blanc technique destiné aux architectes logiciels."
        ),
        "application_url": "https://octo.com/recrutement/stage-rust-rd",
    },
    {
        "title": "Alternance - Ingénieur Infrastructure AWS & Kubernetes",
        "company": "Capgemini",
        "city": "Strasbourg",
        "contract": "Alternance",
        "role": "devops-engineer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 17000,
        "salary_max": 22000,
        "days_ago": 10,
        "skills": [
            ("AWS", True),
            ("Kubernetes", True),
            ("Docker", True),
            ("Terraform", False),
            ("Linux", False),
        ],
        "description": (
            "Intégrez les équipes Cloud & Edge de Capgemini à Strasbourg pour moderniser les infrastructures de nos clients industriels.\n"
            "- Déploiement d'architectures multi-comptes AWS via Terraform (Infrastructure as Code).\n"
            "- Administration de clusters EKS et monitoring Grafana.\n"
            "- Sensibilisation aux architectures FinOps et sécurité cloud."
        ),
        "application_url": "https://capgemini.com/careers/alternance-cloud-aws",
    },
    {
        "title": "Développeur Backend Node.js / GraphQL (CDI)",
        "company": "Contentsquare",
        "city": "Paris",
        "contract": "CDI",
        "role": "backend-developer",
        "experience": "Intermédiaire (3-5 ans)",
        "remote_level": 1,
        "salary_min": 52000,
        "salary_max": 65000,
        "days_ago": 3,
        "skills": [
            ("Node.js", True),
            ("TypeScript", True),
            ("GraphQL", True),
            ("PostgreSQL", False),
            ("Redis", False),
        ],
        "description": (
            "Contentsquare analyse des milliards d'interactions web pour optimiser l'expérience utilisateur des plus grands sites mondiaux.\n"
            "- Développement d'API GraphQL haute cadence en Node.js / TypeScript.\n"
            "- Gestion de caches distribués Redis et optimisation de requêtes analytiques.\n"
            "- Travail au sein d'une équipe R&D internationale et multiculturelle."
        ),
        "application_url": "https://contentsquare.com/careers/backend-graphql",
    },
    {
        "title": "Stage - Développeur Web Frontend React",
        "company": "Mirakl",
        "city": "Paris",
        "contract": "Stage",
        "role": "frontend-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 16000,
        "salary_max": 20000,
        "days_ago": 5,
        "skills": [
            ("React", True),
            ("TypeScript", True),
            ("JavaScript", False),
            ("Tailwind CSS", False),
        ],
        "description": (
            "Mirakl est le pionnier des solutions logicielles de marketplace B2B et B2C.\n"
            "Vous intégrerez l'équipe Marketplace Operator Portal :\n"
            "- Création de nouvelles fonctionnalités pour la gestion des vendeurs et commandes.\n"
            "- Collaboration étroite avec les équipes UX pour optimiser les dashboards d'analyse.\n"
            "- Participation aux tests d'utilisabilité et revues de design."
        ),
        "application_url": "https://jobs.mirakl.com/stage-frontend-react",
    },
    {
        "title": "Ingénieur Cybersécurité / Pentest & Audit (CDI)",
        "company": "Wavestone",
        "city": "Paris",
        "contract": "CDI",
        "role": "cybersecurity-analyst",
        "experience": "Junior (1-3 ans)",
        "remote_level": 1,
        "salary_min": 45000,
        "salary_max": 53000,
        "days_ago": 6,
        "skills": [
            ("Cybersécurité", True),
            ("Linux", True),
            ("Python", False),
            ("Git", False),
        ],
        "description": (
            "Wavestone est un cabinet de conseil de référence en cybersécurité et confiance numérique.\n"
            "- Réalisation de tests d'intrusion techniques (Web, API, Réseau, Cloud).\n"
            "- Évaluation des architectures de sécurité de nos clients du CAC 40.\n"
            "- Rédaction de rapports d'audit pragmatiques et recommandations de remédiation adaptées."
        ),
        "application_url": "https://wavestone.com/careers/consultant-pentest",
    },
    {
        "title": "Alternance - Développeur Data & BI Python / SQL",
        "company": "Carrefour",
        "city": "Paris",
        "contract": "Alternance",
        "role": "data-engineer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 17000,
        "salary_max": 22000,
        "days_ago": 11,
        "skills": [
            ("SQL", True),
            ("Python", True),
            ("PostgreSQL", False),
            ("GCP", False),
        ],
        "description": (
            "Intégrez la direction Carrefour Data & E-Commerce pour optimiser la logistique et les prévisions de stock de la grande distribution.\n"
            "- Écriture de requêtes SQL analytiques avancées sur Google BigQuery.\n"
            "- Création de scripts Python pour l'automatisation des flux ETL.\n"
            "- Restitution sous forme de tableaux de bord interactifs pour les directeurs de magasins."
        ),
        "application_url": "https://recrute.carrefour.fr/alternance-data-bi",
    },
    {
        "title": "Software Engineer C++ - Moteur Graphique & Simulation (CDI)",
        "company": "Dassault Systèmes",
        "city": "Paris",
        "contract": "CDI",
        "role": "backend-developer",
        "experience": "Junior (1-3 ans)",
        "remote_level": 1,
        "salary_min": 47000,
        "salary_max": 56000,
        "days_ago": 4,
        "skills": [
            ("C++", True),
            ("C", False),
            ("Git", False),
            ("Linux", False),
        ],
        "description": (
            "Dassault Systèmes, le leader de l'univers virtuel 3DEXPERIENCE, recrute un(e) ingénieur(e) logiciel pour ses équipes de modélisation géométrique.\n"
            "- Implémentation d'algorithmes géométriques et topologiques complexes en C++.\n"
            "- Parallélisation de calculs (multi-threading, SIMD) pour le rendu temps réel de pièces mécaniques complexes.\n"
            "- Résolution de bugs de précision numérique et optimisation continue du code."
        ),
        "application_url": "https://3ds.com/careers/software-engineer-cpp",
    },
    {
        "title": "Alternance - Développeur Fullstack React / Python",
        "company": "Pennylane",
        "city": "Paris",
        "contract": "Alternance",
        "role": "fullstack-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 20000,
        "salary_max": 25000,
        "days_ago": 2,
        "skills": [
            ("Python", True),
            ("React", True),
            ("TypeScript", True),
            ("PostgreSQL", False),
            ("Docker", False),
        ],
        "description": (
            "Pennylane révolutionne la gestion financière et comptable des entreprises et experts-comptables.\n"
            "- Développement de fonctionnalités complètes de bout en bout (React frontend, API Python backend).\n"
            "- Modélisation de base de données relationnelle sous PostgreSQL.\n"
            "- Pratiques d'ingénierie rigoureuses : tests automatisés systématiques, revue par les pairs, intégration continue."
        ),
        "application_url": "https://pennylane.com/fr/jobs/alternance-fullstack",
    },
    # --- Offres en attente de validation (Admin Pending) ---
    {
        "title": "Stage - Développeur Golang Cloud & Microservices",
        "company": "Dassault Aviation",
        "city": "Paris",
        "contract": "Stage",
        "role": "backend-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 15000,
        "salary_max": 19000,
        "days_ago": 1,
        "is_confirmed": False,
        "active": True,
        "skills": [
            ("Go", True),
            ("Docker", True),
            ("Linux", False),
        ],
        "description": (
            "Offre soumise récemment : Stage de fin d'études au sein de l'équipe R&D Falcon.\n"
            "Conception de microservices distribués en Go pour le traitement de télémétrie de vol."
        ),
        "application_url": "https://dassault-aviation.com/careers/stage-golang",
    },
    {
        "title": "Alternance - Développeur Frontend React & WebGL",
        "company": "Voodoo",
        "city": "Paris",
        "contract": "Alternance",
        "role": "frontend-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 19000,
        "salary_max": 24000,
        "days_ago": 2,
        "is_confirmed": False,
        "active": True,
        "skills": [
            ("React", True),
            ("TypeScript", True),
            ("JavaScript", False),
        ],
        "description": (
            "Offre en attente de relecture : Création de mini-jeux web et expériences interactives au sein du leader du gaming mobile Voodoo."
        ),
        "application_url": "https://voodoo.io/careers/alternance-frontend-webgl",
    },
    # --- Offres archivées / closes ---
    {
        "title": "Stage Développeur Python (Archivé)",
        "company": "Le Figaro",
        "city": "Paris",
        "contract": "Stage",
        "role": "backend-developer",
        "experience": "Stage / Débutant (0-1 an)",
        "remote_level": 1,
        "salary_min": 14000,
        "salary_max": 16000,
        "days_ago": 45,
        "is_confirmed": True,
        "active": False,
        "closed_ago": 10,
        "skills": [
            ("Python", True),
            ("Django", True),
        ],
        "description": "Cette offre est désormais pourvue et archivée.",
        "application_url": "https://lefigaro.fr/jobs/archive",
    },
]

# ---------------------------------------------------------------------------
# 2bis. Offres hors tech et tech complémentaires (marketing, communication,
#       commercial, menuiserie, RH, finance, logistique, design...)
# ---------------------------------------------------------------------------

_DEB = "Stage / Débutant (0-1 an)"
_JUN = "Junior (1-3 ans)"
_INT = "Intermédiaire (3-5 ans)"
_SEN = "Senior (5-8 ans)"
_LEAD = "Lead / Expert (8+ ans)"

_ON_SITE, _HYBRID, _REMOTE = 0, 1, 2


def _offer(
    title: str,
    company: str,
    city: str,
    contract: str,
    role: str,
    experience: str,
    remote_level: int,
    salary: tuple[int, int],
    days_ago: int,
    skills: list[tuple[str, bool]],
    intro: str,
    missions: list[str],
    profile: str,
    url: str,
    **extra: Any,
) -> dict[str, Any]:
    """Construit une offre au même format que OFFERS_SEED_DATA."""
    description = (
        f"{intro}\nVos missions :\n"
        + "\n".join(f"- {m}" for m in missions)
        + f"\n\nProfil recherché : {profile}"
    )
    return {
        "title": title,
        "company": company,
        "city": city,
        "contract": contract,
        "role": role,
        "experience": experience,
        "remote_level": remote_level,
        "salary_min": salary[0],
        "salary_max": salary[1],
        "days_ago": days_ago,
        "skills": skills,
        "description": description,
        "application_url": url,
        **extra,
    }


ADDITIONAL_OFFERS = [
    # ===================== Marketing & communication (20) =====================
    _offer(
        "Alternance - Chargé(e) de marketing digital beauté", "L'Oréal", "Paris",
        "Alternance", "marketing-specialist", _DEB, _HYBRID, (15000, 21000), 3,
        [("Marketing digital", True), ("Réseaux sociaux", True), ("Google Analytics", False), ("Anglais professionnel", False)],
        "Au sein de la division Produits Grand Public, vous accompagnez le lancement de nouvelles gammes de soins sur les canaux digitaux.",
        ["Piloter les campagnes social ads avec les agences média.",
         "Suivre les KPIs (reach, engagement, ventes e-retail) et produire les reportings hebdomadaires.",
         "Coordonner les collaborations avec les créateurs de contenu."],
        "Étudiant(e) en école de commerce ou master marketing, à l'aise avec les chiffres et passionné(e) par l'univers de la beauté.",
        "https://careers.loreal.com/alternance-marketing-digital-2026",
    ),
    _offer(
        "Stage - Assistant(e) Chef de Produit Maroquinerie", "LVMH", "Paris",
        "Stage", "marketing-specialist", _DEB, _ON_SITE, (14000, 16000), 6,
        [("Gestion de projet", True), ("Excel", True), ("Anglais professionnel", True)],
        "Rejoignez une Maison du groupe pour participer au développement des collections maroquinerie de la saison prochaine.",
        ["Analyser les ventes par référence et par marché pour orienter les collections.",
         "Préparer les briefs produits et suivre le rétroplanning avec les ateliers.",
         "Réaliser des benchmarks concurrentiels et des visites boutiques."],
        "Formation supérieure en marketing du luxe, rigueur, sens esthétique et anglais courant.",
        "https://lvmh.com/talents/stage-chef-produit-maroquinerie",
    ),
    _offer(
        "Responsable SEO / SEA (CDI)", "ManoMano", "Bordeaux",
        "CDI", "marketing-specialist", _INT, _HYBRID, (45000, 55000), 8,
        [("SEO", True), ("SEA / Google Ads", True), ("Google Analytics", True), ("SQL", False)],
        "ManoMano, leader européen du bricolage en ligne, cherche son/sa responsable acquisition payante et organique pour le marché français.",
        ["Définir la stratégie SEO technique et éditoriale sur plus de 10 millions de pages produits.",
         "Gérer un budget SEA à 7 chiffres et optimiser le ROAS.",
         "Encadrer deux chargés d'acquisition et travailler avec les équipes data."],
        "3 à 5 ans d'expérience en acquisition e-commerce, esprit analytique, maîtrise de GA4 et Search Console.",
        "https://manomano.jobs/responsable-seo-sea-bordeaux",
    ),
    _offer(
        "Growth Marketer Junior - Fintech", "Lydia", "Paris",
        "CDI", "marketing-specialist", _JUN, _HYBRID, (38000, 44000), 2,
        [("Marketing digital", True), ("SQL", True), ("Emailing", False), ("HubSpot", False)],
        "Lydia accélère sur le marché des 18-25 ans. Vous rejoignez la squad Growth pour imaginer les leviers d'acquisition et de rétention.",
        ["Concevoir et lancer des A/B tests sur l'onboarding et les campagnes de parrainage.",
         "Automatiser les parcours CRM (push, email, in-app).",
         "Analyser les cohortes et partager vos recommandations à l'équipe produit."],
        "Première expérience en growth ou marketing produit, appétence data (SQL apprécié), créativité.",
        "https://lydia-app.com/jobs/growth-marketer-junior",
    ),
    _offer(
        "Chargé(e) de communication interne (CDD 12 mois)", "SNCF", "Lyon",
        "CDD", "communication-officer", _JUN, _HYBRID, (32000, 36000), 10,
        [("Rédaction", True), ("Gestion de projet", True), ("Adobe Creative Suite", False)],
        "Au sein de la direction régionale Auvergne-Rhône-Alpes, vous animez la communication auprès de 8 000 collaborateurs.",
        ["Rédiger la newsletter interne et les articles de l'intranet.",
         "Organiser les conventions managériales et les événements d'équipe.",
         "Accompagner les projets de transformation par des plans de communication dédiés."],
        "Bac+5 en communication, excellente plume, première expérience en communication corporate.",
        "https://www.emploi.sncf.com/cdd-communication-interne-lyon",
    ),
    _offer(
        "Alternance - Community Manager Sport", "Decathlon", "Lille",
        "Alternance", "communication-officer", _DEB, _HYBRID, (13000, 18000), 1,
        [("Réseaux sociaux", True), ("Rédaction", True), ("Adobe Creative Suite", False)],
        "Rejoignez l'équipe social media de Decathlon France au campus de Villeneuve-d'Ascq.",
        ["Animer les communautés Instagram, TikTok et YouTube de la marque.",
         "Produire des contenus courts (stories, reels) avec les sportifs ambassadeurs.",
         "Assurer la modération et la veille des tendances."],
        "Étudiant(e) en communication digitale, sportif(ve) dans l'âme, à l'aise devant et derrière la caméra.",
        "https://joinus.decathlon.fr/alternance-community-manager",
    ),
    _offer(
        "Content Manager Freelance - Mission 6 mois", "Studio Pixel Rouge", "Nantes",
        "Freelance", "marketing-specialist", _INT, _REMOTE, (40000, 55000), 5,
        [("Content marketing", True), ("SEO", True), ("Rédaction", True)],
        "Studio Pixel Rouge, agence de contenu B2B, recherche un(e) content manager freelance pour piloter la ligne éditoriale de trois clients SaaS.",
        ["Construire les calendriers éditoriaux et les briefs pour les rédacteurs.",
         "Rédiger des livres blancs, études de cas et articles de blog optimisés SEO.",
         "Suivre les performances et ajuster la stratégie chaque mois."],
        "Expérience confirmée en content marketing B2B, autonomie totale, portfolio exigé.",
        "https://studiopixelrouge.fr/missions/content-manager",
    ),
    _offer(
        "Chef(fe) de projet événementiel (CDI)", "Pernod Ricard", "Paris",
        "CDI", "communication-officer", _INT, _ON_SITE, (42000, 50000), 12,
        [("Événementiel", True), ("Gestion de projet", True), ("Négociation", False), ("Anglais professionnel", False)],
        "Vous orchestrez les événements de marque et les lancements produits du portefeuille vins & spiritueux.",
        ["Concevoir des expériences de marque (salons, soirées de lancement, masterclass).",
         "Gérer les prestataires, les budgets et la logistique de A à Z.",
         "Mesurer les retombées et capitaliser sur chaque événement."],
        "3 ans minimum en agence ou chez l'annonceur, sens de l'organisation et goût du terrain.",
        "https://www.pernod-ricard.com/careers/chef-projet-evenementiel",
    ),
    _offer(
        "Attaché(e) de presse - Culture & Lifestyle (CDD)", "Agence Écho Relations Presse", "Paris",
        "CDD", "communication-officer", _JUN, _HYBRID, (30000, 34000), 7,
        [("Relations presse", True), ("Rédaction", True), ("Réseaux sociaux", False)],
        "Agence RP indépendante, nous accompagnons festivals, maisons d'édition et marques lifestyle.",
        ["Rédiger communiqués et dossiers de presse.",
         "Entretenir et développer un carnet d'adresses journalistes et influenceurs.",
         "Organiser voyages de presse et interviews, assurer le suivi des retombées."],
        "1 à 2 ans d'expérience en RP, curiosité culturelle et aisance relationnelle.",
        "https://echo-rp.fr/recrutement/attache-presse",
    ),
    _offer(
        "Responsable Marketing B2B (CDI)", "Brevo (Sendinblue)", "Paris",
        "CDI", "marketing-specialist", _SEN, _HYBRID, (60000, 72000), 4,
        [("Marketing digital", True), ("HubSpot", True), ("Content marketing", False), ("Anglais professionnel", True)],
        "Brevo cherche un(e) responsable marketing pour accélérer la génération de leads sur le segment mid-market en Europe.",
        ["Construire le plan marketing annuel et piloter le pipeline marketing-sourced.",
         "Lancer des campagnes ABM avec les équipes Sales.",
         "Manager une équipe de 4 personnes (content, ops, events)."],
        "5 ans+ en marketing B2B SaaS, culture de la performance et leadership bienveillant.",
        "https://careers.brevo.com/responsable-marketing-b2b",
    ),
    _offer(
        "Chargé(e) CRM & Emailing", "Fnac Darty", "Paris",
        "CDI", "marketing-specialist", _JUN, _HYBRID, (36000, 42000), 9,
        [("Emailing", True), ("CRM", True), ("SQL", False), ("Google Analytics", False)],
        "Au sein de la direction relation client, vous animez une base de plus de 10 millions d'adhérents.",
        ["Concevoir les campagnes emailing et SMS (newsletters, relances paniers, programme fidélité).",
         "Segmenter la base clients et personnaliser les messages.",
         "Analyser les taux d'ouverture, de clic et de conversion."],
        "Première expérience en CRM retail, maîtrise d'un outil de routage (Salesforce Marketing Cloud, Selligent...).",
        "https://recrutement.fnacdarty.com/charge-crm-emailing",
    ),
    _offer(
        "Stage - Traffic Manager en agence média", "Publicis Groupe", "Paris",
        "Stage", "marketing-specialist", _DEB, _HYBRID, (13000, 15000), 2,
        [("SEA / Google Ads", True), ("Excel", True), ("Google Analytics", False)],
        "Intégrez une agence média du groupe et gérez les campagnes d'annonceurs grands comptes.",
        ["Paramétrer et optimiser les campagnes Google Ads, Meta et TikTok Ads.",
         "Produire les bilans de campagne et les recommandations budgétaires.",
         "Participer aux pitchs commerciaux."],
        "Étudiant(e) bac+4/5, esprit analytique et intérêt marqué pour la publicité digitale.",
        "https://publicisgroupe.com/careers/stage-traffic-manager",
    ),
    _offer(
        "Chargé(e) de communication touristique", "Office de Tourisme du Lac d'Annecy", "Annecy",
        "CDD", "communication-officer", _JUN, _ON_SITE, (27000, 31000), 14,
        [("Réseaux sociaux", True), ("Rédaction", True), ("Adobe Creative Suite", True)],
        "Pour la saison estivale, l'Office de Tourisme renforce son équipe communication.",
        ["Créer des supports print et web (brochures, affiches, site internet).",
         "Animer les réseaux sociaux et valoriser le territoire en photo et vidéo.",
         "Accueillir des journalistes et blogueurs voyage."],
        "Formation en communication ou tourisme, maîtrise de la suite Adobe, anglais apprécié.",
        "https://lac-annecy.com/recrutement/communication-saison",
    ),
    _offer(
        "Brand Manager Senior - Produits laitiers", "Danone", "Paris",
        "CDI", "marketing-specialist", _SEN, _HYBRID, (65000, 78000), 11,
        [("Gestion de projet", True), ("Négociation", False), ("Anglais professionnel", True), ("Excel", False)],
        "Vous êtes garant(e) de la stratégie d'une marque iconique du rayon frais.",
        ["Définir le positionnement, le mix et le plan de communication de la marque.",
         "Piloter l'innovation produit avec la R&D et les usines.",
         "Gérer un P&L de plusieurs dizaines de millions d'euros."],
        "5 à 8 ans en marketing FMCG, vision stratégique et sens du consommateur.",
        "https://careers.danone.com/brand-manager-senior",
    ),
    _offer(
        "Alternance - Graphiste & Chargé(e) de communication visuelle", "Agence Nuance Créative", "Toulouse",
        "Alternance", "communication-officer", _DEB, _ON_SITE, (12000, 16000), 5,
        [("Adobe Creative Suite", True), ("Figma", False), ("Réseaux sociaux", False)],
        "Petite agence de branding, nous accompagnons PME et associations de la région Occitanie.",
        ["Créer logos, chartes graphiques et supports print.",
         "Décliner les identités visuelles sur le web et les réseaux sociaux.",
         "Participer aux brainstormings créatifs avec les clients."],
        "Étudiant(e) en design graphique, portfolio soigné, sens du détail.",
        "https://nuance-creative.fr/jobs/alternance-graphiste",
    ),
    _offer(
        "Product Marketing Manager - Plateforme IA", "Dataiku", "Paris",
        "CDI", "marketing-specialist", _INT, _HYBRID, (55000, 68000), 3,
        [("Content marketing", True), ("Anglais professionnel", True), ("Machine Learning", False)],
        "Vous faites le lien entre produit, ventes et marketing pour la plateforme de data science de Dataiku.",
        ["Définir le messaging et le positionnement des nouvelles fonctionnalités.",
         "Produire les supports de sales enablement (battlecards, démos, webinars).",
         "Analyser la concurrence et les retours clients."],
        "3 à 5 ans en product marketing B2B tech, aisance à vulgariser des sujets techniques en anglais.",
        "https://www.dataiku.com/careers/product-marketing-manager",
    ),
    _offer(
        "Responsable Communication RSE", "Veolia", "Aix-en-Provence",
        "CDI", "communication-officer", _SEN, _HYBRID, (55000, 65000), 16,
        [("Rédaction", True), ("Relations presse", True), ("Gestion de projet", True)],
        "Veolia renforce sa communication sur la transformation écologique en région Sud.",
        ["Valoriser les engagements environnementaux et sociaux auprès des parties prenantes.",
         "Piloter le rapport RSE régional et les campagnes associées.",
         "Gérer les relations avec la presse locale et les collectivités."],
        "Expérience significative en communication corporate ou institutionnelle, sensibilité environnementale.",
        "https://www.veolia.com/fr/carrieres/responsable-communication-rse",
    ),
    _offer(
        "Chargé(e) de marketing trade - Hypermarchés", "Auchan", "Lille",
        "CDI", "marketing-specialist", _JUN, _ON_SITE, (34000, 40000), 13,
        [("Gestion de projet", True), ("Négociation", True), ("Excel", True)],
        "Au siège de Croix, vous animez les opérations promotionnelles du réseau d'hypermarchés.",
        ["Construire le calendrier promotionnel avec les acheteurs.",
         "Négocier les actions co-marketing avec les fournisseurs.",
         "Mesurer l'efficacité des opérations en magasin."],
        "1 à 3 ans en trade marketing ou chez un industriel de la grande consommation.",
        "https://recrute.auchan.fr/marketing-trade",
    ),
    _offer(
        "Social Media Manager - Jeux vidéo", "Ubisoft", "Montpellier",
        "CDI", "communication-officer", _INT, _HYBRID, (40000, 48000), 6,
        [("Réseaux sociaux", True), ("Content marketing", True), ("Anglais professionnel", True)],
        "Le studio de Montpellier recherche un(e) social media manager pour une franchise AAA.",
        ["Définir la stratégie social media des lancements et mises à jour.",
         "Coordonner la production de trailers et contenus avec les équipes créatives.",
         "Animer la communauté de joueurs et remonter leurs retours au studio."],
        "Gamer(se) passionné(e), 3 ans d'expérience en social media, anglais courant.",
        "https://www.ubisoft.com/careers/social-media-manager-montpellier",
    ),
    _offer(
        "Directeur(rice) Marketing Europe - Pneumatiques", "Michelin", "Clermont-Ferrand",
        "CDI", "marketing-specialist", _LEAD, _HYBRID, (90000, 120000), 20,
        [("Gestion de projet", True), ("Anglais professionnel", True), ("Négociation", False)],
        "Michelin recherche son/sa directeur(rice) marketing pour la ligne pneumatiques tourisme en Europe.",
        ["Définir la stratégie marketing et le plan de lancement des nouvelles gammes.",
         "Manager une équipe internationale de 15 personnes.",
         "Piloter les partenariats sportifs et la communication de marque."],
        "10 ans+ en marketing international, leadership confirmé, anglais courant indispensable.",
        "https://recrutement.michelin.fr/directeur-marketing-europe",
    ),
    # ============================ Menuiserie (5) ==============================
    _offer(
        "Apprenti(e) Menuisier(ère) - CAP / BP", "Menuiserie Lefèvre & Fils", "Rouen",
        "Alternance", "carpenter", _DEB, _ON_SITE, (9000, 14000), 4,
        [("Lecture de plans", False), ("Usinage bois", False), ("Permis B", False)],
        "Entreprise familiale depuis 1972, nous fabriquons et posons fenêtres, portes et escaliers sur mesure.",
        ["Débiter, usiner et assembler les pièces en atelier.",
         "Accompagner les compagnons sur les chantiers de pose.",
         "Apprendre l'entretien des machines et le respect des règles de sécurité."],
        "Motivé(e), manuel(le) et ponctuel(le), aucune expérience exigée : nous vous formons.",
        "https://menuiserie-lefevre.fr/recrutement/apprenti",
    ),
    _offer(
        "Menuisier(ère) Poseur(se) (CDI)", "Agencement Rivière", "Nantes",
        "CDI", "carpenter", _JUN, _ON_SITE, (26000, 32000), 9,
        [("Pose et agencement", True), ("Lecture de plans", True), ("Permis B", True)],
        "Spécialiste de l'agencement intérieur pour les particuliers, nous intervenons dans toute la Loire-Atlantique.",
        ["Poser cuisines, dressings, parquets et menuiseries intérieures.",
         "Réaliser les prises de cotes et les ajustements sur site.",
         "Assurer la relation avec le client lors des chantiers."],
        "CAP/BP menuiserie, 2 ans d'expérience en pose, autonome et soigneux(se). Véhicule de service fourni.",
        "https://agencement-riviere.fr/emploi/menuisier-poseur",
    ),
    _offer(
        "Menuisier(ère) Agenceur(se) - Boutiques & Hôtellerie", "Atelier Bois & Création", "Lyon",
        "CDI", "carpenter", _INT, _ON_SITE, (30000, 37000), 7,
        [("Pose et agencement", True), ("Usinage bois", True), ("AutoCAD", False), ("Finition bois", False)],
        "Notre atelier réalise des agencements haut de gamme pour boutiques de luxe, hôtels et restaurants.",
        ["Fabriquer en atelier des meubles d'agencement et comptoirs sur mesure.",
         "Monter et installer les ouvrages sur chantier en France et en Europe.",
         "Travailler matériaux nobles (bois massif, placages, laiton, pierre)."],
        "Bac pro / BP menuiserie agencement, 3 ans d'expérience, goût du travail bien fait. Déplacements ponctuels.",
        "https://atelier-bois-creation.fr/carrieres/agenceur",
    ),
    _offer(
        "Ébéniste - Restauration de mobilier ancien (CDD)", "Les Compagnons du Chêne", "Dijon",
        "CDD", "carpenter", _SEN, _ON_SITE, (28000, 34000), 15,
        [("Finition bois", True), ("Usinage bois", True), ("Lecture de plans", False)],
        "Atelier d'ébénisterie labellisé Entreprise du Patrimoine Vivant, nous restaurons meubles et boiseries pour musées et particuliers.",
        ["Diagnostiquer l'état des pièces et proposer un protocole de restauration.",
         "Réaliser marqueterie, placage, vernis au tampon et dorure.",
         "Documenter chaque intervention pour les conservateurs."],
        "Brevet des métiers d'art ou DMA ébénisterie, 5 ans d'expérience minimum, patience et minutie.",
        "https://compagnons-du-chene.fr/offres/ebeniste-restauration",
    ),
    _offer(
        "Opérateur(rice) CNC - Menuiserie industrielle", "Bois Industrie de Lorraine", "Metz",
        "CDI", "carpenter", _JUN, _ON_SITE, (27000, 31000), 3,
        [("Machines CNC", True), ("Lecture de plans", True), ("Usinage bois", False)],
        "Fabricant de menuiseries bois et mixtes bois-alu, nous modernisons notre ligne de production.",
        ["Programmer et piloter les centres d'usinage à commande numérique.",
         "Contrôler la qualité des pièces et assurer la maintenance de premier niveau.",
         "Participer à l'amélioration continue de l'atelier."],
        "Formation en menuiserie ou productique, première expérience sur CNC appréciée. Travail en 2x8.",
        "https://bois-industrie-lorraine.fr/emploi/operateur-cnc",
    ),
    # ============================ Commercial (20) =============================
    _offer(
        "Business Developer SaaS RH", "Swile", "Paris",
        "CDI", "sales-representative", _JUN, _HYBRID, (40000, 55000), 2,
        [("Prospection commerciale", True), ("Négociation", True), ("Salesforce", False)],
        "Swile réinvente les avantages salariés. Vous rejoignez l'équipe Sales PME en pleine croissance.",
        ["Prospecter et signer de nouvelles entreprises de 50 à 500 salariés.",
         "Mener des démos et conduire le cycle de vente jusqu'au closing.",
         "Collaborer avec le marketing pour améliorer la qualification des leads."],
        "1 à 3 ans en vente B2B, goût du challenge et de la rémunération variable (fixe + variable déplafonné).",
        "https://jobs.swile.co/business-developer-pme",
    ),
    _offer(
        "Alternance - Sales Development Representative", "Algolia", "Paris",
        "Alternance", "sales-representative", _DEB, _HYBRID, (16000, 22000), 1,
        [("Prospection commerciale", True), ("Anglais professionnel", True), ("Salesforce", False), ("HubSpot", False)],
        "Rejoignez l'équipe SDR EMEA d'Algolia, la plateforme de recherche et découverte utilisée par 17 000 entreprises.",
        ["Identifier et qualifier des comptes cibles par téléphone, email et LinkedIn.",
         "Générer des rendez-vous qualifiés pour les Account Executives.",
         "Tenir le CRM à jour et partager les insights marché."],
        "Étudiant(e) en école de commerce, anglais courant, énergie et persévérance.",
        "https://www.algolia.com/careers/alternance-sdr",
    ),
    _offer(
        "Ingénieur(e) Commercial(e) Grands Comptes - Énergie", "Schneider Electric", "Grenoble",
        "CDI", "sales-representative", _SEN, _HYBRID, (60000, 75000), 10,
        [("Gestion grands comptes", True), ("Négociation", True), ("Anglais professionnel", True)],
        "Vous développez le portefeuille de grands comptes industriels sur les solutions de gestion de l'énergie.",
        ["Définir les plans de compte et anticiper les besoins des clients stratégiques.",
         "Piloter des appels d'offres complexes avec les équipes techniques.",
         "Négocier des contrats pluriannuels à forte valeur."],
        "Ingénieur(e) ou école de commerce avec 5 ans+ en vente de solutions techniques B2B.",
        "https://www.se.com/fr/carrieres/ingenieur-commercial-grands-comptes",
    ),
    _offer(
        "Commercial(e) Terrain - Matériaux de construction", "Saint-Gobain", "Tours",
        "CDI", "sales-representative", _JUN, _ON_SITE, (32000, 42000), 6,
        [("Prospection commerciale", True), ("Négociation", True), ("Permis B", True)],
        "Au sein d'une enseigne de distribution du groupe, vous développez la clientèle d'artisans et d'entreprises du BTP.",
        ["Visiter et fidéliser un portefeuille de 150 clients professionnels.",
         "Conquérir de nouveaux chantiers en lien avec l'agence.",
         "Établir devis et suivre la satisfaction client."],
        "Première expérience commerciale terrain, connaissance du bâtiment appréciée. Véhicule de fonction.",
        "https://joinus.saint-gobain.com/commercial-terrain-tours",
    ),
    _offer(
        "Conseiller(ère) de vente - Rayon Jardin (CDD saison)", "Leroy Merlin", "Reims",
        "CDD", "sales-representative", _DEB, _ON_SITE, (21000, 23000), 2,
        [("Négociation", False), ("Gestion de stocks", False)],
        "Pour la saison printemps-été, notre magasin de Reims renforce son équipe Jardin.",
        ["Conseiller les clients sur les végétaux, l'outillage et l'aménagement extérieur.",
         "Assurer la mise en rayon et la tenue du linéaire.",
         "Réaliser des ventes additionnelles et proposer les services de pose."],
        "Débutant(e) accepté(e), sens du service et intérêt pour le jardinage.",
        "https://recrutement.leroymerlin.fr/cdd-vendeur-jardin-reims",
    ),
    _offer(
        "Chargé(e) d'affaires Entreprises", "Crédit Agricole", "Angers",
        "CDI", "sales-representative", _INT, _HYBRID, (42000, 50000), 12,
        [("Gestion grands comptes", True), ("Négociation", True), ("Comptabilité", False)],
        "Au sein du centre d'affaires, vous accompagnez des PME et ETI du Maine-et-Loire.",
        ["Gérer et développer un portefeuille d'entreprises clientes.",
         "Analyser les bilans et monter les dossiers de financement.",
         "Proposer l'ensemble des offres du groupe (crédit, flux, épargne salariale)."],
        "Bac+5 banque/finance, 3 ans d'expérience en banque d'entreprise.",
        "https://groupecreditagricole.jobs/charge-affaires-entreprises-angers",
    ),
    _offer(
        "Key Account Manager GMS - Produits laitiers", "Fromagerie des Alpes", "Annecy",
        "CDI", "sales-representative", _SEN, _HYBRID, (55000, 65000), 18,
        [("Gestion grands comptes", True), ("Négociation", True), ("Excel", True)],
        "Fromagerie familiale de Haute-Savoie, nous distribuons nos fromages AOP dans la grande distribution nationale.",
        ["Négocier les accords annuels avec les centrales d'achat.",
         "Piloter le chiffre d'affaires et la rentabilité par enseigne.",
         "Construire les plans promotionnels avec le trade marketing."],
        "5 ans+ en vente GMS dans l'agroalimentaire, excellent négociateur(rice).",
        "https://fromagerie-des-alpes.fr/emploi/kam-gms",
    ),
    _offer(
        "Account Executive Mid-Market - AdTech", "Criteo", "Paris",
        "CDI", "sales-representative", _INT, _HYBRID, (50000, 70000), 5,
        [("Négociation", True), ("Anglais professionnel", True), ("Salesforce", True)],
        "Criteo recherche un(e) Account Executive pour développer les retailers et marques e-commerce en Europe du Sud.",
        ["Signer de nouveaux clients sur les solutions de retail media.",
         "Piloter un cycle de vente consultatif avec plusieurs interlocuteurs.",
         "Atteindre et dépasser les objectifs trimestriels."],
        "3 ans+ en vente SaaS ou média digital, anglais courant, espagnol ou italien apprécié.",
        "https://careers.criteo.com/account-executive-mid-market",
    ),
    _offer(
        "Conseiller(ère) commercial(e) sédentaire - Offres Pro", "Orange", "Marseille",
        "CDI", "sales-representative", _JUN, _ON_SITE, (28000, 34000), 8,
        [("CRM", True), ("Négociation", False), ("Prospection commerciale", False)],
        "Au sein de l'agence entreprises de Marseille, vous conseillez les TPE sur leurs solutions télécoms.",
        ["Traiter les demandes entrantes et proposer les offres mobiles, fibre et cloud.",
         "Relancer les clients pour développer leur équipement.",
         "Assurer un suivi de qualité dans le CRM."],
        "Expérience en relation client ou vente à distance, bonne aisance téléphonique.",
        "https://orange.jobs/conseiller-commercial-pro-marseille",
    ),
    _offer(
        "Stage - Assistant(e) commercial(e) export Maritime", "CMA CGM", "Marseille",
        "Stage", "sales-representative", _DEB, _ON_SITE, (12000, 14000), 3,
        [("Anglais professionnel", True), ("Excel", True), ("CRM", False)],
        "Au siège du groupe, vous assistez l'équipe commerciale en charge des lignes Asie-Méditerranée.",
        ["Préparer les cotations de fret et suivre les réservations.",
         "Analyser les volumes et la rentabilité par client.",
         "Participer à la préparation des rendez-vous clients."],
        "Étudiant(e) en commerce international, anglais courant, rigueur.",
        "https://www.cma-cgm.com/careers/stage-commercial-export",
    ),
    _offer(
        "Délégué(e) Pharmaceutique - Médecine générale", "Sanofi", "Bordeaux",
        "CDI", "sales-representative", _JUN, _ON_SITE, (38000, 46000), 11,
        [("Négociation", True), ("Permis B", True), ("CRM", False)],
        "Vous présentez les solutions thérapeutiques de Sanofi aux médecins généralistes de Gironde.",
        ["Organiser et réaliser les visites médicales sur votre secteur.",
         "Informer sur le bon usage des médicaments dans le respect de la réglementation.",
         "Analyser votre secteur et adapter votre plan d'action."],
        "Diplôme de visiteur médical ou formation scientifique, première expérience terrain appréciée.",
        "https://www.sanofi.fr/carrieres/delegue-pharmaceutique-bordeaux",
    ),
    _offer(
        "Agent(e) commercial(e) immobilier indépendant(e)", "Immo Horizon", "Nice",
        "Freelance", "sales-representative", _JUN, _HYBRID, (25000, 80000), 4,
        [("Prospection commerciale", True), ("Négociation", True), ("Permis B", True)],
        "Réseau d'agences immobilières de la Côte d'Azur, nous recrutons des agents indépendants.",
        ["Rentrer des mandats de vente sur votre secteur.",
         "Organiser les visites et accompagner les acquéreurs jusqu'à la signature.",
         "Animer votre réseau local et vos réseaux sociaux."],
        "Statut indépendant, première expérience commerciale, connaissance du marché niçois. Rémunération à la commission.",
        "https://immo-horizon.fr/devenir-agent",
    ),
    _offer(
        "Responsable de secteur Grande Distribution", "Bonduelle", "Rennes",
        "CDI", "sales-representative", _JUN, _ON_SITE, (34000, 40000), 9,
        [("Négociation", True), ("Permis B", True), ("Excel", False)],
        "Vous représentez nos marques de légumes en conserve et surgelés auprès des hypermarchés bretons.",
        ["Négocier implantations, linéaires et opérations promotionnelles en magasin.",
         "Assurer la bonne application des accords nationaux.",
         "Remonter les informations terrain à l'équipe trade."],
        "Bac+3/5 commerce, première expérience en GMS, mobilité sur la Bretagne.",
        "https://www.bonduelle.com/carrieres/responsable-secteur-rennes",
    ),
    _offer(
        "Customer Success Manager - Marketplace freelance", "Malt Community", "Lyon",
        "CDI", "sales-representative", _JUN, _HYBRID, (38000, 45000), 7,
        [("CRM", True), ("Négociation", False), ("Anglais professionnel", False)],
        "Malt connecte entreprises et freelances. Vous accompagnez nos clients grands comptes dans leur adoption de la plateforme.",
        ["Piloter l'onboarding et la montée en usage des comptes clients.",
         "Animer les business reviews trimestrielles.",
         "Identifier les opportunités d'upsell avec les Account Managers."],
        "1 à 3 ans en customer success ou account management SaaS, excellent relationnel.",
        "https://careers.malt.com/customer-success-manager-lyon",
    ),
    _offer(
        "Technico-commercial(e) Matériel électrique", "Legrand", "Limoges",
        "CDI", "sales-representative", _INT, _ON_SITE, (40000, 48000), 13,
        [("Prospection commerciale", True), ("Lecture de plans", False), ("Permis B", True)],
        "Vous prescrivez les solutions Legrand auprès des installateurs électriciens et bureaux d'études.",
        ["Conseiller techniquement les clients sur les gammes d'appareillage et domotique.",
         "Animer des formations produits en agence de distribution.",
         "Suivre les grands projets de construction de votre secteur."],
        "BTS électrotechnique ou équivalent, 3 ans d'expérience en vente technique.",
        "https://www.legrand.fr/carrieres/technico-commercial-limoges",
    ),
    _offer(
        "Ingénieur(e) Avant-Vente Solutions ERP", "Sopra Steria", "Toulouse",
        "CDI", "sales-representative", _SEN, _HYBRID, (55000, 68000), 6,
        [("SAP", True), ("Gestion de projet", True), ("Anglais professionnel", False)],
        "Vous accompagnez les équipes commerciales sur les projets de transformation ERP pour l'aéronautique.",
        ["Analyser les besoins clients et concevoir les solutions techniques.",
         "Réaliser les démonstrations et rédiger les réponses aux appels d'offres.",
         "Chiffrer les projets avec les équipes de delivery."],
        "5 ans+ d'expérience sur SAP, capacité à vulgariser et à convaincre.",
        "https://www.soprasteria.com/careers/avant-vente-erp-toulouse",
    ),
    _offer(
        "Conseiller(ère) commercial(e) automobile", "Renault", "Brest",
        "CDI", "sales-representative", _JUN, _ON_SITE, (28000, 45000), 5,
        [("Négociation", True), ("CRM", False), ("Permis B", True)],
        "Concession du réseau Renault, nous recherchons un(e) vendeur(se) véhicules neufs et électriques.",
        ["Accueillir les clients et réaliser les essais véhicules.",
         "Proposer financements, reprises et services associés.",
         "Atteindre vos objectifs mensuels de ventes."],
        "Première expérience en vente, passion automobile, rémunération fixe + primes attractives.",
        "https://www.renault.fr/recrutement/conseiller-commercial-brest",
    ),
    _offer(
        "Alternance - Chargé(e) de clientèle particuliers", "Société Générale", "Metz",
        "Alternance", "sales-representative", _DEB, _ON_SITE, (14000, 19000), 3,
        [("CRM", False), ("Négociation", False)],
        "En agence, vous accompagnez un portefeuille de clients particuliers aux côtés d'un tuteur.",
        ["Accueillir et conseiller les clients sur leurs projets (épargne, crédit, assurance).",
         "Préparer les rendez-vous et suivre les dossiers.",
         "Participer aux actions commerciales de l'agence."],
        "Étudiant(e) bac+2/3 banque assurance, sens du contact et rigueur.",
        "https://careers.societegenerale.com/alternance-charge-clientele-metz",
    ),
    _offer(
        "Head of Sales France - Crédit en ligne", "Younited Credit", "Paris",
        "CDI", "sales-representative", _LEAD, _HYBRID, (95000, 130000), 15,
        [("Gestion grands comptes", True), ("Négociation", True), ("Salesforce", False), ("Anglais professionnel", True)],
        "Younited recherche son/sa Head of Sales pour développer les partenariats B2B2C en France.",
        ["Définir la stratégie commerciale et les objectifs de l'équipe.",
         "Recruter, manager et faire grandir une équipe de 12 commerciaux.",
         "Négocier les partenariats stratégiques avec retailers et banques."],
        "10 ans+ en vente B2B dont 4 en management, expérience fintech appréciée.",
        "https://careers.younited-credit.com/head-of-sales-france",
    ),
    _offer(
        "Business Developer Freelance - Solutions solaires", "Engie", "Nantes",
        "Freelance", "sales-representative", _INT, _REMOTE, (50000, 70000), 8,
        [("Prospection commerciale", True), ("Négociation", True), ("Gestion grands comptes", False)],
        "Mission de 9 mois pour accélérer le déploiement d'ombrières photovoltaïques auprès des collectivités du Grand Ouest.",
        ["Identifier et approcher collectivités et gestionnaires de parkings.",
         "Qualifier les projets et coordonner les études de faisabilité.",
         "Accompagner la signature des contrats."],
        "Expérience en développement commercial dans l'énergie ou les collectivités, statut freelance.",
        "https://www.engie.fr/carrieres/freelance-bizdev-solaire",
    ),
    # ======================== Tech complémentaire (12) ========================
    _offer(
        "Développeur(se) PHP / Symfony (CDD 18 mois)", "La Poste", "Nantes",
        "CDD", "backend-developer", _JUN, _HYBRID, (36000, 42000), 4,
        [("PHP", True), ("Symfony", True), ("PostgreSQL", False), ("Docker", False)],
        "Au sein de la DSI Courrier-Colis, vous faites évoluer les applications de suivi de tournées des facteurs.",
        ["Développer de nouvelles fonctionnalités sur des applications Symfony.",
         "Migrer progressivement les modules legacy vers une architecture API.",
         "Rédiger les tests et participer aux revues de code."],
        "1 à 3 ans d'expérience en PHP moderne, intérêt pour les projets à fort impact.",
        "https://www.laposterecrute.fr/cdd-developpeur-symfony",
    ),
    _offer(
        "Data Engineer Freelance - Spark / Data Lake", "Crédit Mutuel", "Strasbourg",
        "Freelance", "data-engineer", _SEN, _HYBRID, (110000, 140000), 6,
        [("Apache Spark", True), ("Python", True), ("SQL", True), ("Kubernetes", False)],
        "Mission de 12 mois renouvelable pour industrialiser la plateforme data du groupe.",
        ["Concevoir des pipelines d'ingestion batch et streaming.",
         "Optimiser les traitements Spark sur de gros volumes.",
         "Mettre en place la qualité et le catalogage des données."],
        "5 ans+ en data engineering, expérience du secteur bancaire appréciée.",
        "https://www.creditmutuel.fr/missions/data-engineer-spark",
    ),
    _offer(
        "Ingénieur(e) Logiciel Embarqué C / Rust", "STMicroelectronics", "Grenoble",
        "CDI", "backend-developer", _INT, _ON_SITE, (48000, 58000), 9,
        [("C", True), ("Rust", True), ("Linux", True), ("Git", False)],
        "Rejoignez l'équipe qui développe les SDK des microcontrôleurs STM32.",
        ["Développer drivers et middlewares bas niveau.",
         "Prototyper le support de Rust pour les nouvelles familles de puces.",
         "Valider sur cartes et automatiser les bancs de test."],
        "Ingénieur(e) systèmes embarqués, 3 ans d'expérience en C, curiosité pour Rust.",
        "https://www.st.com/careers/embedded-software-grenoble",
    ),
    _offer(
        "Développeur(se) Mobile Flutter - Application voyageurs", "RATP", "Paris",
        "CDI", "mobile-developer", _JUN, _HYBRID, (42000, 50000), 3,
        [("Flutter", True), ("Git", True), ("CI/CD", False)],
        "Vous faites évoluer l'application utilisée chaque jour par des millions de voyageurs franciliens.",
        ["Développer les nouvelles fonctionnalités (info trafic, achat de titres).",
         "Garantir l'accessibilité et la performance de l'application.",
         "Collaborer avec les designers et les équipes API."],
        "1 à 3 ans en développement mobile, Flutter apprécié, sensibilité UX.",
        "https://www.ratp.fr/carrieres/developpeur-flutter",
    ),
    _offer(
        "Pentesteur(se) / Auditeur(rice) sécurité", "Atos", "Rennes",
        "CDI", "cybersecurity-analyst", _INT, _HYBRID, (45000, 55000), 10,
        [("Cybersécurité", True), ("Linux", True), ("Python", False)],
        "Au sein du pôle cybersécurité rennais, vous réalisez des audits pour des clients défense et industrie.",
        ["Mener des tests d'intrusion web, internes et applicatifs.",
         "Rédiger les rapports et restituer les recommandations aux clients.",
         "Participer à la veille et au développement d'outils internes."],
        "Certification OSCP appréciée, 3 ans d'expérience, éligible à l'habilitation défense.",
        "https://atos.net/careers/pentester-rennes",
    ),
    _offer(
        "QA Automation Engineer - E-commerce de seconde main", "Vestiaire Collective", "Paris",
        "CDI", "qa-engineer", _JUN, _HYBRID, (40000, 48000), 5,
        [("TypeScript", True), ("CI/CD", True), ("Git", False)],
        "Vous garantissez la qualité de la plateforme de mode de seconde main.",
        ["Écrire et maintenir les tests end-to-end (Playwright).",
         "Intégrer les campagnes de tests dans la CI.",
         "Travailler avec les squads pour améliorer la stratégie de test."],
        "Première expérience en automatisation des tests, rigueur et esprit d'équipe.",
        "https://careers.vestiairecollective.com/qa-automation",
    ),
    _offer(
        "Développeur(se) Java Spring - Paiements", "Worldline", "Lille",
        "CDI", "backend-developer", _INT, _HYBRID, (45000, 55000), 7,
        [("Java", True), ("Spring Boot", True), ("Kubernetes", False), ("PostgreSQL", False)],
        "Rejoignez l'équipe qui traite des millions de transactions par jour pour les commerçants européens.",
        ["Développer des microservices de paiement hautement disponibles.",
         "Garantir la conformité PCI-DSS et la sécurité du code.",
         "Participer aux astreintes et à l'amélioration de l'observabilité."],
        "3 à 5 ans en Java, intérêt pour les systèmes critiques.",
        "https://jobs.worldline.com/java-developer-lille",
    ),
    _offer(
        "Stage - Data Analyst Télécom", "Bouygues Telecom", "Paris",
        "Stage", "data-scientist", _DEB, _HYBRID, (14000, 16000), 2,
        [("SQL", True), ("Python", True), ("Excel", False)],
        "Au sein de la direction marketing, vous analysez les usages des clients mobiles et box.",
        ["Construire des tableaux de bord de suivi des offres.",
         "Réaliser des analyses ad hoc sur le churn et la satisfaction.",
         "Présenter vos conclusions aux équipes métiers."],
        "Étudiant(e) en école d'ingénieur ou master data, à l'aise en SQL.",
        "https://www.bouyguestelecom-recrute.fr/stage-data-analyst",
    ),
    _offer(
        "Ingénieur(e) DevOps Freelance - Kubernetes", "Iliad (Free)", "Paris",
        "Freelance", "devops-engineer", _SEN, _REMOTE, (100000, 130000), 4,
        [("Kubernetes", True), ("Terraform", True), ("Linux", True), ("Go", False)],
        "Mission de 6 mois en full remote pour accompagner la migration d'applications vers une plateforme Kubernetes interne.",
        ["Concevoir les chartes Helm et les pipelines GitOps.",
         "Automatiser le provisioning avec Terraform.",
         "Former les équipes de développement aux bonnes pratiques."],
        "5 ans+ en DevOps, expertise Kubernetes en production, statut freelance.",
        "https://www.iliad.fr/missions/devops-kubernetes",
    ),
    _offer(
        "Product Owner - Énergies renouvelables", "EDF", "Lyon",
        "CDI", "product-manager", _INT, _HYBRID, (48000, 58000), 11,
        [("Gestion de projet", True), ("SQL", False), ("Figma", False)],
        "Vous pilotez le produit numérique de suivi des installations solaires des particuliers.",
        ["Recueillir les besoins utilisateurs et prioriser le backlog.",
         "Rédiger les user stories avec l'équipe de développement.",
         "Mesurer l'adoption et l'impact des fonctionnalités."],
        "3 ans d'expérience en tant que PO, certification Scrum appréciée.",
        "https://www.edf.fr/edf-recrute/product-owner-lyon",
    ),
    _offer(
        "Développeur(se) Gameplay Unity / C#", "Ubisoft", "Annecy",
        "CDI", "frontend-developer", _JUN, _ON_SITE, (38000, 46000), 8,
        [("C#", True), ("Unity", True), ("Git", False)],
        "Le studio d'Annecy recherche un(e) développeur(se) gameplay pour un nouveau projet de jeu de glisse.",
        ["Implémenter les mécaniques de jeu avec les game designers.",
         "Optimiser les performances sur consoles et PC.",
         "Participer aux playtests et itérer sur le ressenti joueur."],
        "1 à 3 ans en développement de jeux, portfolio ou projets personnels à présenter.",
        "https://www.ubisoft.com/careers/gameplay-developer-annecy",
    ),
    _offer(
        "Ingénieur(e) Vision par Ordinateur - Aéronautique", "Safran", "Paris",
        "CDI", "data-scientist", _INT, _HYBRID, (50000, 60000), 13,
        [("Python", True), ("PyTorch", True), ("Machine Learning", True), ("C++", False)],
        "Vous concevez des algorithmes d'inspection automatique des pièces moteurs.",
        ["Développer et entraîner des modèles de détection de défauts.",
         "Industrialiser les modèles sur des équipements embarqués.",
         "Collaborer avec les experts qualité et production."],
        "Doctorat ou 3 ans d'expérience en vision par ordinateur, nationalité UE requise.",
        "https://www.safran-group.com/careers/computer-vision-engineer",
    ),
    # ============= RH, finance, logistique, design (10) =============
    _offer(
        "Alternance - Chargé(e) de recrutement", "Teleperformance", "Lille",
        "Alternance", "hr-specialist", _DEB, _HYBRID, (13000, 18000), 2,
        [("Recrutement", True), ("SIRH", False), ("Anglais professionnel", False)],
        "Vous participez au recrutement de conseillers clients multilingues pour nos centres lillois.",
        ["Rédiger et diffuser les annonces.",
         "Présélectionner les candidats et mener les entretiens téléphoniques.",
         "Organiser les sessions de recrutement collectif."],
        "Étudiant(e) en master RH, aisance relationnelle et sens de l'organisation.",
        "https://www.teleperformance.com/careers/alternance-recrutement-lille",
    ),
    _offer(
        "Responsable Ressources Humaines - BTP", "Eiffage", "Lyon",
        "CDI", "hr-specialist", _SEN, _ON_SITE, (55000, 65000), 17,
        [("Droit social", True), ("Recrutement", True), ("SIRH", False)],
        "Vous accompagnez une direction régionale de 1 200 collaborateurs, dont une majorité de compagnons de chantier.",
        ["Piloter le dialogue social et les instances représentatives.",
         "Accompagner les managers sur le recrutement, la formation et la gestion des carrières.",
         "Déployer la politique sécurité et qualité de vie au travail."],
        "5 ans+ en RH généraliste, idéalement en environnement industriel ou BTP.",
        "https://www.eiffage.com/carrieres/responsable-rh-lyon",
    ),
    _offer(
        "Gestionnaire de paie (CDD 6 mois)", "Cabinet Paie Conseil", "Tours",
        "CDD", "hr-specialist", _JUN, _HYBRID, (28000, 32000), 5,
        [("Paie", True), ("Droit social", True), ("Excel", False)],
        "Cabinet spécialisé en externalisation de la paie, nous gérons 3 000 bulletins par mois pour des PME.",
        ["Établir les paies d'un portefeuille de clients multi-conventions.",
         "Réaliser les déclarations sociales (DSN).",
         "Conseiller les clients sur les questions de droit social courant."],
        "BTS/DCG ou titre de gestionnaire de paie, 2 ans d'expérience.",
        "https://paie-conseil-tours.fr/recrutement/gestionnaire-paie",
    ),
    _offer(
        "Comptable Général(e) (CDI)", "Cabinet Fiduciaire Martin", "Le Mans",
        "CDI", "finance-accountant", _INT, _HYBRID, (32000, 38000), 10,
        [("Comptabilité", True), ("Excel", True)],
        "Cabinet d'expertise comptable de 25 personnes, nous accompagnons artisans, commerçants et professions libérales.",
        ["Tenir la comptabilité et réviser les comptes d'un portefeuille de clients.",
         "Établir bilans, liasses fiscales et déclarations de TVA.",
         "Être l'interlocuteur(rice) privilégié(e) des dirigeants."],
        "BTS/DCG comptabilité, 3 ans d'expérience en cabinet.",
        "https://fiduciaire-martin.fr/emploi/comptable",
    ),
    _offer(
        "Contrôleur(se) de gestion industriel(le)", "Stellantis", "Rennes",
        "CDI", "finance-accountant", _INT, _ON_SITE, (45000, 52000), 14,
        [("Contrôle de gestion", True), ("SAP", True), ("Excel", True)],
        "Sur le site de production de La Janais, vous pilotez la performance économique de l'usine.",
        ["Élaborer le budget et les prévisions du site.",
         "Analyser les coûts de production et les écarts.",
         "Accompagner les projets de réduction de coûts."],
        "Bac+5 école de commerce ou d'ingénieur, 3 ans en contrôle de gestion industriel.",
        "https://www.stellantis.com/careers/controleur-gestion-rennes",
    ),
    _offer(
        "Stage - Auditeur(rice) financier(ère)", "Audit & Partenaires", "Bordeaux",
        "Stage", "finance-accountant", _DEB, _ON_SITE, (12000, 15000), 1,
        [("Comptabilité", True), ("Excel", True)],
        "Cabinet d'audit indépendant, nous certifions les comptes d'ETI et d'associations du Sud-Ouest.",
        ["Participer aux missions de commissariat aux comptes.",
         "Réaliser les contrôles sur les cycles achats, ventes et trésorerie.",
         "Rédiger les notes de synthèse."],
        "Étudiant(e) en master CCA ou école de commerce, rigueur et curiosité.",
        "https://audit-partenaires.fr/stages/auditeur",
    ),
    _offer(
        "Responsable d'entrepôt e-commerce", "Amazon", "Lyon",
        "CDI", "supply-chain", _INT, _ON_SITE, (48000, 56000), 7,
        [("Gestion de stocks", True), ("WMS", True), ("Excel", True)],
        "Vous managez une équipe de 80 personnes sur un centre de distribution de la région lyonnaise.",
        ["Piloter la productivité et la qualité des flux réception et expédition.",
         "Animer les équipes et développer les talents.",
         "Mener des projets d'amélioration continue (Lean)."],
        "3 ans+ de management en logistique, culture de la donnée et de la sécurité.",
        "https://www.amazon.jobs/fr/responsable-entrepot-lyon",
    ),
    _offer(
        "Alternance - Approvisionneur(se) ferroviaire", "Alstom", "Strasbourg",
        "Alternance", "supply-chain", _DEB, _ON_SITE, (14000, 19000), 6,
        [("SAP", False), ("Gestion de stocks", True), ("Excel", True)],
        "Sur notre site alsacien, vous sécurisez l'approvisionnement des composants pour la fabrication de trains régionaux.",
        ["Passer les commandes et suivre les délais fournisseurs.",
         "Anticiper les ruptures en lien avec la planification.",
         "Mettre à jour les indicateurs de performance achats."],
        "Étudiant(e) en supply chain ou achats, rigoureux(se) et réactif(ve).",
        "https://www.alstom.com/careers/alternance-approvisionneur",
    ),
    _offer(
        "UX/UI Designer - Plateforme photo", "Meero", "Paris",
        "CDI", "ux-designer", _JUN, _HYBRID, (40000, 48000), 3,
        [("Figma", True), ("UX Research", True), ("Adobe Creative Suite", False)],
        "Vous concevez les parcours des photographes et des clients sur la plateforme Meero.",
        ["Mener des interviews utilisateurs et des tests d'utilisabilité.",
         "Concevoir wireframes, prototypes et maquettes haute fidélité.",
         "Faire évoluer le design system avec les développeurs."],
        "1 à 3 ans en product design, portfolio démontrant votre démarche UX.",
        "https://www.meero.com/careers/ux-ui-designer",
    ),
    _offer(
        "UX Researcher - EdTech (Full remote)", "OpenClassrooms", "Paris",
        "CDI", "ux-designer", _INT, _REMOTE, (45000, 55000), 5,
        [("UX Research", True), ("Figma", False), ("Anglais professionnel", True)],
        "OpenClassrooms forme des centaines de milliers d'apprenants en ligne. Vous éclairez les décisions produit par la recherche utilisateur.",
        ["Planifier et conduire des études qualitatives et quantitatives.",
         "Synthétiser les insights et les partager aux équipes produit.",
         "Diffuser une culture de la recherche utilisateur dans l'entreprise."],
        "3 à 5 ans en UX research, maîtrise des méthodes mixtes, anglais courant.",
        "https://openclassrooms.com/fr/careers/ux-researcher",
    ),
]

OFFERS_SEED_DATA.extend(ADDITIONAL_OFFERS)

# ---------------------------------------------------------------------------
# 3. Fonction principale de seed
# ---------------------------------------------------------------------------

def seed_reference_data(db: Session) -> dict[str, dict[str, Any]]:
    """Crée les données de référence si nécessaire et renvoie les dictionnaires de correspondance."""

    # 1. Types de contrat
    contract_map: dict[str, ContractType] = {}
    for name in CONTRACT_TYPES:
        row = db.scalar(select(ContractType).where(ContractType.name == name))
        if row is None:
            row = ContractType(name=name)
            db.add(row)
            db.flush()
        contract_map[name] = row

    # 2. Niveaux d'expérience
    experience_map: dict[str, Experience] = {}
    for item in EXPERIENCES:
        row = db.scalar(select(Experience).where(Experience.name == item["name"]))
        if row is None:
            row = Experience(
                name=item["name"],
                min_years=item["min_years"],
                max_years=item["max_years"],
            )
            db.add(row)
            db.flush()
        experience_map[item["name"]] = row

    # 3. Rôles métier
    role_map: dict[str, JobRole] = {}
    for item in JOB_ROLES:
        row = db.scalar(select(JobRole).where(JobRole.code == item["code"]))
        if row is None:
            row = JobRole(code=item["code"], name=item["name"])
            db.add(row)
            db.flush()
        role_map[item["code"]] = row

    # 4. Compétences
    skill_map: dict[str, Skill] = {}
    for item in SKILLS:
        row = db.scalar(select(Skill).where(Skill.slug == item["slug"]))
        if row is None:
            row = Skill(name=item["name"], slug=item["slug"])
            db.add(row)
            db.flush()
        skill_map[item["name"]] = row

    db.commit()

    return {
        "contracts": contract_map,
        "experiences": experience_map,
        "roles": role_map,
        "skills": skill_map,
    }


def seed_job_offers(app: FastAPI) -> int:
    """
    Insère les offres d'emploi fictives en base de données.

    Les embeddings sont calculés avec create_offer_embedding, donc avec le
    modèle chargé dans app.state.ml_model : il doit être chargé avant l'appel.
    """
    # create_offer_embedding attend une Request ; au démarrage il n'y en a pas,
    # on lui passe un objet qui expose seulement request.app.state.ml_model.
    request_like = SimpleNamespace(app=app)

    with session_local() as db:
        ref_data = seed_reference_data(db)

        # Dictionnaires d'entreprises et localisations
        companies = {c.name.lower(): c for c in db.scalars(select(Company)).all()}
        
        # Pour les villes, récupérer la première location correspondant au nom
        cities = sorted({item["city"] for item in OFFERS_SEED_DATA})
        location_map = {}
        for city in cities:
            loc = db.scalars(select(Location).where(Location.name == city).limit(1)).first()
            if loc:
                location_map[city] = loc

        now = datetime.now(UTC)
        created_count = 0

        for item in OFFERS_SEED_DATA:
            # Vérifier si l'offre existe déjà par son titre
            existing_offer = db.scalar(select(JobOffer).where(JobOffer.title == item["title"]))
            if existing_offer is not None:
                continue

            comp = companies.get(item["company"].lower())
            if comp is None:
                # Créer l'entreprise si absente
                comp = Company(name=item["company"])
                db.add(comp)
                db.flush()
                companies[item["company"].lower()] = comp

            loc = location_map.get(item["city"])
            contract = ref_data["contracts"].get(item["contract"])
            role = ref_data["roles"].get(item["role"])
            exp = ref_data["experiences"].get(item["experience"])

            published = now - timedelta(days=item.get("days_ago", 1))
            expires = now + timedelta(days=60)
            start_d = (now + timedelta(days=30)).date()

            is_active = item.get("active", True)
            is_confirmed = item.get("is_confirmed", True)
            closed_at = now - timedelta(days=item.get("closed_ago", 5)) if not is_active else None

            offer = JobOffer(
                company_id=comp.id,
                location_id=loc.id if loc else None,
                contract_type_id=contract.id if contract else None,
                job_role_id=role.id if role else None,
                experience_id=exp.id if exp else None,
                title=item["title"],
                description=item["description"],
                remote_level=item.get("remote_level", 1),
                application_url=item["application_url"],
                start_date=start_d,
                salary_min=item.get("salary_min"),
                salary_max=item.get("salary_max"),
                active=is_active,
                is_confirmed=is_confirmed,
                published_at=published,
                expires_at=expires,
                closed_at=closed_at,
            )

            # Les compétences passent par la relation offer.skills pour être
            # visibles par create_offer_string_feature avant le flush.
            for skill_name, is_necessary in item.get("skills", []):
                skill = ref_data["skills"].get(skill_name)
                if skill:
                    offer.skills.append(JobSkill(skill=skill, is_necessary=is_necessary))

            create_offer_embedding(offer, request_like)

            db.add(offer)
            db.flush()

            created_count += 1

        db.commit()
        print(f"[SEED] ✅ {created_count} offres d'emploi ajoutées avec succès.")
        return created_count


if __name__ == "__main__":
    from sentence_transformers import SentenceTransformer

    from app.main import _MODEL_NAME

    standalone_app = FastAPI()
    standalone_app.state.ml_model = SentenceTransformer(_MODEL_NAME)
    count = seed_job_offers(standalone_app)
    print(f"Total offres traitées : {count}")
