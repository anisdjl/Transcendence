/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   router.tsx                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/09 12:01:19 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 21:22:29 by arouland         ###   ########.fr       */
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
import RegisterPage from "../pages/RegisterPage";
import RequireAuth from "../components/RequireAuth";
import ProfilePage from "../pages/ProfilePage";
import AuthCallbackPage from "../pages/AuthCallbackPage";
import PendingPage from "../pages/admin/PendingPage";
import DataPage from "../pages/admin/DataPage";
import Cgu from "../pages/Cgu";
import Policy from "../pages/Policy";

import SavedOffersPage from "../pages/SavedOffersPage";
import CreateAdminPage from "../pages/CreateAdmin";
import ApplicationsPage from "../pages/ApplicationsPage";
import Rtfm from "../pages/Rtfm";
import FriendsPage from "../pages/FriendsPage";
import StudentProfilePage from "../pages/StudentProfilePage";
import CreateOffer from "../pages/CreateOffer";
import DeleteAccountPage from "../pages/DeleteAccountPage";
import ForgotPasswordPage from "../pages/ForgotPasswordPage";
import ResetPasswordPage from "../pages/ResetPasswordPage";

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
        path: "/login",
        element: <LoginPage />,
        handle: pageHandle("pages.login"),
    },
    {
        path: "/forgot-password",
        element: <ForgotPasswordPage />
    },
    {
        path: "/reset-password",
        element: <ResetPasswordPage />
    },
    {
        path: "/delete-data",
        element: <DeleteAccountPage />,
        handle: pageHandle("pages.deleteAccount"),
    },
    {
        path: "/register",
        element: <RegisterPage />,
        handle: pageHandle("pages.register"),
    },
    {
        path: "/auth/callback",
        element: <AuthCallbackPage />,
        handle: pageHandle("pages.login"),
    },
	{
        path: "/terms-of-services",
        element: <Cgu />,
    },
    {
        path: "/policy",
        element: <Policy />,
    },
    {
        element: <RequireAuth />,
        children: [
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
                        element: <SavedOffersPage />,
                        handle: pageHandle("pages.saved"),
                    },
                    {
                        path: "applications",
                        element: <ApplicationsPage/>,
                        handle: pageHandle("pages.applications"),
                    },
                    {
                        path: "profile",
                        element: <ProfilePage />,
                        handle: pageHandle("pages.profile"),
                    },
                    {
                        path: "friends",
                        element: <FriendsPage />,
                        handle: pageHandle("pages.friends"),
                    },
                    {
                        path: "students/:studentId",
                        element: <StudentProfilePage />,
                        handle: pageHandle("pages.studentProfile"),
                    },
                    {
                        path: "submit",
                        element: <CreateOffer />,
                        handle: pageHandle("pages.submit"),
                    },
                    {
                        path: "resources",
                        element: <Rtfm />,
                        handle: pageHandle("pages.resources"),
                    },
                   
                    {
                        path: "*",
                        element: <PagePlaceholder titleKey="pages.notFound" />,
                        handle: pageHandle("pages.notFound"),
									},
									{
												element: <RequireAuth allowedroles={["staff", "admin"]} />,
											 children: [
													{
			                        path: "admin/create",
			                        element: <CreateAdminPage />,
			                    },
			                    {
			                        path: "admin/pending-offers",
			                        element: <PendingPage />,
			                        handle: pageHandle("pages.pendingOffers"),
			                    },
			                    {
			                        path: "admin/students",
			                        element: <PagePlaceholder titleKey="pages.students" />,
			                        handle: pageHandle("pages.students"),
			                    },
			                    {
			                        path: "admin/analytics",
			                        element: <DataPage />,
			                        handle: pageHandle("pages.analytics"),
													},
										 ],
                  },
                ],
            },
        ],
    },
]);
