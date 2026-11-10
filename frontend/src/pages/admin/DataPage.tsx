import { useEffect, useState } from "react";
import { useTranslation } from "react-i18next";
import type { AdminAnalytics } from "../../types/contract";
import ChartPieContract from "../../components/analytics/ChartPieContract";
import OffersRankings from "../../components/analytics/OffersRankings";
import StatCard from "../../components/analytics/StatCard";

export default function DataPage() 
{
  const { t } = useTranslation();
  const [data, setData] = useState<AdminAnalytics | null>(null);
  const [loadFailed, setLoadFailed] = useState(false);

  useEffect(() =>
  {
    async function getData() 
    {
      const response = await fetch(`/api/admin/dashboard/analytics`,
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
    getData().then((data) => 
      {
        setData(data);
      })
      .catch((error) => 
      {
        console.error("Data not found", error);
        setLoadFailed(true);
      });
  }, []);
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
    <div className="flex flex-col gap-4">
      <div className="grid grid-cols-1 gap-4 lg:grid-cols-4">
        <StatCard title={t("analyticsUi.totalOffers")} value={data.stats.total_offers_count} />
        <StatCard title={t("analyticsUi.totalUsers")} value={data.stats.total_users} />
        <StatCard title={t("pages.pendingOffers")} value={data.stats.pending_job_offers} />
        <StatCard title={t("analyticsUi.recentOffers")} value={data.stats.recent_offers_count} />
      </div>
      <ChartPieContract data={data.offer_per_contract_type} />
      <OffersRankings rankings={data.rankings} />
    </div>
  );

}
