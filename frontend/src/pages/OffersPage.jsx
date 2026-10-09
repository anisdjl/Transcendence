/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   OffersPage.jsx                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/06 12:40:25 by arouland          #+#    #+#             */
/*   Updated: 2026/10/09 17:26:48 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import SearchBar from "../components/SearchBar"

export default function OffersPage()
{
    function handleSearch(query)
    {
        //TEMP
        console.log("Recherche validée : ", query);
    }

    return (
        <>        
            <header className="flex min-h-12 flex-wrap items-center justify-between gap-4">
                <h1 className="text-[32px] leading-[45px] font-semibold">Offres d'emploi</h1>
                <button type="button" className="flex h-10 w-[294px] max-w-full items-center justify-center rounded-[4px] border border-outline bg-surface px-3 text-sm leading-5 font-medium">
                    Mes recherches sauvegardées
                </button>
            </header>
            <SearchBar onSearch={handleSearch} />
        </>
    )
}