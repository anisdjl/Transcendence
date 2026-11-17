import { useTranslation } from "react-i18next";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, DefaultLegendContent, ResponsiveContainer } from "recharts";
import chroma from "chroma-js";
import type { DailyVisit } from "../../types/dashBoard";
import { useEffect, useState } from "react";

export default function DailyBarChart({ data }: { data: DailyVisit[] })
{
  const { t, i18n } = useTranslation();
  const campuses = [...new Set(data.flatMap((row) => Object.keys(row.per_campus)))].sort();
  const [baseColors, setBaseColors] = useState<string[]>([]);

  useEffect(() => {
  
    function updateColors()
    {
      const styles = getComputedStyle(document.documentElement);
      setBaseColors([
        styles.getPropertyValue("--color-accent").trim(),
        styles.getPropertyValue("--color-primary").trim(),
        styles.getPropertyValue("--color-chart-sage").trim(),
        styles.getPropertyValue("--color-chart-light-sage").trim(),
      ]);
    }
    const observer = new MutationObserver(updateColors);
    observer.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    updateColors();
    return () => observer.disconnect();
  }, []);
  
  const palette = campuses.length > 0 && baseColors.length > 0
    ? chroma.scale(baseColors).mode("lab").colors(campuses.length)
    : [];
  const periodTotal = data.reduce((total, row) => total + row.total, 0);
  const numberFormat = new Intl.NumberFormat(i18n.resolvedLanguage);

  return (
    <div className="h-[420px] w-full min-w-0">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="day" tickFormatter={(day) => day.slice(0, 10)} />
          <YAxis allowDecimals={false} />
          <Tooltip<number, string>
            formatter={(value) => numberFormat.format(value)}
            labelFormatter={(day: string, payload) => {
              const visit: DailyVisit | undefined = payload[0]?.payload;
              return (
                <>
                  <span className="text-black">{day.slice(0, 10)}</span>
                  {visit && (
                    <strong className="block text-black">
                      {t("analyticsUi.dailyVisitTotal", { total: numberFormat.format(visit.total) })}
                    </strong>
                  )}
                </>
              );
            }}
          />
          <Legend
            content={({ payload }) => (
              <>
                <DefaultLegendContent payload={payload} />
                <p className="mt-1 text-center text-sm font-semibold text-ink">
                  {t("analyticsUi.periodVisitTotal")}{" "}
                  <span className="ml-1 tabular-nums">{numberFormat.format(periodTotal)}</span>
                </p>
              </>
            )}
          />
          {campuses.map((campus, index) => (
            <Bar
              key={campus}
              name={campus}
              dataKey={(row: DailyVisit) => row.per_campus[campus] ?? 0}
              stackId="visits"
              fill={palette[index]}
            />
          ))}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
