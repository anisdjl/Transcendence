/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   Sidebar.tsx                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: anis <anis@student.42.fr>                  +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/07 08:40:54 by arouland          #+#    #+#             */
/*   Updated: 2026/11/13 18:46:27 by anis             ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import SidebarSettings from "./SidebarSettings";
import ThemeIcon from "./ThemeIcon";
import { Link, NavLink } from "react-router";
import { useAuth } from "../contexts/AuthContext";
import { useTranslation } from "react-i18next";

const navigationItems = [
    {
        id: "offers",
        to: "/offers",
        labelKey: "pages.offers",
        icon: "/icons/search.svg",
        allowedRoles: ["student", "staff", "admin", "guest"],
    },
    {
        id: "saved",
        to: "/saved",
        labelKey: "pages.saved",
        icon: "/icons/heart.svg",
        allowedRoles: ["student", "guest"],
    },
    {
        id: "applications",
        to: "/applications",
        labelKey: "pages.applications",
        icon: "/icons/briefcase.svg",
        allowedRoles: ["student", "guest"],
    },
    {
        id: "profile",
        to: "/profile",
        labelKey: "pages.profile",
        icon: "/icons/user.svg",
        allowedRoles: ["student"],
    },
    {
        id: "friends",
        to: "/friends",
        labelKey: "pages.friends",
        icon: "/icons/users.svg",
        allowedRoles: ["student"],
    },
    {
        id: "pending-offers",
        to: "/admin/pending-offers",
        labelKey: "pages.pendingOffers",
        icon: "/icons/pending-offers.svg",
        allowedRoles: ["staff", "admin"],
    },
    {
        id: "students",
        to: "/admin/students",
        labelKey: "pages.students",
        icon: "/icons/students-search.svg",
        allowedRoles: ["staff", "admin"],
    },
    {
        id: "analytics",
        to: "/admin/analytics",
        labelKey: "pages.analytics",
        icon: "/icons/analytics.svg",
        allowedRoles: ["staff", "admin"],
    },
    {
        id: "resources",
        to: "/resources",
        labelKey: "pages.resources",
        icon: "/icons/book.svg",
        allowedRoles: ["student", "staff", "admin"],
    },
    {
        id: "submit",
        to: "/submit",
        labelKey: "pages.submit",
        icon: "/icons/plus.svg",
        allowedRoles: ["student", "staff", "admin", "guest"],
    },
    {
      id: "createAdmin",
      to: "/admin/create",
      labelKey: "createAdmin.title",
      icon: "/icons/admin-create.svg",
      allowedRoles: ["staff", "admin"]
    },
]

export default function Sidebar()
{
    const { t } = useTranslation();
    const { user } = useAuth();

    let name = "";
    let role = t("login.guest");

    if (user)
    {
        name = user.login;
        role = user.role;

        if (user.student_profile)
            name = `${user.student_profile.first_name} ${user.student_profile.last_name}`

        if (user.role === "student")
            role = t("roles.student");
        else if (user.role === "staff")
            role = t("roles.staff");
        else if (user.role === "admin")
            role = t("roles.admin");
    }

    const visibleItems = navigationItems.filter((item) => item.allowedRoles.includes(user ? user.role : "guest"));
    
    const authButtonClass = `flex min-h-10 w-full shrink-0 items-center justify-center rounded border border-outline bg-surface px-3 py-2 text-sm font-medium text-ink
        hover:bg-subtle focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

    return (
        <aside className="flex w-full shrink-0 flex-col gap-6 bg-sidebar p-4
            md:sticky md:top-0 md:h-dvh md:w-56 md:self-start md:overflow-y-auto">
            <div className="flex h-12 shrink-0 justify-center items-center gap-3">
                <ThemeIcon src="/icons/logo-42.svg" alt="42" width={46} height={32.2767} />
                <span className="text-[21px] leading-[30px] font-semibold">Jobboard</span>
            </div>
                <p className="h-7 shrink-0 truncate rounded bg-surface px-2 text-center text-[12px] leading-7 font-medium">
                    {role}
                </p>

                <nav aria-label={t("common.mainNavigation")}>
                    <ul className="flex flex-col gap-1">
                        {visibleItems.map((item) => (
                            <li key={item.id}>
                                <NavLink to={item.to}
                                        className={({isActive}) =>
                                            `flex min-h-11 items-center gap-3 rounded-[4px] p-2 text-[13px] leading-[19px] font-medium
                                            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent
                                            ${isActive ? "bg-tint text-accent" : "text-muted"}
                                            `
                                        }
                                >
                                    <ThemeIcon src={item.icon} darkSrc={item.id === "createAdmin" ? "/icons/dark/admin-create.svg" : undefined} className="text-muted" />
                                    <span>{t(item.labelKey)}</span>
                                </NavLink>
                            </li>
                        ))}
                    </ul>
                </nav>

                <div className="flex flex-col gap-6 md:mt-auto">
                    <SidebarSettings />
                    <div className="flex flex-col gap-3">
                        {user && (
                            <Link to="/profile" className="rounded p-2 hover:bg-subtle">
                                <p className="truncate text-sm font-medium text-ink">
                                    {name}
                                </p>
                                <p className="truncate text-xs text-muted">
                                    {user.login}
                                </p>
                            </Link>
                        )}

                        {!user && (
                            <Link to="/login" className={authButtonClass}>
                                {t("login.submit")}
                            </Link>
                        )}
                    </div>
                </div>
        </aside>
    )
}
