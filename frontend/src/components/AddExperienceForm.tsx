/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   AddExperienceForm.tsx                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/19 16:31:54 by arouland          #+#    #+#             */
/*   Updated: 2026/11/22 10:11:38 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useState } from "react";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";
import type { FormEvent } from "react";

export default function AddExperienceForm()
{
    const { t } = useTranslation();
    const { user, refreshProfile, clearSession } = useAuth();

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

        if (!title || (!isCurrentExperience && !endDate))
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
            const response = await fetch("/api/profile/work-experiences", {
                method: "POST",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    title,
                    organization: organisation || null,
                    description: description || null,
                    start_date: startDate || null,
                    end_date: endDate || null,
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

    if (!user?.student_profile) return null;

    return (
        <div className="mt-4">
            {!isOpen ? (
                <button type="button" disabled={isSubmitting}
                    className={`${buttonClass} w-full sm:w-auto`}
                    onClick={() => {
                        setErrorKey(null);
                        setSaved(false);
                        setIsOpen(true);
                        setIsCurrentExperience(false);
                    }}
                >
                    {t("profileExperience.add")}
                </button>
            ) : (
                <form onSubmit={handleSubmit}>
                    

                    <fieldset disabled={isSubmitting}
                        className="grid min-w-0 gap-4 sm:grid-cols-2">
                        
                        <div className="min-w-0 sm:col-span-2">
                            <label htmlFor="experience-title"
                                className="mb-2 block text-sm font-medium">
                                {t("profileExperience.title")}
                                <span aria-hidden="true" className="ml-1 text-red-500">
                                    *
                                </span>
                            </label>

                            <input id="experience-title" name="title" type="text" maxLength={120} required autoFocus className={inputClass}/>
                        </div>

                        <div className="min-w-0 sm:col-span-2">
                            <label htmlFor="experience-organization"
                                className="mb-2 block text-sm font-medium">
                                {t("profileExperience.organization")}
                            </label>

                            <input id="experience-organization" name="organisation" type="text" maxLength={120} className={inputClass}/>
                        </div>

                        <div className="min-w-0">
                            <label htmlFor="experience-start" className="mb-2 block text-sm font-medium">
                                {t("profileExperience.startDate")}
                            </label>

                            <input id="experience-start" name="start_date" type="date" className={inputClass}/>
                        </div>
                        
                        <div className="min-w-0">
                            <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
                                <span className="text-sm font-medium">
                                    {t("profileExperience.endDate")}
                                    
                                    {!isCurrentExperience && (
                                        <span aria-hidden="true" className="ml-1 text-red-500">
                                            *
                                        </span>
                                    )}
                                </span>

                                <button type="button" aria-pressed={isCurrentExperience}
                                    onClick={() => {
                                        setIsCurrentExperience(!isCurrentExperience);
                                        setErrorKey(null);
                                    }}
                                    className={`min-h-11 rounded border px-3 py-2 text-sm font-medium
                                        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent
                                        ${isCurrentExperience ? "border-accent bg-tint text-accent" : "border-outline bg-surface text-ink hover:bg-subtle"}`}
                                >
                                    {t("profileExperience.current")}
                                </button>
                            </div>


                            {!isCurrentExperience && (
                                <>
                                    <label htmlFor="experience-end" className="sr-only">
                                        {t("profileExperience.endDate")}
                                    </label>

                                    <input id="experience-end" name="end_date" type="date" required className={inputClass}/>
                                </>
                            )}
                        </div>

                        <div className="min-w-0 sm:col-span-2">
                            <label htmlFor="experience-description" className="mb-2 block text-sm font-medium">
                                {t("profileExperience.description")}
                            </label>

                            <textarea id="experience-description" name="description" rows={4} maxLength={1000} className={`${inputClass} resize-y`}/>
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