import { TrendingUp } from "lucide-react";
import { Cell, Label, Pie, PieChart, Tooltip } from "recharts";

const chartData = [
  { name: "CDI", value: 0, color: "#2563eb" },
  { name: "CDD", value: 0, color: "#16a34a" },
  { name: "Stage", value: 0, color: "#f97316" },
  { name: "alternance", value: 0, color: "#9333ea" },
  { name: "Autres", value: 0, color: "#64748b" },
];

export function ChartPieContract()
{
	// const chartData = ge
	const totalVisitors = chartData.reduce((total, item) => total + item.value, 0);
   
  return (
    <section className="flex flex-col rounded-lg border border-outline bg-surface p-6">
      <header className="text-center">
        <h1 className="text-xl font-semibold text-ink">Offers</h1>
        {/*<p className="text-sm text-muted">Janvier - Juin 2024</p>*/}
			</header>
      <div className="mx-auto h-[280px] w-full max-w-[360px]">
        <PieChart width={360} height={280}>
          <Tooltip />
          <Pie
            data={chartData}
            dataKey="value"
            nameKey="name"
            innerRadius={70}
            outerRadius={105}
            strokeWidth={2}
          >
            {chartData.map((item) => (
              <Cell key={item.name} fill={item.color} />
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
                      {totalVisitors.toLocaleString()}
                    </tspan>
                    <tspan x={viewBox.cx} dy="1.5em" className="fill-muted text-xs">
                      Visiteurs
                    </tspan>
                  </text>
                );
              }}
            />
          </Pie>
        </PieChart>
      </div>
      <p className="flex items-center justify-center gap-2 text-sm font-medium text-ink">
        En hausse de 5,2 % ce mois-ci <TrendingUp className="h-4 w-4" />
      </p>
    </section>
  );
}
