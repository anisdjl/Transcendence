/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   OfferDetailsPage.tsx                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/14 15:56:31 by arouland          #+#    #+#             */
/*   Updated: 2026/11/07 17:49:20 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";
import { useTranslation } from "react-i18next";

import { useAuth } from "../contexts/AuthContext";
import type { JobOfferStudent } from "../types/jobOffer";

export default function OfferDetailsPage()
{
    const { t } = useTranslation();
    const { offerId } = useParams<{ offerId: string}>();
    const navigate = useNavigate();
    const { clearSession } = useAuth();

    const [offer, setOffer] = useState<JobOfferStudent | null>(null);
    const [loading, setLoading] = useState(true);
    const [errorStatus, setErrorStatus] = useState<number | null>(null);
    const [reloadCount, setReloadCount] = useState(0);

    useEffect(() => {
        const controller = new AbortController();
        const id = Number(offerId);

        setOffer(null);
        setLoading(true);
        setErrorStatus(null);

        if (!Number.isSafeInteger(id) || id <= 0)
        {
            setErrorStatus(404);
            setLoading(false);
            return ;
        }
        
        async function loadOffer()
        {
            try {
                const response = await fetch(`/api/offers/${id}`, {
                    credentials: "same-origin",
                    signal: controller.signal,
                });

                if (controller.signal.aborted) return;

                if (response.status === 401)
                {
                    clearSession();
                    navigate("/login", {
                        replace: true,
                        state: {from: `/offers/${id}`},
                    });
                    return ;
                }

                if (!response.ok)
                {
                    setErrorStatus(response.status);
                    return ;
                }

                const data: JobOfferStudent = await response.json();

                if (controller.signal.aborted) return;

                if (data.id !== id || typeof data.is_saved !== "boolean")
                    throw new Error("Invalid offer response");

                setOffer(data);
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

        loadOffer();

        return () => controller.abort();
    }, [offerId, reloadCount, clearSession, navigate]);

    const changingOffer = offer !== null && offer.id !== Number(offerId);

    return (
        <section className="flex min-w-0 flex-col gap-6">
            <Link to="/offers" 
                className="self-start rounded text-sm text-accent
                    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent">
                    <span aria-hidden="true">← </span>
                    {t("pages.offers")}
            </Link>

            {loading || changingOffer ? (
                <p role="status">{t("offerDetails.loading")}</p>
            ) : errorStatus !== null ? (
                <div className="flex flex-col items-start gap-3">
                    <p role="alert">
                        {t(errorStatus === 404 ? "offer.notFound" : errorStatus === 403 ? "offerDetails.forbidden" : "offerDetails.loadError")}
                    </p>
                    
                    {errorStatus !== 403 && errorStatus !== 404 && (
                        <button type="button"
                            onClick={() => setReloadCount((count => count + 1))}
                            className="min-h-10 rounded border border-outline bg-surface px-4 py-2 text-sm font-medium text-ink focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                        >
                            {t("offersUi.retry")}
                        </button>
                    )}
                </div>
            ) : offer ? (
                <article className="flex min-w-0 flex-col gap-4">
                    <header className="flex flex-col gap-2">
                        <h1 className="text-2xl font-semibold
                        [overflow-wrap:anywhere] sm:text-[32px]">
                            {offer.title}
                        </h1>
                            
                        <p className="text-muted [overflow-wrap:anywhere]">
                            {offer.company.name}
                        </p>
                    </header>

                    {offer.description && (
                        <p className="whitespace-pre-wrap [overflow-wrap:anywhere]">
                            {offer.description}
                        </p>
                    )}
                </article>
            ) : null}
        </section>
    );
}