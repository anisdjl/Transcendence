/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   OfferDetailsPage.tsx                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/14 15:56:31 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 13:54:47 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useEffect, useRef, useState, useContext } from "react";
import { NotificationsContext } from "../contexts/NotificationsContext";
import { Link, useNavigate, useParams } from "react-router";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

import JobCard from "../components/JobCard";
import Logo from "../components/Logo";
import ApplicationConfirmModal from "../components/ApplicationConfirmModal";
import type { JobOfferStudent, JobOfferStudentDetail } from "../types/jobOffer";

type ConsultationField = | "clicked_at" | "viewed_10s_at" | "site_visited_at";
type InteractionChanges = {
    clicked_at?: string;
    viewed_10s_at?: string;
    site_visited_at?: string;
    saved_at?: string | null;
    applied_at?: string;
};

type SimilarOffersResponse = {
    items: JobOfferStudent[];
    total: number;
    page: number;
    page_size: number;
    total_pages: number;
}

function patchInteraction(offerId: number, changes: InteractionChanges, signal?: AbortSignal): Promise<Response> {
    return fetch("/api/interaction/", {
        method: "PATCH",
        credentials: "same-origin",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify({
            job_offer_id: offerId,
            ...changes,
        }),
        signal,
    });
}

async function trackConsultation(offerId: number, field: ConsultationField,): Promise<void> {
    try {
        const response = await patchInteraction(offerId, {
            [field]: new Date().toISOString(),
        });

        if (!response.ok)
            throw new Error(`Interaction failed: HTTP ${response.status}`);
    }
    catch (error) {
        console.warn(`Unable to record ${field}`, error);
    }
}

