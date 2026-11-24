/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   OffersPage.tsx                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/06 12:40:25 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 13:48:49 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useEffect, useState, useContext } from "react";
import { NotificationsContext } from "../contexts/NotificationsContext";
import { useNavigate } from "react-router";
import { useTranslation } from "react-i18next";

import SearchBar from "../components/SearchBar"
import type { FilterOption, OfferSearch, } from "../components/SearchBar";
import JobCard from "../components/JobCard";

import type { JobOffer, JobOfferStudent } from "../types/jobOffer";
import { useAuth } from "../contexts/AuthContext";

type Mode = "offers" | "recommended"

type SortOrder = "asc" | "desc"

type FilterOptions = {
    contractOptions: FilterOption[];
    skillOptions: FilterOption[];
    experienceOptions: FilterOption[];
};

type OffersResponse = {
    items: JobOfferStudent[];
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
}

type RecommendedResponse = {
    items: JobOffer[];
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
};

const emptySearch: OfferSearch = {
    query: "",
    contractTypeIds: [],
    locationIds: [],
    skillIds: [],
    experienceLevels: [],
};

export const buttonClass = `min-h-10 rounded border border-outline bg-surface px-3 text-sm text-ink
                    disabled:opacity-40 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

export default function OffersPage()
{
    const { t } = useTranslation();
    const { user, clearSession } = useAuth();
    const navigate = useNavigate();

    const [search, setSearch] = useState<OfferSearch>(emptySearch);

    const [request, setRequest] = useState<{mode: Mode; search: OfferSearch; page: number; order: SortOrder;}>({
        mode: "offers",
        search: emptySearch,
        page: 1,
        order: "desc",
    });

    const [offers, setOffers] = useState<JobOfferStudent[]>([]);
    const [savingId, setSavingId] = useState<number | null>(null);
    const [saveFailed, setSaveFailed] = useState(false);
    const [total, setTotal] = useState(0);
    const [totalPages, setTotalPages] = useState(1);
    const [loading, setLoading] = useState(true);
    const [errorStatus, setErrorStatus] = useState<number | null>(null);

    const [options, setOptions] = useState<FilterOptions>({
        contractOptions: [],
        skillOptions: [],
        experienceOptions: [],
    });
    const [optionsLoading, setOptionsLoading] = useState(true);
    const [optionsFailed, setOptionsFailed] = useState(false);

    const [locationQuery, setLocationQuery] = useState("");
    const [locationOptions, setLocationOptions] = useState<FilterOption[]>([]);
    const [locationLoading, setLocationLoading] = useState(false);
    const [locationFailed, setLocationFailed] = useState(false);

    const [hidingId, setHidingId] = useState<number | null>(null);
    const [hideFailed, setHideFailed] = useState(false);

    const notificationsContext = useContext(NotificationsContext);

    if (notificationsContext === null)
    {
        throw new Error("NotificationsProvider is missing");
    }

    const { addNotification } = notificationsContext;

    useEffect(() => {
        const controller = new AbortController();

        setOptionsLoading(true);
        setOptionsFailed(false);

        async function loadOptions() {
            try {
                const response = await fetch("/api/offer-filter-options", {
                    credentials: "same-origin",
                    signal: controller.signal,
                });

                if (!response.ok)
                    throw new Error("Unable to load filters");

                const data: FilterOptions = await response.json();

                if (!controller.signal.aborted)
                    setOptions(data);
            }
            catch {
                if (!controller.signal.aborted)
                    setOptionsFailed(true);
            }
            finally {
                if (!controller.signal.aborted)
                    setOptionsLoading(false);
            }
        }

        loadOptions();

        return () => { controller.abort();};
    }, []);

    useEffect(() => {
        const controller = new AbortController();

        const query = locationQuery.trim();

        setLocationOptions([]);
        setLocationFailed(false);
        setLocationLoading(false);

        if (query.length < 2) return;

        setLocationLoading(true);

        async function loadLocations()
        {
            try {
                const params = new URLSearchParams({q: query});
                const response = await fetch (`/api/locations?${params}`, {
                    credentials: "same-origin",
                    signal: controller.signal,
                });

                if (!response.ok)
                    throw new Error("locations");

                const data: FilterOption[] = await response.json();

                if (!controller.signal.aborted)
                    setLocationOptions(data);
            }
            catch {
                if (!controller.signal.aborted)
                    setLocationFailed(true);
            }
            finally {
                if (!controller.signal.aborted)
                    setLocationLoading(false);
            }

        }

        loadLocations();

        return () => {controller.abort()}

    }, [locationQuery]);

    useEffect(() => {
        const controller = new AbortController();

        setLoading(true);
        setErrorStatus(null);

        async function loadOffers() {
            try {
                let url = "/api/offers/recommended";

                const params = new URLSearchParams({
                    page: String(request.page),
                    page_size: "10",
                });

                if (request.mode === "offers")
                {
                    params.set("sort_by", "published_at");
                    params.set("order", request.order);

                    if (request.search.query)
                        params.set("q", request.search.query);

                    for (const id of request.search.contractTypeIds)
                        params.append("contract_type_ids", id);

                    for (const id of request.search.locationIds)
                        params.append("location_ids", id);

                    for (const id of request.search.skillIds)
                        params.append("skill_ids", id);

                    for (const id of request.search.experienceLevels)
                        params.append("experience_ids", id);

                    url = `/api/offers?${params}`;
                }
                else
                {
                    url = `/api/offers/recommended?${params}`;
                }

                const response = await fetch (url, {
                    credentials: "same-origin",
                    signal: controller.signal,
                })

                if (controller.signal.aborted)
                    return ;

                if (response.status === 401)
                {
                    clearSession();
                    navigate("/login", {
                        replace: true,
                        state: {from: "/offers"},
                    });
                    return ;
                }

                if (!response.ok)
                {
                    setErrorStatus(response.status);
                    return ;
                }

                if (request.mode === "recommended")
                {
                    const data: RecommendedResponse = await response.json();

                    if (controller.signal.aborted) return;

                    if (!data || !Array.isArray(data.items) || data.total < 0 || !Number.isInteger(data.total_pages) || data.total_pages < 0)
                        throw new Error("Invalid recommendations response");

                    const lastPage = Math.max(1, data.total_pages);

                    if (request.page > lastPage)
                    {
                        setRequest(current => ({
                            ...current,
                            page: lastPage,
                        }));
                        return ;
                    }

                    setOffers(data.items.map(offer => ({
                        ...offer,
                        is_saved: false,
                    })));

                    setTotal(data.total);
                    setTotalPages(data.total_pages);
                }
                else
                {
                    const data: OffersResponse = await response.json();

                    if (controller.signal.aborted) return;

                    if (!data || !Array.isArray(data.items) || !Number.isInteger(data.total) || data.total < 0 || !Number.isInteger(data.total_pages) || data.total_pages < 0)
                        throw new Error("Invalid offers response");

                    const lastPage = Math.max(1, data.total_pages);

                    if (request.page > lastPage)
                    {
                        setRequest(current => ({
                            ...current,
                            page: lastPage,
                        }));
                        return ;
                    }

                    setOffers(data.items);
                    setTotal(data.total);
                    setTotalPages(data.total_pages);
                }
            }
            catch {
                if (!controller.signal.aborted)
                    setErrorStatus(0);
            }
            finally {
                if (!controller.signal.aborted)
                    setLoading(false);
            }

        }

        loadOffers();

        return () => {controller.abort();};

    }, [request, navigate, clearSession])

    function handleSearch(criteria : OfferSearch)
    {
        if (savingId !== null || hidingId !== null) return;

        setOffers([]);
        setHideFailed(false);
        setLoading(true);

        setRequest(current => ({
            mode: "offers",
            search: {
                ...criteria,
                query: criteria.query.trim(),
            },
            page: 1,
            order: current.order,
        }));
    }

    function toggleOrder()
    {
        if (loading || savingId !== null || hidingId !== null) return;

        setOffers([]);
        setLoading(true);
        setRequest(current => ({
            ...current,
            order: current.order === "desc" ? "asc" : "desc",
            page: 1,
        }));
    }

    function changePage(page: number)
    {

        if (loading || savingId !== null || hidingId !== null ||
            page === request.page || page < 1 || page > totalPages) return;

        setOffers([]);
        setLoading(true);
        setRequest((current) => ({
            ...current, page,
        }));
    }

    function changeMode(mode: Mode)
    {
        if (mode === request.mode || savingId !== null || hidingId !== null) return;

        setOffers([]);
        setSaveFailed(false);
        setHideFailed(false);
        setLoading(true);
        setLocationQuery("");

        setRequest(current => ({
            ...current,
            mode,
            page: 1,
        }));
    }

    async function handleToggleSaved(id: number)
    {
        if (!user?.student_profile || savingId !== null || hidingId !== null || loading) return;

        const offer = offers.find(offer => offer.id === id);
        if (!offer) return;

        setSavingId(id);
        setSaveFailed(false);

        try {
            const response = await fetch("/api/interaction/", {
                method: "PATCH",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    job_offer_id: id,
                    saved_at: offer.is_saved ? null : new Date().toISOString(),
                }),
            })

            if (response.status === 401)
            {
                clearSession();
                navigate("/login", {
                    replace: true,
                    state: {from: "/offers"},
                });
                return ;
            }

            if (!response.ok)
                throw new Error("Unable to update saved offer");

            const interaction: {saved_at: string | null} = await response.json();

            const isSaved = interaction.saved_at !== null;

            setOffers(current => current.map(item => item.id === id ? {...item, is_saved: interaction.saved_at !== null} : item))
            addNotification(isSaved ? "notifications.offerSaved" : "notifications.offerUnsaved");
        }
        catch {
            setSaveFailed(true);
        }
        finally {
            setSavingId(null);
        }
    }

    async function handleHideOffer(id: number)
    {
        if (!user?.student_profile || loading || savingId !== null || hidingId !== null) return;

        setHidingId(id);
        setHideFailed(false);

        try {
            const response = await fetch("/api/interaction/", {
                method: "PATCH",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    job_offer_id: id,
                    masked_at: new Date().toISOString(),
                }),
            });

            if (response.status === 401)
            {
                clearSession();
                navigate("/login", {
                    replace: true,
                    state: {from: "/offers"},
                });
                return ;
            }

            if (!response.ok)
                throw new Error("Unable to hide offer");

            const interaction: {
                job_offer_id: number;
                masked_at: string | null;
            } = await response.json();

            if (!interaction || interaction.job_offer_id !== id || typeof interaction.masked_at !== "string")
                throw new Error("Invalid hide response");

            setOffers(current => current.filter(offer => offer.id !== id));
            setLoading(true);
            setRequest(current => ({...current}));
        }
        catch {
            setHideFailed(true);
        }
        finally {
            setHidingId(null);
        }
    }

    const first = offers.length ? (request.page - 1) * 10 + 1 : 0;
    const last = offers.length ? first + offers.length - 1 : 0;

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

            <div role="group" aria-label={t("offersUi.mode", {
                defaultValue: "Offer list mode",
            })} className="flex flex-wrap gap-2">
                <button type="button" aria-pressed={request.mode === "offers"}
                    onClick={() => changeMode("offers")}
                    className={`${buttonClass} ${request.mode === "offers" ? "!border-accent !bg-tint !text-accent" : ""}`}
                >
                    {t("pages.offers")}
                </button>

                <button type="button" aria-pressed={request.mode === "recommended"}
                    onClick={() => changeMode("recommended")}
                    className={`${buttonClass} inline-flex items-center justify-center gap-2
					${request.mode === "recommended" ? "!border-accent !bg-tint !text-accent" : ""}`}
                >
					{t("offersUi.recommended", {
                        defaultValue: "Recommendations",
                    })}
					 <svg
						xmlns="http://www.w3.org/2000/svg"
						viewBox="0 0 24 24"
						fill="none"
						stroke="currentColor"
						strokeWidth={1.7}
						strokeLinecap="round"
						strokeLinejoin="round"
						className="size-4 shrink-0"
						aria-hidden="true"
						focusable="false"
					>
						<path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5L12 3Z" />
						<path d="M20 2v4M18 4h4" />
					</svg>
                </button>
            </div>

            {request.mode === "offers" ? (
                <>
                <SearchBar search={search} onChange={setSearch} onSearch={handleSearch} {...options} locationOptions={locationOptions}
                     onLocationQueryChange={setLocationQuery} locationLoading={locationLoading} locationFailed={locationFailed} />

                {optionsLoading && (
                    <p role="status">
                        {t("offersUi.loading", {
                            defaultValue: "Loading...",
                        })}
                    </p>
                )}

                {optionsFailed && (
                    <p role="alert">
                        {t("offersUi.optionsError", {
                            defaultValue: "Unable to load filters. Reload the page to try again."
                        })}
                    </p>
                )}
                </>
            ) : (
                <p className="text-sm text-muted">
                    {t("offersUi.recommendedDescription", {
                        defaultValue: "Recommendations based on your profile and interactions.",
                    })}
                </p>
            )}

            {saveFailed && (
                <p role="alert" className="text-sm text-ink">
                    {t("offer.saveError")}
                </p>
            )}

            {hideFailed && (
                <p role="alert" className="text-sm text-ink">
                    {t("offer.hideError")}
                </p>
            )}

            {loading && offers.length === 0 ? (
                <p role="status">
                    {t("offersUi.loading", {
                        defaultValue: "Loading...",
                    })}
                </p>
                ) : errorStatus !== null ? (
                    <div role="alert" className="flex flex-col items-start gap-3">
                        <p>
                            {errorStatus === 403
                            ? t("offersUi.forbidden", {
                                defaultValue:
                                    "Your account cannot access these offers.",
                            })
                            : t("offersUi.loadError", {
                                defaultValue: "Unable to load offers.",
                            })}
                        </p>

                        <button type="button" className={buttonClass}
                            onClick={() => {
                                setLoading(true);
                                setRequest(current => ({...current}));
                            }}
                        >
                            {t("offersUi.retry", {
                                defaultValue: "Retry",
                            })}
                        </button>
                    </div>
                ) : (
                    <section className="flex min-w-0 flex-col gap-4">
                        <div className="flex flex-wrap items-center justify-between gap-3">
                            <p role="status" className="text-sm font-medium text-ink">
                                {
                                    request.mode === "offers" ?
                                        t("offersUi.available", {count: total,}) :
                                        t("offersUi.recommendedCount", {
                                            count: total,
                                            defaultValue: "{{count}} recommendations returned",
                                        })
                                }
                            </p>

                            {request.mode === "offers" && (
                                <button type="button" onClick={toggleOrder}
                                    disabled={loading || savingId !== null || hidingId !== null}
                                    aria-label={request.order === "desc" ? t("offersUi.sortNewestLabel") : t("offersUi.sortOldestLabel")}
                                    className={`${buttonClass} inline-flex items-center justify-center gap-2`}
                                >
                                    {request.order === "desc" ? t("offersUi.sortNewest") : t("offersUi.sortOldest")}
                                    <svg
                                        xmlns="http://www.w3.org/2000/svg"
                                        viewBox="0 0 24 24"
                                        fill="none"
                                        stroke="currentColor"
                                        strokeWidth={1.7}
                                        strokeLinecap="round"
                                        strokeLinejoin="round"
                                        className={`size-4 shrink-0 transition-transform ${request.order === "asc" ? "rotate-180" : ""}`}
                                        aria-hidden="true"
                                        focusable="false"
                                    >
                                        <path d="M12 5v14M6 13l6 6 6-6" />
                                    </svg>
                                </button>
                            )}
                        </div>

                        {offers.length === 0 ? (
                            <p className="rounded border border-outline bg-surface px-4 py-10 text-center">
                                {request.mode === "offers" ?
                                    t("offersUi.emptyTitle") :
                                    t("offersUi.noRecommendations", {defaultValue: "No recommendations available for now.",})
                                }
                            </p>
                        ) : (
                            <ul className="flex min-w-0 flex-col gap-3">
                                {offers.map(offer => (
                                    <li key={offer.id}>
                                        <JobCard offer={offer} isSaved={offer.is_saved} isSaving={savingId === offer.id}
                                            saveDisabled={loading || savingId !== null || hidingId !== null}
                                            onToggleSaved={user?.student_profile ? handleToggleSaved : undefined}
                                            isHiding={hidingId === offer.id}
                                            hideDisabled={loading || savingId !== null || hidingId !== null}
                                            onHide={user?.student_profile ? handleHideOffer : undefined}/>
                                    </li>
                                ))}
                            </ul>
                        )}

                        {total > 0 && (
                            <footer className="flex flex-wrap items-center justify-between gap-4 border-t border-outline pt-4">
                                <p className="text-sm text-muted">
                                    {t("offersUi.range", {first, last, total})}
                                </p>

                                {totalPages > 1 && (
                                    <nav aria-label={t("offersUi.pagination")}
                                        className="flex items-center gap-2"
                                    >
                                        <button type="button" className={buttonClass} disabled={loading || savingId !== null || hidingId !== null || request.page <= 1}
                                            onClick={() => changePage(request.page -1)}
                                        >
                                            {t("offersUi.previous")}
                                        </button>

                                        <span className="text-sm text-muted">
                                            {t("offersUi.page", {
                                                current: request.page,
                                                total: totalPages,
                                            })}
                                        </span>

                                        <button type="button" className={buttonClass} disabled={loading || savingId !== null || hidingId !== null || request.page >= totalPages}
                                            onClick={() => changePage(request.page + 1)}
                                        >
                                            {t("offersUi.next")}
                                        </button>
                                    </nav>
                                )}

                            </footer>
                        )}
                    </section>
        )}
        </>
    )
}
