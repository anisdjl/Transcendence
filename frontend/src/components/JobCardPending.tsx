import { useId } from "react";
import { useTranslation } from "react-i18next";
import type { JobOffer } from "../types/jobOffer";
import { Link } from "react-router";

type JobCardProps = {
    offer: JobOffer;
    Accept: (id: JobOffer["id"]) => void;
    Reject: (id: JobOffer["id"]) => void;
}

const tagClassName = `
    max-w-full rounded bg-subtle px-2 py-[5.5px]
    text-xs leading-[17px] font-medium text-muted
    [overflow-wrap:anywhere]`;


// import.meta.env.VITE_SOME_KEY

export default function JobCardPending({offer, Accept, Reject} : JobCardProps)
{
    const { t, i18n } = useTranslation();
    const titleId = useId();
    const logoUrl = offer.company.url_logo ? new URL(offer.company.url_logo) : null;
    if (logoUrl)
    {
      logoUrl.searchParams.set("token", import.meta.env.VITE_LOGO_CDN);
      logoUrl.searchParams.set("format", "png");
      // logoUrl.searchParams.set("theme", "dark"); il faudrait pouvoir le turn automatiquement
    }
    const date = offer.published_at ? new Date(offer.published_at) : null;
    const publishedDate = date && !Number.isNaN(date.getTime()) ? date : null;
    return (
        <article aria-labelledby={titleId} className="flex min-w-0 flex-col gap-6 rounded-lg border border-outline bg-surface p-5 lg:flex-row">
            <div className="flex min-w-0 flex-1 flex-col gap-2">
                <header className="flex items-center gap-3">
            <span aria-hidden="true"
              className={`flex size-11 shrink-0 items-center justify-center rounded ${logoUrl ? "bg-transparent" : "bg-tint"} text-[22px] leading-[31px] font-semibold text-accent`}>
                          {logoUrl ? (<img src={logoUrl.href} alt={offer.company.name} className="size-full object-contain"/>) : (offer.company.name.trim().slice(0, 1).toLocaleLowerCase())}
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
                            {offer.skills.map(({ skill }) => (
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

                    <button
                        type="button"
                        onClick={() => Accept(offer.id)}
                        className="min-h-10 w-full cursor-pointer rounded border border-green-300 bg-green-200 px-3 py-2 text-sm leading-5 font-medium text-green-900
                                hover:bg-green-300 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-green-700 sm:w-[180px]"
                    >
                        {t("offer.accept")}
                    </button>
                    
                    <button
                        type="button"
                        onClick={() => Reject(offer.id)}
                        className="min-h-10 w-full cursor-pointer rounded border border-red-300
                            bg-red-200 px-3 py-2 text-sm leading-5 font-medium text-red-900
                            hover:bg-red-300
                            focus-visible:outline-2 focus-visible:outline-offset-2
                            focus-visible:outline-red-700 sm:w-[180px]"
                    >
                        {t("offer.reject")}
                    </button>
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
