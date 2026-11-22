import { useTranslation } from "react-i18next";
import { Link } from "react-router";

export default function Cgu()
{
  const { t } = useTranslation("cgu");
  const sections = t("sections", { returnObjects: true }) as {
    title: string;
    content: string;
  }[];

  return (
    <>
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
          <p className="text-sm text-muted">{t("version")}</p>
          <div className="space-y-1 text-2xl">
            <p>{t("publisher")}</p>
            <p>
              {t("contactLabel")}{" "}
              <a
                href={`mailto:${t("contactEmail")}`}
                className="text-accent underline underline-offset-4"
              >
                {t("contactEmail")}
              </a>
            </p>
            <p>{t("hosting")}</p>
          </div>
          <p className="leading-7 text-lg">{t("introduction")}</p>
        </header>
        <div className="mt-9 space-y-8">
          {sections.map((section, index) => (
            <section key={index} aria-labelledby={`cgu-section-${index + 1}`}>
              <h2
                id={`cgu-section-${index + 1}`}
                className="text-xl font-semibold leading-tight"
              >
                {section.title}
              </h2>
              <p className="mt-3 leading-7 text-2xl">{section.content}</p>
            </section>
          ))}
        </div>
      </article>
    </main>
    </>
  );
}
