import { Link } from "react-router";
import { Trans, useTranslation } from "react-i18next";

export default function CguFooter()
{
  const { t } = useTranslation(["cgu", "policy"]);

  return (
    <footer className="mt-8 flex flex-wrap items-center justify-center gap-x-6 gap-y-2 text-center text-sm text-muted">
      <p>
        <Trans
          t={t}
          ns="cgu"
          i18nKey="footer"
          components={{
            termsLink: (
              <Link to="/terms-of-services" className="text-accent underline underline-offset-4" />
            ),
          }}
        />
      </p>
      <p>
        <Trans
          t={t}
          ns="policy"
          i18nKey="footer"
          components={{
            policyLink: (
              <Link to="/policy" className="text-accent underline underline-offset-4" />
            ),
          }}
        />
      </p>
    </footer>
  );
}
