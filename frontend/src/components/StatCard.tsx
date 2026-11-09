import { useTranslation } from "react-i18next";

type StatCardProps = {
  title: string;
  value: number;
};

export function StatCard({ title, value }: StatCardProps) {
  const { i18n } = useTranslation();

  return (
    <dl className="flex min-w-0 flex-col gap-2 rounded-lg border border-outline bg-surface p-5">
      <dt className="text-sm text-muted">{title}</dt>
      <dd className="mt-2 text-3xl font-semibold text-ink">
        {(value ?? 0).toLocaleString(i18n.resolvedLanguage)}
      </dd>
    </dl>
  );
}
