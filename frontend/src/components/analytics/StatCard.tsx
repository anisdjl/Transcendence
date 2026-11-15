import { useTranslation } from "react-i18next";

type StatCardProps = {
  title: string;
  value: number;
};

export default function StatCard({ title, value }: StatCardProps) 
{
  return (
    <div className="flex min-w-0 flex-col gap-2 rounded-lg border border-outline bg-surface p-5">
      <div className="text-sm text-muted">{title}</div>
      <div className="mt-2 text-3xl font-semibold text-ink">
        {(value ?? 0)}
      </div>
    </div>
  );
}
