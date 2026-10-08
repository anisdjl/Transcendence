/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   Topbar.jsx                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/08 15:05:14 by arouland          #+#    #+#             */
/*   Updated: 2026/10/08 15:49:54 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

export default function Topbar({pageTitle, streakCount})
{
    return (
        <div className="flex min-h-11 flex-wrap items-center gap-3">
            
            <nav aria-label="path">
                <ol className="flex flex-wrap items-center gap-3 text-[12px] leading-[17px]">
                    <li className="text-muted">Mon espace</li>
                    <li aria-hidden="true" className="text-muted">/</li>
                    <li aria-current="page" className="text-ink">{pageTitle}</li>
                </ol>
            </nav>

            <div className="ml-auto flex shrink-0 items-center gap-3">
                <button type="button" aria-label={`Série d'activité: ${streakCount} jours`}
                    className="flex h-11 w-[72px] items-center justify-center gap-2">
                    <img src="/icons/flame.svg" alt="" className="shrink-0" />
                    <span className="flex size-10 shrink-0 items-center justify-center rounded-full border-[1.5px] border-primary bg-tint text-[20px] leading-7 font-bold text-primary">
                        {streakCount}    
                    </span>    
                </button>

                <button type="button" aria-label="Notifications" className="flex size-9 items-center justify-center">
                    <img src="/icons/bell.svg" alt="" className="theme-icon-light shrink-0" />
                    <img src="/icons/dark/bell.svg" alt="" className="theme-icon-dark shrink-0" />
                </button>
            </div>
        </div>
    )
}