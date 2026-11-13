/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   jobOffer.ts                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: ymoumene <ymoumene@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/12 12:59:28 by arouland          #+#    #+#             */
/*   Updated: 2026/11/12 23:31:12 by ymoumene         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

export enum RemoteLevel
{
    on_site = 0,
    hybrid = 1,
    full_remote = 2,
}


export interface JobOffer {
    id: number;
    title: string;
    description: string;

    company: {
        id: number;
        name: string;
        url_website: string | null;
        url_logo: string | null;
    };

    contract_type: {
        id: number;
        name: string;
    } | null;

    job_role: {
        id: number;
        code: string;
        name: string;
    } | null;

    location: {
        id: number;
        name: string;
        code_postal: string | null;
        department_code: string;
        latitude: number | null;
        longitude: number | null;
    } | null;

    experience: {
        id: number;
        name: string;
        min_years: number | null;
        max_years: number | null;
    } | null;

    remote_level: RemoteLevel | null;
    salary_min: number | null;
    salary_max: number | null;
    application_url: string;
    start_date: string;
    active: boolean;
    published_at: string;
    expires_at: string | null;
    closed_at: string | null;
    created_at: string;
    updated_at: string;

    skills: {
        skill: {
            id: number;
            name: string;
            slug: string;
        };
        is_necessary: boolean;
    }[];
}

export interface JobOfferStudent extends JobOffer
{
    is_saved: boolean;
}

export interface JobOfferAdmin extends JobOffer
{
    submitted_by_user_id: number | null;
    is_confirmed: boolean;
}

export interface JobOfferStudentDetail extends JobOfferStudent
{
	applied_at: string | null;
}