export default function OfferDetailsPage() {
    const { t, i18n } = useTranslation();
    const { offerId } = useParams<{ offerId: string }>();
    const navigate = useNavigate();
    const { clearSession } = useAuth();

    const [offer, setOffer] = useState<JobOfferStudentDetail | null>(null);
    const [loading, setLoading] = useState(true);
    const [errorStatus, setErrorStatus] = useState<number | null>(null);
    const [reloadCount, setReloadCount] = useState(0);

    const [saving, setSaving] = useState(false);
    const [saveFailed, setSaveFailed] = useState(false);

    const [similarOffers, setSimilarOffers] = useState<JobOfferStudent[]>([])
    const [similarLoading, setSimilarLoading] = useState(true);
    const [similarFailed, setSimilarFailed] = useState(false);
    const [similarReloadCount, setSimilarReloadCount] = useState(0);

    const [similarSavingId, setSimilarSavingId] = useState<number | null>(null);
    const [similarSaveFailed, setSimilarSaveFailed] = useState(false);

    const lastOpenedOfferId = useRef<number | null>(null);

    const [showApplicationConfirm, setShowApplicationConfirm] = useState(false);
    const [applying, setApplying] = useState(false);
    const [applicationFailed, setApplicationFailed] = useState(false);

    const applicationRequest = useRef<AbortController | null>(null);
    const applicationDate = useRef<string | null>(null);

    const { user } = useAuth();
    const isStaffOrAdmin = user?.role === "staff" || user?.role === "admin";

    const [archiving, setArchiving] = useState(false);
    const [archiveFailed, setArchiveFailed] = useState(false);

    const notificationsContext = useContext(NotificationsContext);

    if (notificationsContext === null)
    {
        throw new Error("NotificationsProvider is missing");
    }

    const { addNotification } = notificationsContext;

    async function handleArchiveOffer() {
        if (!offer || archiving) return;
        
        setArchiving(true);
        setArchiveFailed(false);

        try {
            const response = await fetch(`/api/admin/offers/${offer.id}/archive`, {
                method: "POST",
                credentials: "same-origin",
            });
            
            if (!response.ok) {
                throw new Error(`HTTP ${response.status}`);
            }

            setOffer(prev => prev ? { ...prev, active: false} : null);
        } catch {
            setArchiveFailed(true);
        } finally {
            setArchiving(false);
        }
    }
    
    useEffect(() => {
        setShowApplicationConfirm(false);
        setApplying(false);
        setApplicationFailed(false);
        applicationDate.current = null;

        return () => {
            applicationRequest.current?.abort();
            applicationRequest.current = null;
        };
    }, [offerId, reloadCount, isStaffOrAdmin])

    useEffect(() => {
        const controller = new AbortController();
        const id = Number(offerId);

        setOffer(null);
        setLoading(true);
        setErrorStatus(null);

        setSaveFailed(false);

        if (!Number.isSafeInteger(id) || id <= 0) {
            setErrorStatus(404);
            setLoading(false);
            return;
        }

        async function loadOffer() {
            try {
                const response = await fetch(`/api/offers/${id}`, {
                    credentials: "same-origin",
                    signal: controller.signal,
                });

                if (controller.signal.aborted) return;

                if (response.status === 401) {
                    clearSession();
                    navigate("/login", {
                        replace: true,
                        state: { from: `/offers/${id}` },
                    });
                    return;
                }

                if (!response.ok) {
                    setErrorStatus(response.status);
                    return;
                }

                const data: JobOfferStudentDetail = await response.json();

                if (controller.signal.aborted) return;

                if (!data || data.id !== id || typeof data.is_saved !== "boolean" || (data.applied_at !== null && typeof data.applied_at !== "string"))
                    throw new Error("Invalid offer response");

                setOffer(data);

                if (!isStaffOrAdmin && lastOpenedOfferId.current !== id) {
                    lastOpenedOfferId.current = id;
                    trackConsultation(id, "clicked_at");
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

        loadOffer();

        return () => controller.abort();
    }, [offerId, reloadCount, clearSession, navigate, isStaffOrAdmin]);

    const loadedOfferId = offer?.id;

    useEffect(() => {
        if (isStaffOrAdmin ||loadedOfferId === undefined || loadedOfferId !== Number(offerId)) return;

        const id = loadedOfferId;

        let remaining = 10_000;
        let startedAt: number | null = null;
        let timer: number | undefined;
        let recorded = false;

        function pauseTimer() {
            window.clearTimeout(timer);

            if (startedAt !== null) {
                const elapsed = performance.now() - startedAt;
                remaining = Math.max(0, remaining - elapsed);
                startedAt = null;
            }
        }

        function startTimer() {
            if (recorded || startedAt !== null || document.visibilityState !== "visible") return;

            startedAt = performance.now();

            timer = window.setTimeout(() => {
                if (document.visibilityState !== "visible") {
                    pauseTimer();
                    return;
                }

                recorded = true;

                trackConsultation(id, "viewed_10s_at");
            }, remaining);
        }

        function handleVisibilityChange() {
            if (document.visibilityState === "visible") {
                startTimer();
            }
            else {
                pauseTimer();
            }
        }

        document.addEventListener("visibilitychange", handleVisibilityChange,);
        startTimer();

        return () => {
            pauseTimer();
            document.removeEventListener("visibilitychange", handleVisibilityChange,);
        }
    }, [loadedOfferId, offerId, isStaffOrAdmin]);

    useEffect(() => {
        setSimilarOffers([]);
        setSimilarFailed(false);
        setSimilarSaveFailed(false);

        if (isStaffOrAdmin)
        {
          setSimilarLoading(false);
          return;
      } 
      else
        setSimilarLoading(true);

        if (loadedOfferId === undefined || loadedOfferId !== Number(offerId)) return;

        const id = loadedOfferId;
        const controller = new AbortController();

        async function loadSimilarOffers() {
            try {
                const response = await fetch(`/api/offers/${id}/similar-offers?page=1&page_size=5`, {
                    credentials: "same-origin",
                    signal: controller.signal,
                });

                if (controller.signal.aborted) return;

                if (response.status === 401) {
                    clearSession();
                    navigate("/login", {
                        replace: true,
                        state: { from: `/offers/${id}` },
                    });
                    return;
                }

                if (!response.ok)
                    throw new Error(`Similar offers: HTTP ${response.status}`)

                const data: SimilarOffersResponse = await response.json();

                if (controller.signal.aborted) return;

                if (!data || !Array.isArray(data.items) || data.items.some(item => typeof item.is_saved !== "boolean")) {
                    throw new Error("Invalid similar offers response");
                }

                setSimilarOffers(data.items);
            }
            catch {
                if (!controller.signal.aborted)
                    setSimilarFailed(true);
            }
            finally {
                if (!controller.signal.aborted)
                    setSimilarLoading(false);
            }
        }

        loadSimilarOffers();

        return () => controller.abort();

    }, [loadedOfferId, offerId, similarReloadCount, clearSession, navigate, isStaffOrAdmin]);

    async function handleToggleSaved() {
        if (isStaffOrAdmin ||!offer || saving) return;

        const id = offer.id;

        setSaving(true);
        setSaveFailed(false);

        try {
            const response = await patchInteraction(id, {
                saved_at: offer.is_saved ? null : new Date().toISOString(),
            });

            if (response.status === 401) {
                clearSession();
                navigate("/login", {
                    replace: true,
                    state: { from: `/offers/${id}` },
                });

                return;
            }

            if (!response.ok)
                throw new Error("Unable to update saved offer");

            const interaction: {saved_at: string | null} = await response.json();

            const isSaved = interaction.saved_at !== null;

            setOffer(current => current?.id === id ? {...current, is_saved: isSaved} : current);
            addNotification(isSaved ? "notifications.offerSaved" : "notifications.offerUnsaved");
        }
        catch {
            setSaveFailed(true);
        }
        finally {
            setSaving(false);
        }
    }

    async function handleToggleSimilarSaved(id: number) {
        if (isStaffOrAdmin ||similarSavingId !== null || similarLoading) return;

        const selectedOffer = similarOffers.find(item => item.id === id);
        if (!selectedOffer) return;

        setSimilarSavingId(id);
        setSimilarSaveFailed(false);

        try {
            const response = await patchInteraction(id, {
                saved_at: selectedOffer.is_saved ? null : new Date().toISOString(),
            });

            if (response.status === 401) {
                clearSession();
                navigate("/login", {
                    replace: true,
                    state: { from: `/offers/${offerId}` },
                });
                return;
            }

            if (!response.ok)
                throw new Error("Unable to update saved offer");

            const interaction: { saved_at: string | null } = await response.json();
            const isSaved = interaction.saved_at !== null;

            setSimilarOffers(current => current.map(item => item.id === id ? {...item, is_saved: isSaved} : item));
            addNotification(isSaved ? "notifications.offerSaved" : "notifications.offerUnsaved");
        }
        catch {
            setSimilarSaveFailed(true);
        }
        finally {
            setSimilarSavingId(null);
        }
    }

    async function handleConfirmApplication() {
        if (isStaffOrAdmin || !offer || offer.id !== Number(offerId) || offer.applied_at !== null || !showApplicationConfirm || applicationRequest.current !== null) return;

        const id = offer.id;
        const controller = new AbortController();

        applicationRequest.current = controller;

        if (applicationDate.current === null)
            applicationDate.current = new Date().toISOString();

        setApplying(true);
        setApplicationFailed(false);

        try {
            const response = await patchInteraction(
                id,
                { applied_at: applicationDate.current },
                controller.signal,
            );

            if (controller.signal.aborted) return;

            if (response.status === 401) {
                clearSession();
                navigate("/login", {
                    replace: true,
                    state: { from: `/offers/${id}` },
                });
                return;
            }

            if (!response.ok)
                throw new Error("Unable to record application");

            const interaction: { job_offer_id: number; applied_at: string | null; } = await response.json();

            if (controller.signal.aborted) return;

            if (!interaction || interaction.job_offer_id !== id || typeof interaction.applied_at !== "string"
                || Number.isNaN(Date.parse(interaction.applied_at))) {
                throw new Error("Invalid application response");
            }

            setOffer(current => current?.id === id ? {
                ...current,
                applied_at: interaction.applied_at,
            } : current);

            addNotification("notifications.applicationRecorded");
            setShowApplicationConfirm(false);
        }
        catch {
            if (!controller.signal.aborted)
                setApplicationFailed(true);
        }
        finally {
            if (applicationRequest.current === controller) {
                applicationRequest.current = null;
                setApplying(false);
            }
        }
    }

    const changingOffer = offer !== null && offer.id !== Number(offerId);

    const buttonClass = `inline-flex min-h-10 items-center justify-center gap-2 rounded     border border-outline bg-surface px-3 py-2 text-sm font-medium text-ink
        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent
        disabled:cursor-wait disabled:opacity-60`;

    const backLink = (
        <Link to="/offers"
            className={`${buttonClass} w-full shrink-0 sm:w-auto sm:min-w-[194px]`}
        >
            <span aria-hidden="true">←</span>
            {t("offerDetails.back")}
        </Link>
    );

    if (loading || changingOffer) {
        return <p role="status">{t("offerDetails.loading")}</p>
    }

    if (errorStatus !== null) {
        const errorKey = errorStatus === 404 ? "offer.notFound" : errorStatus === 403 ? "offerDetails.forbidden" : "offerDetails.loadError";

        return (
            <section className="flex flex-col items-start gap-3">
                {backLink}

                <p role="alert">{t(errorKey)}</p>

                {errorStatus !== 403 && errorStatus !== 404 && (
                    <button type="button" className={buttonClass}
                        onClick={() => setReloadCount(count => count + 1)}
                    >
                        {t("offersUi.retry")}
                    </button>
                )}
            </section>
        )
    }

    if (!offer) return null;

    const remoteLabels = [
        t("offerDetails.onSite"),
        t("offerDetails.hybrid"),
        t("offerDetails.fullRemote"),
    ]

    const remoteLabel = offer.remote_level === null ? t("offerDetails.unspecified") : remoteLabels[offer.remote_level];

    const stack = offer.skills.map(({ skill }) => skill.name).join(" · ");

    const publishedDate = new Date(offer.published_at);
    const hasPublishedDate = !Number.isNaN(publishedDate.getTime());

    const numberFormat = new Intl.NumberFormat(i18n.resolvedLanguage);
    let salary = t("offerDetails.unspecified");

    if (offer.salary_min !== null && offer.salary_max !== null) {
        salary = offer.salary_min === offer.salary_max ? numberFormat.format(offer.salary_min) : `${numberFormat.format(offer.salary_min)} - ${numberFormat.format(offer.salary_max)}`
    }
    else if (offer.salary_min !== null) {
        salary = t("offerDetails.salaryFrom", {
            amount: numberFormat.format(offer.salary_min),
        });
    }
    else if (offer.salary_max !== null) {
        salary = t("offerDetails.salaryUpTo", {
            amount: numberFormat.format(offer.salary_max),
        });
    }

    let applicationUrl: string | null = null;

    try {
        const url = new URL(offer.application_url);

        if (url.protocol === "https:" || url.protocol === "http:")
            applicationUrl = url.href;
    }
    catch {
        applicationUrl = null;
    }

    return (
        <section className="flex min-w-0 flex-col gap-4">

            <header className="flex min-h-12 flex-col gap-3
                sm:flex-row sm:items-center sm:justify-between"
            >
                <h1 className="min-w-0 text-[28px] font-semibold leading-tight [overflow-wrap:anywhere] sm:text-[32px] sm:leading-[45px]">
                    {offer.title}
                </h1>
                {backLink}
            </header>

            <div className="flex min-w-0 items-center gap-3">
                <Logo name={offer.company.name} url_logo={offer.company.url_logo} />
                <p className="min-w-0 text-[22px] font-semibold leading-[31px] [overflow-wrap:anywhere]">
                    {offer.company.name}
                </p>
            </div>

            <div className="rounded-md border border-outline bg-subtle p-5">
                <dl className="grid min-w-0 grid-cols-1 gap-x-6 gap-y-4
                    sm:grid-cols-2 xl:grid-cols-4"
                >

                    <div className="min-w-0">
                        <dt className="text-xs leading-[17px] text-muted">
                            {t("offerDetails.contract")}
                        </dt>
                        <dd className="mt-1 text-base font-medium leading-[23px] [overflow-wrap:anywhere]">
                            {offer.contract_type?.name ?? t("offerDetails.unspecified")}
                        </dd>
                    </div>

                    <div className="min-w-0">
                        <dt className="text-xs leading-[17px] text-muted">
                            {t("offerDetails.duration")}
                        </dt>
                        <dd className="mt-1 text-base font-medium leading-[23px] [overflow-wrap:anywhere]">
                            {t("offerDetails.unspecified")}
                        </dd>
                    </div>

                    <div className="min-w-0">
                        <dt className="text-xs leading-[17px] text-muted">
                            {t("offerDetails.location")}
                        </dt>
                        <dd className="mt-1 text-base font-medium leading-[23px] [overflow-wrap:anywhere]">
                            {offer.location?.name ?? t("offerDetails.unspecified")}
                        </dd>
                    </div>

                    <div className="min-w-0">
                        <dt className="text-xs leading-[17px] text-muted">
                            {t("offerDetails.remote")}
                        </dt>
                        <dd className="mt-1 text-base font-medium leading-[23px] [overflow-wrap:anywhere]">
                            {remoteLabel}
                        </dd>
                    </div>


                    <div className="min-w-0 xl:col-span-2">
                        <dt className="text-xs leading-[17px] text-muted">
                            {t("offer.stack")}
                        </dt>
                        <dd className="mt-1 text-sm leading-5 [overflow-wrap:anywhere]">
                            {stack || t("offerDetails.unspecified")}
                        </dd>
                    </div>


                    <div className="min-w-0 xl:col-span-2">
                        <dt className="text-xs leading-[17px] text-muted">
                            {t("offerDetails.salary")}
                        </dt>
                        <dd className="mt-1 text-sm leading-5">
                            {salary}
                        </dd>
                    </div>
                </dl>
            </div>

            <div className="grid min-w-0 grid-cols-1 items-start gap-6 xl:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
                <article className="flex min-w-0 flex-col gap-5">
                    <h2 className="text-[23px] font-semibold leading-[33px]">
                        {t("offerDetails.presentation")}
                    </h2>

                    <p className="whitespace-pre-wrap text-[15px] leading-[21px] text-muted [overflow-wrap:anywhere]">
                        {offer.description}
                    </p>
                </article>

                <aside className="flex min-w-0 flex-col gap-4">
                    <div className="flex flex-col gap-3 rounded-md border border-outline bg-surface p-5">
                        {applicationUrl ? (
                            <a href={applicationUrl} target="_blank" rel="noopener noreferrer"
                                className="inline-flex min-h-10 w-full items-center justify-center gap-2 rounded bg-primary px-3 py-2 text-center text-sm font-medium text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                                onClick={() => {
                                    if (isStaffOrAdmin)
                                        return ; 
                                    trackConsultation(offer.id, "site_visited_at");

                                    if (offer.applied_at === null)
                                        setShowApplicationConfirm(true);
                                }}>
                                {t("offerDetails.apply")}
                            </a>
                        ) : (
                            <p className="text-sm text-muted">
                                {t("offerDetails.noApplicationUrl")}
                            </p>
                        )}

                        {!isStaffOrAdmin && (offer.applied_at !== null ? (
                            <p role="status" className="w-full text-center text-sm font-medium text-accent">
                                {t("offerDetails.applicationRecorded")}
                            </p>
                        ) : (
                            <button type="button"
                                onClick={() => setShowApplicationConfirm(true)}
                                disabled={applying}
                                className="inline-flex min-h-10 w-full items-center justify-center
									gap-2 rounded border border-outline bg-subtle px-3 py-2
									text-sm font-medium text-muted
									transition-colors enabled:hover:bg-surface enabled:hover:text-ink
									focus-visible:outline-2 focus-visible:outline-offset-2
									focus-visible:outline-accent
									disabled:cursor-wait disabled:opacity-60"
                            >
                                <svg
                                    aria-hidden="true"
                                    viewBox="0 0 24 24"
                                    fill="none"
                                    stroke="currentColor"
                                    strokeWidth={1.8}
                                    strokeLinecap="round"
                                    strokeLinejoin="round"
                                    className="size-4 shrink-0"
                                >
                                    <circle cx="12" cy="12" r="9" />
                                    <path d="M9.5 9a2.5 2.5 0 0 1 5 .5c0 1.5-2.5 2-2.5 3.5" />
                                    <path d="M12 16.5h.01" />
                                </svg>
                                {t("offerDetails.declareApplication")}
                            </button>
                        ))}

              {!isStaffOrAdmin && (<button type="button" disabled={saving} aria-pressed={offer.is_saved} aria-busy={saving} aria-label={t(offer.is_saved ? "offer.unsaveLabel" : "offer.saveLabel", { title: offer.title },)}
                onClick={handleToggleSaved}
                className={`${buttonClass} w-full ${offer.is_saved ? "!border-accent !bg-tint !text-accent" : ""}`}
              >
                <span aria-hidden="true">
                  {offer.is_saved ? "❤️" : "♡"}
                </span>

                {t(saving ? "offer.saving" : offer.is_saved ? "offer.saved" : "offer.save")}
                </button>
              )}
                        {!isStaffOrAdmin && saveFailed && (
                            <p role="alert" className="text-sm">
                                {t("offer.saveError")}
                            </p>
                        )}

                        {isStaffOrAdmin && offer.active && (
                            <div className="flex flex-col gap-2">
                                <button
                                    type="button"
                                    disabled={archiving}
                                    onClick={handleArchiveOffer}
                                    className={`${buttonClass} w-full !border-red-500/40 !bg-red-500/10 !text-red-600 hover:!bg-red-500/20`}
                                >
                                    <span aria-hidden="true">📦</span>
                                    {t(archiving ? "offerDetails.archiving" : "offerDetails.archive")}
                                </button>

                                {archiveFailed && (
                                    <p role="alert" className="text-center text-sm text-red-500">
                                        {t("offerDetails.archiveError")}
                                    </p>
                                )}
                            </div>
                        )}

                        {!offer.active && (
                            <p className="rounded border border-outline bg-subtle p-3 text-center text-sm font-medium text-muted">
                                {t("offerDetails.archivedNotice")}
                            </p>
                        )}
                    </div>

                    {hasPublishedDate && (
                        <section className="flex flex-col gap-2 rounded-md border border-outline bg-surface p-5">
                            <h2 className="text-lg font-semibold leading-[26px]">
                                {t("offerDetails.provenance")}
                            </h2>

                            <p className="text-[13px] leading-[19px] text-muted">
                                <time dateTime={publishedDate.toISOString()}>
                                    {t("offer.published", {
                                        date: new Intl.DateTimeFormat(
                                            i18n.resolvedLanguage,
                                            { dateStyle: "long" },
                                        ).format(publishedDate),
                                    })}
                                </time>
                            </p>
                        </section>
                    )}
                </aside>
            </div>

            {!isStaffOrAdmin && (<section aria-labelledby="similar-offers-title"
                className="mt-6 flex min-w-0 flex-col gap-4">
                <h2 id="similar-offers-title"
                    className="text-[23px] font-semibold leading-[33px]"
                >
                    {t("offerDetails.similarTitle")}
                </h2>

                {similarSaveFailed && (
                    <p role="alert">
                        {t("offer.saveError")}
                    </p>
                )}

                {similarLoading ? (
                    <p role="status">
                        {t("offersUi.loading")}
                    </p>
                ) : similarFailed ? (
                    <div role="alert" className="flex flex-col items-start gap-3">
                        <p>{t("offerDetails.similarError")}</p>
                        <button type="button" className={buttonClass}
                            onClick={() => {
                                setSimilarLoading(true);
                                setSimilarReloadCount(count => count + 1);
                            }}
                        >
                            {t("offersUi.retry")}
                        </button>
                    </div>
                ) : similarOffers.length === 0 ? (
                    <p className="rounded border border-outline bg-surface p-5 text-muted">
                        {t("offerDetails.similarEmpty")}
                    </p>
                ) : (
                    <ul className="flex min-w-0 flex-col gap-3">
                        {similarOffers.map(similarOffer => (
                            <li key={similarOffer.id}>
                                <JobCard offer={similarOffer} isSaved={similarOffer.is_saved}
                                    isSaving={similarSavingId === similarOffer.id}
                                    saveDisabled={similarSavingId !== null}
                                    onToggleSaved={handleToggleSimilarSaved} />
                            </li>
                        ))}
                    </ul>
                )}

            </section>)}

            {!isStaffOrAdmin && showApplicationConfirm && offer.applied_at === null && (
                <ApplicationConfirmModal
                    applying={applying} failed={applicationFailed}
                    onConfirm={handleConfirmApplication}
                    onClose={() => {
                        setShowApplicationConfirm(false);
                        setApplicationFailed(false);
                    }}
                />
            )}

        </section>
    );
}
