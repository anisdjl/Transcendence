import { Link, Navigate, useLocation } from "react-router";
import { useTranslation } from "react-i18next";
import { useRef, useState } from "react";
import type { FormEvent } from "react";
import { RegisterError, useAuth } from "../contexts/AuthContext";
import { authScreenClass, inputClass, primaryClass, secondaryClass } from "../components/authStyles";

type RegisterErrorKey =
    | "register.emailUsed"
    | "register.loginUsed"
    | "register.weakPassword"
    | "register.passwordMismatch"
    | "register.invalidEmail"
    | "register.validation"
    | "register.rateLimited"
    | "register.serverError"
    | "login.networkError";


function isStrongPassword(password: string): boolean
{
    return password.length >= 8
        && /[A-Z]/.test(password)
        && /[a-z]/.test(password)
        && /\d/.test(password)
        && /[!-/:-@[-`{-~]/.test(password);
}

type FieldProps = {
    id: string;
    name: string;
    label: string;
    type?: string;
    autoComplete?: string;
    placeholder?: string;
    describedBy?: string;
    disabled: boolean;
};

function Field({ id, name, label, type = "text", autoComplete, placeholder, describedBy, disabled }: FieldProps)
{
    return (
        <div className="flex flex-col gap-2">
            <label htmlFor={id} className="text-sm font-medium">
                {label}
            </label>
            <input id={id} name={name} type={type} autoComplete={autoComplete} placeholder={placeholder}
                aria-describedby={describedBy} required disabled={disabled} className={inputClass}
                autoCapitalize={type === "text" ? "none" : undefined} spellCheck={false} />
        </div>
    );
}

export default function RegisterPage()
{
    const { t } = useTranslation();
    const { user, loading, register } = useAuth();
    const location = useLocation();
    const [isSubmitting, setIsSubmitting] = useState(false);
    const submitLock = useRef(false);
    const [errorKey, setErrorKey] = useState<RegisterErrorKey | null>(null);
    const [accountCreated, setAccountCreated] = useState(false);

    const from = location.state?.from;
    const redirectTo = typeof from === "string" ? from : "/offers";

    async function handleSubmit(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();
        if (submitLock.current)
            return;

        const formData = new FormData(event.currentTarget);
        const value = (key: string) => String(formData.get(key) ?? "");

        const password = value("password");

        if (password !== value("passwordConfirm"))
        {
            setErrorKey("register.passwordMismatch");
            return;
        }
        if (!isStrongPassword(password))
        {
            setErrorKey("register.weakPassword");
            return;
        }

        submitLock.current = true;
        setIsSubmitting(true);
        setErrorKey(null);

        try {
            await register({
                first_name: value("firstName").trim(),
                last_name: value("lastName").trim(),
                login_stud: value("login").trim(),
                email: value("email").trim(),
                campus: value("campus").trim(),
                password,
            });

            setAccountCreated(true);
        }
        catch (error)
        {
            if (error instanceof RegisterError)
            {
                if (error.code === "registerFailed")
                    setErrorKey("register.serverError");
                else
                    setErrorKey(`register.${error.code}`);
            }
            else if (error instanceof TypeError)
                setErrorKey("login.networkError");
            else
                setErrorKey("register.serverError");
        }
        finally {
            submitLock.current = false;
            setIsSubmitting(false);
        }
    }

    if (loading)
    {
        return (
            <main className={authScreenClass}>
                <p role="status">{t("login.checkingSession")}</p>
            </main>
        );
    }

    if (user && !isSubmitting)
    {
        if (!accountCreated)
        {
            return <Navigate to={redirectTo} replace />;
        }
        return (
            <main className={authScreenClass}>
                <section aria-labelledby="register-success-title"
                    className="w-full max-w-[540px] rounded-lg border border-outline bg-surface p-5 sm:p-8"
                >
                    <h1 id="register-success-title" className="text-2xl font-semibold">
                        {t("register.successTitle")}
                    </h1>

                    <p role="status" className="mt-3 text-sm text-muted">
                        {t("register.successMessage")}
                    </p>

                    <Link to={redirectTo} replace
                        className={`${primaryClass} mt-6 flex items-center justify-center text-center`}
                    >
                        {t("register.continue")}
                    </Link>
                </section>
            </main>
        );
    }

    return (
        <main className={authScreenClass}>
            <section aria-labelledby="register-title" className="w-full max-w-[540px]">
                <form className="flex flex-col gap-5 rounded-lg border border-outline bg-surface p-4 sm:p-6"
                    aria-busy={isSubmitting}
                    onSubmit={handleSubmit}
                >
                    <h1 id="register-title" className="text-[22px] leading-[30px] font-semibold text-ink">
                        {t("pages.register")}
                    </h1>

                    <div className="grid gap-5 sm:grid-cols-2">
                        <Field id="register-first-name" name="firstName" label={t("register.firstName")}
                            autoComplete="given-name" disabled={isSubmitting} />
                        <Field id="register-last-name" name="lastName" label={t("register.lastName")}
                            autoComplete="family-name" disabled={isSubmitting} />
                    </div>

                    <Field id="register-login" name="login" label={t("register.login")}
                        autoComplete="username" placeholder={t("register.loginPlaceholder")} disabled={isSubmitting} />

                    <Field id="register-email" name="email" type="email" label={t("register.email")}
                        autoComplete="email" placeholder={t("register.emailPlaceholder")} disabled={isSubmitting} />

                    <Field id="register-campus" name="campus" label={t("register.campus")}
                        placeholder={t("register.campusPlaceholder")} disabled={isSubmitting} />

                    <Field id="register-password" name="password" type="password" label={t("login.password")}
                        autoComplete="new-password" describedBy="register-password-hint" disabled={isSubmitting} />
                    <p id="register-password-hint" className="-mt-3 text-xs text-muted">
                        {t("register.passwordHint")}
                    </p>

                    <Field id="register-password-confirm" name="passwordConfirm" type="password" label={t("register.passwordConfirm")}
                        autoComplete="new-password" disabled={isSubmitting} />

                    {errorKey && (
                        <p role="alert" className="rounded border border-outline bg-subtle p-3 text-sm text-ink">
                            {t(errorKey)}
                        </p>
                    )}

                    <button type="submit" disabled={isSubmitting} className={primaryClass}>
                        {isSubmitting ? t("register.loading") : t("register.submit")}
                    </button>

                    <Link to="/login" state={{ from: redirectTo }} className={secondaryClass}>
                        {t("register.backToLogin")}
                    </Link>
                </form>
            </section>
        </main>
    );
}
