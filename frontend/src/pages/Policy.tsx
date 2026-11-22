import { useTranslation } from "react-i18next";
import { Link } from "react-router";

export default function Policy()
{
  const { t } = useTranslation("policy");

  return (
    <main className="min-h-screen bg-page px-4 py-8 text-ink sm:px-8 sm:py-12">
      <article className="mx-auto max-w-3xl">
        <Link
          to="/"
          className="mb-6 inline-block text-accent underline underline-offset-4"
        >
          ← {t("common.backToSite", { ns: "translation" })}
        </Link>
        <header className="space-y-4">
          <h1 className="text-3xl font-semibold leading-tight sm:text-4xl">{t("title")}</h1>
          <p className="leading-7">{t("introduction")}</p>
        </header>
      </article>
    </main>
  );
}
