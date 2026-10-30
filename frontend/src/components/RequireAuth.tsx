/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   RequireAuth.tsx                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/27 10:17:44 by arouland          #+#    #+#             */
/*   Updated: 2026/10/27 11:31:19 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { Navigate, Outlet, useLocation } from "react-router";
import { useAuth } from "../contexts/AuthContext";

export default function RequireAuth()
{
    const { user } = useAuth();
    const location = useLocation();

    if (!user) {
        const from = location.pathname + location.search + location.hash;
        
        return (
            <Navigate to="/login" replace state={{ from }} />
        );
    }

    return <Outlet />
}