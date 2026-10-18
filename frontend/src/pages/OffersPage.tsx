/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   OffersPage.tsx                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/06 12:40:25 by arouland          #+#    #+#             */
/*   Updated: 2026/10/16 13:30:41 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useState } from "react";
import { useTranslation } from "react-i18next";
import SearchBar from "../components/SearchBar"
import type { FilterOption, OfferSearch} from "../components/SearchBar"
import type { JobOffer } from "../types/jobOffer";
import JobCard from "../components/JobCard";
import { mockJobOffers } from "../utils/mockJobOffers";

type OfferSort = "relevance" | "newest";



export default function OffersPage()
{
    const { t } = useTranslation();
    const [offers, setOffers] = useState(mockJobOffers);

    function handleSearch(query : string)
    {
        //TEMP
        console.log("Recherche validée : ", query);
    }

    function handleToggleSaved(id: number) {
        setOffers((current) => current.map((offer) => offer.id === id ? {...offer, is_saved: !offer.is_saved} : offer,),);
    }

    return (
        <>        
            <header className="flex min-h-12 flex-wrap items-center justify-between gap-4">
                <h1 className="text-[32px] leading-[45px] font-semibold">
                    {t("pages.offers")}
                </h1>
                
                <button type="button" className="flex h-10 w-[294px] max-w-full items-center justify-center rounded-[4px] border border-outline bg-surface px-3 text-sm leading-5 font-medium">
                    {t("search.savedSearches")}
                </button>
            </header>
            
            <SearchBar onSearch={handleSearch} />

            <ul aria-label={t("pages.offers")} className="flex min-w-0 flex-col gap-3">
                {offers.map((offer) => (
                    <li key={offer.id} className="min-w-0">
                        <JobCard offer={offer} onToggleSaved={handleToggleSaved} />
                    </li>
                ))}
            </ul>
        </>
    )
}