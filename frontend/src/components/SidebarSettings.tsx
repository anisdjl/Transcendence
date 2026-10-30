/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   SidebarSettings.tsx                                :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/07 14:31:19 by arouland          #+#    #+#             */
/*   Updated: 2026/10/27 14:42:17 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useEffect, useState } from "react";
import { languages } from "../utils/i18n";
import { useTranslation } from "react-i18next";

type Theme = "light" | "dark";

function getInitialTheme() : Theme
{
    try {
        const savedTheme = localStorage.getItem("jobboard-theme");

        if (savedTheme === "light" || savedTheme === "dark")
            return savedTheme;
    }
    catch {
        // A voir, si navigateur bloque accès au stockage
    }
    return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"
}

export default function SidebarSettings()
{
    const [theme, setTheme] = useState(getInitialTheme);
    const {t, i18n} = useTranslation();
    const activeLanguage = i18n.resolvedLanguage;

    useEffect(() => {
        document.documentElement.dataset.theme = theme

        try {
            localStorage.setItem("jobboard-theme", theme)
        }
        catch {
            
        }
    }, [theme])

    function getButtonClasses(isSelected :  boolean) {
        const baseClasses = `flex border h-9 items-center justify-center rounded-[4px] text-sm font-medium 
            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

        return `${baseClasses} ${isSelected ? "border-transparent bg-tint text-accent" : "border-outline bg-surface text-ink"}`
    }

    return (
        <div className="flex flex-col w-48 max-w-full flex-col gap-2">
            
            <div role="group" aria-label={t("settings.language")} className="flex gap-2">
               {languages.map((language) => {
                const isSelected = activeLanguage === language.code;

                return (
                    <button key={language.code} type="button" lang={language.code} aria-label={language.name} aria-pressed={isSelected}
                        onClick={() => i18n.changeLanguage(language.code)}
                        className={`${getButtonClasses(isSelected)} w-[58px] cursor-pointer`}>
                        {language.label}
                    </button>
                )
               })}
            </div>
            
            <div role="group" aria-label={t("settings.appearance")} className="flex gap-2">
                <button type="button" aria-pressed={theme === "light"}
                    onClick={() => setTheme("light")} 
                    className={`${getButtonClasses(theme === "light")} w-[92px] cursor-pointer`}>
                        {t("settings.light")}
                </button>
                <button type="button" aria-pressed={theme === "dark"}
                    onClick={() => setTheme("dark")} 
                    className={`${getButtonClasses(theme === "dark")} w-[92px] cursor-pointer`}>
                        {t("settings.dark")}
                </button>
            </div>
        </div>
    )
}