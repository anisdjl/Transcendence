/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   mockJobOffers.ts                                   :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/12 16:50:30 by arouland          #+#    #+#             */
/*   Updated: 2026/10/20 14:54:23 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import type { JobOffer } from "../types/jobOffer";

export const mockJobOffers: JobOffer[] = [
    {
        id: 101,
        external_id: "demo-101",

        title: "Développeur·se backend",
        description: [
            "Atelier développe des outils de gestion pour les indépendants et les petites entreprises.",
            "Vous participerez au développement de services Python, à la conception des endpoints et à la maintenance de la base de données.",
            "Vous travaillerez avec l’équipe sur les tests, la documentation et les revues de code.",
        ].join("\n\n"),

        company: {
            id: 12,
            name: "Atelier",
            url_website: null,
        },

        source: {
            id: 1,
            code: "demo-partner",
            name: "Source partenaire — démo",
        },

        submitted_by_user_id: null,

        contract_type: {
            id: 1,
            name: "Stage",
        },

        job_role: {
            id: 1,
            code: "backend-developer",
            name: "Développement backend",
        },

        sector: {
            id: 1,
            code: "software",
            name: "Édition de logiciels",
        },

        location: {
            id: 1,
            name: "Paris",
            postcode: "75011",
        },

        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: null,
        start_date: "2026-11-02",

        status: "published",

        published_at: "2026-10-08T09:00:00Z",
        created_at: "2026-10-07T15:00:00Z",
        updated_at: "2026-10-08T09:00:00Z",

        skills: [
            {
                id: 1,
                name: "Python",
                slug: "python",
                is_necessary: true,
            },
            {
                id: 2,
                name: "FastAPI",
                slug: "fastapi",
                is_necessary: false,
            },
            {
                id: 3,
                name: "SQL",
                slug: "sql",
                is_necessary: true,
            },
        ],

        is_saved: false,
    },
    {
        id: 101,
        external_id: "demo-101",

        title: "Développeur·se backend",
        description: [
            "Atelier développe des outils de gestion pour les indépendants et les petites entreprises.",
            "Vous participerez au développement de services Python, à la conception des endpoints et à la maintenance de la base de données.",
            "Vous travaillerez avec l’équipe sur les tests, la documentation et les revues de code.",
        ].join("\n\n"),

        company: {
            id: 12,
            name: "Atelier",
            url_website: null,
        },

        source: {
            id: 1,
            code: "demo-partner",
            name: "Source partenaire — démo",
        },

        submitted_by_user_id: null,

        contract_type: {
            id: 1,
            name: "Stage",
        },

        job_role: {
            id: 1,
            code: "backend-developer",
            name: "Développement backend",
        },

        sector: {
            id: 1,
            code: "software",
            name: "Édition de logiciels",
        },

        location: {
            id: 1,
            name: "Paris",
            postcode: "75011",
        },

        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: null,
        start_date: "2026-11-02",

        status: "published",

        published_at: "2026-10-08T09:00:00Z",
        created_at: "2026-10-07T15:00:00Z",
        updated_at: "2026-10-08T09:00:00Z",

        skills: [
            {
                id: 1,
                name: "Python",
                slug: "python",
                is_necessary: true,
            },
            {
                id: 2,
                name: "FastAPI",
                slug: "fastapi",
                is_necessary: false,
            },
            {
                id: 3,
                name: "SQL",
                slug: "sql",
                is_necessary: true,
            },
        ],

        is_saved: false,
    },
    {
        id: 101,
        external_id: "demo-101",

        title: "Développeur·se backend",
        description: [
            "Atelier développe des outils de gestion pour les indépendants et les petites entreprises.",
            "Vous participerez au développement de services Python, à la conception des endpoints et à la maintenance de la base de données.",
            "Vous travaillerez avec l’équipe sur les tests, la documentation et les revues de code.",
        ].join("\n\n"),

        company: {
            id: 12,
            name: "Atelier",
            url_website: null,
        },

        source: {
            id: 1,
            code: "demo-partner",
            name: "Source partenaire — démo",
        },

        submitted_by_user_id: null,

        contract_type: {
            id: 1,
            name: "Stage",
        },

        job_role: {
            id: 1,
            code: "backend-developer",
            name: "Développement backend",
        },

        sector: {
            id: 1,
            code: "software",
            name: "Édition de logiciels",
        },

        location: {
            id: 1,
            name: "Paris",
            postcode: "75011",
        },

        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: null,
        start_date: "2026-11-02",

        status: "published",

        published_at: "2026-10-08T09:00:00Z",
        created_at: "2026-10-07T15:00:00Z",
        updated_at: "2026-10-08T09:00:00Z",

        skills: [
            {
                id: 1,
                name: "Python",
                slug: "python",
                is_necessary: true,
            },
            {
                id: 2,
                name: "FastAPI",
                slug: "fastapi",
                is_necessary: false,
            },
            {
                id: 3,
                name: "SQL",
                slug: "sql",
                is_necessary: true,
            },
        ],

        is_saved: false,
    },
    {
        id: 101,
        external_id: "demo-101",

        title: "Développeur·se backend",
        description: [
            "Atelier développe des outils de gestion pour les indépendants et les petites entreprises.",
            "Vous participerez au développement de services Python, à la conception des endpoints et à la maintenance de la base de données.",
            "Vous travaillerez avec l’équipe sur les tests, la documentation et les revues de code.",
        ].join("\n\n"),

        company: {
            id: 12,
            name: "Atelier",
            url_website: null,
        },

        source: {
            id: 1,
            code: "demo-partner",
            name: "Source partenaire — démo",
        },

        submitted_by_user_id: null,

        contract_type: {
            id: 1,
            name: "Stage",
        },

        job_role: {
            id: 1,
            code: "backend-developer",
            name: "Développement backend",
        },

        sector: {
            id: 1,
            code: "software",
            name: "Édition de logiciels",
        },

        location: {
            id: 1,
            name: "Paris",
            postcode: "75011",
        },

        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: null,
        start_date: "2026-11-02",

        status: "published",

        published_at: "2026-10-08T09:00:00Z",
        created_at: "2026-10-07T15:00:00Z",
        updated_at: "2026-10-08T09:00:00Z",

        skills: [
            {
                id: 1,
                name: "Python",
                slug: "python",
                is_necessary: true,
            },
            {
                id: 2,
                name: "FastAPI",
                slug: "fastapi",
                is_necessary: false,
            },
            {
                id: 3,
                name: "SQL",
                slug: "sql",
                is_necessary: true,
            },
        ],

        is_saved: false,
    },

    {
        id: 102,
        external_id: null,

        title: "Ingénieur·e logiciel junior",
        description: null,

        company: {
            id: 13,
            name: "Kanso",
            url_website: null,
        },

        source: {
            id: 2,
            code: "demo-community",
            name: "Communauté — démo",
        },

        submitted_by_user_id: 42,

        contract_type: null,
        job_role: null,
        sector: null,
        location: null,

        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: null,
        start_date: null,

        status: "published",

        published_at: null,
        created_at: "2026-10-09T10:00:00Z",
        updated_at: "2026-10-09T10:00:00Z",

        skills: [],

        is_saved: true,
    },

    {
        id: 103,
        external_id: "demo-103",

        title:
            "Développeur·se fullstack — applications pédagogiques et outils de suivi des parcours de formation",

        description: [
            "Octave conçoit des applications web accessibles pour accompagner les apprenants et faciliter le travail des équipes de formation.",
            "Vous développerez des interfaces React et participerez à leur connexion aux services backend.",
            "Les fonctionnalités devront fonctionner sur ordinateur, tablette et mobile.",
            "Vous contribuerez également aux tests, à la documentation et à l’amélioration de l’accessibilité.",
        ].join("\n\n"),

        company: {
            id: 14,
            name: "Octave",
            url_website: null,
        },

        source: {
            id: 1,
            code: "demo-partner",
            name: "Source partenaire — démo",
        },

        submitted_by_user_id: null,

        contract_type: {
            id: 2,
            name: "Alternance",
        },

        job_role: {
            id: 2,
            code: "fullstack-developer",
            name: "Développement fullstack",
        },

        sector: {
            id: 2,
            code: "education",
            name: "Éducation et formation",
        },

        location: {
            id: 2,
            name: "Aix-en-Provence",
            postcode: "13100",
        },

        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: null,
        start_date: null,

        status: "published",

        published_at: "2026-10-07T14:00:00Z",
        created_at: "2026-10-06T08:30:00Z",
        updated_at: "2026-10-07T14:00:00Z",

        skills: [
            {
                id: 4,
                name: "React",
                slug: "react",
                is_necessary: true,
            },
            {
                id: 5,
                name: "TypeScript",
                slug: "typescript",
                is_necessary: true,
            },
            {
                id: 6,
                name: "PostgreSQL",
                slug: "postgresql",
                is_necessary: false,
            },
        ],

        is_saved: false,
    },
];