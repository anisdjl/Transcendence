/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   Topbar.tsx                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/08 15:05:14 by arouland          #+#    #+#             */
/*   Updated: 2026/10/10 12:19:24 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import ThemeIcon from "./ThemeIcon"
import { useTranslation } from "react-i18next"

type TopbarProps = {
    pageTitle: string;
    streakCount: number;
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
                <button type="button" aria-label={t("common.streak", { count: streakCount })}
                    className="flex h-11 w-[72px] items-center justify-center gap-2">
                    <img src="/icons/flame.svg" alt="" className="shrink-0" />
                    <span className="flex size-10 shrink-0 items-center justify-center rounded-full border-[1.5px] border-primary bg-tint text-[20px] leading-7 font-bold text-primary">
                        {streakCount}    
                    </span>    
                </button>

                <button type="button" aria-label={t("common.notifications")} className="flex size-9 items-center justify-center">
                    <ThemeIcon src="/icons/bell.svg" width={20} height={20} className="text-muted" />
                </button>
            </div>
        </div>
    )
}