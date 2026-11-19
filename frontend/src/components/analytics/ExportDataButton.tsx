import { ChevronDown, Download, LoaderCircle } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import DropMenu from "./DropMenu";
type ExportDataButtonProps = {
  filters: string;
};

export default function ExportDataButton({ filters }: ExportDataButtonProps)
{
  const { t } = useTranslation();
  const [exporting, setExporting] = useState(false);
  const [exportFailed, setExportFailed] = useState(false);

  async function exportData(format: "csv" | "json")
  {
    if (exporting) return;
    setExporting(true);
    setExportFailed(false);

    try
    {
      const response = await fetch(`/api/admin/dashboard/analytics/export_${format}?${filters}`,
        {
          credentials: "same-origin"
        });
      if (!response.ok)
        throw new Error(`HTTP ${response.status}`);
      
      const blob = await response.blob();
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `dashboard_analytics.${format}`;
      document.body.appendChild(link);
      link.click();
      link.remove();
    }
    catch
    {
      setExportFailed(true);
    }
    finally
    {
      setExporting(false);
    }
  }
  
  return (
    <>
        <div className="w-full sm:w-[250px]">
          <DropMenu<"csv" | "json">
          title={t(exporting ? "analyticsUi.exporting" : "analyticsUi.exportData")}
          options={[
            { value: "csv", name: t("analyticsUi.exportCsv") },
            { value: "json", name: t("analyticsUi.exportJson") },]}
          Trigger={(format) => void exportData(format)} />
          {exportFailed && <p role="alert" className="mt-2 text-sm text-ink">{t("analyticsUi.exportError")}</p>}
        </div>
    </>
  );
}
