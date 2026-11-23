/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   DeleteAccountPage.tsx                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/22 22:11:15 by arouland          #+#    #+#             */
/*   Updated: 2026/11/22 23:54:50 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useState } from "react";
import { Link, useLocation, useSearchParams } from "react-router";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";
import { authScreenClass } from "../components/authStyles";

export default function DeleteAccountPage()
{
    const { t } = useTranslation();
    const { user, loading, sessionError, clearSession } = useAuth();

    const location = useLocation();
    const [searchParams, setSearchParams] = useSearchParams();
    const token = searchParams.get("token");

    const [isSubmitting, setIsSubmitting] = useState(false);
    const [deleted, setDeleted] = useState(false);
    const [errorKey, setErrorKey] = useState<string | null>(null);

    const linkClass =
        `inline-flex min-h-11 items-center justify-center rounded border border-outline bg-surface px-4 py-2 text-sm font-medium text-ink hover:bg-subtle
        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

    async function handleDelete()
    {
        
    }
        
    return (
        <main className={authScreenClass}>
            <section className="w-full max-w-lg rounded-lg border border-outline bg-surface p-5 sm:p-8">
                <h1 className="text-2xl font-semibold">
                    {t("pages.deleteAccount")}
                </h1>

                {deleted ? (
                    
                ) : loading ? (
                    
                ) : sessionError ? (
                    
                ) : !token ? (
                    
                ) : !user (
                    
                ) : (
                    <div className="mt-5 space-y-4">
                        

                        {errorKey && (
                            <p role="alert" className="text-sm">
                                {t(errorKey)}
                            </p>
                        )}
                    </div>
                )}
            </section>
        </main>
    );
}