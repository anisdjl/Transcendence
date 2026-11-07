/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   SavedOffersPage.tsx                                :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/06 22:12:13 by arouland          #+#    #+#             */
/*   Updated: 2026/11/07 10:36:53 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

import JobCard from "../components/JobCard";
import type { JobOffer } from "../types/jobOffer";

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

    useEffect(() => {
        const controller = new AbortController();

        setLoading(true);
        setErrorStatus(null);

        async function loadSavedOffers()
        {
            try {
                const response = await fetch("/api/offers/saved", {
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
                    return;
                }

                const data: JobOffer[] = await response.json();

                if (!Array.isArray(data))
                    throw new Error("Invalid saved offers response");

                if (!controller.signal.aborted)
                    setOffers(data);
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

        loadSavedOffers();
        
        return () => controller.abort();
    }, [navigate, reloadCount, clearSession]);


    async function handleRemoveSaved(id: number)
    {
        if (removingId !== null) return;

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

            setOffers(current => current.filter(offer => offer.id !== id));
        }
        catch {
            setRemoveFailed(true);
        }
        finally {
            setRemovingId(null);
        }
    }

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

            {loading ? (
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
                            count: offers.length,
                        })}
                    </p>

                    <ul className="flex min-w-0 flex-col gap-3">
                        {offers.map(offer => (
                            <li key={offer.id}>
                                <JobCard offer={offer} isSaved={true} isSaving={removingId === offer.id} saveDisabled={removingId !== null} onToggleSaved={handleRemoveSaved} />
                            </li>
                        ))}
                    </ul>
                </section>
            )}
        </>
    )
}