import { useEffect, useId, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import type { AnalyticsRankings } from "../../types/contract";
import  DropMenu  from "./DropMenu";
import  TableOffersRankings  from "./TableOffersRankings";

type OfferRankingsProps = {
  rankings: AnalyticsRankings;
};

type RankingView = keyof AnalyticsRankings;



export default function OfferRankings({ rankings }: OfferRankingsProps) 
{
  const { t } = useTranslation();
  const titleId = useId();
  const tableRef = useRef<HTMLDivElement>(null);
  const views = ["viewed_offers", "saved_offers", "companies"] as const;
  const limits = [5, 10, 15, 20, 50, Infinity] as const;
  const [view, setView] = useState<RankingView>("viewed_offers");
  const [limit, setLimit] = useState(5);
  const rankingRows = rankings[view];
  const rows = limit === Infinity ? rankingRows : rankingRows.slice(0, limit);

  useEffect(() => 
  {
    if (tableRef.current) 
      tableRef.current.scrollTop = 0;
  }, [view, limit]);

  return (
    <section aria-labelledby={titleId} className="isolate min-w-0 rounded-lg border border-outline bg-surface p-4 sm:p-5">
      
      <header className="mb-4 flex flex-wrap items-end justify-between gap-3">
        
        <h2 id={titleId} className="text-xl font-semibold text-ink">{t("analyticsUi.rankings.title")}</h2>
        <div className="grid w-full max-w-[420px] grid-cols-[minmax(0,1fr)_6rem] items-end gap-2">
          
          <DropMenu
            value={view}
            options={views.map((value) => ({ value, name: t(`analyticsUi.rankings.${value}`) }))}
            Trigger={setView}
          />
          
          <DropMenu
            value={limit}
            options={limits.map((value) => ({ value, name: value === Infinity ? t("analyticsUi.rankings.all") : value }))}
            Trigger={setLimit}
          />
        </div>
      </header>
      
      {/* <TableOffersRankings view={view} rows={rows} scrollRef={tableRef} /> */}
    
    </section>
  );
}