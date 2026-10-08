/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   Sidebar.jsx                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/07 08:40:54 by arouland          #+#    #+#             */
/*   Updated: 2026/10/08 15:37:42 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import SidebarSettings from "./SidebarSettings.jsx";

const navigationItems = [
    {
        id: "offers",
        label: "Offres d'emploi",
        icon: "/icons/search.svg",
        icon_dark: "/icons/dark/search.svg",
    },
    {
        id: "saved",
        label: "Offres sauvegardées",
        icon: "/icons/heart.svg",
        icon_dark: "/icons/dark/heart.svg",
    },
    {
        id: "applications",
        label: "Mes candidatures",
        icon: "/icons/briefcase.svg",
        icon_dark: "/icons/dark/briefcase.svg",
    },
    {
        id: "profile",
        label: "Mon profil",
        icon: "/icons/user.svg",
        icon_dark: "/icons/dark/user.svg",
    },
    {
        id: "resources",
        label: "RTFM & ressources",
        icon: "/icons/book.svg",
        icon_dark: "/icons/dark/book.svg",
    },
    {
        id: "submit",
        label: "Proposer une offre",
        icon: "/icons/plus.svg",
        icon_dark: "/icons/dark/plus.svg",
    },
]

export default function Sidebar()
{
    return (
        <aside className="flex w-full shrink-0 flex-col gap-6 bg-sidebar p-4 md:w-56">
            <div className="flex h-12 shrink-0 items-center gap-3">
                <img src="/icons/logo-42.svg" alt="42" className="theme-icon-light shrink-0" />
                <img src="/icons/dark/logo-42.svg" alt="42" className="theme-icon-dark shrink-0" />
                <span className="text-[21px] leading-[30px] font-semibold">Jobboard</span>
            </div>
                <p className="flex h-7 shrink-0 items-center justify-center rounded-[4px] bg-surface px-2 text-[12px] leading-[17px] font-medium">
                    42 Paris · Étudiant
                </p>

                <nav aria-label="Navigation principale">
                    <ul className="flex flex-col gap-1">
                        {navigationItems.map((item) => {
                            const isActive = item.id === "offers";
                            /* Par la suite remplacer par des buttons ! */
                            return (
                                <li key={item.id}>
                                    <span aria-current={isActive ? "page" : undefined}
                                    className={`flex h-11 items-center gap-3 rounded-[4px] p-2 text-[13px] leading-[19px] font-medium ${
                                        isActive ? "bg-tint text-accent" : "text-muted"
                                    }`}>
                                        <img src={item.icon} alt="" className="theme-icon-light shrink-0" />
                                        <img src={item.icon_dark} alt="" className="theme-icon-dark shrink-0" />
                                        <span>{item.label}</span>
                                    </span>
                                </li>
                            )
                        })   
                        }
                    </ul>
                </nav>
                <SidebarSettings />
        </aside>
    )
}