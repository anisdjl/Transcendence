import { Link, Navigate, useLocation } from "react-router";
import { useTranslation } from "react-i18next"
import { useState } from "react"
import type { FormEvent } from "react"
import { useAuth  } from "../contexts/AuthContext";

import ThemeIcon from "../components/ThemeIcon";


export default function CreateAdminPage()
{
    const { user, loading } = useAuth();
    const { t } = useTranslation();
    
    if (loading) {
        return <div className="p-6 text-sm text-muted">Loading...</div>;
    }
    if (!user || user.role !== "admin" && user.role !== "staff") {
        return <Navigate to="/offers" replace/>;
    }
    const inputClass =
    "min-h-11 w-full rounded border border-outline bg-surface px-3 py-2 text-sm text-ink placeholder:text-muted focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";


    return (
    <div className="mx-auto w-full max-w-[540px] py-6 sm:py-12">
        <div className="flex flex-col gap-5 rounded-lg border border-outline bg-surface p-4 sm:p-6">
        <h1 className="text-xl font-semibold text-ink">
            {t("createAdmin.title")}
        </h1>

        <form className="flex flex-col gap-4">
            <div className="flex flex-col gap-1.5">
            <label htmlFor="login_staff" className="text-sm font-medium text-ink">
                Login
            </label>
            <input
                id="login_staff"
                type="text"
                placeholder="ex: jdupont"
                className={inputClass}
                required
            />
            </div>

            <div className="flex flex-col gap-1.5">
            <label htmlFor="email" className="text-sm font-medium text-ink">
                Email
            </label>
            <input
                id="email"
                type="email"
                placeholder="admin@exemple.com"
                className={inputClass}
                required
            />
            </div>

            <button
            type="submit"
            className="mt-2 min-h-11 rounded bg-primary px-4 py-2 text-sm font-semibold text-[#182824] hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
            >
            {t("createAdmin.submit")}
            </button>
        </form>
        </div>
    </div>
    );
}