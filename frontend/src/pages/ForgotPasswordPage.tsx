/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ForgotPasswordPage.tsx                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/24 18:58:47 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 19:22:10 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useState } from "react";
import { Link } from "react-router";
import { useTranslation } from "react-i18next";
import type { FormEvent } from "react";

import { authScreenClass, inputClass, primaryClass, secondaryClass } from "../components/authStyles";

export default function ForgotPasswordPage()
{
    const { t } = useTranslation();

    const [isSubmitting, setIsSubmitting] = useState(false);
    const [requestAccepted, setRequestAccepted] = useState(false);
    const [errorKey, setErrorKey] = useState<string | null>(null);

    async function handleSubmit(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();

        if (isSubmitting) return;

        const formData = new FormData(event.currentTarget);
        const email = String(formData.get("email") ?? "").trim();

        if (!email)
        {
            setErrorKey("forgotPassword.invalidEmail");
            return ;
        }

        setIsSubmitting(true);
        setErrorKey(null);

        try {
            const response = await fetch("/api/profile/forget-password", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({email}),
            });

            if (response.status === 422)
            {
                setErrorKey("forgotPassword.invalidEmail");
                return ;
            }

            if (response.status === 429)
            {
                setErrorKey("forgotPassword.tooManyRequests");
                return ;
            }

            if (!response.ok)
            {
                setErrorKey("forgotPassword.failed");
                return ;
            }

            setRequestAccepted(true);
        }
        catch {
            setErrorKey("forgotPassword.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    return (
        <main className={authScreenClass}>
            <section aria-labelledby="forgot-password-title"
                className="w-full max-w-[540px] rounded-lg border border-outline bg-surface p-4 sm:p-6"
            >
                <h1 id="forgot-password-title" className="text-[22px] font-semibold text-ink">
                    {t("forgotPassword.title")}
                </h1>

                {requestAccepted ? (
                    <p role="status" className="mt-4 text-sm text-muted">
                        {t("forgotPassword.accepted")}
                    </p>
                ) : (
                    <>
                        <p className="mt-3 text-sm text-muted">
                            {t("forgotPassword.description")}
                        </p>

                        <form onSubmit={handleSubmit} aria-busy={isSubmitting} className="mt-5">
                            <fieldset disabled={isSubmitting} className="min-w-0 space-y-4">
                                <div>
                                    <label htmlFor="forgot-email" className="mb-2 block text-sm font-medium">
                                        {t("forgotPassword.email")}
                                        <span aria-hidden="true" className="ml-1 text-red-500">*</span>
                                    </label>

                                    <input id="forgot-email" name="email" type="email" autoComplete="email" required className={inputClass} />
                                </div>

                                <button type="submit" disabled={isSubmitting} className={`${primaryClass} w-full`}>
                                    {t(isSubmitting ? "forgotPassword.sending" : "forgotPassword.submit")}
                                </button>
                            </fieldset>
                        </form>
                    </>
                )}

                {errorKey && (
                    <p role="alert" className="mt-4 text-sm text-ink">
                        {t(errorKey)}
                    </p>
                )}

                <Link to="/login" className={`${secondaryClass} mt-5`}>{t("forgotPassword.backToLogin")}</Link>
            </section>
        </main>
    );
}
