"""
Test embeddings

Pytest rules:
- file name must start with test_
- testing functions must start with test_
- testing functions must use assert
- testing class must start with Test (no __init__)
"""

import pytest

# ====================================================
# Fixtures (fake data)
# ====================================================


@pytest.fixture
def fake_user():
    """
    Simplified user class.
    """
    return [
        {
            "id": 1,
            "education": [
                {
                    "school_name": "42 Paris",
                    "diploma": "Architecte Logiciel",
                    "higher_education_level": "Master",
                    "description": "Conception, développement d'un serveur web HTTP et \
d'un systeme de recommendation en machine learning.",
                    "start_year": 2025,
                    "graduation_year": 2026,
                },
                {
                    "school_name": "Paris Dauphine",
                    "diploma": "Financial Engineering",
                    "higher_education_level": "Master",
                    "description": "Conception, développement d'un serveur web HTTP et \
d'un systeme de recommendation en machine learning.",
                    "start_year": 2016,
                    "graduation_year": 2020,
                },
            ],
            "professional_experiences": [
                {
                    "company_name": "France Télévisions Publicité",
                    "job_title": "Marketing Product Owner - Apprentissage",
                    "sector": "Régie publicitaire et médias",
                    "description": "Participation aux stratégies marketing et\
 à la promotion des offres publicitaires.",
                    "start_year": 2021,
                    "graduation_year": 2022,
                },
                {
                    "company_name": "France Télévisions Publicité",
                    "job_title": "Commercial",
                    "sector": "Régie publicitaire et médias",
                    "description": "Développement commercial et gestion des\
 relations avec les annonceurs.",
                    "start_year": 2022,
                    "graduation_year": 2025,
                },
            ],
            "skills": ["Python", "C++", "AI Engineering", "Relation Client"],
            "embedding": None,
        },
    ]


@pytest.fixture
def fake_job_offers():
    return [
        {
            "company_name": "TechNova",
            "job_title": "Développeur Python Backend",
            "job_description": "Conception et maintenance d'API pour une plateforme SaaS.",
            "required_skills": ["Python", "Django", "PostgreSQL", "Docker"],
            "salary_range": "45 000 - 55 000 € brut annuel",
            "publication_date": "2025-01-10",
            "contract_type": "CDI",
        },
        {
            "company_name": "DataVision",
            "job_title": "Data Scientist",
            "job_description": "Développement de modèles prédictifs et analyse de données métier.",
            "required_skills": ["Python", "Machine Learning", "SQL", "scikit-learn"],
            "salary_range": "50 000 - 65 000 € brut annuel",
            "publication_date": "2025-01-12",
            "contract_type": "CDI",
        },
        {
            "company_name": "GreenEnergy Solutions",
            "job_title": "Ingénieur DevOps",
            "job_description": "Automatisation des déploiements et amélioration de la disponibilité des services.",
            "required_skills": ["AWS", "Kubernetes", "Terraform", "CI/CD"],
            "salary_range": "55 000 - 70 000 € brut annuel",
            "publication_date": "2025-01-15",
            "contract_type": "CDI",
        },
        {
            "company_name": "Studio Pixel",
            "job_title": "Développeur Frontend React",
            "job_description": "Création d'interfaces web accessibles et performantes.",
            "required_skills": ["JavaScript", "TypeScript", "React", "CSS"],
            "salary_range": "40 000 - 52 000 € brut annuel",
            "publication_date": "2025-01-18",
            "contract_type": "CDI",
        },
        {
            "company_name": "FinSecure",
            "job_title": "Ingénieur Cybersécurité",
            "job_description": "Protection des infrastructures et participation aux audits de sécurité.",
            "required_skills": ["Linux", "Réseaux", "SIEM", "Tests d'intrusion"],
            "salary_range": "52 000 - 68 000 € brut annuel",
            "publication_date": "2025-01-20",
            "contract_type": "CDI",
        },
        {
            "company_name": "Mobilité Urbaine",
            "job_title": "Product Manager",
            "job_description": "Définition de la stratégie produit et coordination des équipes techniques.",
            "required_skills": ["Gestion de produit", "Agile", "Roadmap", "Analyse utilisateur"],
            "salary_range": "48 000 - 60 000 € brut annuel",
            "publication_date": "2025-01-22",
            "contract_type": "CDI",
        },
        {
            "company_name": "CloudFactory",
            "job_title": "Ingénieur Cloud Junior",
            "job_description": "Accompagnement des projets de migration vers le cloud.",
            "required_skills": ["Azure", "Linux", "Réseaux", "PowerShell"],
            "salary_range": "38 000 - 45 000 € brut annuel",
            "publication_date": "2025-01-25",
            "contract_type": "CDD",
        },
        {
            "company_name": "HealthConnect",
            "job_title": "Développeur Mobile",
            "job_description": "Développement et évolution d'une application mobile de santé.",
            "required_skills": ["Flutter", "Dart", "REST", "Git"],
            "salary_range": "42 000 - 55 000 € brut annuel",
            "publication_date": "2025-01-28",
            "contract_type": "CDI",
        },
        {
            "company_name": "MediaLab",
            "job_title": "UX/UI Designer",
            "job_description": "Conception d'expériences numériques centrées sur les utilisateurs.",
            "required_skills": ["Figma", "Recherche utilisateur", "Prototypage", "Design system"],
            "salary_range": "36 000 - 48 000 € brut annuel",
            "publication_date": "2025-02-01",
            "contract_type": "Freelance",
        },
        {
            "company_name": "LogiTrack",
            "job_title": "Analyste Business Intelligence",
            "job_description": "Création de tableaux de bord et accompagnement des décisions stratégiques.",
            "required_skills": ["SQL", "Power BI", "Excel", "Analyse de données"],
            "salary_range": "40 000 - 52 000 € brut annuel",
            "publication_date": "2025-02-04",
            "contract_type": "CDI",
        },
    ]
# function we want to test


def func_test(a: int, b: int) -> int:
    return 3

# testing functions


def test_add_positive_numbers():
    assert func_test(2, 3) == 5

# testing functions


def test_add_negative_numbers():
    assert func_test(-2, -3) == -5


def main():
    pass


if __name__ == "__main__":
    main()
