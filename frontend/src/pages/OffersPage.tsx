/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   OffersPage.tsx                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/06 12:40:25 by arouland          #+#    #+#             */
/*   Updated: 2026/11/05 19:15:47 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useEffect, useId, useState } from "react";
import { useNavigate } from "react-router";
import { useTranslation } from "react-i18next";

import SearchBar from "../components/SearchBar"
import JobCard from "../components/JobCard";

import type {OfferSearch} from "../components/SearchBar"
import type { JobOffer } from "../types/jobOffer";
import { contractOptions, locationOptions, skillOptions, experienceOptions } from "../utils/TEMPofferFilterOptions";

type OffersResponse = {
    items: JobOffer[];
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
}

const PAGE_SIZES = [5, 10, 20, 50];

const focusStyle = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

export default function OffersPage()
{
    const { t } = useTranslation();
    const navigate = useNavigate();
    const pageSizeId = useId();
    
    const [search, setSearch] = useState<OfferSearch>({
        query: "",
        contractTypeIds: [],
        locationIds: [],
        skillIds: [],
        experienceLevels: [],
    });

    const [request, setRequest] = useState({
        query: "",
        page: 1,
        pageSize: 10,
    });
    
    const [result, setResult] = useState<OffersResponse | null>(null);
    const [loading, setLoading] = useState(true);
    const [failed, setFailed] = useState(false);
    const [savedOfferIds, setSavedOfferIds] = useState<number[]>([]);

    useEffect(() => {
        let active = true;

        setLoading(true);
        setFailed(false);
        setResult(null);

        async function loadOffers()
        {
            try {
                const params = new URLSearchParams({
                    page: String(request.page),
                    page_size: String(request.pageSize),
                    sort_by: "created_at",
                    order: "desc",
                });

                if (request.query)
                    params.set("q", request.query);

                const response = await fetch(`/api/offers?${params}`, {
                    credentials: "same-origin",
                });

                if (!active) return;

                if (response.status === 401)
                {
                    navigate("/login", {
                        replace: true,
                        state: {from: "/offers"},
                    });
                    return ;
                }

                if (!response.ok)
                    throw new Error("offersFailed");

                const data: OffersResponse = await response.json();

                if (!Array.isArray(data.items))
                    throw new Error("invalidResponse");

                if (active)
                    setResult(data);
            }
            catch {
                if (active)
                    setFailed(true);
            }
            finally {
                if (active)
                    setLoading(false);
            }
        }

        loadOffers();

        return () => { active = false;};
    }, [request, navigate]);

    function handleSearch(criteria : OfferSearch)
    {
        setLoading(true);
        setRequest((current) => ({
            ...current,
            query: criteria.query.trim(),
            page: 1,
        }));
    }

    function changePage(page: number)
    {
        setLoading(true);

        setRequest((current) => ({
            ...current, page,
        }));
    }

    function handlePageSizeChange(pageSize: number)
    {
        setLoading(true);
        setRequest((current) => ({ ...current, page: 1, pageSize }));
    }

    function handleToggleSaved(id: number)
    {
        setSavedOfferIds((current) => current.includes(id)
            ? current.filter((savedId) => savedId !== id)
            : [...current, id]);
    }

    const first = result && result.items.length > 0 ? (result.page - 1) * result.page_size + 1 : 0;
    const last = result && result.items.length > 0 ? first + result.items.length -1 : 0;

    return (
        <>        
            <header className="flex min-h-12 flex-wrap items-center justify-between gap-4">
                <h1 className="text-[32px] leading-[45px] font-semibold">
                    {t("pages.offers")}
                </h1>
                
                <button type="button" className="flex h-10 w-[294px] max-w-full items-center justify-center rounded-[4px] border border-outline bg-surface px-3 text-sm leading-5 font-medium">
                    {t("search.savedSearches")}
                    {/* ON FERA ICI LE FETCH POUR LES RECHERCHES SAUVEGARDEES */}
                </button>
            </header>
            
            <SearchBar search={search} onChange={setSearch} onSearch={handleSearch} onSaveSearch={() => console.log("not yet")}
                contractOptions={contractOptions} locationOptions={locationOptions} skillOptions={skillOptions} experienceOptions={experienceOptions} />
            
            {!loading && !failed && result && <section aria-label={t("pages.offers")} className="flex min-w-0 flex-col gap-4">
                <p role="status" className="text-sm font-medium text-ink">
                    {t("offersUi.available", {count: result.total})}
                </p>

                {result.total === 0 ? (
                    <div className="rounded border border-outline bg-surface px-4 py-10 text-center">
                        <p className="font-medium text-ink">
                            {t("offersUi.emptyTitle")}
                        </p>
                        <p className="mt-2 text-sm text-muted">
                            {t("offersUi.emptyDescription")}
                        </p>
                    </div>
                ) : (
                    <ul aria-label={t("pages.offers")} className="flex min-w-0 flex-col gap-3">
                        {result.items.map((offer) => (
                            <li key={offer.id} className="min-w-0">
                                <JobCard offer={offer} isSaved={savedOfferIds.includes(offer.id)} onToggleSaved={handleToggleSaved} />
                            </li>
                        ))}
                    </ul>
                )}
                <footer className="flex min-w-0 flex-col gap-4 border-t border-outline pt-4 lg:flex-row lg:flex-wrap lg:items-center lg:justify-between">
                    <div className="flex flex-wrap items-center gap-x-6 gap-y-3">
                        <p className="text-sm text-muted">
                            {t("offersUi.range", {first, last, total: result.total})}
                        </p>
                    </div>
                    <div className="flex items-center gap-2">
                        <label htmlFor={pageSizeId} className="text-sm text-muted">
                            {t("offersUi.perPage")}
                        </label>
                        <select id={pageSizeId} value={request.pageSize}
                            onChange={(event) => handlePageSizeChange(Number(event.target.value))}
                            className={`h-10 border border-outline bg-surface px-3 text-sm text-ink ${focusStyle}`}>
                            {PAGE_SIZES.map((size) => (
                                <option key={size} value={size}>{size}</option>
                            ))}    
                        </select>
                    </div>

                    <nav aria-label={t("offersUi.pagination")} className="flex flex-wrap items-center gap-2 self-end lg:ml-auto">
                        <button type="button" disabled={result.page <= 1}
                            onClick={() => changePage(result.page - 1)}
                            className={`inline-flex min-h-10 items-center justify-center rounded border border-outline bg-surface px-3 text-sm font-medium text-ink 
                                enabled:hover:bg-subtle disabled:cursor-not-allowed disabled:opacity-40 ${focusStyle}`}>
                            {t("offersUi.previous")}
                        </button>
                        
                        <span aria-current="page" className="px-1 text-sm text-muted">
                            {t("offersUi.page", {current: result.page, total: result.total_pages,})}
                        </span>

                        <button type="button" disabled={result.page >= result.total_pages}
                            onClick={() => changePage(result.page + 1)}
                            className={`inline-flex min-h-10 items-center justify-center rounded border border-outline bg-surface px-3 text-sm font-medium text-ink 
                                enabled:hover:bg-subtle disabled:cursor-not-allowed disabled:opacity-40 ${focusStyle}`}>
                                {t("offersUi.next")}
                        </button>
                    </nav>

                </footer>
            </section>}

        </>
    )
}
