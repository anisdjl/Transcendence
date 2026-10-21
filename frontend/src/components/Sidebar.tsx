/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   Sidebar.tsx                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/07 08:40:54 by arouland          #+#    #+#             */
/*   Updated: 2026/10/20 18:31:28 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import SidebarSettings from "./SidebarSettings";
import ThemeIcon from "./ThemeIcon";
import { NavLink } from "react-router";
import { useTranslation } from "react-i18next";

const navigationItems = [
    {
        id: "offers",
        to: "/offers",
        labelKey: "pages.offers",
        icon: "/icons/search.svg",
    },
    {
        id: "saved",
        to: "/saved",
        labelKey: "pages.saved",
        icon: "/icons/heart.svg",
    },
    {
        id: "applications",
        to: "/applications",
        labelKey: "pages.applications",
        icon: "/icons/briefcase.svg",
    },
    {
        id: "profile",
        to: "/profile",
        labelKey: "pages.profile",
        icon: "/icons/user.svg",
    },
    {
        id: "resources",
        to: "/resources",
        labelKey: "pages.resources",
        icon: "/icons/book.svg",
    },
    {
        id: "submit",
        to: "/submit",
        labelKey: "pages.submit",
        icon: "/icons/plus.svg",
    },
]

export default function Sidebar()
{
    const { t } = useTranslation();

    return (
        <aside className="flex w-full shrink-0 flex-col gap-6 bg-sidebar p-4 
            md:sticky md:top-0 md:h-dvh md:w-56 md:self-start md:overflow-y-auto">
            <div className="flex h-12 shrink-0 justify-center items-center gap-3">
                <ThemeIcon src="/icons/logo-42.svg" alt="42" width={46} height={32.2767} />
                <span className="text-[21px] leading-[30px] font-semibold">Jobboard</span>
            </div>
                <p className="flex h-7 shrink-0 items-center justify-center rounded-[4px] bg-surface px-2 text-[12px] leading-[17px] font-medium">
                    {t("common.studentBadge")}
                </p>

                <nav aria-label={t("common.mainNavigation")}>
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
                                    <span>{t(item.labelKey)}</span>
                                </NavLink>
                            </li>
                        ))}
                    </ul>
                </nav>
                <SidebarSettings />
        </aside>
    )
}