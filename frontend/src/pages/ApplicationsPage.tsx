/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ApplicationsPage.tsx                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/11 12:04:53 by arouland          #+#    #+#             */
/*   Updated: 2026/11/11 14:28:43 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router";
import { useTranslation } from "react-i18next";

import JobCard from "../components/JobCard";
import { useAuth } from "../contexts/AuthContext";
import type { JobOfferStudentDetail } from "../types/jobOffer";

const buttonClass = `inline-flex min-h-10 items-center justify-center rounded 
        border border-outline bg-surface px-4 py-2 text-sm font-medium text-ink
        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

export default function ApplicationsPage()
{
    const { t, i18n } = useTranslation();
    const navigate = useNavigate();
    const { clearSession } = useAuth();

    const [offers, setOffers] = useState<JobOfferStudentDetail[]>([]);
    const [loading, setLoading] = useState(true);
    const [errorStatus, setErrorStatus] = useState<number | null>(null);
    const [reloadCount, setReloadCount] = useState(0);

    useEffect(() => {
        const controller = new AbortController();

        setLoading(true);
        setErrorStatus(null);

        async function loadApplications()
        {
            try {
                const response = await fetch("/api/offers/applied", {
                    credentials: "same-origin",
                    signal: controller.signal,
                });

                if (controller.signal.aborted) return;

                if (response.status === 401)
                {
                    clearSession();
                    navigate("/login", {
                        replace: true,
                        state: { from: "/applications"}
                    })

                    return;
                }

                if (!response.ok)
                {
                    setErrorStatus(response.status);
                    return ;
                }

                const data: JobOfferStudentDetail[] = await response.json();
                
                if (controller.signal.aborted) return;

                if (!Array.isArray(data)) {
                    throw new Error("Invalid applications response");
                }

                const invalidDate = data.some(
                    offer => 
                        typeof offer.applied_at !== "string" ||
                        Number.isNaN(Date.parse(offer.applied_at)),
                );

                if (invalidDate)
                    throw new Error("Missing or invalid application date");

                setOffers(data);
            }
            catch {
                if (!controller.signal.aborted)
                {
                    setErrorStatus(0);
                }
            }
            finally {
                if (!controller.signal.aborted)
                {
                    setLoading(false);
                }
            }
        }

        loadApplications();

        return () => controller.abort();
    }, [reloadCount, clearSession, navigate]);

    const dateFormat = new Intl.DateTimeFormat(
        i18n.resolvedLanguage,
        { dateStyle: "medium" },
    );

    return (
        <section className="flex min-w-0 flex-col gap-5">
            <header className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <h1 className="text-[28px] font-semibold leading-tight sm:text-[32px]">
                    {t("pages.applications")}
                </h1>

                <Link to="/offers" className={`${buttonClass} w-full sm:w-auto`}>
                    {t("applicationsUi.browse")}
                </Link>
            </header>

            {loading ? (
                <p role="status">
                    {t("applicationsUi.loading")}
                </p>
            ) : errorStatus !== null ? (
                <div className="flex flex-col items-start gap-3">
                    <p role="alert">
                        {t(errorStatus === 403 ? "applicationsUi.forbidden" : "applicationsUi.loadError")}
                    </p>

                    {errorStatus !== 403 && (
                        <button type="button" className={buttonClass}
                            onClick={() => {
                                setLoading(true);
                                setReloadCount(count => count + 1);
                            }}
                        >
                            {t("applicationsUi.retry")}
                        </button>
                    )}
                </div>
            ) : offers.length === 0 ? (
                <p className="rounded-lg border border-outline bg-surface px-4 py-10 text-center text-muted">
                    {t("applicationsUi.empty")}
                </p>
            ) : (
                <>
                <p role="status" className="text-sm font-medium">
                    {t("applicationsUi.count", {
                        count: offers.length,
                    })}
                </p>

                <ul className="flex min-w-0 flex-col gap-6">
                    {
                        offers.map((offer) => (
                            <li key={offer.id} className="flex min-w-0 flex-col gap-2">
                                
                                {offer.applied_at !== null && (
                                    <p className="text-sm text-muted">
                                        <time dateTime={offer.applied_at}>
                                            {t("applicationsUi.declaredOn", {
                                                date: dateFormat.format(
                                                    new Date(offer.applied_at),
                                                ),
                                            })}
                                        </time>
                                    </p>
                                )}
                                
                                <JobCard offer={offer} showNotRelevant={false}/>
                            </li>
                        ))
                    }
                </ul>
                </>
            )}
        </section>
    )
}

