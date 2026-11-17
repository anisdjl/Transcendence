/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   AuthCallbackPage.tsx                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/03 20:30:03 by arouland          #+#    #+#             */
/*   Updated: 2026/11/04 17:27:26 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useEffect, useRef, useState } from "react";
import { Link, useNavigate } from "react-router";
import { authScreenClass } from "../components/authStyles";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

export default function AuthCallbackPage()
{
    const { t } = useTranslation();
    const navigate = useNavigate();
    const { loading, loginWith42 } = useAuth();

    const [failed, setFailed] = useState(false);
    const loginRequest = useRef<Promise<boolean> | null>(null);
    const redirectTo = useRef("/offers");

    useEffect(() => {
        if (loading) return;

        let active = true;

        async function finishLogin()
        {
            try {
                if (loginRequest.current === null)
                {
                    const params = new URLSearchParams(window.location.search);
                    const code = params.get("code");
                    const state = params.get("state");

                    const expectedState = sessionStorage.getItem("oauth42State");
                    const savedPage = sessionStorage.getItem("oauth42ReturnTo");

                    if (savedPage && savedPage.startsWith("/"))
                        redirectTo.current = savedPage;

                    sessionStorage.removeItem("oauth42State");
                    sessionStorage.removeItem("oauth42ReturnTo");

                    if (params.has("error") || !code || !state || state !== expectedState)
                        throw new Error("Invalid OAuth callback");

                    loginRequest.current = loginWith42(code);
                }

                const needsCode = await loginRequest.current;
                
                if (!active) return;

                if (needsCode)
                {
                    navigate("/login", {
                        replace: true,
                        state: {
                            needsCode: true,
                            from: redirectTo.current,
                        },
                    });
                }
                else
                {
                    navigate(redirectTo.current, {
                        replace: true,
                    });
                }
            }
            catch {
                if (active)
                    setFailed(true);
            }
        }

        finishLogin();

        return () => {active = false;};
    }, [loading, loginWith42, navigate]);
    
    return (
        <main className={authScreenClass}>
        <section className="flex w-full max-w-[540px] flex-col gap-4">
            <h1 className="text-2xl font-semibold text-ink">
                {t("pages.login")}
            </h1>

            {failed ? (
                <>
                    <p role="alert">{t("login.oauthFailed")}</p>

                    <Link to="/login" replace state={{from: redirectTo.current}}
                        className="self-start rounded border border-outline bg-surface px-4 py-2 text-ink
                            hover:bg-subtle focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                    >
                        {t("login.retry")}
                    </Link>
                </>    
            ) : (
                    <p role="status">{t("login.checkingSession")}</p>
                )}
        </section>
        </main>
    )
}
