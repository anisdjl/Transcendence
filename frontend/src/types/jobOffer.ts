/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   jobOffer.ts                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/12 12:59:28 by arouland          #+#    #+#             */
/*   Updated: 2026/10/16 12:03:46 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

export interface JobOffer {
    id: number;
    external_id: string | null;
    title: string;
    description: string | null;

    company: {
        id: number;
        name: string;
        url_website: string | null;
    }

    source: {
        id: number;
        code: string;
        name: string;
    }

    submitted_by_user_id: number | null;

    contract_type: {
        id: number;
        name: string;
    } | null;

    job_role: {
        id: number;
        code: string;
        name: string;
    } | null;

    sector: {
        id: number;
        code: string;
        name: string;
    } | null;

    location: {
        id: number;
        name: string;
        postcode: string | null;
    } | null;

    remote_level: number | null;
    salary_min: number | null;
    salary_max: number | null;
    application_url: string | null;
    start_date: string | null;
    status: string;
    published_at: string | null;
    created_at: string;
    updated_at: string;

    skills: {
        id: number;
        name: string;
        slug: string;
        is_necessary: boolean;
    }[];

    is_saved: boolean;
    
<<<<<<< HEAD
}

export interface JobOfferAdmin extends JobOffer
{
  // submitted_by_user_id: number | null;  si recherche d'etudiant
  is_confirmed: boolean;
=======
>>>>>>> origin/feature/mergeFrontBack
}