/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   App.jsx                                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/01 00:36:05 by arouland          #+#    #+#             */
/*   Updated: 2026/10/10 11:47:28 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import Sidebar from "./components/Sidebar";
import Topbar from "./components/Topbar";
import { Outlet, useMatches } from "react-router";
import { useTranslation } from "react-i18next";

export default function App()
{
    const { t } = useTranslation();
    const matches = useMatches();

    const currentPage = [...matches].reverse().find((match) => match.handle?.titleKey);
    const pageTitle = currentPage? t(currentPage.handle.titleKey) : "Jobboard";
    
    return (
      <div className="flex min-h-screen flex-col bg-page font-sans text-ink md:flex-row">
        <Sidebar />
        <main className="flex min-w-0 flex-1 flex-col gap-4 px-4 pt-4 pb-8 sm:px-8">
            <Topbar pageTitle={pageTitle} streakCount={5} />
            <Outlet />
        </main>
      </div>
    );
}