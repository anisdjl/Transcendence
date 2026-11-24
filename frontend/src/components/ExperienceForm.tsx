/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ExperienceForm.tsx                                 :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/19 16:31:54 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 12:14:35 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useId, useState, useContext } from "react";
import { NotificationsContext } from "../contexts/NotificationsContext";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";
import type { FormEvent } from "react";

interface Experience {
    id: number;
    title: string;
    organization: string | null;
    description: string | null;
    start_date: string | null;
    end_date: string | null;
}

interface ExperienceFormProps {
    experience?: Experience;
}

export default function ExperienceForm({experience,}: ExperienceFormProps)
{
    const { t } = useTranslation();
    const { user, refreshProfile, clearSession } = useAuth();
    const formId = useId();

    const [isOpen, setIsOpen] = useState(false);
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [errorKey, setErrorKey] = useState<string | null>(null);
    const [saved, setSaved] = useState(false);
    const [isCurrentExperience, setIsCurrentExperience] = useState(false);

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
        const organisation = String(formData.get("organisation") ?? "").trim();
        const startDate = String(formData.get("start_date") ?? "").trim();
        const endDate = isCurrentExperience ? null : String(formData.get("end_date") ?? "").trim() || null;
        const description = String(formData.get("description") ?? "").trim();

        if (!title)
        {
            setErrorKey("profileExperience.invalidFields");
            return ;
        }

        if (startDate && endDate && endDate < startDate)
        {
            setErrorKey("profileExperience.invalidDates");
            return ;
        }

        setIsSubmitting(true);

        try {
            const url = experience ? `/api/profile/work-experiences/${experience.id}` : "/api/profile/work-experiences";

            const response = await fetch(url, {
                method: experience ? "PATCH" : "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    title,
                    organization: organisation || null,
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
                setErrorKey("profileExperience.invalidFields");
                return ;
            }

            if (!response.ok)
            {
                setErrorKey("profileExperience.failed");
                return ;
            }

            addNotification(experience ? "notifications.experienceUpdated" : "notifications.experienceCreated");
            setIsOpen(false);

            try {
                await refreshProfile();
                setSaved(true);
            }
            catch {
                setErrorKey("profileExperience.refreshFailed");
            }
        }
        catch {
            setErrorKey("profileExperience.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    async function handleDelete()
    {
        if (!experience || isSubmitting) return;

        const confirmed = window.confirm(
            t("profileExperience.confirmDelete", {
                title: experience.title,
            })
        );

        if (!confirmed) return;

        setErrorKey(null);
        setSaved(false);
        setIsSubmitting(true);

        try {
            const response = await fetch(
                `/api/profile/work-experiences/${experience.id}`, {
                    method: "DELETE",
                    credentials: "same-origin",
                }
            );

            if (response.status === 401)
            {
                clearSession();
                return ;
            }

            if (!response.ok)
            {
                setErrorKey("profileExperience.failed");
                return ;
            }

            addNotification("notifications.experienceDeleted");
            setIsOpen(false);

            try {
                await refreshProfile();
            }
            catch {
                setErrorKey("profileExperience.refreshFailed");
            }
        }
        catch {
            setErrorKey("profileExperience.failed");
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
                    <button type="button" disabled={isSubmitting}
                        className={`${buttonClass}`}
                        onClick={() => {
                            setErrorKey(null);
                            setSaved(false);
                            setIsOpen(true);
                            setIsCurrentExperience(experience ? experience.end_date === null : false);
                        }}
                    >
                        {t(experience ? "profileExperience.edit" : "profileExperience.add")}
                    </button>

                    {experience && (
                        <button type="button" disabled={isSubmitting} onClick={handleDelete}
                            className="min-h-11 rounded border border-transparent px-4 py-2 text-sm font-medium text-red-600
                                enabled:hover:border-red-500/30 enabled:hover:bg-red-500/10 disabled:cursor-wait disabled:opacity-60
                                focus-visible:outline-2 focus-visible:outline-offset-2
                                focus-visible:outline-red-500 dark:text-red-400"
                        >
                            {t("profileExperience.delete")}
                        </button>
                    )}
                
                </div>
            ) : (
                <form onSubmit={handleSubmit} className="rounded-lg border border-outline bg-subtle p-4 sm:p-5">
                    

                    <fieldset disabled={isSubmitting}
                        className="grid min-w-0 gap-x-5 gap-y-5 sm:grid-cols-2">
                        
                        <div className="min-w-0 sm:col-span-2">
                            <label htmlFor={`${formId}-title`}
                                className="mb-2 block text-sm font-medium">
                                {t("profileExperience.title")}
                                <span aria-hidden="true" className="ml-1 text-red-500">
                                    *
                                </span>
                            </label>

                            <input id={`${formId}-title`} name="title" type="text" defaultValue={experience?.title ?? ""} maxLength={120} required autoFocus className={inputClass}/>
                        </div>

                        <div className="min-w-0 sm:col-span-2">
                            <label htmlFor={`${formId}-organization`}
                                className="mb-2 block text-sm font-medium">
                                {t("profileExperience.organization")}
                            </label>

                            <input id={`${formId}-organization`} name="organisation" type="text" defaultValue={experience?.organization ?? ""} maxLength={120} className={inputClass}/>
                        </div>

                        <div className="min-w-0">
                            <label htmlFor={`${formId}-start`} className="mb-2 block text-sm font-medium">
                                {t("profileExperience.startDate")}
                            </label>

                            <input id={`${formId}-start`} name="start_date" type="date" defaultValue={experience?.start_date ?? ""} className={`${inputClass} min-w-0 max-w-full`}/>
                        </div>
                        
                        <div className="min-w-0">
                            <label htmlFor={`${formId}-end`} className="mb-2 block text-sm font-medium">
                                    {t("profileExperience.endDate")}
                            </label>

                            <input id={`${formId}-end`} name="end_date" type="date" defaultValue={experience?.end_date ?? ""}
                                disabled={isCurrentExperience} 
                                className={`${inputClass} min-w-0 max-w-full
                                    disabled:cursor-not-allowed disabled:bg-subtle disabled:text-muted `}/>

                            <label htmlFor={`${formId}-current`} className="mt-2 flex min-h-11 cursor-pointer items-center gap-3 text-sm text-muted">
                                <input id={`${formId}-current`} type="checkbox" checked={isCurrentExperience} 
                                    onChange={(event) => {
                                        setIsCurrentExperience(event.currentTarget.checked);
                                        setErrorKey(null);
                                    }}
                                    className="h-4 w-4 shrink-0 accent-accent
                                        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                                />
                                {t("profileExperience.current")}          
                            </label>
                        </div>

                        <div className="min-w-0 sm:col-span-2">
                            <label htmlFor={`${formId}-description`} className="mb-2 block text-sm font-medium">
                                {t("profileExperience.description")}
                            </label>

                            <textarea id={`${formId}-description`} name="description" defaultValue={experience?.description ?? ""} rows={4} maxLength={1000} className={`${inputClass} resize-y`}/>
                        </div>

                        <div className="flex flex-col gap-3 sm:col-span-2 sm:flex-row sm:justify-end">
                            <button type="button"
                                className={buttonClass}
                                onClick={() => {
                                    setIsOpen(false);
                                    setErrorKey(null);
                                }}
                            >
                                {t("profileEdit.cancel")}
                            </button>

                            <button type="submit"
                                className={buttonClass}>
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
                    {t("profileExperience.saved")}
                </p>
            )}
        </div>
    )
}