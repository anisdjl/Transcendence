/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   LoginPage.tsx                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/16 12:24:29 by arouland          #+#    #+#             */
/*   Updated: 2026/10/16 12:49:16 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { Link } from "react-router";
import { useTranslation } from "react-i18next";

const inputClass = `min-h-11 w-full rounded border border-outline bg-surface px-3 py-2 text-sm text-ink
        placeholder:text-muted focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

export default function LoginPage() 
{
    const { t } = useTranslation();    

    return (
        <section aria-labelledby="login-title" className="mx-auto w-full max-w-[540px] py-8 md:py-20">
            <form className="flex flex-col gap-6 rounded-lg border border-outline bg-surface p-6"
                // TEMPORAIRE le onSubmit
                onSubmit={(event) => event.preventDefault()} >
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
                            placeholder={t("login.identifierPlaceholder")} className={inputClass} />
                    </div>
                    
                    <div className="flex flex-col gap-2">
                        <label htmlFor="login-password" className="text-sm font-medium">
                            {t("login.password")}
                        </label>
                        <input id="login-password" name="password" type="password" autoComplete="current-password" required placeholder={t("login.passwordPlaceholder")} className={inputClass}/>
                    </div>

                    {/* TEMPORAIRE -> ATTENTE BRANCHEMENT DE LA CONNEXION */}
                    <button type="submit" className="min-h-11 rounded bg-primary px-4 py-2 text-sm font-medium text-white">
                        {t("login.submit")}
                    </button>

                    <Link to="/offers" className="flex min-h-11 items-center justify-center rounded border border-outline px-3 py-2 text-center text-sm
                        focus-visible:outline-2 focus-visible:outilne-offset-2 focus-visible:outline-accent">
                        {t("login.back")}
                    </Link>
            </form>
                
        </section>
    )
}