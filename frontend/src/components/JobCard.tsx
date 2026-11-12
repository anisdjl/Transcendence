/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   JobCard.tsx                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/12 16:54:12 by arouland          #+#    #+#             */
/*   Updated: 2026/11/11 12:04:20 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useId } from "react";
import { useTranslation } from "react-i18next";
import type { JobOffer } from "../types/jobOffer";
import { Link } from "react-router";

type JobCardProps = {
    offer: JobOffer;
    isSaved?: boolean;
    isSaving?: boolean;
    saveDisabled?:boolean;
    onToggleSaved?: (id: number) => void;
    showNotRelevant?: boolean;
}

const tagClassName = `
    max-w-full rounded bg-subtle px-2 py-[5.5px]
    text-xs leading-[17px] font-medium text-muted
    [overflow-wrap:anywhere]`;

export default function JobCard({offer, isSaved = false, isSaving = false, saveDisabled = false, onToggleSaved, showNotRelevant = true,} : JobCardProps)
{
    const { t, i18n } = useTranslation();
    const titleId = useId();

    const date = offer.published_at ? new Date(offer.published_at) : null;
    const publishedDate = date && !Number.isNaN(date.getTime()) ? date : null;

    return (
        <article aria-labelledby={titleId} className="flex min-w-0 flex-col gap-6 rounded-lg border border-outline bg-surface p-5 lg:flex-row">
            <div className="flex min-w-0 flex-1 flex-col gap-2">
                <header className="flex items-center gap-3">
                    <span aria-hidden="true"
                        className="flex size-11 shrink-0 items-center justify-center rounded bg-tint text-[22px] leading-[31px] font-semibold text-accent">
                            {/* TEMPORAIRE -> APRES ON METTRA LES LOGO !! */}
                            {offer.company.name.trim().slice(0,1).toLocaleLowerCase()}
                    </span>
                    <div className="min-w-0">
                        <h2 id={titleId} className="text-[21px] leading-[30px] font-semibold [overflow-wrap:anywhere]">
                            {offer.title}
                        </h2>
                        <p className="text-[13px] leading-[19px] text-muted [overflow-wrap:anywhere]">
                            {offer.company.name}
                        </p>
                    </div>
                </header>

                {offer.description && (
                    <p className="line-clamp-3 text-[13px] leading-[19px] [overflow-wrap:anywhere]">
                        {offer.description}
                    </p>
                )}

                <ul className="flex flex-wrap gap-2">

                    {offer.contract_type && (
                        <li className={tagClassName}>
                            {offer.contract_type.name}
                        </li>
                    )}

                    {offer.location && (
                        <li className={tagClassName}>
                            {offer.location.name}
                        </li>
                    )}

                    {offer.salary_min === null && offer.salary_max === null && (
                        <li className={tagClassName}>
                            {t("offer.salaryUnspecified")}
                        </li>
                    )}

                </ul>

                {offer.skills.length > 0 && (
                    <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs leading-[17px] text-muted">
                            {t("offer.stack")}
                        </span>

                        <ul className="flex min-w-0 flex-wrap gap-2">
                            {offer.skills.map(({skill}) => (
                                <li key={skill.id} className={tagClassName}>
                                    {skill.name}
                                </li>
                            ))}
                        </ul>
                    </div>
                )}

                <div className="flex flex-wrap gap-3">
                    <Link to={`/offers/${offer.id}`}
                        className="inline-flex min-h-10 w-full items-center justify-center rounded bg-primary px-3 py-2 text-sm leading-5 font-medium text-white
                            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent sm:w-[156px]">
                        {t("offer.view")}
                        <span aria-hidden="true" className="ml-1">→</span>
                    </Link>

                    {onToggleSaved && (
                        <button type="button" disabled={saveDisabled} aria-pressed={isSaved} aria-label={t(isSaved ? "offer.unsaveLabel" : "offer.saveLabel", {title: offer.title})} aria-busy={isSaving}
                            onClick={() => onToggleSaved(offer.id)}
                            className={`min-h-10 w-full cursor-pointer rounded border px-3 py-2 text-sm leading-5 font-medium
                                focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent sm:w-[180px]
                                ${isSaved ? "border-accent bg-tint text-accent" : "border-outline bg-surface"}`}
                        >
                            {isSaving ? t("offer.saving") : t(isSaved ? "offer.saved" : "offer.save")}
                            <span aria-hidden="true">
                                {isSaved && !isSaving ? " ❤️" : null}
                            </span>
                        </button>
                    )}


                    {showNotRelevant && (
                        <button type="button"
                            className="min-h-10 w-full cursor-pointer rounded border px-3 py-2 text-sm leading-5 font-medium sm:w-[180px]">
                            {/* PLACEHOLDER -> TO DO  */}
                            {t("offer.notRelevant")}
                        </button>
                    )}
                </div>
            </div>

            {publishedDate && (
                <p className="text-xs leading-[17px] text-muted
                    lg:w-[280px] lg:shrink-0 lg:self-end lg:text-right">
                    <time dateTime={publishedDate.toISOString()}>
                        {t("offer.published", {
                            date: new Intl.DateTimeFormat(i18n.resolvedLanguage, {dateStyle: "medium"},).format(publishedDate)
                        })}
                    </time>
                </p>
            )}
        </article>
    )
}
