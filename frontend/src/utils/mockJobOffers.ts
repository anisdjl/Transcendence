/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   mockJobOffers.ts                                   :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/12 16:50:30 by arouland          #+#    #+#             */
/*   Updated: 2026/10/12 16:51:18 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import type { JobOffer } from "../types/jobOffer";

export const mockJobOffers: JobOffer[] = [
  {
    id: 101,
    title: "Développeur·se backend",
    description:
      "Outils de gestion pour les indépendants et les petites entreprises.",
    company: {
      id: 12,
      name: "Atelier",
      url_website: null,
    },
    contract_type: {
      id: 1,
      name: "Stage",
    },
    location: {
      id: 1,
      name: "Paris",
      postcode: "75011",
    },
    remote_level: null,
    salary_min: null,
    salary_max: null,
    start_date: "2026-11-02",
    published_at: "2026-10-08T09:00:00Z",
    application_url: null,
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
    title: "Ingénieur·e logiciel junior",
    description: null,
    company: {
      id: 13,
      name: "Kanso",
      url_website: null,
    },
    contract_type: null,
    location: null,
    remote_level: null,
    salary_min: null,
    salary_max: null,
    start_date: null,
    published_at: null,
    application_url: null,
    skills: [],
    is_saved: true,
  },
  {
    // Texte volontairement long pour tester les retours à la ligne.
    id: 103,
    title:
      "Développeur·se fullstack — applications pédagogiques et outils de suivi des parcours de formation",
    description:
      "Concevoir des applications web accessibles pour accompagner les apprenants, organiser les ressources pédagogiques et faciliter le travail des équipes de formation sur ordinateur, tablette et mobile.",
    company: {
      id: 14,
      name: "Octave",
      url_website: null,
    },
    contract_type: {
      id: 2,
      name: "Alternance",
    },
    location: {
      id: 2,
      name: "Aix-en-Provence",
      postcode: "13100",
    },
    remote_level: null,
    salary_min: null,
    salary_max: null,
    start_date: null,
    published_at: "2026-10-07T14:00:00Z",
    application_url: null,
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