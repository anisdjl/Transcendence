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

type RequireAuthProps = {
	allowedroles?: string[]
}

export default function RequireAuth({ allowedroles } : RequireAuthProps)
{
    const { user, loading, sessionError } = useAuth();
    const location = useLocation();
    const { t } = useTranslation();

    if (loading) {
        return (
            <div className="flex min-h-screen items-center justify-center bg-page px-4 font-sans text-ink">
                <p role="status">{t("login.checkingSession")}</p>
            </div>
        );
    }

    if (sessionError) {
        return (
            <div className="flex min-h-screen flex-col items-center justify-center gap-3 bg-page px-4 font-sans text-ink">
                <p role="alert">{t("login.sessionFailed")}</p>
                <button type="button" onClick={() => window.location.reload()}
                    className="rounded border border-outline bg-surface px-4 py-2 text-ink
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

	if (allowedroles && !allowedroles.includes(user.role))
	{
		const from = location.pathname + location.search + location.hash;
		return (<Navigate to="/offers" replace state={{ from }} />)
	}

    return <Outlet />
}