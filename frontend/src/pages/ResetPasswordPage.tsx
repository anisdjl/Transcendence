/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ResetPasswordPage.tsx                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/24 19:50:17 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 21:27:56 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useState } from "react";
import { Link, useSearchParams } from "react-router";
import { useTranslation } from "react-i18next";
import type { FormEvent } from "react";

import { authScreenClass, inputClass, primaryClass, secondaryClass } from "../components/authStyles";

export default function ResetPasswordPage()
{
    const { t } = useTranslation();
    const [searchParams] = useSearchParams();
    const token = searchParams.get("token");

    const [isSubmitting, setIsSubmitting] = useState(false);
    const [saved, setSaved] = useState(false);
    const [errorKey, setErrorKey] = useState<string | null>(null);

    async function handleSubmit(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();

        if (!token || isSubmitting) return;

        const form = event.currentTarget;
        const formData = new FormData(form);

        const password = String(formData.get("password") ?? "");
        const confirmation = String(formData.get("confirmation") ?? "");

        setErrorKey(null);

        if (password !== confirmation)
        {
            setErrorKey("profilePassword.mismatch");
            return ;
        }

        setIsSubmitting(true);

        try {
            const response = await fetch("/api/profile/reset-password", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    token,
                    new_password: password,
                }),
            });

            if (response.status === 400)
            {
                const data = await response.json();

                if (data.detail === "Invalid or expired token")
                    setErrorKey("resetPassword.invalidLink");
                else if (data.detail === "The new password must be different than the old one")
                    setErrorKey("profilePassword.samePassword");
                else
                    setErrorKey("profilePassword.invalidPassword");

                return;
            }

            if (response.status === 422)
            {
                setErrorKey("profilePassword.invalidPassword");
                return ;
            }

            if (response.status === 429)
            {
                setErrorKey("forgotPassword.tooManyRequests");
                return ;
            }

            if (!response.ok)
            {
                setErrorKey("resetPassword.failed");
                return ;
            }

            form.reset();
            setSaved(true);
        }
        catch {
            setErrorKey("resetPassword.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    return (
        <main className={authScreenClass}>
            <section aria-labelledby="reset-password-title"
                className="w-full max-w-[540px] rounded-lg border border-outline bg-surface p-4 sm:p-6"
            >
                <h1 id="reset-password-title" className="text-[22px] font-semibold text-ink">
                    {t("resetPassword.title")}
                </h1>

                {saved ? (
                    <p role="status" className="mt-4 text-sm text-accent">
                        {t("resetPassword.saved")}
                    </p>
                ) : !token ? (
                    <p role="alert" className="mt-4 text-sm">
                        {t("resetPassword.invalidLink")}
                    </p>
                ) : (
                    <form onSubmit={handleSubmit} aria-busy={isSubmitting} className="mt-5">
                        <fieldset disabled={isSubmitting} className="min-w-0 space-y-4">
                            <div>
                                <label htmlFor="reset-password" className="mb-2 block text-sm font-medium">
                                    {t("profilePassword.new")}
                                    <span aria-hidden="true" className="ml-1 text-red-500">*</span>
                                </label>

                                <input id="reset-password" name="password" type="password" autoComplete="new-password" minLength={8} required aria-describedby="reset-password-rules" className={inputClass}/>

                                <p id="reset-password-rules" className="mt-2 text-sm text-muted">
                                    {t("profilePassword.rules")}
                                </p>
                            </div>
                            <div>
                                <label htmlFor="reset-confirmation" className="mb-2 block text-sm font-medium">
                                    {t("profilePassword.confirm")}
                                    <span aria-hidden="true" className="ml-1 text-red-500">*</span>
                                </label>

                                <input id="reset-confirmation" name="confirmation" type="password" autoComplete="new-password" minLength={8} required className={inputClass}/>
                            </div>

                            <button type="submit" disabled={isSubmitting} className={`${primaryClass} w-full`}>
                                {t(isSubmitting ? "profilePassword.saving" : "profilePassword.submit")}
                            </button>
                        </fieldset>
                    </form>
                )}

                {errorKey && (
                    <p role="alert" className="mt-4 text-sm">
                        {t(errorKey)}
                    </p>
                )}

                {!saved && (
                    <Link to="/forgot-password" className={`${secondaryClass} mt-5`}>
                        {t("resetPassword.requestLink")}
                    </Link>
                )}

                <Link to="/login" className={`${secondaryClass} mt-3`}>
                    {t("forgotPassword.backToLogin")}
                </Link>
            </section>
        </main>
    );
}