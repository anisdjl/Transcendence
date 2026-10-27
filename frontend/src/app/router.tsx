/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   router.tsx                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/09 12:01:19 by arouland          #+#    #+#             */
/*   Updated: 2026/10/16 12:35:27 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { createBrowserRouter, Navigate } from "react-router"
import App from "../App"
import OffersPage from "../pages/OffersPage"
import { useTranslation } from "react-i18next";
import { pageHandle } from "./pageTitles";
import type { PageTitleKey } from "./pageTitles";
import OfferDetailsPage from "../pages/OfferDetailsPage";
import LoginPage from "../pages/LoginPage";


type PagePlaceholderProps = {
    titleKey: PageTitleKey;
}

function PagePlaceholder({titleKey}: PagePlaceholderProps)
{   
    const { t } = useTranslation();

  return (
    <header className="flex min-h-12 flex-col items-center">
      <h1 className="text-[32px] leading-[45px] font-semibold">
        {t(titleKey)}
      </h1>

      {titleKey !== "pages.notFound" && (
        <p className="text-[32px] text-[red]">
          {t("common.underConstruction")}
        </p>
      )}
    </header>
  );
}

export const router = createBrowserRouter([
    {
        path: "/",
        element: <App />,
        children: [
            {
                index: true,
                element: <Navigate to="/offers" replace />,
            },
            {
                path: "offers",
                element: <OffersPage />,
                handle: pageHandle("pages.offers"),
            },
            {
                path: "offers/:offerId",
                element: <OfferDetailsPage />,
                handle: pageHandle("pages.offers"),
            },
            {
                path: "saved",
                element: <PagePlaceholder titleKey="pages.saved" />,
                handle: pageHandle("pages.saved"),
            },
            {
                path: "applications",
                element: <PagePlaceholder titleKey="pages.applications" />,
                handle: pageHandle("pages.applications"),
            },
            {
                path: "login",
                element: <LoginPage />,
                handle: pageHandle("pages.login"),
            },
            {
                path: "profile",
                element: <PagePlaceholder titleKey="pages.profile" />,
                handle: pageHandle("pages.profile"),
            },
            {
                path: "resources",
                element: <PagePlaceholder titleKey="pages.resources" />,
                handle: pageHandle("pages.resources"),
            },
            {
                path: "submit",
                element: <PagePlaceholder titleKey="pages.submit" />,
                handle: pageHandle("pages.submit"),
            },
            {
                path: "*",
                element: <PagePlaceholder titleKey="pages.notFound" />,
                handle: pageHandle("pages.notFound"),
            },
        ]
    }
]);