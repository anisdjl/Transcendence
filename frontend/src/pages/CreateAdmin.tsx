import { Navigate } from "react-router";
import { useTranslation } from "react-i18next";
import { useRef, useState } from "react";
import type { FormEvent } from "react";
import { useAuth } from "../contexts/AuthContext";

type BackendValidationIssue = {
    loc?: unknown[];
    type?: string;
};

function getBackendErrorKey(status: number, detail: unknown): string {
    if (status === 401)
        return "createAdmin.sessionExpired";
    if (status === 403)
        return "createAdmin.forbidden";
    if (status === 429)
        return "createAdmin.rateLimited";

    if (detail === "Email already used")
        return "createAdmin.emailUsed";
    if (detail === "Login already used")
        return "createAdmin.loginUsed";

    if (Array.isArray(detail)) {
        const issues = detail as BackendValidationIssue[];
        const emailIssue = issues.find((issue) => issue.loc?.includes("email"));
        if (emailIssue)
            return "createAdmin.invalidEmail";

        const loginIssue = issues.find((issue) => issue.loc?.includes("login_staff"));
        if (loginIssue?.type === "missing")
            return "createAdmin.loginRequired";

        return "createAdmin.validationError";
    }

    return "createAdmin.serverError";
}

export default function CreateAdminPage() {
    const { user, loading } = useAuth();
    const { t } = useTranslation();
    const [loginStaff, setLoginStaff] = useState("");
    const [email, setEmail] = useState("");
    const [isSubmitting, setIsSubmitting] = useState(false);
    const submitLock = useRef(false);
    const [errorKey, setErrorKey] = useState("");
    const [isSuccess, setIsSuccess] = useState(false);

    async function handleSubmit(e: FormEvent<HTMLFormElement>) {
        e.preventDefault();
        if (submitLock.current)
            return;

        const normalizedLogin = loginStaff.trim();
        const normalizedEmail = email.trim();
        const emailInput = e.currentTarget.elements.namedItem("email");

        if (!normalizedLogin) {
            setIsSuccess(false);
            setErrorKey("createAdmin.loginRequired");
            return;
        }
        if (!normalizedEmail) {
            setIsSuccess(false);
            setErrorKey("createAdmin.emailRequired");
            return;
        }
        if (emailInput instanceof HTMLInputElement && !emailInput.validity.valid) {
            setIsSuccess(false);
            setErrorKey("createAdmin.invalidEmail");
            return;
        }

        submitLock.current = true;
        setIsSubmitting(true);
        try {
            const response = await fetch("/api/auth/register/staff", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                credentials: "same-origin",
                body: JSON.stringify({
                    login_staff: normalizedLogin,
                    email: normalizedEmail,
                }),
            });

            if (!response.ok) {
                const data = await response.json().catch(() => null) as { detail?: unknown } | null;
                setIsSuccess(false);
                setErrorKey(getBackendErrorKey(response.status, data?.detail));
                return;
            }

            setErrorKey("");
            setIsSuccess(true);
            setLoginStaff("");
            setEmail("");
        } catch {
            setIsSuccess(false);
            setErrorKey("createAdmin.networkError");
        } finally {
            submitLock.current = false;
            setIsSubmitting(false);
        }
    }

    if (loading) {
        return (
            <div className="mx-auto w-full max-w-[540px] py-6 sm:py-12" aria-busy="true">
                <div className="flex flex-col gap-5 rounded-lg border border-outline bg-surface p-4 sm:p-6">
                    <div className="h-7 w-2/3 rounded bg-subtle" />
                    <div className="flex flex-col gap-1.5">
                        <div className="h-4 w-16 rounded bg-subtle" />
                        <div className="h-11 w-full rounded bg-subtle" />
                    </div>
                    <div className="flex flex-col gap-1.5">
                        <div className="h-4 w-20 rounded bg-subtle" />
                        <div className="h-11 w-full rounded bg-subtle" />
                    </div>
                    <div className="h-11 w-full rounded bg-subtle" />
                </div>
            </div>
        );
    }

    if (!user)
        return <Navigate to="/login" replace />;

    if (user.role !== "admin" && user.role !== "staff")
        return <Navigate to="/offers" replace />;

    const inputClass = "min-h-11 w-full rounded border border-outline bg-surface px-3 py-2 text-sm text-ink placeholder:text-muted focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

    return (
        <div className="mx-auto w-full max-w-[540px] py-6 sm:py-12">
            <div className="flex flex-col gap-5 rounded-lg border border-outline bg-surface p-4 sm:p-6">
                <h1 className="text-xl font-semibold text-ink">
                    {t("createAdmin.title")}
                </h1>

                <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-4">
                    <div className="flex flex-col gap-1.5">
                        <label htmlFor="login_staff" className="text-sm font-medium text-ink">
                            {t("createAdmin.loginLabel")}
                        </label>
                        <input
                            id="login_staff"
                            name="login_staff"
                            type="text"
                            value={loginStaff}
                            onChange={(e) => setLoginStaff(e.target.value)}
                            placeholder={t("createAdmin.loginPlaceholder")}
                            className={inputClass}
                            autoComplete="username"
                            required
                        />
                    </div>

                    <div className="flex flex-col gap-1.5">
                        <label htmlFor="email" className="text-sm font-medium text-ink">
                            {t("createAdmin.emailLabel")}
                        </label>
                        <input
                            id="email"
                            name="email"
                            type="email"
                            value={email}
                            onChange={(e) => setEmail(e.target.value)}
                            placeholder={t("createAdmin.emailPlaceholder")}
                            className={inputClass}
                            autoComplete="email"
                            required
                        />
                    </div>

                    <button
                        type="submit"
                        aria-disabled={isSubmitting}
                        aria-busy={isSubmitting}
                        className="mt-2 min-h-11 rounded bg-primary px-4 py-2 text-sm font-semibold text-[#182824] hover:opacity-90 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                    >
                        {t("createAdmin.submit")}
                    </button>
                </form>

                {(errorKey || isSuccess) && (
                    <div aria-live="polite" aria-atomic="true">
                        {errorKey && (
                            <p role="alert" className="rounded border border-red-500/40 bg-red-500/10 p-3 text-sm text-red-500">
                                {t(errorKey)}
                            </p>
                        )}
                        {isSuccess && (
                            <p role="status" className="rounded border border-emerald-500/40 bg-emerald-500/10 p-3 text-sm text-emerald-500">
                                {t("createAdmin.success")}
                            </p>
                        )}
                    </div>
                )}
            </div>
        </div>
    );
}
