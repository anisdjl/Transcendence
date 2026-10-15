/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   jobOffer.ts                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/12 12:59:28 by arouland          #+#    #+#             */
/*   Updated: 2026/10/12 16:54:55 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

export interface JobOffer {
    id: number;
    title: string;
    description: string | null;

    company : {
        id: number;
        name: string;
        url_website: string | null;
    };

    contract_type: {
        id: number;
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
    start_date: string | null;
    published_at: string | null;
    application_url: string | null;

    skills: {
        id: number;
        name: string;
        slug: string;
        is_necessary: boolean;
    }[];

    is_saved: boolean;
    
}