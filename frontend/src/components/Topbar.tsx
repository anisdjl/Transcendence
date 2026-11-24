/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   Topbar.tsx                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/08 15:05:14 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 16:02:35 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import NotificationsMenu from "./NotificationsMenu";
import { useTranslation } from "react-i18next"

type TopbarProps = {
    pageTitle: string;
    streakCount: number | null;
};

export default function Topbar({pageTitle, streakCount} : TopbarProps)
{
    const { t } = useTranslation();

    return (
        <div className="flex min-h-12 flex-wrap items-center gap-3">
            
            <nav aria-label={t("common.breadcrumb")}>
                <ol className="flex flex-wrap items-center gap-3 text-[12px] leading-[17px]">
                    <li className="text-muted">{t("common.workspace")}</li>
                    <li aria-hidden="true" className="text-muted">/</li>
                    <li aria-current="page" className="text-ink">{pageTitle}</li>
                </ol>
            </nav>

            <div className="ml-auto flex shrink-0 items-center gap-3">
                {streakCount !== null && (
                    <div 
                        title={t("common.streak", {count: streakCount})} 
                        className="flex min-h-11 items-center justify-center gap-2"
                    >
                            <span className="sr-only">
                                {t("common.streak", {count: streakCount})}
                            </span>
                            <img src="/icons/flame.svg" alt="" className="shrink-0" />
                            <span aria-hidden="true" className="flex size-10 shrink-0 items-center justify-center rounded-full border-[1.5px] border-primary bg-tint text-[20px] leading-7 font-bold text-primary">
                                {streakCount}    
                            </span>
                    </div>
                )}
                <NotificationsMenu />
            </div>
        </div>
    )
}