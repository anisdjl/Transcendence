/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   AuthContext.tsx                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/23 22:25:01 by arouland          #+#    #+#             */
/*   Updated: 2026/11/16 17:05:15 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { createContext, useCallback, useContext, useEffect, useState } from "react";
import type { ReactNode } from "react";

type AuthUser = {
    id: number;
    login: string;
    email: string;
    role: string;

    is_a2f_enabled: boolean;
    has_password: boolean;
    profile_picture_url: string | null;
    
    student_profile?: {
        id: number;
        first_name: string;
        last_name: string;
        campus: string;
        phone: string | null;
        bio: string | null;
        cv_file: string | null;

        desired_roles : string[] | null;
        accepted_remote_levels: number[];

        contract_types: {
            contract_type: {
                id: number;
                name: string;
            };
        }[];

        skills: {
            skill: {
                id: number;
                name: string;
                slug: string;
            };
        }[];

        work_experiences: {
            id: number;
            title: string;
            organization: string | null;
            description: string | null;
            start_date: string | null;
            end_date: string | null;
        }[];

        education: {
            id: number;
            title: string;
            school: string | null;
            degree: string | null;
            field_of_study: string | null;
            description: string | null;
            start_date: string | null;
            end_date: string | null;
        }[];

        student_gamification?: {
            xp: number;
            level: number;
            current_streak: number;
            longest_streak: number;
            last_activity: string | null;
            badges: {
                badge_code: string;
                earned_at: string;
            }[];
        } | null;

        gamification?: {
            xp: number;
            level: number;
            current_streak: number;
            longest_streak: number;
            last_activity: string | null;
            badges: {
                badge_code: string;
                earned_at: string;
            }[];
        } | null;

    } | null;
};

export type RegisterPayload = {
    first_name: string;
    last_name: string;
    login_stud: string;
    email: string;
    password: string;
    campus: string;
};

export type RegisterErrorCode = "emailUsed" | "loginUsed" | "weakPassword" | "invalidEmail" | "validation" | "rateLimited" | "registerFailed";

export class RegisterError extends Error {
    code: RegisterErrorCode;

    constructor(code: RegisterErrorCode) {
        super(code);
        this.code = code;
    }
}

function getRegisterErrorCode(status: number, detail: unknown): RegisterErrorCode
{
    if (status === 429)
        return "rateLimited";
    if (detail === "Email already used")
        return "emailUsed";
    if (detail === "Login already used")
        return "loginUsed";
    if (detail === "Invalid password")
        return "weakPassword";
    if (status === 422 && Array.isArray(detail))
    {
        const emailIssue = detail.some((issue) => Array.isArray(issue?.loc) && issue.loc.includes("email"));
        return emailIssue ? "invalidEmail" : "validation";
    }
    return "registerFailed";
}

type AuthContextValue = {
    user: AuthUser | null;
    loading: boolean;
    sessionError: boolean;
    login: (identifier: string, password: string, code?: string) => Promise<boolean>;
    loginWith42: (code: string) => Promise<boolean>;
    register: (payload: RegisterPayload) => Promise<void>;
    logout: () => Promise<void>;
    clearSession: () => void;
    refreshProfile: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

async function getProfile(): Promise<AuthUser | null>
{
    const response = await fetch("/api/profile", {
        credentials: "same-origin",
    });

    if (response.status === 401)
        return null;

    if (!response.ok)
        throw new Error("profileFailed");

    const user = await response.json();
    if (!user || typeof user.id !== "number" || typeof user.login !== "string" || typeof user.email !== "string" 
        || typeof user.role !== "string" || typeof user.is_a2f_enabled !== "boolean" || typeof user.has_password !== "boolean" 
        || (user.profile_picture_url !== null && typeof user.profile_picture_url !== "string"))
        throw new Error("invalidResponse");

    return user;
}

export function AuthProvider({ children }: { children: ReactNode })
{
    const [user, setUser] = useState<AuthUser | null>(null);
    const [loading, setLoading] = useState(true);
    const [sessionError, setSessionError] = useState(false);

    // Un 401 signifie que l'utilisateur en mémoire n'est plus connecté.
    const clearSession = useCallback(() => {
        setUser(null);
        setSessionError(false);
    }, []);

    const refreshProfile = useCallback(async (): Promise<void> => {
        const profile = await getProfile();

        if (profile === null)
        {
            clearSession();
            throw new Error("sessionExpired");
        }

        setUser(profile);
        setSessionError(false);
    }, [clearSession]);

    useEffect(() => {
        let active = true;

        async function restoreSession() {
            try {
                const profile = await getProfile();

                if (active)
                    setUser(profile);
            }
            catch {
                if (active)
                    setSessionError(true);
            }
            finally {
                if (active)
                    setLoading(false);
            }
        }

        restoreSession();

        return () => {active = false};
    }, []);

    async function login(identifier: string, password: string, twoFaCode?:string): Promise<boolean>
    {
        let response;

        if (twoFaCode !== undefined)
        {
            response = await fetch("/api/auth/login/verify-2fa-code", {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({ code: twoFaCode.trim() }),
            });
        }
        else
        {
            response = await fetch("/api/auth/login", {
                method: "POST",
                credentials: "same-origin",
                body: new URLSearchParams({
                    username: identifier.trim(),
                    password,
                }),
            });
        }

        if ( twoFaCode !== undefined && response.status === 400)
            throw new Error("invalidCode");
        if ( twoFaCode !== undefined && (response.status === 401 || response.status === 403))
            throw new Error("codeExpired");
        if (response.status === 401)
            throw new Error("invalidCredentials");
        if (!response.ok)
            throw new Error("loginFailed");

        const data = await response.json();

        if (data.require_2fa === true)
            return true;

        if (data.require_2fa !== false)
            throw new Error("invalidResponse");

        const profile = await getProfile();
        if (!profile)
            throw new Error("profileFailed");

        setUser(profile);
        setSessionError(false);

        return false;
    }

    const loginWith42 = useCallback(async (code: string): Promise<boolean> => {
        const response = await fetch("/api/auth/42/login", {
            method: "POST",
            credentials: "same-origin",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({ code }),
        });

        if (!response.ok)
            throw new Error("oauthFailed");

        const data = await response.json();

        if (data.require_2fa === true)
            return true;

        const profile = await getProfile();
        if (!profile)
            throw new Error("profileFailed");

        setUser(profile);
        setSessionError(false);

        return false;
    }, [])

    async function register(payload: RegisterPayload): Promise<void>
    {
        const response = await fetch("/api/auth/register/student", {
            method: "POST",
            credentials: "same-origin",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(payload),
        });

        if (!response.ok)
        {
            let detail: unknown = null;
            try {
                detail = (await response.json())?.detail;
            }
            catch {
                detail = null;
            }
            throw new RegisterError(getRegisterErrorCode(response.status, detail));
        }

        // Le backend pose déjà le cookie access_token : on récupère le profil
        const profile = await getProfile();
        if (!profile)
            throw new RegisterError("registerFailed");

        setUser(profile);
        setSessionError(false);
    }

    async function logout(): Promise<void>
    {
        const response = await fetch("/api/auth/logout", {
            method: "POST",
            credentials: "same-origin",
        });

        if (!response.ok)
            throw new Error("logoutFailed");

        setUser(null);
        setSessionError(false);
    }

    return (
        <AuthContext.Provider value={{ user, loading, sessionError, login, loginWith42, register, logout, clearSession, refreshProfile }}>
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth()
{
    const context = useContext(AuthContext);

    if (context === null)
        throw new Error("useAuth must be used inside AuthProvider");

    return context;
}
