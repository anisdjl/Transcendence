/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   AuthContext.tsx                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/23 22:25:01 by arouland          #+#    #+#             */
/*   Updated: 2026/10/27 12:53:31 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { createContext, useContext, useState } from "react";
import type { ReactNode } from "react";

type AuthUser = {
    id: number;
    login: string;
    email: string;
    role: string;
    student_profile?: {
        first_name: string;
        last_name: string;
    } | null;
};

type Session = {
    token: string;
    user: AuthUser;
};

type AuthContextValue = {
    user: AuthUser | null;
    token: string | null;
    login: (identifier: string, password: string, signal: AbortSignal) => Promise<void>;
    logout: () => void;
};

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({children }: { children: ReactNode })
{
    const [session, setSession] = useState<Session | null>(null);

    async function login(identifier: string, password: string, signal: AbortSignal)
    {
        const response = await fetch("/api/auth/login", {
            method: "POST",
            body: new URLSearchParams({
                username: identifier.trim(),
                password,
            }),
            signal,
        });

        if (response.status === 401)
            throw new Error("invalidCredentials");
        if (!response.ok)
            throw new Error("loginFailed");

        const data = await response.json();

        if (typeof data?.access_token !== "string" || !data.access_token)
            throw new Error("invalidResponse");

        const profileResponse = await fetch("/api/profile", {
            headers: {
                Authorization: `Bearer ${data.access_token}`,
            },
            signal
        });

        if (!profileResponse.ok)
            throw new Error("profileFailed");

        const user: AuthUser = await profileResponse.json();

        if (!user || typeof user.id !== "number" || typeof user.login !== "string" 
                || typeof user.email !== "string" || typeof user.role !== "string")
            throw new Error("invalidResponse");

        signal.throwIfAborted();
        
        setSession({token: data.access_token, user,});
    }

    function logout() {
        setSession(null);
    }

    return (
        <AuthContext.Provider value={{
            user: session?.user ?? null,
            token: session?.token ?? null,
            login,
            logout,
        }}>
            {children}
        </AuthContext.Provider>
    )
}

export function useAuth()
{
    const context = useContext(AuthContext);

    if (context === null)
        throw new Error("useAuth must be used inside AuthProvider");

    return context;
}