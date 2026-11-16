import { useTranslation } from "react-i18next";
import { Link } from "react-router";
import type { JobOffer } from "../types/jobOffer";
import Logo from "./Logo";

type JobCardArchivedProps = {
    offer: JobOffer;
    Restore: () => void;
    Delete: () => void;
};

const tagClassName = "max-w-full rounded bg-subtle px-2 py-[5.5px] text-xs leading-[17px] font-medium text-muted [overflow-wrap:anywhere]";
const buttonClass = "min-h-10 w-full rounded border px-3 py-2 text-sm leading-5 font-medium sm:w-auto focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

export default function JobCardArchived({ offer, Restore, Delete }: JobCardArchivedProps)
{
    const { t, i18n } = useTranslation();
    const date = offer.published_at ? new Date(offer.published_at) : null;
    const publishedDate = date && !Number.isNaN(date.getTime()) ? date : null;

    return (
        <article className="flex min-w-0 flex-col gap-6 rounded-lg border border-outline bg-surface p-5 lg:flex-row">
            <div className="flex min-w-0 flex-1 flex-col gap-2">
                <header className="flex items-center gap-3">
                    <Logo name={offer.company.name} url_logo={offer.company.url_logo} />
                    <div className="min-w-0">
                        <h2 className="text-[21px] leading-[30px] font-semibold [overflow-wrap:anywhere]">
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
                    {offer.contract_type && <li className={tagClassName}>{offer.contract_type.name}</li>}
                    {offer.location && <li className={tagClassName}>{offer.location.name}</li>}
                    {offer.salary_min === null && offer.salary_max === null && (
                        <li className={tagClassName}>{t("offer.salaryUnspecified")}</li>
                    )}
                </ul>

                {offer.skills.length > 0 && (
                    <div className="flex flex-wrap items-center gap-2">
                        <span className="text-xs leading-[17px] text-muted">{t("offer.stack")}</span>
                        <ul className="flex min-w-0 flex-wrap gap-2">
                            {offer.skills.map(({ skill }) => (
                                <li key={skill.id} className={tagClassName}>{skill.name}</li>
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

                    <button type="button" aria-haspopup="dialog" onClick={Restore}
                        className={`${buttonClass} border-outline bg-surface text-ink hover:bg-subtle sm:min-w-[180px]`}>
                        {t("archiveOffers.restore")}
                    </button>
                    <button type="button" aria-haspopup="dialog" onClick={Delete}
                        className={`${buttonClass} border-red-300 bg-red-200 text-red-900 hover:bg-red-300 sm:min-w-[180px]`}>
                        {t("archiveOffers.delete")}
                    </button>
                </div>
            </div>

            {publishedDate && (
                <p className="text-xs leading-[17px] text-muted lg:w-[280px] lg:shrink-0 lg:self-end lg:text-right">
                    <time dateTime={publishedDate.toISOString()}>
                        {t("offer.published", {
                            date: new Intl.DateTimeFormat(i18n.resolvedLanguage, { dateStyle: "medium" }).format(publishedDate),
                        })}
                    </time>
                </p>
            )}
        </article>
    );
}
