/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   TEMPofferFilterOptions.ts                          :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/18 09:25:20 by arouland          #+#    #+#             */
/*   Updated: 2026/10/19 10:02:13 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import type { FilterOption } from "../components/SearchBar";

// Données de démonstration.
// Aucun de ces IDs n'est un contrat avec l'API.
// Les IDs numériques correspondent uniquement aux mocks actuels.

export const contractOptions: FilterOption[] = [
  { value: "demo:cdi", label: "CDI" },
  { value: "demo:cdd", label: "CDD" },
  { value: "1", label: "Stage" },
  { value: "2", label: "Alternance" },
  { value: "demo:freelance", label: "Freelance" },
];

export const locationOptions: FilterOption[] = [
  { value: "1", label: "Paris — France" },
  { value: "2", label: "Aix-en-Provence — France" },
  { value: "demo:lyon", label: "Lyon — France" },
  { value: "demo:lille", label: "Lille — France" },
];

export const skillOptions: FilterOption[] = [
  { value: "1", label: "Python" },
  { value: "2", label: "FastAPI" },
  { value: "3", label: "SQL" },
  { value: "4", label: "React" },
  { value: "5", label: "TypeScript" },
  { value: "6", label: "PostgreSQL" },
];

// Codes provisoires : le backend ne définit pas encore ce filtre.
export const experienceOptions: FilterOption[] = [
  { value: "entry", label: "Débutant / Diplômé" },
  { value: "junior", label: "Junior" },
  { value: "intermediate", label: "Intermédiaire" },
  { value: "senior", label: "Senior" },
  { value: "expert", label: "Expert / Leadership" },
];