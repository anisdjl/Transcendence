

import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from "recharts";
import chroma from "chroma-js"
import type { DailyVisit } from "../../types/contract";




export default function DailyBarChart({ data }: { data: DailyVisit[] }) {

  const campuses = [...new Set(data.flatMap((row) => Object.keys(row.per_campus))),].sort();
  const styles = getComputedStyle(document.documentElement);
  const baseColors = [
    "--color-accent",
    "--color-primary",
    "--color-chart-sage",
    "--color-chart-light-sage",
  ].map((name) => styles.getPropertyValue(name).trim());
  const palette = campuses.length === 0 ? [] : chroma.scale(baseColors).mode("lab").colors(campuses.length);

  return (
    <div className="h-[420px] w-full min-w-0">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="day" tickFormatter={(day) => day.slice(0, 10)} />
          <YAxis allowDecimals={false} />
          <Tooltip labelFormatter={(day: string) => day.slice(0, 10)}/>
          <Legend />
          {campuses.map((campus, index) => {
            return (
              <Bar
                key={campus}
                name={campus}
                dataKey={(row: DailyVisit) => row.per_campus[campus] ?? 0}
                stackId="visits"
                fill={palette[index]}
              />
            );
          })}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}



// import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, createHorizontalChart } from 'recharts';
// import { generateMockData, MockDataType, RechartsDevtools } from '@recharts/devtools';
// 
// const data: ReadonlyArray<MockDataType> = generateMockData(6, 823);
// 
// const Typed = createHorizontalChart<MockDataType, string, number>()({
//   BarChart,
//   Bar,
//   XAxis,
//   YAxis,
//   Tooltip,
// });
// 
// const StackedBarChart = () => {
//   return (
//     <Typed.BarChart
//       style={{ width: '100%', maxWidth: '700px', maxHeight: '70vh', aspectRatio: 1.618 }}
//       responsive
//       data={data}
//       margin={{
//         top: 20,
//         right: 0,
//         left: 0,
//         bottom: 5,
//       }}
//     >
//       <CartesianGrid />
//       <Typed.XAxis dataKey="label" niceTicks="snap125" />
//       <Typed.YAxis width="auto" niceTicks="snap125" />
//       <Typed.Tooltip />
//       <Legend />
//       <Typed.Bar dataKey="x" stackId="a" background />
//       <Typed.Bar dataKey="y" stackId="a" background />
//       <RechartsDevtools />
//     </Typed.BarChart>
//   );
// };
// 
// export default StackedBarChart;