import type { Ref } from "react";
import { useTranslation } from "react-i18next";
import type { AnalyticsRankings } from "../../types/contract";
import Logo from "../Logo";

type TableOffersRankingsProps = {
  view: keyof AnalyticsRankings;
  rows: AnalyticsRankings[keyof AnalyticsRankings];
  scrollRef: Ref<HTMLDivElement>;
};

export default function TableOffersRankings({ view, rows, scrollRef }: TableOffersRankingsProps)
{
  const { t } = useTranslation();
  const isCompanyRanking = view === "companies";
  const countLabels = {
    viewed_offers: "analyticsUi.rankings.viewers",
    saved_offers: "analyticsUi.rankings.saves",
    companies: "analyticsUi.rankings.offerCount",
  };
  const headingCell = "sticky top-0 z-10 border-b border-outline bg-subtle px-3 py-2.5 font-medium text-muted";

  return (
    <>
      <div
        ref={scrollRef}
        data-slot="table-container"
        tabIndex={0}
        className="max-h-[328px] overflow-auto rounded-md border border-outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
      >
        <table className="w-full border-separate border-spacing-0 text-sm text-ink">
          <caption className="sr-only">{t(`analyticsUi.rankings.${view}`)}</caption>
          <thead className="text-xs">
            <tr>
              <th scope="col" className={`${headingCell} w-12 text-left`}>
                {t("analyticsUi.rankings.rank")}
              </th>
              <th scope="col" className={`${headingCell} text-left`}>
                {isCompanyRanking ? t("analyticsUi.rankings.company") : t("analyticsUi.offers", { count: 1 })}
              </th>
              {!isCompanyRanking && (
                <th scope="col" className={`${headingCell} hidden text-left sm:table-cell`}>
                  {t("offersUi.contract")}
                </th>
              )}
              <th scope="col" className={`${headingCell} w-28 text-right sm:w-36`}>
                {t(countLabels[view])}
              </th>
            </tr>
          </thead>
          <tbody className="[&_tr:last-child>td]:border-b-0">
            {rows.length === 0 && (
              <tr>
                <td colSpan={isCompanyRanking ? 3 : 4} className="px-3 py-8 text-center text-muted">
                  {t("analyticsUi.rankings.empty")}
                </td>
              </tr>
            )}
            {rows.map((row, index) => {
              const isCompany = "offer_count" in row;
              const companyName = isCompany ? row.name : row.company_name;
              const count = isCompany ? row.offer_count : row.count;
              const contractType = isCompany ? null : row.contract_type?.trim();
              const contractLabel = contractType
                ? t(`analyticsUi.contractTypes.${contractType.toLowerCase()}`, { defaultValue: contractType })
                : t("analyticsUi.rankings.unspecifiedContract");

              return (
                <tr key={row.id} className="hover:bg-subtle [&>td]:border-b [&>td]:border-outline [&>td]:px-3 [&>td]:py-2">
                  <td className="tabular-nums text-muted">{index + 1}</td>
                  <td>
                    <div className="flex min-w-0 items-center gap-2.5">
                      <Logo name={companyName} url_logo={row.url_logo} />
                      <div className="min-w-0 break-words">
                        <div className="font-medium">{isCompany ? companyName : row.title}</div>
                        {!isCompany && (
                          <div className="text-xs text-muted">
                            {companyName}<span className="sm:hidden"> · {contractLabel}</span>
                          </div>
                        )}
                      </div>
                    </div>
                  </td>
                  {!isCompany && (
                    <td className="hidden sm:table-cell">
                      <span className="rounded bg-subtle px-1.5 py-0.5 text-xs text-muted">{contractLabel}</span>
                    </td>
                  )}
                  <td className="text-right font-semibold whitespace-nowrap text-accent tabular-nums">
                    {count ?? "—"}
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <p role="status" className="mt-2 flex items-center gap-2 text-xs text-muted">
        {t("analyticsUi.rankings.shownRows")}
        <span className="font-medium text-ink tabular-nums">{rows.length}</span>
      </p>
    </>
  );
}
