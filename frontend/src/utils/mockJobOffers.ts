/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   mockJobOffers.ts                                   :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/12 16:50:30 by arouland          #+#    #+#             */
/*   Updated: 2026/10/20 18:38:51 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import type { JobOfferWithSavedState } from "../types/jobOffer";

export const mockJobOffers: JobOfferWithSavedState[] = [
    {
        id: 101,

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
            url_logo: null,
        },

        contract_type: {
            id: 1,
            name: "Stage",
        },

        job_role: {
            id: 1,
            code: "backend-developer",
            name: "Développement backend",
        },

        location: {
            id: 1,
            name: "Paris",
            code_postal: "75011",
            department_code: "75",
            latitude: null,
            longitude: null,
        },

        experience: null,
        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: "https://example.com/offers/101",
        start_date: "2026-11-02T00:00:00Z",

        active: true,
        expires_at: null,
        closed_at: null,

        published_at: "2026-10-08T09:00:00Z",
        created_at: "2026-10-07T15:00:00Z",
        updated_at: "2026-10-08T09:00:00Z",

        skills: [
            {
                skill: {
                    id: 1,
                    name: "Python",
                    slug: "python",
                },
                is_necessary: true,
            },
            {
                skill: {
                    id: 2,
                    name: "FastAPI",
                    slug: "fastapi",
                },
                is_necessary: false,
            },
            {
                skill: {
                    id: 3,
                    name: "SQL",
                    slug: "sql",
                },
                is_necessary: true,
            },
        ],

        is_saved: false,
    },
    {
        id: 111,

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
            url_logo: null,
        },

        contract_type: {
            id: 1,
            name: "Stage",
        },

        job_role: {
            id: 1,
            code: "backend-developer",
            name: "Développement backend",
        },

        location: {
            id: 1,
            name: "Paris",
            code_postal: "75011",
            department_code: "75",
            latitude: null,
            longitude: null,
        },

        experience: null,
        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: "https://example.com/offers/111",
        start_date: "2026-11-02T00:00:00Z",

        active: true,
        expires_at: null,
        closed_at: null,

        published_at: "2026-10-08T09:00:00Z",
        created_at: "2026-10-07T15:00:00Z",
        updated_at: "2026-10-08T09:00:00Z",

        skills: [
            {
                skill: {
                    id: 1,
                    name: "Python",
                    slug: "python",
                },
                is_necessary: true,
            },
            {
                skill: {
                    id: 2,
                    name: "FastAPI",
                    slug: "fastapi",
                },
                is_necessary: false,
            },
            {
                skill: {
                    id: 3,
                    name: "SQL",
                    slug: "sql",
                },
                is_necessary: true,
            },
        ],

        is_saved: false,
    },
    {
        id: 121,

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
            url_logo: null,
        },

        contract_type: {
            id: 1,
            name: "Stage",
        },

        job_role: {
            id: 1,
            code: "backend-developer",
            name: "Développement backend",
        },

        location: {
            id: 1,
            name: "Paris",
            code_postal: "75011",
            department_code: "75",
            latitude: null,
            longitude: null,
        },

        experience: null,
        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: "https://example.com/offers/121",
        start_date: "2026-11-02T00:00:00Z",

        active: true,
        expires_at: null,
        closed_at: null,

        published_at: "2026-10-08T09:00:00Z",
        created_at: "2026-10-07T15:00:00Z",
        updated_at: "2026-10-08T09:00:00Z",

        skills: [
            {
                skill: {
                    id: 1,
                    name: "Python",
                    slug: "python",
                },
                is_necessary: true,
            },
            {
                skill: {
                    id: 2,
                    name: "FastAPI",
                    slug: "fastapi",
                },
                is_necessary: false,
            },
            {
                skill: {
                    id: 3,
                    name: "SQL",
                    slug: "sql",
                },
                is_necessary: true,
            },
        ],

        is_saved: false,
    },
    {
        id: 131,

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
            url_logo: null,
        },

        contract_type: {
            id: 1,
            name: "Stage",
        },

        job_role: {
            id: 1,
            code: "backend-developer",
            name: "Développement backend",
        },

        location: {
            id: 1,
            name: "Paris",
            code_postal: "75011",
            department_code: "75",
            latitude: null,
            longitude: null,
        },

        experience: null,
        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: "https://example.com/offers/131",
        start_date: "2026-11-02T00:00:00Z",

        active: true,
        expires_at: null,
        closed_at: null,

        published_at: "2026-10-08T09:00:00Z",
        created_at: "2026-10-07T15:00:00Z",
        updated_at: "2026-10-08T09:00:00Z",

        skills: [
            {
                skill: {
                    id: 1,
                    name: "Python",
                    slug: "python",
                },
                is_necessary: true,
            },
            {
                skill: {
                    id: 2,
                    name: "FastAPI",
                    slug: "fastapi",
                },
                is_necessary: false,
            },
            {
                skill: {
                    id: 3,
                    name: "SQL",
                    slug: "sql",
                },
                is_necessary: true,
            },
        ],

        is_saved: false,
    },

    {
        id: 102,

        title: "Ingénieur·e logiciel junior",
        description: "Poste de développement logiciel junior au sein de Kanso.",

        company: {
            id: 13,
            name: "Kanso",
            url_website: null,
            url_logo: null,
        },

        contract_type: null,
        job_role: null,
        location: null,

        experience: null,
        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: "https://example.com/offers/102",
        start_date: "2026-11-02T00:00:00Z",

        active: true,
        expires_at: null,
        closed_at: null,

        published_at: "2026-10-09T10:00:00Z",
        created_at: "2026-10-09T10:00:00Z",
        updated_at: "2026-10-09T10:00:00Z",

        skills: [],

        is_saved: true,
    },

    {
        id: 103,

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
            url_logo: null,
        },

        contract_type: {
            id: 2,
            name: "Alternance",
        },

        job_role: {
            id: 2,
            code: "fullstack-developer",
            name: "Développement fullstack",
        },

        location: {
            id: 2,
            name: "Aix-en-Provence",
            code_postal: "13100",
            department_code: "13",
            latitude: null,
            longitude: null,
        },

        experience: null,
        remote_level: null,

        salary_min: null,
        salary_max: null,

        application_url: "https://example.com/offers/103",
        start_date: "2026-11-02T00:00:00Z",

        active: true,
        expires_at: null,
        closed_at: null,

        published_at: "2026-10-07T14:00:00Z",
        created_at: "2026-10-06T08:30:00Z",
        updated_at: "2026-10-07T14:00:00Z",

        skills: [
            {
                skill: {
                    id: 4,
                    name: "React",
                    slug: "react",
                },
                is_necessary: true,
            },
            {
                skill: {
                    id: 5,
                    name: "TypeScript",
                    slug: "typescript",
                },
                is_necessary: true,
            },
            {
                skill: {
                    id: 6,
                    name: "PostgreSQL",
                    slug: "postgresql",
                },
                is_necessary: false,
            },
        ],

        is_saved: false,
    },
];
