/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   DeleteAccountRequest.tsx                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/22 21:55:28 by arouland          #+#    #+#             */
/*   Updated: 2026/11/22 22:05:20 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useState } from "react";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

export default function DeleteAccountRequest()
{
    const { t } = useTranslation();
    const { user, clearSession } = useAuth();

    const [isSubmitting, setIsSubmitting] = useState(false);
    const [requested, setRequested] = useState(false);
    const [errorKey, setErrorKey] = useState<string | null>(null);

    async function handleRequest()
    {
        if (!user || isSubmitting || requested) return;

        setErrorKey(null);
        setIsSubmitting(true);

        try {
            const response = await fetch("/api/gdpr/delete-data", {
                method: "POST",
                credentials: "same-origin",
            });

            if (response.status === 401)
            {
                clearSession();
                return;
            }

            if (response.status === 429)
            {
                setErrorKey("deleteAccount.tooManyRequests");
                return;
            }

            if (!response.ok)
            {
                setErrorKey("deleteAccount.requestFailed");
                return;
            }

            setRequested(true);
        }
        catch {
            setErrorKey("deleteAccount.requestFailed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    if (!user) return null;

    return (
        <div className="border-outline">
            <button type="button"
                onClick={handleRequest}
                disabled={isSubmitting || requested}
                className="mt-4 min-h-11 w-full rounded border border-red-500 px-4 py-2 text-sm font-medium text-red-600
                    enabled:hover:bg-red-500/10 disabled:opacity-60
                    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-500
                    dark:text-red-400"
            >
                {t(isSubmitting ? "deleteAccount.requesting" : "deleteAccount.request")}
            </button>

             {requested && (
                <p role="status" className="mt-3 text-sm">
                    {t("deleteAccount.requested")}
                </p>
            )}

            {errorKey && (
                <p role="alert" className="mt-3 text-sm">
                    {t(errorKey)}
                </p>
            )}
        </div>
    )
}