"""
Script de seed pour peupler la base de données avec des offres d'emploi fictives réalistes,
ainsi que les types de contrats, niveaux d'expérience, rôles et compétences associés.
"""

from datetime import UTC, date, datetime, timedelta
import math
import random
from typing import Any

import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import session_local
from app.models.company import Company, JobRole
from app.models.experience import Experience
from app.models.job import ContractType, JobOffer
from app.models.location import Location
from app.models.skill import JobSkill, Skill


def _generate_normalized_embedding(seed_str: str) -> list[float]:
    """Génère un vecteur unitaire déterministe de dimension 384 basé sur une graine."""
    rng = random.Random(seed_str)
    raw = [rng.gauss(0.0, 1.0) for _ in range(384)]
    norm = math.sqrt(sum(x * x for x in raw))
    return [float(x / norm) for x in raw]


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


def seed_job_offers() -> int:
    """Insère les offres d'emploi fictives en base de données."""
    with session_local() as db:
        ref_data = seed_reference_data(db)

        # Dictionnaires d'entreprises et localisations
        companies = {c.name.lower(): c for c in db.scalars(select(Company)).all()}
        
        # Pour les villes, récupérer la première location correspondant au nom
        cities = ["Paris", "Lyon", "Marseille", "Bordeaux", "Toulouse", "Nantes", "Lille", "Rennes", "Strasbourg", "Montpellier", "Nice"]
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

            embedding = _generate_normalized_embedding(item["title"])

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
                embedding=embedding,
            )
            db.add(offer)
            db.flush()

            # Ajouter les compétences associées
            for skill_name, is_necessary in item.get("skills", []):
                skill = ref_data["skills"].get(skill_name)
                if skill:
                    db.add(JobSkill(
                        job_offer_id=offer.id,
                        skill_id=skill.id,
                        is_necessary=is_necessary
                    ))

            created_count += 1

        db.commit()
        print(f"[SEED] ✅ {created_count} offres d'emploi ajoutées avec succès.")
        return created_count


if __name__ == "__main__":
    count = seed_job_offers()
    print(f"Total offres traitées : {count}")
