/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   TwoFactorSettings.tsx                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/18 12:14:10 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 14:15:15 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useState, useContext } from "react";
import { NotificationsContext } from "../contexts/NotificationsContext";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";
import type { FormEvent } from "react";

export default function TwoFactorSettings()
{
    const { t } = useTranslation();
    const { user, refreshProfile, clearSession } = useAuth();

    const [action, setAction] = useState< "enable" | "disable" | null>(null);
    const [qrCode, setQrCode] = useState<string | null>(null);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [errorKey, setErrorKey] = useState<string | null>(null);
    const [successKey, setSuccessKey] = useState<string | null>(null);

    const buttonClass = 
        `min-h-11 w-full rounded border border-outline bg-surface px-4 py-2 text-sm font-medium text-ink
        enabled:hover:bg-subtle disabled:cursor-wait disabled:opacity-60
        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

    const notificationsContext = useContext(NotificationsContext);

    if (notificationsContext === null)
    {
        throw new Error("NotificationsProvider is missing");
    }

    const { addNotification } = notificationsContext;

    async function startSetup()
    {
        if (!user || user.is_a2f_enabled || isSubmitting) return;

        setErrorKey(null);
        setSuccessKey(null);
        setIsSubmitting(true);

        try {
            const response = await fetch("/api/auth/2fa/setup", {
                method: "POST",
                credentials: "same-origin",
            });

            if (response.status === 401)
            {
                clearSession();
                return ;
            }

            if (response.status === 429)
            {
                setErrorKey("profile2fa.tooManyAttempts");
                return ;
            }

            if (response.status === 400)
            {
                setErrorKey("profile2fa.stateChanged");
                return ;
            }

            if (!response.ok)
            {
                setErrorKey("profile2fa.failed");
                return ;
            }

            const data = await response.json();

            if (typeof data.qr_code !== "string")
            {
                setErrorKey("profile2fa.failed");
                return ;
            }
            
            setQrCode(data.qr_code);
            setAction("enable");
        }
        catch {
            setErrorKey("profile2fa.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    async function handleConfirm(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();

        if (!user || !action || isSubmitting) return;

        setErrorKey(null);
        setSuccessKey(null);

        const formData = new FormData(event.currentTarget);
        const code = String(formData.get("code") ?? "").trim();

        if (!/^[0-9]{6}$/.test(code))
        {
            setErrorKey("profile2fa.invalidCode");
            return ;
        }

        setIsSubmitting(true);

        try {
            const response = await fetch(`/api/auth/2fa/${action}`, {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ code }),
            });

            if (response.status === 401)
            {
                clearSession();
                return ;
            }

            if (response.status === 429)
            {
                setErrorKey("profile2fa.tooManyAttempts");
                return ;
            }

            if (response.status === 400)
            {
                const data = await response.json();

                if (data.detail === "Invalid or expired token")
                    setErrorKey("profile2fa.invalidCode");
                else
                    setErrorKey("profile2fa.stateChanged");

                return ;
            }

            if (response.status === 422)
            {
                setErrorKey("profile2fa.invalidCode");
                return ;
            }

            if (!response.ok)
            {
                setErrorKey("profile2fa.failed");
                return ;
            }

            addNotification(action === "enable" ? "notifications.twoFactorEnabled" : "notifications.twoFactorDisabled");
            setAction(null);
            setQrCode(null);

            try {
                await refreshProfile();

                setSuccessKey(action === "enable" ? "profile2fa.enableSuccess" : "profile2fa.disableSuccess");
            }
            catch {
                setErrorKey("profile2fa.refreshFailed");
            }
        }
        catch {
            setErrorKey("profile2fa.failed");
        }
        finally {
            setIsSubmitting(false);
        }
        
    }

    if (!user) return null;

    const needsReload = errorKey === "profile2fa.refreshFailed" || errorKey === "profile2fa.stateChanged";
    
    return (
        <section className="min-w-0 rounded-md border border-outline bg-surface p-5 sm:p-6">
            <h2 className="text-lg font-semibold">
                {t("profile2fa.title")}
            </h2>

            {!needsReload && (
                <p className="mt-2 text-sm text-muted">
                    {t(user.is_a2f_enabled ? "profile2fa.enabled" : "profile2fa.disabled")}
                </p>
            )}

            {needsReload ? (
                <button type="button" className={`${buttonClass} mt-4`}
                    onClick={() => window.location.reload()}
                >
                    {t("profile2fa.reload")}
                </button>
            ) : action === null ? (
                <button type="button" disabled={isSubmitting} className={`${buttonClass} mt-4`}
                    onClick={() => {
                        if (user.is_a2f_enabled)
                        {
                            setErrorKey(null);
                            setSuccessKey(null);
                            setAction("disable");
                        }
                        else
                        {
                            startSetup();
                        }
                    }}
                >
                    {t(isSubmitting ? "profile2fa.loading" : user.is_a2f_enabled ? "profile2fa.disable" : "profile2fa.enable")}
                </button>
            ) : (
                <form onSubmit={handleConfirm} className="mt-4">
                    {action === "enable" && qrCode && (
                        <div className="mb-4 space-y-3">
                            <p id="two-factor-setup-hint" className="text-sm text-muted text-center">
                                {t("profile2fa.scan")}
                            </p>
                            
                            <img src={qrCode} alt={t("profile2fa.qrAlt")} className="mx-auto block w-52 max-w-full rounded bg-white p-3" />
                        </div>
                    )}

                    <fieldset disabled={isSubmitting} className="min-w-0 space-y-4">
                        <div>
                            <label htmlFor="two-factor-code" className="mb-2 block text-sm font-medium">
                                {t("profile2fa.code")}
                            </label>

                            <input id="two-factor-code" name="code" type="text" inputMode="numeric" autoComplete="one-time-code"
                                pattern="[0-9]{6}" minLength={6} maxLength={6} required autoFocus
                                className="min-h-11 w-full rounded border border-outline bg-surface px-3 py-2 text-center text-lg tracking-widest text-ink
                                    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                            />
                        </div>

                        <button type="submit" className={buttonClass}>
                            {t(isSubmitting ? "profile2fa.loading" : "profile2fa.confirm")}
                        </button>

                        <button type="button" className={buttonClass}
                            onClick={() => {
                                setAction(null);
                                setQrCode(null);
                                setErrorKey(null);
                            }}>
                            {t("profile2fa.cancel")}
                        </button>
                    </fieldset>
                </form>
            )}

            {errorKey && (
                <p role="alert" className="mt-4 text-sm">
                    {t(errorKey)}
                </p>
            )}

            {successKey && (
                <p role="status" className="mt-4 text-sm text-accent">
                    {t(successKey)}
                </p>
            )}
        </section>
    )
}