/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   RequireAuth.tsx                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/27 10:17:44 by arouland          #+#    #+#             */
/*   Updated: 2026/10/27 11:31:19 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { Navigate, Outlet, useLocation } from "react-router";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

export default function RequireAuth()
{
    const { user, loading, sessionError } = useAuth();
    const location = useLocation();
    const { t } = useTranslation();

    if (loading) {
        return <p role="status">{t("login.checkingSession")}</p>;
    }

    if (sessionError) {
        return (
            <div className="flex flex-col gap-3">
                <p role="alert">{t("login.sessionFailed")}</p>
                <button type="button" onClick={() => window.location.reload()}
                    className="self-start rounded border border-outline bg-surface px-4 py-2 text-ink
                        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                >
                    {t("login.retry")}
                </button>
            </div>
        );
    }

    if (!user) {
        const from = location.pathname + location.search + location.hash;
        
        return (
            <Navigate to="/login" replace state={{ from }} />
        );
    }

    return <Outlet />
}