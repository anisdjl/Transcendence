/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   router.jsx                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/09 12:01:19 by arouland          #+#    #+#             */
/*   Updated: 2026/10/09 17:15:45 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { createBrowserRouter, Navigate } from "react-router"
import App from "../App.jsx"
import OffersPage from "../pages/OffersPage"

function PagePlaceholder({title})
{
    return (
        <header className="flex flex-col min-h-12 items-center">
            <h1 className="text-[32px] leading-[45px] font-semibold">{title}</h1>
            <p className="text-[32px] text-[red]">EN CONSTRUCTION...</p>
        </header>
    );
}

export const router = createBrowserRouter([
    {
        path: "/",
        element: <App />,
        children: [
            {
                index: true,
                element: <Navigate to="/offers" replace />,
            },
            {
                path: "offers",
                element: <OffersPage />,
                handle: { title: "Offres d'emploi"},
            },
            {
                path: "saved",
                element: <PagePlaceholder title="Offres sauvegardées" />,
                handle: { title: "Offres sauvegardées"},
            },
            {
                path: "applications",
                element: <PagePlaceholder title="Mes candidatures" />,
                handle: { title: "Mes candidatures"},
            },
            {
                path: "profile",
                element: <PagePlaceholder title="Mon profil" />,
                handle: { title: "Mon profil"},
            },
            {
                path: "resources",
                element: <PagePlaceholder title="RTFM & ressources" />,
                handle: { title: "RTFM & ressources" },
            },
            {
                path: "submit",
                element: <PagePlaceholder title="Proposer une offre" />,
                handle: { title: "Proposer une offre" },
            },
            {
                path: "*",
                element: <PagePlaceholder title="Page introuvable" />,
                handle: { title: "Page introuvable" },
            },
        ]
    }
]);