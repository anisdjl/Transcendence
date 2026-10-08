/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   OffersPage.jsx                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/06 12:40:25 by arouland          #+#    #+#             */
/*   Updated: 2026/10/08 21:21:17 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import Topbar from "../components/Topbar"
import SearchBar from "../components/SearchBar"

export default function OffersPage()
{
    function handleSearch(query)
    {
        //TEMP
        console.log("Recherche validée : ", query);
    }

    return (
        <main className="flex flex-col gap-4 px-4 pt-4 pb-8 sm:px-8">
            <Topbar pageTitle="Offres d'emplois" streakCount={5} />
            <header className="flex min-h-12 flex-wrap items-center justify-between gap-4">
                <h1 className="text-[32px] leading-[45px] font-semibold">Offres d'emploi</h1>
                <button type="button" className="flex h-10 w-[294px] max-w-full items-center justify-center rounded-[4px] border border-outline bg-surface px-3 text-sm leading-5 font-medium">
                    Mes recherches sauvegardées
                </button>
            </header>
            <SearchBar onSearch={handleSearch} />
        </main>   
    )
}