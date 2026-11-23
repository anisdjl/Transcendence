/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   DeleteAccountPage.tsx                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/22 22:11:15 by arouland          #+#    #+#             */
/*   Updated: 2026/11/23 16:03:46 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useState } from "react";
import { Link, useLocation, useSearchParams } from "react-router";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";
import { authScreenClass, secondaryClass } from "../components/authStyles";

export default function DeleteAccountPage()
{
    const { t } = useTranslation();
    const { user, loading, sessionError, clearSession } = useAuth();

    const location = useLocation();
    const [searchParams] = useSearchParams();
    const token = searchParams.get("token");

    const [isSubmitting, setIsSubmitting] = useState(false);
    const [deleted, setDeleted] = useState(false);
    const [errorKey, setErrorKey] = useState<string | null>(null);

    async function handleDelete()
    {
        if (!token || !user || isSubmitting || deleted) return;

        setErrorKey(null);
        setIsSubmitting(true);

        try {
            const query = new URLSearchParams({payload: token});

            const response = await fetch(`/api/gdpr/confirm-delete-data?${query.toString()}`, {
                method: "POST",
                credentials: "same-origin",
            });

            if (response.status === 401)
            {
                clearSession();
                return ;
            }

            if (response.status === 400)
            {
                setErrorKey("deleteAccount.invalidLink");
                return ;
            }

            if (response.status === 429)
            {
                setErrorKey("deleteAccount.tooManyRequests");
                return ;
            }

            if (!response.ok)
            {
                setErrorKey("deleteAccount.failed");
                return ;
            }

            setDeleted(true);
            clearSession();
        }
        catch {
            setErrorKey("deleteAccount.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }
        
    return (
        <main className={authScreenClass}>
            <section aria-labelledby="delete-account-title"
                className="w-full max-w-lg rounded-lg border border-outline bg-surface p-5 sm:p-8">
                <h1 id="delete-account-title" className="text-2xl font-semibold">
                    {t("pages.deleteAccount")}
                </h1>

                <div className="mt-5 space-y-4">
                    
                    {deleted ? (
                        <>
                            <p role="status">
                                {t("deleteAccount.deleted")}
                            </p>

                            <Link to="/login" className={secondaryClass}>
                                {t("deleteAccount.backToLogin")}
                            </Link>
                        </>
                    ) : loading ? (
                        <p role="status">
                            {t("login.checkingSession")}
                        </p>
                    ) : sessionError ? (
                        <>
                            <p role="alert">
                                {t("login.sessionFailed")}
                            </p>

                            <button type="button"
                                onClick={() => window.location.reload()}
                                className={`${secondaryClass} w-full`}
                            >
                                {t("login.retry")}
                            </button>
                        </>
                    ) : !token ? (
                        <>
                            <p role="alert">
                                {t("deleteAccount.invalidLink")}
                            </p>

                            <Link to="/profile" className={secondaryClass}>
                                {t("deleteAccount.backToProfile")}
                            </Link>
                        </>
                    ) : !user ? (
                        <>
                            <p>
                                {t("deleteAccount.loginRequired")}
                            </p>

                            <Link to="/login"
                                state={{
                                    from: location.pathname + location.search,
                                }}
                                className={secondaryClass}
                            >
                                {t("deleteAccount.login")}
                            </Link>
                        </>
                    ) : (
                        <>
                            <p>{t("deleteAccount.warning")}</p>
                            <p className="break-words font-medium">
                                {user.email}
                            </p>

                            <button type="button" onClick={handleDelete} disabled={isSubmitting}
                                className="min-h-11 w-full rounded border border-red-500 px-4 py-2 text-sm font-medium text-red-600
                                    enabled:hover:bg-red-500/10 disabled:cursor-wait disabled:opacity-60
                                    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-500 dark:text-red-400"
                            >
                                {t(isSubmitting ? "deleteAccount.deleting" : "deleteAccount.confirm")}
                            </button>

                            {!isSubmitting && (
                                <Link to="/profile" className={secondaryClass}>
                                    {t("deleteAccount.backToProfile")}
                                </Link>
                            )}

                            {errorKey && (
                                <p role="alert" className="text-sm">
                                    {t(errorKey)}
                                </p>
                            )}
                        </>
                    )}
                </div>
            </section>
        </main>
    );
}
