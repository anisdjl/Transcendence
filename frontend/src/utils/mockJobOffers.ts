/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   mockJobOffers.ts                                   :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/12 16:50:30 by arouland          #+#    #+#             */
/*   Updated: 2026/11/05 12:44:51 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import type { JobOfferStudent } from "../types/jobOffer";
import { RemoteLevel } from "../types/jobOffer";

export const mockJobOffers: JobOfferStudent[] = [
    {
    id: 101,
    title: "Développeur backend",
    description: "Développement de services Python et d’API.",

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

    remote_level: RemoteLevel.hybrid,
    salary_min: null,
    salary_max: null,

    // Adresse fictive, uniquement pour le mock.
    application_url: "https://example.com/offers/101",
    start_date: "2026-12-01T00:00:00Z",

    active: true,
    published_at: "2026-11-01T09:00:00Z",
    expires_at: null,
    closed_at: null,
    created_at: "2026-10-31T15:00:00Z",
    updated_at: "2026-11-01T09:00:00Z",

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
                name: "SQL",
                slug: "sql",
            },
            is_necessary: false,
        },
    ],

    is_saved: false,
}
];
