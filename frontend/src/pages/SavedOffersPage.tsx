/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   SavedOffersPage.tsx                                :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/06 22:12:13 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 13:56:44 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useEffect, useState, useContext } from "react";
import { NotificationsContext } from "../contexts/NotificationsContext";
import { Link, useNavigate } from "react-router";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

import JobCard from "../components/JobCard";
import type { JobOffer } from "../types/jobOffer";

type SavedOffersResponse = {
    items: JobOffer[];
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
}

const buttonClass = `inline-flex min-h-10 items-center justify-center rounded border border-outline bg-surface px-4 py-2
                    text-sm font-medium text-ink focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`

export default function SavedOffersPage()
{
    const { t } = useTranslation();
    const navigate = useNavigate();
    const { clearSession } = useAuth();

    const [offers, setOffers] = useState<JobOffer[]>([]);
    const [loading, setLoading] = useState(true);
    const [errorStatus, setErrorStatus] = useState<number | null>(null);
    const [reloadCount, setReloadCount] = useState(0);
    const [removingId, setRemovingId] = useState<number | null>(null);
    const [removeFailed, setRemoveFailed] = useState(false);

    const [page, setPage] = useState(1);
    const [total, setTotal] = useState(0);
    const [totalPages, setTotalPages] = useState(0);

    const PAGE_SIZE = 10;

    const notificationsContext = useContext(NotificationsContext);

    if (notificationsContext === null)
    {
        throw new Error("NotificationsProvider is missing");
    }

    const { addNotification } = notificationsContext;

    useEffect(() => {
        const controller = new AbortController();

        setLoading(true);
        setErrorStatus(null);

        async function loadSavedOffers()
        {
            try {
                const params = new URLSearchParams({
                    page: String(page),
                    page_size: String(PAGE_SIZE),
                });

                const response = await fetch(`/api/offers/saved?${params}`, {
                    credentials: "same-origin",
                    signal: controller.signal,
                });

                if (controller.signal.aborted) return;

                if (response.status === 401)
                {
                    clearSession();
                    navigate("/login", {
                        replace: true,
                        state: {from : "/saved"},
                    });
                    return ;
                }

                if (!response.ok)
                {
                    setErrorStatus(response.status);
                    setLoading(false);
                    return;
                }

                const data: SavedOffersResponse = await response.json();

                if (controller.signal.aborted) return;

                if (!data || !Array.isArray(data.items) || !Number.isInteger(data.total)
                    || data.total < 0 || !Number.isInteger(data.total_pages) || data.total_pages < 0)
                {
                    throw new Error("Invalid saved offers response");
                }

                const lastPage = Math.max(1, data.total_pages);

                if (page > lastPage)
                {
                    setOffers([]);
                    setPage(lastPage);
                    return ;
                }

                setOffers(data.items);
                setTotal(data.total);
                setTotalPages(data.total_pages);
                setLoading(false);
            }
            catch {
                if (!controller.signal.aborted)
                {
                    setErrorStatus(0);
                    setLoading(false);
                }
            }
        }

        loadSavedOffers();

        return () => controller.abort();
    }, [page, navigate, reloadCount, clearSession]);

    function changePage(nextPage: number)
    {
        if (loading || removingId !== null || nextPage === page || nextPage < 1 || nextPage > totalPages) return;

        setOffers([]);
        setLoading(true);
        setRemoveFailed(false);
        setPage(nextPage);
    }


    async function handleRemoveSaved(id: number)
    {
        if (removingId !== null || loading) return;

        setRemovingId(id);
        setRemoveFailed(false);

        try {
            const response = await fetch("/api/interaction/", {
                method: "PATCH",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    job_offer_id: id,
                    saved_at: null,
                }),
            });

            if (response.status === 401)
            {
                clearSession();
                navigate("/login", {
                    replace: true,
                    state: {from: "/saved"},
                });
                return ;
            }

            if (!response.ok)
                throw new Error("Unable to remove saved offer");

            addNotification("notifications.offerUnsaved");
            setOffers(current => current.filter(offer => offer.id !== id));
            setTotal(current => Math.max(0, current - 1));
            setLoading(true);

            if (offers.length === 1 && page > 1)
            {
                setPage(page - 1);
            }
            else {
                setReloadCount(count => count + 1);
            }
        }
        catch {
            setRemoveFailed(true);
        }
        finally {
            setRemovingId(null);
        }
    }

    const first = offers.length ? (page - 1) * PAGE_SIZE + 1 : 0;
    const last = offers.length ? first + offers.length - 1 : 0;

    return (
        <>
            <header className="flex flex-wrap items-center justify-between gap-4">
                <h1 className="text-[32px] font-semibold leading-[45px]">
                    {t("pages.saved")}
                </h1>

                <Link to="/offers" className={buttonClass}>
                    {t("savedOffers.browse")}
                </Link>
            </header>

            {removeFailed && (
                <p role="alert" className="text-sm text-ink">
                    {t("savedOffers.removeError")}
                </p>
            )}

            {loading && offers.length === 0 ? (
                <p role="status">
                    {t("savedOffers.loading")}
                </p>
            ) : errorStatus !== null ? (
                <div className="flex flex-col items-start gap-3">
                    <p role="alert">
                        {t(errorStatus === 403 ? "savedOffers.forbidden" : "savedOffers.loadError")}
                    </p>

                    {errorStatus !== 403 && (
                        <button type="button" className={buttonClass}
                            onClick={() => setReloadCount(current => current + 1)}
                        >
                            {t("savedOffers.retry")}
                        </button>
                    )}
                </div>
            ) : offers.length === 0 ? (
                <p className="rounded-lg border border-outline bg-surface px-4 py-10 text-center text-muted">
                    {t("savedOffers.empty")}
                </p>
            ) : (
                <section className="flex min-w-0 flex-col gap-4">
                    <p role="status" className="text-sm font-medium">
                        {t("savedOffers.count", {
                            count: total,
                        })}
                    </p>

                    <ul className="flex min-w-0 flex-col gap-3">
                        {offers.map(offer => (
                            <li key={offer.id}>
                                <JobCard offer={offer} isSaved={true} isSaving={removingId === offer.id} saveDisabled={loading || removingId !== null} onToggleSaved={handleRemoveSaved} />
                            </li>
                        ))}
                    </ul>

                    {total > 0 && (
                        <footer className="flex flex-wrap items-center justify-between gap-4 border-t border-outline pt-4">
                            <p className="text-sm text-muted">
                                {t("offersUi.range", {first, last, total})}
                            </p>

                            {totalPages > 1 && (
                                <nav aria-label={t("offersUi.pagination")} className="flex flex-wrap items-center justify-center gap-3 pt-4 sm:justify-end">
                                    <button type="button" className={buttonClass}
                                        disabled={loading || removingId !== null || page <= 1}
                                        onClick={() => changePage(page - 1)}
                                    >
                                        {t("offersUi.previous")}
                                    </button>

                                    <span className="text-sm text-muted">
                                        {t("offersUi.page", {
                                            current: page,
                                            total: totalPages,
                                        })}
                                    </span>

                                    <button type="button" className={buttonClass} disabled={loading || removingId !== null || page >= totalPages}
                                        onClick={() => changePage(page + 1)}
                                    >
                                        {t("offersUi.next")}
                                    </button>
                                </nav>
                            )}
                        </footer>
                        )
                    }

                </section>
            )}
        </>
    )
}
