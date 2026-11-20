import { useTranslation } from "react-i18next";

export default function Policy()
{
  const { t } = useTranslation("policy");

  return (
    <main className="min-h-screen bg-page px-4 py-8 text-ink sm:px-8 sm:py-12">
      <article className="mx-auto max-w-3xl">
        <header className="space-y-4">
          <h1 className="text-3xl font-semibold leading-tight sm:text-4xl">{t("title")}</h1>
          <p className="leading-7">{t("introduction")}</p>
        </header>
      </article>
    </main>
  );
}
