/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   App.jsx                                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/01 00:36:05 by arouland          #+#    #+#             */
/*   Updated: 2026/10/07 10:48:39 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import Sidebar from "./components/Sidebar";
import OffersPage from "./pages/OffersPage";

export default function App()
{
    return (
      <div className="flex min-h-screen flex-col bg-surface font-sans text-ink md:flex-row">
        <Sidebar />
        <div className="min-w-0 flex-1">
            <OffersPage />
        </div>
      </div>
    );
}