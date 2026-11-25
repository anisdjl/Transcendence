/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   EducationForm.tsx                                  :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/22 14:54:36 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 12:15:54 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useId, useState, useContext } from "react";
import { NotificationsContext } from "../contexts/NotificationsContext";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

import type { FormEvent } from "react";

interface Education {
    id: number;
    title: string;
    school: string | null;
    degree: string | null;
    field_of_study: string | null;
    description: string | null;
    start_date: string | null;
    end_date: string | null;
}

interface EducationFormProps {
    education?: Education;
}

export default function EducationForm({education,}: EducationFormProps)
{
    const { t } = useTranslation();
    const { user, refreshProfile, clearSession } = useAuth();

    const formId = useId();

    const [isOpen, setIsOpen] = useState(false);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [isCurrent, setIsCurrent] = useState(false);
    const [errorKey, setErrorKey] = useState<string | null>(null);
    const [saved, setSaved] = useState(false);

    const inputClass = 
        `min-h-11 w-full rounded border border-outline bg-surface px-3 py-2 text-sm text-ink
            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

    const buttonClass = 
        `min-h-11 rounded border border-outline bg-surface px-4 py-2 text-sm font-medium text-ink
            enabled:hover:bg-subtle disabled:cursor-wait disabled:opacity-60
            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

    const notificationsContext = useContext(NotificationsContext);

    if (notificationsContext === null)
    {
        throw new Error("NotificationsProvider is missing");
    }

    const { addNotification } = notificationsContext;

    async function handleSubmit(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();

        if (!user?.student_profile || isSubmitting) return;

        setErrorKey(null);
        setSaved(false);

        const formData = new FormData(event.currentTarget);

        const title = String(formData.get("title") ?? "").trim();
        const school = String(formData.get("school") ?? "").trim();
        const degree = String(formData.get("degree") ?? "").trim();

        const fieldOfStudy = String(formData.get("field_of_study") ?? "").trim();
        const description = String(formData.get("description") ?? "").trim();
        const startDate = String(formData.get("start_date") ?? "").trim();
        const endDate = isCurrent ? null : String(formData.get("end_date") ?? "").trim() || null;

        if (!title)
        {
            setErrorKey("profileEducation.invalidFields");
            return ;
        }

        if (startDate && endDate && endDate < startDate)
        {
            setErrorKey("profileEducation.invalidDates");
            return ;
        }

        setIsSubmitting(true);

        try {
            const url = education ? `/api/profile/education/${education.id}`: "/api/profile/education";

            const response = await fetch(url, {
                method: education ? "PATCH" : "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    title,
                    school: school || null,
                    degree: degree || null,
                    field_of_study: fieldOfStudy || null,
                    description: description || null,
                    start_date: startDate || null,
                    end_date: endDate,
                }),
            });

            if (response.status === 401)
            {
                clearSession();
                return ;
            }

            if (response.status === 400 || response.status === 422)
            {
                setErrorKey("profileEducation.invalidFields");
                return;
            }

            if (!response.ok)
            {
                setErrorKey("profileEducation.failed");
                return;
            }

            addNotification(education ? "notifications.educationUpdated" : "notifications.educationCreated");
            setIsOpen(false);

            try {
                await refreshProfile();
                setSaved(true);
            }
            catch {
                setErrorKey("profileEducation.refreshFailed");
            }
        }
        catch {
            setErrorKey("profileEducation.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    async function handleDelete()
    {
        if (!education || isSubmitting) return;
        
        const confirmed = window.confirm(t("profileEducation.confirmDelete", {title: education.title,}));

        if (!confirmed) return;

        setErrorKey(null);
        setSaved(false);
        setIsSubmitting(true);

        try {
            const response = await fetch(`/api/profile/education/${education.id}`, {
                method: "DELETE",
                credentials: "same-origin",
            });

            if (response.status === 401)
            {
                clearSession();
                return;
            }

            if (!response.ok)
            {
                setErrorKey("profileEducation.failed");
                return;
            }

            addNotification("notifications.educationDeleted");
            setIsOpen(false);

            try {
                await refreshProfile();
            }
            catch {
                setErrorKey("profileEducation.refreshFailed");
            }
        }
        catch {
            setErrorKey("profileEducation.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    if (!user?.student_profile) return null;

    return (
        <div className="mt-4">
            {!isOpen ? (
                <div className="flex flex-wrap gap-3">
                    <button type="button" disabled={isSubmitting} className={buttonClass}
                        onClick={() => {
                            setErrorKey(null);
                            setSaved(false);
                            setIsCurrent(education ? education.end_date === null : false);
                            setIsOpen(true);
                        }}
                    >
                        {t(education ? "profileEducation.edit" : "profileEducation.add")}
                    </button>

                    {education && (
                        <button type="button" disabled={isSubmitting} onClick={handleDelete}
                            className="min-h-11 rounded border border-transparent px-4 py-2 text-sm font-medium text-red-600
                                enabled:hover:border-red-500/30 enabled:hover:bg-red-500/10 disabled:cursor-wait disabled:opacity-60
                                focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-500
                                dark:text-red-400"
                        >
                            {t("profileEducation.delete")}
                        </button>
                    )}
                </div>
            ) : (
                <form onSubmit={handleSubmit} className="rounded-lg border border-outline bg-subtle p-4 sm:p-5">
                    <fieldset disabled={isSubmitting} className="grid min-w-0 gap-x-5 gap-y-5 sm:grid-cols-2">
                        <div className="min-w-0 sm:col-span-2">
                            <label htmlFor={`${formId}-title`}
                                className="mb-2 block text-sm font-medium">
                                {t("profileEducation.title")}
                                <span aria-hidden="true" className="ml-1 text-red-500">
                                    *
                                </span>
                            </label>

                            <input id={`${formId}-title`} name="title" type="text" defaultValue={education?.title ?? ""} maxLength={120} required autoFocus className={inputClass} />
                        </div>

                        <div className="min-w-0 sm:col-span-2">
                            <label htmlFor={`${formId}-school`} className="mb-2 block text-sm font-medium">
                                {t("profileEducation.school")}
                            </label>

                            <input id={`${formId}-school`} name="school" type="text" defaultValue={education?.school ?? ""} maxLength={120} className={inputClass} />
                        </div>

                        <div className="min-w-0">
                            <label htmlFor={`${formId}-degree`} className="mb-2 block text-sm font-medium">
                                {t("profileEducation.degree")}
                            </label>

                            <input id={`${formId}-degree`} name="degree" type="text" defaultValue={education?.degree ?? ""} maxLength={120} className={inputClass} />
                        </div>

                        <div className="min-w-0">
                            <label htmlFor={`${formId}-field`} className="mb-2 block text-sm font-medium">
                                {t("profileEducation.fieldOfStudy")}
                            </label>

                            <input id={`${formId}-field`} name="field_of_study" type="text" defaultValue={education?.field_of_study ?? ""} maxLength={120} className={inputClass} />
                        </div>

                        <div className="min-w-0">
                            <label htmlFor={`${formId}-start`} className="mb-2 block text-sm font-medium">
                                {t("profileEducation.startDate")}
                            </label>

                            <input id={`${formId}-start`} name="start_date" type="date" defaultValue={education?.start_date ?? ""} className={inputClass} />
                        </div>

                        <div className="min-w-0">
                            <label htmlFor={`${formId}-end`} className="mb-2 block text-sm font-medium">
                                {t("profileEducation.endDate")}
                            </label>


                            <input id={`${formId}-end`} name="end_date" type="date" defaultValue={education?.end_date ?? ""} disabled={isCurrent} className={`${inputClass} disabled:cursor-not-allowed disabled:bg-subtle disabled:text-muted`} />

                            <label htmlFor={`${formId}-current`} className="mt-2 flex min-h-11 cursor-pointer items-center gap-3 text-sm text-muted">
                                <input id={`${formId}-current`} type="checkbox" checked={isCurrent} 
                                    onChange={(event) => {
                                        setIsCurrent(event.currentTarget.checked);
                                        setErrorKey(null);
                                    }}
                                    className="h-4 w-4 shrink-0 accent-accent
                                        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                                />
                                {t("profileEducation.current")}
                            </label>
                        </div>

                        <div className="min-w-0 sm:col-span-2">
                            <label htmlFor={`${formId}-description`} className="mb-2 block text-sm font-medium">
                                {t("profileEducation.description")}
                            </label>

                            <textarea id={`${formId}-description`} name="description" defaultValue={education?.description ?? ""} rows={4} maxLength={1000}
                                className={`${inputClass} resize-y`}
                            />
                        </div>

                    
                        <div className="flex flex-col gap-3 sm:col-span-2 sm:flex-row sm:justify-end">
                            <button type="button" className={buttonClass} 
                                onClick={() => {
                                    setIsOpen(false);
                                    setErrorKey(null);  
                                }}
                            >
                                {t("profileEdit.cancel")}
                            </button>

                            <button type="submit" className={buttonClass}>
                                {t(isSubmitting ? "profileEdit.saving" : "profileEdit.save")}
                            </button>
                        </div>

                    </fieldset>
                </form>
            )}

            {errorKey && (
                <p role="alert" className="mt-3 text-sm">
                    {t(errorKey)}
                </p>
            )}

            {saved && (
                <p role="status" className="mt-3 text-sm text-accent">
                    {t("profileEducation.saved")}
                </p>
            )}
        </div>
    )
}