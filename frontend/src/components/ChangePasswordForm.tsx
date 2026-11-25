/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ChangePasswordForm.tsx                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/17 23:45:23 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 14:10:24 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useState, useContext } from "react";
import { NotificationsContext } from "../contexts/NotificationsContext";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

import type { FormEvent } from "react";

export default function ChangePasswordForm()
{
    const { t } = useTranslation();
    const { user, clearSession } = useAuth();

    const [isSubmitting, setIsSubmitting] = useState(false);
    const [errorKey, setErrorKey] = useState<string | null>(null);
    const [saved, setSaved] = useState(false);

    const inputClass =
        `min-h-11 w-full rounded border border-outline bg-surface px-3 py-2 text-sm text-ink
            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

    const notificationsContext = useContext(NotificationsContext);

    if (notificationsContext === null)
    {
        throw new Error("NotificationsProvider is missing");
    }

    const { addNotification } = notificationsContext;

    async function handleSubmit(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();

        if (!user?.has_password || isSubmitting) return;

        setErrorKey(null);
        setSaved(false);

        const form = event.currentTarget;
        const formData = new FormData(form);

        const currentPassword = String(formData.get("current_password") ?? "");
        const newPassword = String(formData.get("new_password") ?? "");
        const confirmation = String(formData.get("confirmation") ?? "");

        if (newPassword !== confirmation)
        {
            setErrorKey("profilePassword.mismatch");
            return ;
        }

        if (newPassword === currentPassword)
        {
            setErrorKey("profilePassword.samePassword");
            return ;
        }

        setIsSubmitting(true);

        try {
            const response = await fetch("/api/profile/password", {
                method: "PATCH",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    current_password: currentPassword,
                    new_password: newPassword,
                }),
            });

            if (response.status === 401)
            {
                clearSession();
                return ;
            }

            if (response.status === 400)
            {
                const data = await response.json();
                
                if (data.detail === "Invalid current password")
                    setErrorKey("profilePassword.wrongCurrent");
                else if (data.detail === "New password must be different from current password")
                    setErrorKey("profilePassword.samePassword");
                else
                    setErrorKey("profilePassword.invalidPassword");

                return ;
            }

            if (response.status === 422)
            {
                setErrorKey("profilePassword.invalidPassword");
                return ;
            }

            if (!response.ok)
            {
                setErrorKey("profilePassword.failed");
                return ;
            }

            addNotification("notifications.passwordUpdated");
            form.reset();
            setSaved(true);
        }
        catch {
            setErrorKey("profilePassword.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    if (!user)
        return null;

    return (
        <section className="min-w-0 rounded-md border border-outline bg-surface p-5 sm:p-6">
            <h2 className="text-lg font-semibold">
                {t("profilePassword.title")}
            </h2>

            {!user.has_password ? (
                <p className="mt-4 text-sm text-muted">
                    {t("profilePassword.noPassword")}
                </p>
            ) : (
                <form onSubmit={handleSubmit} className="mt-4">
                    <fieldset disabled={isSubmitting} className="min-w-0 space-y-4">
                        <div>
                            <label htmlFor="current-password" className="mb-2 block text-sm font-medium">
                                {t("profilePassword.current")}
                            </label>

                            <input id="current-password" name="current_password" type="password" autoComplete="current-password"
                                required className={inputClass}
                            />
                        </div>

                        <div>
                            <label htmlFor="new-password" className="mb-2 block text-sm font-medium">
                                {t("profilePassword.new")}
                            </label>

                            <input id="new-password" name="new_password" type="password" required className={inputClass} />
                            
                            <p id="password-rules" className="mt-2 text-sm text-muted">
                                {t("profilePassword.rules")}
                            </p>
                        </div>

                        <div>
                            <label htmlFor="confirm-password" className="mb-2 block text-sm font-medium">
                                {t("profilePassword.confirm")}
                            </label>

                            <input id="confirm-password" name="confirmation" type="password" autoComplete="new-password" minLength={8} required className={inputClass}/>
                        </div>

                        <button type="submit"
                            className="min-h-11 w-full rounded border border-outline bg-surface px-4 py-2 text-sm font-medium text-ink
                                enabled:hover:bg-subtle disabled:cursor-wait disabled:opacity-60
                                focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                        >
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

            {saved && (
                <p role="status" className="mt-4 text-sm text-accent">
                    {t("profilePassword.saved")}
                </p>
            )}
        </section>
    )
}