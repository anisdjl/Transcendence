import { useTranslation } from "react-i18next";
import { Cell, Label, Legend, Pie, PieChart, Tooltip } from "recharts";
import type { OfferPerContract } from "../../types/dashBoard";

type ChartPieContractProps = {
  data: OfferPerContract[];
};

const colors: Record<string, string> = {
  cdi: "var(--color-chart-sage)",
  cdd: "var(--color-accent)",
  stage: "var(--color-chart-light-sage)",
  alternance: "var(--color-primary)",
  freelance: "var(--color-chart-pale-sage)",
  other: "var(--color-chart-pale-sage)",
};

export default function ChartPieContract({ data }: ChartPieContractProps)
{
  const { t, i18n } = useTranslation();
  const chartData = data.map((row) => {
    const contractType = row.contract_type.trim().toLowerCase();
    return {
      id: row.contract_type_id ?? row.contract_type,
      name: t(`analyticsUi.contractTypes.${contractType}`, { defaultValue: row.contract_type }),
      value: row.total,
      color: Object.hasOwn(colors, contractType) ? colors[contractType] : colors.other,
    };
  });

  const totalOffers = chartData.reduce((total, item) => total + item.value, 0);
  return (
    <section className="flex flex-col rounded-lg border border-outline bg-surface p-6">
      <header className="text-center">
        <h1 className="text-xl font-semibold text-ink">{t("analyticsUi.activeOffers")}</h1>
      </header>
      <div className="mx-auto h-[340px] w-full max-w-[360px]">
        <PieChart width={360} height={280}>
          <Tooltip
            formatter={(value) => typeof value === "number" ? value.toLocaleString(i18n.resolvedLanguage) : value}
            contentStyle={{
              backgroundColor: "var(--color-surface)",
              borderColor: "var(--color-outline)",
              color: "var(--color-ink)",
            }}
            itemStyle={{ color: "var(--color-ink)" }}
          />
          <Pie
            data={chartData}
            dataKey="value"
            nameKey="name"
            innerRadius={70}
            outerRadius={105}
            stroke="var(--color-surface)"
            strokeWidth={2}
          >
            {chartData.map((item) => (
              <Cell key={item.id} fill={item.color} />
            ))}
            <Label
              position="center"
              content={({ viewBox }) => {
                if (!viewBox || !("cx" in viewBox) || !("cy" in viewBox)) {
                  return null;
                }
                return (
                  <text x={viewBox.cx} y={viewBox.cy} textAnchor="middle">
                    <tspan x={viewBox.cx} dy="-0.2em" className="fill-ink text-2xl font-bold">
                      {totalOffers.toLocaleString(i18n.resolvedLanguage)}
                    </tspan>
                    <tspan x={viewBox.cx} dy="1.5em" className="fill-muted text-xs">
                      {t("analyticsUi.offers", { count: totalOffers })}
                    </tspan>
                  </text>
                );
              }}
            />
          </Pie>
            <Legend
    verticalAlign="bottom"
    align="center"
    iconType="circle"
    iconSize={10}
    wrapperStyle={{
      fontSize: "12px",
      paddingTop: "16px",
    }}
  />
        </PieChart>
      </div>
    </section>
  );
}
