/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ProfilePage.tsx                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/27 14:46:46 by arouland          #+#    #+#             */
/*   Updated: 2026/11/05 14:01:31 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useTranslation } from "react-i18next";
import { useState } from "react";
import { useAuth } from "../contexts/AuthContext";

export default function ProfilePage()
{
    const { t } = useTranslation();
    const { user, logout } = useAuth();
    const [isLoggingOut, setIsLoggingOut] = useState(false);
    const [logoutError, setLogoutError] = useState(false);

    async function handleLogout()
    {
        if (isLoggingOut) return;

        setIsLoggingOut(true);
        setLogoutError(false);

        try {
            await logout();
        }
        catch {
            setLogoutError(true);
        }
        finally {
            setIsLoggingOut(false);
        }
    }

    if (!user)
    {
        return null;
    }

    let role = user.role;
    if (user.role === "student")
        role = t("roles.student");
    else if (user.role === "staff")
        role = t("roles.staff");
    else if (user.role === "admin")
        role = t("roles.admin");

    return (
        <section className="w-full max-w-3xl">
            <h1 className="mb-6 text-3xl font-semibold">
                {t("pages.profile")}
            </h1>

            <dl className="grid grid-cols-1 gap-6 rounded-lg border border-outline bg-surface p-4 sm:grid-cols-2 sm:p-6">
                {user.student_profile && (
                    <>
                        <div>
                            <dt className="text-sm text-muted">
                                {t("profile.firstName")}
                            </dt>
                            <dd className="mt-1 break-words font-medium">
                                {user.student_profile.first_name}
                            </dd>
                        </div>

                        <div>
                            <dt className="text-sm text-muted">
                                {t("profile.lastName")}
                            </dt>
                            <dd className="mt-1 break-words font-medium">
                                {user.student_profile.last_name}
                            </dd>
                        </div>
                    </>
                )}

                <div>
                    <dt className="text-sm text-muted">
                        {t("profile.username")}
                    </dt>
                    <dd className="mt-1 break-words font-medium">
                        {user.login}
                    </dd>
                </div>

                <div>
                    <dt className="text-sm text-muted">
                        {t("profile.email")}
                    </dt>
                    <dd className="mt-1 break-words font-medium">
                        {user.email}
                    </dd>
                </div>

                <div>
                    <dt className="text-sm text-muted">
                        {t("profile.role")}
                    </dt>
                    <dd className="mt-1 font-medium">
                        {role}
                    </dd>
                </div>

            </dl>

            <div className="mt-6 flex flex-col items-start gap-3">
                <button type="button" onClick={handleLogout} disabled={isLoggingOut}
                    className="min-h-11 w-full rounded border border-outline bg-surface px-4 py-2 text-sm font-medium text-ink sm:w-auto
                        enabled:hover:bg-subtle disabled:cursor-wait disabled:opacity-60
                        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent">
                    {t(isLoggingOut ? "login.loggingOut" : "login.logout")}
                </button>

                {logoutError && (
                    <p role="alert" className="text-sm text-ink">
                        {t("login.logoutFailed")}
                    </p>
                )}
            </div>
        </section>
    )
}