/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   LoginPage.tsx                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/16 12:24:29 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 19:24:39 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { Link, Navigate, useLocation } from "react-router";
import { useTranslation } from "react-i18next";
import { useState } from "react";
import type { FormEvent } from "react";
import { useAuth } from "../contexts/AuthContext";

import ThemeIcon from "../components/ThemeIcon";
import CguFooter from "../components/CguFooter";
import { authScreenClass, inputClass, primaryClass, secondaryClass } from "../components/authStyles";


type LoginErrorKey = | "login.invalidCredentials" | "login.invalidCode" | "login.codeExpired" | "login.networkError" | "login.serverError" | "login.oauthUnavailable";

export default function LoginPage() 
{
    const { t } = useTranslation();
    const { user, loading, login } = useAuth();
    const location = useLocation();
    const [needsCode, setNeedsCode] = useState(location.state?.needsCode === true);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [errorKey, setErrorKey] = useState<LoginErrorKey | null>(null);

    const from = location.state?.from;
    const redirectTo = typeof from === "string" ? from : "/offers";

    let submitLabel = t("login.submit");
    if (isSubmitting)
        submitLabel = t("login.loading");
    else if (needsCode)
        submitLabel = t("login.verifyCode");

    function start42Login()
    {
        const clientId = import.meta.env.VITE_42_CLIENT_ID?.trim();

        if (!clientId)
        {
            setErrorKey("login.oauthUnavailable");
            return;
        }

        setErrorKey(null);

        try {
            const state = crypto.randomUUID();
            sessionStorage.setItem("oauth42State", state);
            sessionStorage.setItem("oauth42ReturnTo", redirectTo);

            const params = new URLSearchParams({
                client_id: clientId,
                redirect_uri: window.location.origin + "/auth/callback",
                response_type: "code",
                scope: "public",
                state,
            });

            const authorizationUrl = "https://api.intra.42.fr/oauth/authorize?" + params;
            window.location.assign(authorizationUrl);
        }
        catch {
            setErrorKey("login.serverError");
        }
    }

    async function handleSubmit(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();
        
        if (isSubmitting) return;

        const formData = new FormData(event.currentTarget);
        const identifier = String(formData.get("username") ?? "").trim();
        const password = String(formData.get("password") ?? "");
        const code = String(formData.get("code") ?? "").trim();

        let verificationCode: string | undefined;

        if (needsCode)
        {
            if (!/^\d{6}$/.test(code)) {
                setErrorKey("login.invalidCode");
                return ;
            }
            verificationCode = code;
        }
        else {
            if (!identifier || !password) return;
        }

        setIsSubmitting(true);
        setErrorKey(null);

        try {
            const requiresCode = await login(identifier, password, verificationCode);
            setNeedsCode(requiresCode);
        }
        catch (error)
        {
            let errorMessage = "";
            
            if (error instanceof Error)
                errorMessage = error.message;
            
            if (errorMessage === "invalidCredentials")
                setErrorKey("login.invalidCredentials");
            else if (errorMessage === "invalidCode")
            {
                setErrorKey("login.invalidCode");
            }
            else if (errorMessage === "codeExpired")
            {
                setNeedsCode(false);
                setErrorKey("login.codeExpired");
            }
            else if (error instanceof TypeError)
            {
                setErrorKey("login.networkError");
            }
            else
            {
                setErrorKey("login.serverError");
            }
        }
        finally {
            setIsSubmitting(false);
        }
    }

    function restartLogin()
    {
        setNeedsCode(false);
        setErrorKey(null);
    }

    if (loading)
    {
        return (
            <main className={authScreenClass}>
                <p role="status">{t("login.checkingSession")}</p>
            </main>
        );
    }

    if (user)
    {
        return <Navigate to={redirectTo} replace />;
    }

    return (
        <main className={authScreenClass}>
        <section aria-labelledby="login-title" className="w-full max-w-[540px]">
            <form className="flex flex-col gap-5 rounded-lg border border-outline bg-surface p-4 sm:p-6"
                aria-busy={isSubmitting}
                onSubmit={handleSubmit} 
            >
                    <h1 id="login-title" className="text-[22px] leading-[30px] font-semibold text-ink">
                        {t("pages.login")}
                    </h1>
                    
                    {!needsCode && (
                        <>
                            <button type="button" onClick={start42Login} disabled={isSubmitting}
                                className="flex min-h-12 items-center justify-center gap-3 rounded-md bg-ink px-4 py-3 text-sm font-semibold text-surface
                                hover:opacity-90
                                disabled:opacity-60
                                focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                            >
                                <ThemeIcon src="/icons/logo-42.svg" width={28} height={19.647} />
                                <span>{t("login.with42")}</span>
                            </button>

                            <div className="flex items-center gap-3 text-xs text-muted">
                                <span className="h-px flex-1 bg-outline" />
                                <span>{t("login.or")}</span>
                                <span className="h-px flex-1 bg-outline" />
                            </div>
                            
                            <div className="flex flex-col gap-2">
                                <label htmlFor="login-identifier" className="text-sm font-medium">
                                    {t("login.identifier")}
                                </label>
                                <input id="login-identifier" name="username" type="text" autoComplete="username" autoCapitalize="none" spellCheck={false} required
                                    placeholder={t("login.identifierPlaceholder")} className={inputClass} disabled={isSubmitting} />
                            </div>
                            
                            <div className="flex flex-col gap-2">
                                <label htmlFor="login-password" className="text-sm font-medium">
                                    {t("login.password")}
                                </label>
                                <input id="login-password" name="password" type="password" autoComplete="current-password" required placeholder={t("login.passwordPlaceholder")} className={inputClass} disabled={isSubmitting}/>
                                <Link to="/forgot-password"
                                    className="self-end rounded text-sm text-accent hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent">
                                    {t("forgotPassword.link")}
                                </Link>
                            </div>
                        </>
                    )}
                    
                    {needsCode && (
                        <div className="flex flex-col gap-2">
                            <label htmlFor="login-code" className="text-sm font-medium">
                                {t("login.codeLabel")}
                            </label>
                            <p id="code-hint" className="text-sm text-muted">
                                {t("login.codeHint")}
                            </p>

                            <input id="login-code" name="code" type="text" inputMode="numeric" autoComplete="one-time-code" pattern="[0-9]{6}" minLength={6} maxLength={6} aria-describedby="code-hint" autoFocus required disabled={isSubmitting} className={inputClass} />
                        </div>
                    )}

                    {errorKey && (
                        <p role="alert" className="rounded border border-outline bg-subtle p-3 text-sm text-ink">
                            {t(errorKey)}
                        </p>
                    )}

                    <button type="submit" disabled={isSubmitting} className={primaryClass}>
                        {submitLabel}
                    </button>

                    {needsCode && (
                        <button type="button" onClick={restartLogin} disabled={isSubmitting} className={secondaryClass}>
                            {t("login.restart")}
                        </button>
                    )}

                    {!needsCode && (
                        <Link to="/register" state={{ from: redirectTo }} className={secondaryClass}>
                            {t("login.createAccount")}
                        </Link>
                    )}
            </form>

		<CguFooter />
        </section>
        </main>

    )
}