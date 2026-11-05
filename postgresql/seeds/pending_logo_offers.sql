-- Offres entierement fictives utilisant les noms et domaines d'entreprises reelles.
-- Reservees aux tests de logos : aucune offre ni condition d'emploi n'est authentique.
-- Relancable sans doublons et sans reinitialiser les decisions de moderation.
-- Les URL Logo.dev suivent GetLogoViaWebsite ; aucun token n'est stocke ici.
-- Execution depuis la racine du projet :
-- podman compose exec -T postgresql sh -c 'psql -X -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB"' < postgresql/seeds/pending_logo_offers.sql

BEGIN;

CREATE TEMP TABLE demo_pending_logo_offers (
    slug text PRIMARY KEY,
    company_name text NOT NULL,
    domain text NOT NULL UNIQUE,
    title text NOT NULL,
    contract text NOT NULL,
    remote_level integer NOT NULL,
    skill_slugs text[] NOT NULL
) ON COMMIT DROP;

INSERT INTO demo_pending_logo_offers VALUES
    ('github', 'GitHub', 'github.com', 'Développeur backend — test logo GitHub', 'CDI', 1,
     ARRAY['python', 'git', 'postgresql']),
    ('gitlab', 'GitLab', 'gitlab.com', 'Ingénieur DevOps — test logo GitLab', 'CDI', 2,
     ARRAY['docker', 'linux', 'git']),
    ('microsoft', 'Microsoft', 'microsoft.com', 'Stage développement web — test logo Microsoft', 'Stage', 1,
     ARRAY['typescript', 'react', 'git']),
    ('google', 'Google', 'google.com', 'Développeur Python — test logo Google', 'CDI', 1,
     ARRAY['python', 'sql', 'git']),
    ('spotify', 'Spotify', 'spotify.com', 'Alternance frontend — test logo Spotify', 'Alternance', 1,
     ARRAY['react', 'typescript', 'css']),
    ('netflix', 'Netflix', 'netflix.com', 'Développeur plateforme — test logo Netflix', 'CDI', 2,
     ARRAY['python', 'docker', 'linux']),
    ('airbnb', 'Airbnb', 'airbnb.com', 'Stage fullstack — test logo Airbnb', 'Stage', 1,
     ARRAY['react', 'python', 'postgresql']),
    ('stripe', 'Stripe', 'stripe.com', 'Développeur API — test logo Stripe', 'CDI', 1,
     ARRAY['python', 'postgresql', 'git']);

INSERT INTO contract_type (name)
SELECT DISTINCT contract FROM demo_pending_logo_offers
ON CONFLICT (name) DO NOTHING;

INSERT INTO skill (name, slug) VALUES
    ('Python', 'python'), ('Git', 'git'), ('PostgreSQL', 'postgresql'),
    ('Docker', 'docker'), ('Linux', 'linux'), ('TypeScript', 'typescript'),
    ('React', 'react'), ('SQL', 'sql'), ('CSS', 'css')
ON CONFLICT (slug) DO NOTHING;

-- Reutiliser une entreprise existante dont le domaine correspond.
INSERT INTO company (name, url_website, url_logo)
SELECT demo.company_name, 'https://' || demo.domain, 'https://img.logo.dev/' || demo.domain
FROM demo_pending_logo_offers demo
WHERE NOT EXISTS (
    SELECT 1 FROM company existing
    WHERE substring(lower(existing.url_website) FROM '^https?://(?:www\.)?([^/:?#]+)') = demo.domain
);

-- Choisir une seule entreprise meme si la base contient deja des doublons.
CREATE TEMP TABLE demo_logo_companies ON COMMIT DROP AS
SELECT demo.slug, matched.id AS company_id
FROM demo_pending_logo_offers demo
CROSS JOIN LATERAL (
    SELECT existing.id FROM company existing
    WHERE substring(lower(existing.url_website) FROM '^https?://(?:www\.)?([^/:?#]+)') = demo.domain
    ORDER BY existing.id
    LIMIT 1
) matched;

-- Completer seulement les logos absents ; conserver ceux deja renseignes.
UPDATE company
SET url_logo = 'https://img.logo.dev/' || demo.domain
FROM demo_logo_companies matched
JOIN demo_pending_logo_offers demo ON demo.slug = matched.slug
WHERE company.id = matched.company_id
  AND nullif(btrim(company.url_logo), '') IS NULL;

INSERT INTO job_offer (
    company_id, submitted_by_user_id, location_id, contract_type_id,
    title, description, remote_level, application_url, start_date,
    salary_min, salary_max, active, is_confirmed, published_at,
    expires_at, closed_at, created_at, updated_at
)
SELECT
    matched.company_id,
    (SELECT id FROM "user" WHERE role IN ('staff', 'admin') ORDER BY id LIMIT 1),
    (SELECT id FROM location WHERE name = 'Paris' ORDER BY id LIMIT 1),
    contract_type.id,
    '[FICTIF - LOGO] ' || demo.title,
    'Offre entièrement fictive, créée uniquement pour tester les logos et la modération. '
        || 'Le nom et le domaine de ' || demo.company_name || ' sont réels, mais cette entreprise '
        || 'n''a pas publié cette annonce. Le poste, le contrat, la localisation et les modalités '
        || 'sont des données de démonstration. Aucun recrutement réel et aucune candidature à envoyer.',
    demo.remote_level,
    'https://offres-fictives.example/logos/' || demo.slug,
    CURRENT_DATE + 30,
    NULL,
    NULL,
    TRUE,
    FALSE,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP + INTERVAL '60 days',
    NULL,
    CURRENT_TIMESTAMP,
    CURRENT_TIMESTAMP
FROM demo_pending_logo_offers demo
JOIN demo_logo_companies matched ON matched.slug = demo.slug
JOIN contract_type ON contract_type.name = demo.contract
WHERE NOT EXISTS (
    SELECT 1 FROM job_offer existing
    WHERE existing.application_url = 'https://offres-fictives.example/logos/' || demo.slug
)
RETURNING id, title, active, is_confirmed;

INSERT INTO job_skill (job_offer_id, skill_id, is_necessary)
SELECT offer.id, skill.id, requested.position = 1
FROM demo_pending_logo_offers demo
JOIN job_offer offer ON offer.application_url = 'https://offres-fictives.example/logos/' || demo.slug
CROSS JOIN LATERAL unnest(demo.skill_slugs) WITH ORDINALITY AS requested(slug, position)
JOIN skill ON skill.slug = requested.slug
ON CONFLICT (job_offer_id, skill_id) DO NOTHING;

SELECT offer.id, company.name, offer.is_confirmed, offer.active,
       nullif(btrim(company.url_logo), '') IS NOT NULL AS has_logo,
       (SELECT count(*) FROM job_skill WHERE job_offer_id = offer.id) AS skill_count
FROM demo_pending_logo_offers demo
JOIN job_offer offer ON offer.application_url = 'https://offres-fictives.example/logos/' || demo.slug
JOIN company ON company.id = offer.company_id
ORDER BY demo.slug;

COMMIT;
