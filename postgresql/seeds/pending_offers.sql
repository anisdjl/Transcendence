-- Offres fictives pour tester la moderation et la pagination (12 offres).
-- Relancable sans doublons et sans reinitialiser les decisions de moderation.
-- Execution depuis la racine du projet :
-- podman compose exec -T postgresql sh -c 'psql -X -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < postgresql/seeds/pending_offers.sql

BEGIN;

CREATE TEMP TABLE demo_pending_offers (
    number integer PRIMARY KEY,
    title text NOT NULL,
    company_name text NOT NULL,
    company_slug text NOT NULL,
    city text NOT NULL,
    contract text NOT NULL,
    remote_level integer NOT NULL,
    salary_min integer,
    salary_max integer,
    description text NOT NULL,
    skills text[] NOT NULL
) ON COMMIT DROP;

INSERT INTO demo_pending_offers VALUES
    (1, 'Développeur backend Python junior', 'Atelier Nuage (fictif)', 'atelier-nuage', 'Paris', 'CDI', 1, 38000, 43000,
     'Concevoir des API FastAPI, maintenir une base PostgreSQL et participer aux revues de code. Accompagnement par un développeur expérimenté.', ARRAY['Python', 'FastAPI', 'PostgreSQL']),
    (2, 'Développeuse frontend React', 'Studio Pixel (fictif)', 'studio-pixel', 'Lyon', 'CDI', 1, 37000, 44000,
     'Développer des interfaces React accessibles et adaptatives. Collaborer avec les équipes produit et design sur un espace client.', ARRAY['React', 'TypeScript', 'CSS']),
    (3, 'Stage développement fullstack', 'Boussole Tech (fictif)', 'boussole-tech', 'Lille', 'Stage', 0, 12000, 15000,
     'Stage de six mois : créer des fonctionnalités web avec React et Python, écrire des tests et découvrir les revues de code.', ARRAY['React', 'Python', 'Git']),
    (4, 'Alternance DevOps junior', 'Hexagone Cloud (fictif)', 'hexagone-cloud', 'Nantes', 'Alternance', 1, 18000, 24000,
     'Automatiser les déploiements, maintenir les conteneurs et améliorer la supervision avec un tuteur dédié.', ARRAY['Docker', 'Linux', 'Git']),
    (5, 'Développeur systèmes C / C++', 'Mistral Logiciels (fictif)', 'mistral-logiciels', 'Toulouse', 'CDI', 0, 39000, 47000,
     'Développer des composants système sous Linux, analyser les performances et renforcer les tests de non-régression.', ARRAY['C', 'C++', 'Linux']),
    (6, 'Data engineer junior', 'Lumen Data (fictif)', 'lumen-data', 'Bordeaux', 'CDI', 2, 40000, 46000,
     'Construire des pipelines de données Python et SQL, contrôler la qualité des données et documenter les traitements.', ARRAY['Python', 'SQL', 'PostgreSQL']),
    (7, 'Développeuse backend Node.js', 'Atelier Nuage (fictif)', 'atelier-nuage', 'Paris', 'CDD', 2, 38000, 45000,
     'CDD de douze mois pour développer des services Node.js et TypeScript. Participer à la conception des API et des tests.', ARRAY['Node.js', 'TypeScript', 'PostgreSQL']),
    (8, 'Stage qualité logicielle et automatisation', 'Studio Pixel (fictif)', 'studio-pixel', 'Lyon', 'Stage', 1, 12000, 14400,
     'Écrire des scénarios de tests, automatiser les parcours critiques et contribuer au suivi des anomalies avec les développeurs.', ARRAY['Python', 'Git', 'SQL']),
    (9, 'Alternance développement web accessible', 'Boussole Tech (fictif)', 'boussole-tech', 'Lille', 'Alternance', 1, 19000, 25000,
     'Créer des interfaces web accessibles, intégrer les maquettes et tester les parcours au clavier avec une équipe pédagogique.', ARRAY['React', 'TypeScript', 'CSS']),
    (10, 'Administratrice systèmes Linux junior', 'Hexagone Cloud (fictif)', 'hexagone-cloud', 'Nantes', 'CDD', 0, 34000, 40000,
     'CDD de six mois : maintenir les serveurs Linux, suivre les sauvegardes et documenter les procédures de déploiement.', ARRAY['Linux', 'Docker', 'Git']),
    (11, 'Développeur outils internes Python', 'Mistral Logiciels (fictif)', 'mistral-logiciels', 'Toulouse', 'CDI', 1, 36000, 42000,
     'Créer des outils internes en Python, automatiser les tâches répétitives et concevoir des API pour les équipes métier.', ARRAY['Python', 'FastAPI', 'Git']),
    (12, 'Stage analyse de données', 'Lumen Data (fictif)', 'lumen-data', 'Bordeaux', 'Stage', 1, NULL, NULL,
     'Explorer des jeux de données de démonstration, préparer des requêtes SQL et présenter des analyses simples avec un tuteur.', ARRAY['Python', 'SQL', 'Git']);

