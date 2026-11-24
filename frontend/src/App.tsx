/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   App.tsx                                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/01 00:36:05 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 15:50:10 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import Sidebar from "./components/Sidebar";
import Topbar from "./components/Topbar";
import { Outlet, useMatches } from "react-router";
import { useTranslation } from "react-i18next";
import { isPageHandle } from "./app/pageTitles";
import { useAuth } from "./contexts/AuthContext";
import CguFooter from "./components/CguFooter";

export default function App()
{
    const { t } = useTranslation();
    const { user } = useAuth();
    const matches = useMatches();

    const currentHandle = [...matches].reverse().map((match) => match.handle).find(isPageHandle);
    const pageTitle = currentHandle? t(currentHandle.titleKey) : "Jobboard";
    const profile = user?.student_profile;
    const streakCount = profile ? profile.student_gamification?.current_streak ?? 0 : null;
    
    return (
      <div className="flex min-h-screen flex-col bg-page font-sans text-ink md:flex-row">
        <Sidebar />
        <main className="flex min-w-0 flex-1 flex-col gap-4 px-4 pt-4 pb-8 sm:px-8">
            <Topbar pageTitle={pageTitle} streakCount={streakCount} />
          <Outlet />
          <CguFooter />
        </main>
      </div>
    );
}