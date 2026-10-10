/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   router.jsx                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/09 12:01:19 by arouland          #+#    #+#             */
/*   Updated: 2026/10/10 12:11:10 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { createBrowserRouter, Navigate } from "react-router"
import App from "../App.jsx"
import OffersPage from "../pages/OffersPage"
import { useTranslation } from "react-i18next";

function PagePlaceholder({titleKey})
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
                handle: { titleKey: "pages.offers"},
            },
            {
                path: "saved",
                element: <PagePlaceholder titleKey="pages.saved" />,
                handle: { titleKey: "pages.saved"},
            },
            {
                path: "applications",
                element: <PagePlaceholder titleKey="pages.applications" />,
                handle: { titleKey: "pages.applications"},
            },
            {
                path: "profile",
                element: <PagePlaceholder titleKey="pages.profile" />,
                handle: { titleKey: "pages.profile"},
            },
            {
                path: "resources",
                element: <PagePlaceholder titleKey="pages.resources" />,
                handle: { titleKey: "pages.resources" },
            },
            {
                path: "submit",
                element: <PagePlaceholder titleKey="pages.submit" />,
                handle: { titleKey: "pages.submit" },
            },
            {
                path: "*",
                element: <PagePlaceholder titleKey="pages.notFound" />,
                handle: { titleKey: "pages.notFound" },
            },
        ]
    }
]);