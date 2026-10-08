/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   SidebarSettings.jsx                                :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/07 14:31:19 by arouland          #+#    #+#             */
/*   Updated: 2026/10/08 01:01:02 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useEffect, useState } from "react";

function getInitialTheme()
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

    useEffect(() => {
        document.documentElement.dataset.theme = theme

        try {
            localStorage.setItem("jobboard-theme", theme)
        }
        catch {
            
        }
    }, [theme])

    function getButtonClasses(isSelected) {
        const baseClasses = `flex border h-9 items-center justify-center rounded-[4px] text-sm font-medium 
            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

        return `${baseClasses} ${isSelected ? "border-transparent bg-tint text-accent" : "border-outline bg-surface text-ink"}`
    }

    return (
        <div className="mt-auto flex w-48 max-w-full flex-col gap-2">
            
            <div role="group" aria-label="Langue" className="flex gap-2">
                <button type="button" aria-pressed={true} className={`${getButtonClasses(true)} w-[58px]`}>FR</button>
                <button type="button" aria-pressed={false} className={`${getButtonClasses(false)} w-[58px]`}>EN</button>
                <button type="button" aria-pressed={false} className={`${getButtonClasses(false)} w-[58px]`}>ES</button>
            </div>
            
            <div role="group" aria-label="Apparence" className="flex gap-2">
                <button type="button" aria-pressed={theme === "light"}
                    onClick={() => setTheme("light")} 
                    className={`${getButtonClasses(theme === "light")} w-[92px] cursor-pointer`}>
                        Clair
                </button>
                <button type="button" aria-pressed={theme === "dark"}
                    onClick={() => setTheme("dark")} 
                    className={`${getButtonClasses(theme === "dark")} w-[92px] cursor-pointer`}>
                        Sombre
                </button>
            </div>
        </div>
    )
}