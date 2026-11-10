

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";

const data = [
  { label: "A", x: 400, y: 240 },
  { label: "B", x: 300, y: 139 },
  { label: "C", x: 200, y: 980 },
  { label: "D", x: 278, y: 390 },
  { label: "E", x: 189, y: 480 },
  { label: "F", x: 239, y: 380 },
];

export default function SimpleBarChart() {
  return (
    <div className="h-[400px] w-full min-w-0">
      <ResponsiveContainer width="100%" height="100%">
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="label" />
          <YAxis />
          <Tooltip />
          <Legend />
          <Bar dataKey="x" fill="#6366f1" radius={[10, 10, 0, 0]} />
          <Bar dataKey="y" fill="#22c55e" radius={[10, 10, 0, 0]} />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

