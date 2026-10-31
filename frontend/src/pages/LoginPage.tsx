/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   LoginPage.tsx                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/16 12:24:29 by arouland          #+#    #+#             */
/*   Updated: 2026/10/31 17:42:25 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { Link, Navigate, useLocation } from "react-router";
import { useTranslation } from "react-i18next";
import { useState } from "react";
import type { FormEvent } from "react";
import { useAuth } from "../contexts/AuthContext";

const inputClass = `min-h-11 w-full rounded border border-outline bg-surface px-3 py-2 text-sm text-ink
        placeholder:text-muted focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

type LoginErrorKey = | "login.invalidCredentials" | "login.networkError" | "login.serverError";

export default function LoginPage() 
{
    const { t } = useTranslation();
    const { user, login } = useAuth();
    const location = useLocation();
    const [needsCode, setNeedsCode] = useState(false);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [errorKey, setErrorKey] = useState<LoginErrorKey | null>(null);

    async function handleSubmit(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();
        
        if (isSubmitting) return;

        const formData = new FormData(event.currentTarget);
        const identifier = String(formData.get("username") ?? "").trim();
        const password = String(formData.get("password") ?? "");
        const code = String(formData.get("code") ?? "").trim();

        if (needsCode)
        {
            if (!code) return;
            else {
                if (!identifier || !password) return;
            }
        }

        setIsSubmitting(true);
        setErrorKey(null);

        try {
            const requiresCode = await login(identifier, password, needsCode ? code : undefined);
            setNeedsCode(requiresCode);
        }
        catch (error)
        {
            if (error instanceof Error && error.message === "invalidCredentials")
                setErrorKey("login.invalidCredentials");
            else if (error instanceof Error && error.message === "invalidCredentials")
                setErrorKey("login.invalidCode");
            else if (error instanceof Error && error.message === "codeExpired")
            {
                setErrorKey("login.codeExpired");
                setNeedsCode(false);
            }
            else if (error instanceof TypeError)
                setErrorKey("login.networkError")
            else
                setErrorKey("login.serverError")
        }
        finally {
            setIsSubmitting(false);
        }
    }

    const from = location.state?.from;
    const redirectTo = typeof from === "string" ? from : "/offers";
    if (user)
    {
        return <Navigate to={redirectTo} replace />;
    }

    return (
        <section aria-labelledby="login-title" className="mx-auto w-full max-w-[540px] py-8 md:py-20">
            <form className="flex flex-col gap-6 rounded-lg border border-outline bg-surface p-6"
                aria-busy={isSubmitting}
                onSubmit={handleSubmit} >
                    <p className="text-xs font-semibold uppercase tracking-wide text-accent">
                        {t("login.personalSpace")}
                    </p>
                    <h1 id="login-title" className="text-[32px] leading-tight font-semibold">
                        {t("pages.login")}
                    </h1>
                    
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
                    </div>

                    {errorKey && (
                        <p role="alert" className="rounded border border-outline bg-subtle p-3 text-sm text-ink">
                            {t(errorKey)}
                        </p>
                    )}

                    <button type="submit" disabled={isSubmitting} className="min-h-11 rounded bg-primary px-4 py-2 text-sm font-semibold text-[#182824]
                        disabled:cursor-wait disabled:opacity-60 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent">
                        {t(isSubmitting ? "login.loading" : "login.submit")}
                    </button>

                    <Link to="/offers" className="flex min-h-11 items-center justify-center rounded border border-outline px-3 py-2 text-center text-sm
                        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent">
                        {t("login.back")}
                    </Link>
            </form>
                
        </section>
    )
}