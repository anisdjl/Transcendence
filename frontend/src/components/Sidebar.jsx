/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   Sidebar.jsx                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/07 08:40:54 by arouland          #+#    #+#             */
/*   Updated: 2026/10/09 17:13:08 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import SidebarSettings from "./SidebarSettings.jsx";
import ThemeIcon from "./ThemeIcon.jsx";
import { NavLink } from "react-router";

const navigationItems = [
    {
        id: "offers",
        to: "/offers",
        label: "Offres d'emploi",
        icon: "/icons/search.svg",
    },
    {
        id: "saved",
        to: "/saved",
        label: "Offres sauvegardées",
        icon: "/icons/heart.svg",
    },
    {
        id: "applications",
        to: "/applications",
        label: "Mes candidatures",
        icon: "/icons/briefcase.svg",
    },
    {
        id: "profile",
        to: "/profile",
        label: "Mon profil",
        icon: "/icons/user.svg",
    },
    {
        id: "resources",
        to: "/resources",
        label: "RTFM & ressources",
        icon: "/icons/book.svg",
    },
    {
        id: "submit",
        to: "/submit",
        label: "Proposer une offre",
        icon: "/icons/plus.svg",
    },
]

export default function Sidebar()
{
    return (
        <aside className="flex w-full shrink-0 flex-col gap-6 bg-sidebar p-4 md:w-56">
            <div className="flex h-12 shrink-0 justify-center items-center gap-3">
                <ThemeIcon src="/icons/logo-42.svg" alt="42" width={46} height={32.2767} />
                <span className="text-[21px] leading-[30px] font-semibold">Jobboard</span>
            </div>
                <p className="flex h-7 shrink-0 items-center justify-center rounded-[4px] bg-surface px-2 text-[12px] leading-[17px] font-medium">
                    42 Paris · Étudiant
                </p>

                <nav aria-label="Navigation principale">
                    <ul className="flex flex-col gap-1">
                        {navigationItems.map((item) => (
                            <li key={item.id}>
                                <NavLink to={item.to}
                                        className={({isActive}) => 
                                            `flex min-h-11 items-center gap-3 rounded-[4px] p-2 text-[13px] leading-[19px] font-medium
                                            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent
                                            ${isActive ? "bg-tint text-accent" : "text-muted"}
                                            `
                                        }
                                >
                                    <ThemeIcon src={item.icon} className="text-muted" />
                                    <span>{item.label}</span>
                                </NavLink>
                            </li>
                        ))}
                    </ul>
                </nav>
                <SidebarSettings />
        </aside>
    )
}