/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   OffersPage.jsx                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/06 12:40:25 by arouland          #+#    #+#             */
/*   Updated: 2026/10/08 15:50:24 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import Topbar from "../components/Topbar"

export default function OffersPage()
{
    return (
        <main className="flex flex-col gap-4 p-4 sm:p-8">
            <Topbar pageTitle="Offres d'emplois" streakCount={5} />
            <header className="flex min-h-12 flex-wrap items-center justify-between gap-4">
                <h1 className="text-[32px] leading-[45px] font-semibold">Offres d'emploi</h1>
                <button type="button" className="flex h-10 w-[294px] max-w-full items-center justify-center rounded-[4px] border border-outline bg-surface px-3 text-sm leading-5 font-medium">
                    Mes recherches sauvegardées
                </button>
            </header>
        </main>   
    )
}