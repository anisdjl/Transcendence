import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import type { AdminAnalytics } from "../../types/dashBoard";
import ChartPieContract from "../../components/analytics/ChartPieContract";
import OffersRankings from "../../components/analytics/OffersRankings";
import StatCard from "../../components/analytics/StatCard";
import DailyBarChart from "../../components/analytics/DailybarChart";
import FilterBar from "../../components/analytics/FilterBar";
import type { AnalyticsFilters } from "../../components/analytics/FilterBar"
import ExportDataButton from "../../components/analytics/ExportDataButton";

export default function DataPage() 
{
  const { t } = useTranslation();
  const [data, setData] = useState<AdminAnalytics | null>(null);
  const [filters, setFilters] = useState<AnalyticsFilters>({
    days: 0,
    campus: [],
    contractTypes: [],
  });
  const [loadFailed, setLoadFailed] = useState(false);
  const [ParamsStr, setParamsStr] = useState<string>("");
  useEffect(() =>
  {
    async function getData() 
    {
      const params = new URLSearchParams();
      if (filters.days > 0)
        params.append("periods", filters.days.toString());
      if (filters.campus.length > 0)
        filters.campus.forEach((campus) => params.append("campuses", campus));
      if (filters.contractTypes.length > 0)
        filters.contractTypes.forEach((contractType) => params.append("contract_types", contractType));
      setParamsStr(params.toString())
      const response = await fetch(`/api/admin/dashboard/analytics?${params.toString()}`,
      {
        method: "GET",
        credentials: "same-origin"
      }
      );
      if (!response.ok)
        throw new Error(`HTTP ${response.status}`);
      const data = await response.json();
      return data;
    }

    let active = true;
    let alreadytrying = false;
    
    function refreshData()
    {
      if (!active || alreadytrying)
          return;
    
      alreadytrying = true;
    
      getData().then((newData) =>
      {
        if (!active)
          return;
        setData(newData);
        setLoadFailed(false);
      })
        .catch((error) =>
        {
          if (!active)
            return;
          console.error("Data not found", error);
          setLoadFailed(true);
        })
        .finally(() =>
        {
          alreadytrying = false;
        });
    }
    refreshData();
    const interval = window.setInterval(refreshData, 5000);
    return () =>
    {
      active = false;
      window.clearInterval(interval);
    };
  }, [filters]);

  if (loadFailed) 
    return (<main>
        <p role="alert">{t("analyticsUi.loadError")}</p>;
      </main>  
    );
  if (data === null) 
    return (<main>
       <p role="status">{t("analyticsUi.loading")}</p>;
    </main>
   );
  return (
    <>
      <header className="flex min-h-12 flex-wrap items-center justify-between gap-4 mb-4">
          <h1 className="text-[32px] leading-[45px] font-semibold">
            {t("pages.analytics")}
        </h1>
          <ExportDataButton filters={ParamsStr} />
      </header>  
    <FilterBar filters={filters} campuses={data.all_campuses} trigger={setFilters} ></FilterBar>
    <div className="flex flex-col gap-4 mb-8">
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-4">
        <StatCard title={t("analyticsUi.totalOffers")} value={data.stats.total_offers_count} />
        <StatCard title={t("analyticsUi.totalUsers")} value={data.stats.total_users} />
        <StatCard title={t("pages.pendingOffers")} value={data.stats.pending_job_offers} />
        <StatCard title={t("analyticsUi.recentOffers")} value={data.stats.recent_offers_count} />
      </div>
     <div className="grid grid-cols-1 gap-4 lg:grid-cols-3 mb-8">
        <div className="min-w-0 lg:col-span-2">
         <DailyBarChart data={data.daily_visit} />
        </div>
        <div className="min-w-0 lg:col-span-1">
        <ChartPieContract data={data.offer_per_contract_type} />
        </div>
      </div>
      <OffersRankings rankings={data.rankings} />
    </div>
    </>
  );

}
