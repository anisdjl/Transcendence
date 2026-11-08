import { useTranslation } from "react-i18next";

type StatCardProps = {
  label: string;
  value: number;
};

export function StatCard({ label, value }: StatCardProps) {
  const { i18n } = useTranslation();

  return (
    <dl className="flex min-w-0 flex-col gap-6 rounded-lg border border-outline bg-surface p-5 lg:flex-row">
      <dt className="text-sm text-muted">{label}</dt>
      <dd className="mt-2 text-3xl font-semibold text-ink">
        {value.toLocaleString(i18n.resolvedLanguage)}
      </dd>
    </dl>
  );
}