INSERT INTO contract_type (name)
SELECT DISTINCT contract FROM demo_pending_offers
ON CONFLICT (name) DO NOTHING;

INSERT INTO skill (name, slug) VALUES
    ('Python', 'python'), ('FastAPI', 'fastapi'), ('PostgreSQL', 'postgresql'),
    ('React', 'react'), ('TypeScript', 'typescript'), ('CSS', 'css'),
    ('Git', 'git'), ('Docker', 'docker'), ('Linux', 'linux'),
    ('C', 'c'), ('C++', 'cpp'), ('SQL', 'sql'), ('Node.js', 'nodejs')
ON CONFLICT (slug) DO NOTHING;

INSERT INTO company (name, url_website)
SELECT DISTINCT demo.company_name, 'https://' || demo.company_slug || '.example'
FROM demo_pending_offers demo
WHERE NOT EXISTS (
    SELECT 1 FROM company existing
    WHERE existing.name = demo.company_name
      AND existing.url_website = 'https://' || demo.company_slug || '.example'
);

INSERT INTO job_offer (
    company_id, submitted_by_user_id, location_id, contract_type_id,
    title, description, remote_level, application_url, start_date,
    salary_min, salary_max, active, is_confirmed, published_at,
    expires_at, closed_at, created_at, updated_at
)
SELECT
    company.id,
    (SELECT id FROM "user" WHERE role IN ('staff', 'admin') ORDER BY id LIMIT 1),
    location.id,
    contract_type.id,
    '[FICTIF] ' || demo.title,
    'Offre et entreprise fictives, réservées aux tests de validation. '
        || 'Aucun recrutement réel. Les rémunérations indiquées sont annuelles brutes. '
        || demo.description,
    demo.remote_level,
    'https://offres-fictives.example/offres/' || demo.number,
    CURRENT_DATE + 30,
    demo.salary_min,
    demo.salary_max,
    TRUE,
    FALSE,
    CURRENT_TIMESTAMP - (demo.number - 1) * INTERVAL '2 hours',
    CURRENT_TIMESTAMP + INTERVAL '60 days',
    NULL,
    CURRENT_TIMESTAMP - (demo.number - 1) * INTERVAL '2 hours',
    CURRENT_TIMESTAMP - (demo.number - 1) * INTERVAL '2 hours'
FROM demo_pending_offers demo
JOIN company ON company.name = demo.company_name
    AND company.url_website = 'https://' || demo.company_slug || '.example'
JOIN location ON location.name = demo.city
JOIN contract_type ON contract_type.name = demo.contract
WHERE NOT EXISTS (
    SELECT 1 FROM job_offer existing
    WHERE existing.application_url = 'https://offres-fictives.example/offres/' || demo.number
)
RETURNING id, title, active, is_confirmed;

INSERT INTO job_skill (job_offer_id, skill_id, is_necessary)
SELECT offer.id, skill.id, requested.position = 1
FROM demo_pending_offers demo
JOIN job_offer offer ON offer.application_url = 'https://offres-fictives.example/offres/' || demo.number
CROSS JOIN LATERAL unnest(demo.skills) WITH ORDINALITY AS requested(name, position)
JOIN skill ON skill.slug = CASE requested.name
    WHEN 'C++' THEN 'cpp'
    WHEN 'Node.js' THEN 'nodejs'
    ELSE lower(requested.name)
END
ON CONFLICT (job_offer_id, skill_id) DO NOTHING;

COMMIT;
