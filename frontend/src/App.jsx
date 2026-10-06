/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   App.jsx                                            :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/01 00:36:05 by arouland          #+#    #+#             */
/*   Updated: 2026/10/06 19:54:56 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import OffersPage from "./pages/OffersPage";

export default function App()
{
    return (
      <div className="min-h-screen bg-surface font-sans text-ink">
        <OffersPage />
      </div>
    );
}