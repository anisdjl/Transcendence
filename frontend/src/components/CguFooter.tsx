import { Link } from "react-router";
import { Trans, useTranslation } from "react-i18next";

export default function CguFooter()
{
  const { t } = useTranslation("cgu");

  return (
    <footer className="mt-8 text-center text-sm text-muted">
      <p>
        <Trans
          t={t}
          i18nKey="footer"
          components={{
            termsLink: (
              <Link to="/CGU" className="text-accent underline underline-offset-4" />
            ),
          }}
        />
      </p>
    </footer>
  );
}
