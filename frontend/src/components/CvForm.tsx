/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   CvForm.tsx                                         :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/22 20:52:36 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 12:19:56 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useId, useState, useContext } from "react";
import { NotificationsContext } from "../contexts/NotificationsContext";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

import type { FormEvent } from "react";

export default function CvForm()
{
    const { t } = useTranslation();
    const { user, refreshProfile, clearSession } = useAuth();

    const formId = useId();
    const [isSubmitting, setIsSubmitting] = useState(false);
    const [errorKey, setErrorKey] = useState<string | null>(null);
    const [successKey, setSuccessKey] = useState<string | null>(null);
    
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

    async function handleUpload(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();

        if (!user?.student_profile || isSubmitting) return;

        setErrorKey(null);
        setSuccessKey(null);

         const form = event.currentTarget;
        const formData = new FormData(form);
        const file = formData.get("file");

        if (!(file instanceof File) || file.size === 0)
        {
            setErrorKey("profileCv.chooseFile");
            return;
        }

        const acceptedTypes = [
            "application/pdf",
            "image/png",
            "image/jpeg",
        ];

        if (!acceptedTypes.includes(file.type))
        {
            setErrorKey("profileCv.invalidType");
            return;
        }

        if (file.size > 5_000_000)
        {
            setErrorKey("profileCv.tooLarge");
            return;
        }

        setIsSubmitting(true);

        try {
            const body = new FormData();
            body.append("file", file);

            const response = await fetch("/api/post-cv", {
                method: "POST",
                credentials: "same-origin",
                body,
            });

            if (response.status === 401)
            {
                clearSession();
                return;
            }

            if (response.status === 413)
            {
                setErrorKey("profileCv.tooLarge");
                return;
            }

            if (response.status === 415)
            {
                setErrorKey("profileCv.invalidType");
                return;
            }

            if (!response.ok)
            {
                setErrorKey("profileCv.failed");
                return;
            }

            addNotification("notifications.cvSaved");
            form.reset();

            try {
                await refreshProfile();
                setSuccessKey("profileCv.saved");
            }
            catch {
                setErrorKey("profileCv.refreshFailed");
            }
        }
        catch {
            setErrorKey("profileCv.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    async function handleDelete()
    {
        if (!user?.student_profile?.cv_file || isSubmitting) return;

        if (!window.confirm(t("profileCv.confirmDelete"))) return;

        setErrorKey(null);
        setSuccessKey(null);
        setIsSubmitting(true);

        try {
            const response = await fetch("/api/delete-cv", {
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
                setErrorKey("profileCv.failed");
                return;
            }

            addNotification("notifications.cvDeleted");

            try {
                await refreshProfile();
                setSuccessKey("profileCv.deleted");
            }
            catch {
                setErrorKey("profileCv.refreshFailed");
            }
        }
        catch {
            setErrorKey("profileCv.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    if (!user?.student_profile) return null;
    
    return (
        <div className="mt-4 space-y-4">
             <p className="text-sm text-muted">
                {t(user?.student_profile.cv_file ? "profileOverview.cvAvailable" : "profileOverview.noCv")}
            </p>
            
            {user?.student_profile.cv_file && (
                <div className="flex flex-wrap gap-3">
                    <a href="/api/get-cv"
                        className={`${buttonClass} inline-flex items-center justify-center hover:bg-subtle`}>
                        {t("profileCv.download")}        
                    </a>

                    <button type="button" disabled={isSubmitting} onClick={handleDelete}
                        className="min-h-11 rounded border border-transparent px-4 py-2 text-sm font-medium text-red-600
                            enabled:hover:border-red-500/30 enabled:hover:bg-red-500/10 disabled:cursor-wait disabled:opacity-60
                            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-500
                            dark:text-red-400"
                    >
                        {t("profileCv.delete")}
                    </button>
                </div>
            )}

            <form onSubmit={handleUpload}
                className="rounded-lg border border-outline bg-subtle p-4"
            >
                <fieldset disabled={isSubmitting} className="min-w-0">
                    <label htmlFor={`${formId}-file`} className="mb-2 block text-sm font-medium">
                        {t("profileCv.file")}
                    </label>

                    <input id={`${formId}-file`} name="file" type="file" accept="application/pdf,image/png,image/jpeg" required
                        className="block w-full min-w-0 text-sm text-muted
                            file:mr-3 file:min-h-11 file:rounded file:border file:border-outline file:bg-surface file:px-3 file:py-2 file:text-ink
                            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                    />

                    <p id={`${formId}-hint`} className="mt-2 text-sm text-muted">
                        {t("profileCv.hint")}
                    </p>

                    <div className="mt-4 flex justify-end">
                        <button type="submit" className={buttonClass}>
                            {t(isSubmitting ? "profileCv.processing" : user?.student_profile.cv_file ? "profileCv.replace" : "profileCv.upload")}
                        </button>
                    </div>
                </fieldset>
            </form>

            {errorKey && (
                <p role="alert" className="text-sm">
                    {t(errorKey)}
                </p>
            )}

            {successKey && (
                <p role="status" className="text-sm text-accent">
                    {t(successKey)}
                </p>
            )}

        </div>
    );
}