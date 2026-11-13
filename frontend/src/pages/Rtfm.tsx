import { ArrowUpRight } from "lucide-react";
import { useTranslation } from "react-i18next";

const staffContacts = [
    { department: "pedagogy", email: "pedago@42paris.fr" },
    { department: "communications", email: "comm@42paris.fr" },
    { department: "administration", email: "adm@42paris.fr" },
    { department: "informationSystems", email: "si@42paris.fr" },
    { department: "enterpriseRelations", email: "re@42paris.fr" },
    { department: "inclusion", email: "inclusion@42paris.fr" },
] as const;

const rtfmUrl = "https://rtfm.42paris.fr/";
const enterpriseKitUrl = "https://ft42.notion.site/Kit-de-ressources-des-Relations-Entreprises-de-42-Paris-3409c27081be80f89104c513b9bdd1f4";

export default function Rtfm() {
    const { t } = useTranslation();

    return (
        <div className="mx-auto flex w-full max-w-5xl flex-col gap-6 py-3">
            <section className="rounded-lg border border-outline bg-surface p-5 sm:p-6">
                <h1 className="mb-4 text-xl font-semibold text-ink">
                    {t("rtfmPage.documentationTitle")}
                </h1>
                <a
                    href={rtfmUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex min-h-11 items-center gap-2 rounded border border-outline bg-subtle px-4 py-2 text-sm font-medium text-ink hover:bg-tint focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                >
                    <span>rtfm.42paris.fr</span>
                    <ArrowUpRight aria-hidden="true" size={18} strokeWidth={2.25} className="shrink-0" />
                </a>
            </section>

            <section className="rounded-lg border border-outline bg-surface p-5 sm:p-6">
                <h2 className="mb-4 text-xl font-semibold text-ink">
                    {t("rtfmPage.enterpriseKitTitle")}
                </h2>
                <a
                    href={enterpriseKitUrl}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex min-h-11 items-center gap-2 rounded border border-outline bg-subtle px-4 py-2 text-sm font-medium text-ink hover:bg-tint focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                >
                    <span>{t("rtfmPage.openEnterpriseKit")}</span>
                    <ArrowUpRight aria-hidden="true" size={18} strokeWidth={2.25} className="shrink-0" />
                </a>
            </section>

            <section className="rounded-lg border border-outline bg-surface p-5 sm:p-6">
                <h2 className="mb-4 text-xl font-semibold text-ink">
                    {t("rtfmPage.contactsTitle")}
                </h2>
                <ul className="grid gap-3 sm:grid-cols-2">
                    {staffContacts.map((contact) => (
                        <li key={contact.email} className="flex min-h-20 flex-col justify-center gap-1 rounded border border-outline bg-subtle p-4">
                            <h3 className="text-sm font-medium text-ink">
                                {t(`rtfmPage.departments.${contact.department}`)}
                            </h3>
                            <a
                                href={`mailto:${contact.email}`}
                                className="w-fit text-sm text-accent underline-offset-4 hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                            >
                                {contact.email}
                            </a>
                        </li>
                    ))}
                </ul>
            </section>
        </div>
    );
}
