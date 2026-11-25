/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ProfilePictureForm.tsx                             :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/19 11:37:46 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 12:17:07 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useState, useContext } from "react";
import { NotificationsContext } from "../contexts/NotificationsContext";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

import type { FormEvent } from "react";

const MAX_FILE_SIZE = 5 * 1024 * 1024;

export default function ProfilePictureForm()
{
    const { t } = useTranslation();
    const { user, refreshProfile, clearSession } = useAuth();

    const [isSubmitting, setIsSubmitting] = useState(false);
    const [errorKey, setErrorKey] = useState<string | null>(null);
    const [successKey, setSuccessKey] = useState<string | null>(null);

    const buttonClass =
        `min-h-11 rounded border border-outline bg-surface px-4 py-2 text-sm font-medium text-ink
            enabled:hover:bg-subtle disabled:cursor-wait disabled:opacity-60
            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent
        `;

    const notificationsContext = useContext(NotificationsContext);

    if (notificationsContext === null)
    {
        throw new Error("NotificationsProvider is missing");
    }

    const { addNotification } = notificationsContext;

    async function handleUpload(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();

        if (!user || isSubmitting) return;

        setErrorKey(null);
        setSuccessKey(null);

        const form = event.currentTarget;
        const formData = new FormData(form);
        const file = formData.get("file");

        if (!(file instanceof File) || file.size === 0 || !["image/png", "image/jpeg"].includes(file.type))
        {
            setErrorKey("profilePicture.invalidFile");
            return ;
        }

        if (file.size > MAX_FILE_SIZE)
        {
            setErrorKey("profilePicture.tooLarge");
            return ;
        }

        setIsSubmitting(true);

        try {
            const response = await fetch("/api/profile-picture", {
                method: "PUT",
                credentials: "same-origin",
                body: formData,
            });

            if (response.status === 401)
            {
                clearSession();
                return;
            }

            if (response.status === 413)
            {
                setErrorKey("profilePicture.tooLarge");
                return ;
            }

            if (response.status === 415 || response.status === 422)
            {
                setErrorKey("profilePicture.invalidFile");
                return ;
            }

            if (!response.ok)
            {
                setErrorKey("profilePicture.failed");
                return ;
            }

            addNotification("notifications.pictureSaved");
            form.reset();

            try {
                await refreshProfile();
                setSuccessKey("profilePicture.uploaded");
            }
            catch {
                setErrorKey("profilePicture.refreshFailed");
            }
        }
        catch {
            setErrorKey("profilePicture.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    async function handleDelete()
    {
        if (!user || isSubmitting) return;

        setErrorKey(null);
        setSuccessKey(null);
        setIsSubmitting(true);

        try {
            const response = await fetch("/api/profile-picture", {
                method: "DELETE",
                credentials: "same-origin",
            });

            if (response.status === 401)
            {
                clearSession();
                return ;
            }

            if (!response.ok)
            {
                setErrorKey("profilePicture.failed");
                return ;
            }

            addNotification("notifications.pictureDeleted");

            try {
                await refreshProfile();
                setSuccessKey("profilePicture.deleted");
            }
            catch {
                setErrorKey("profilePicture.refreshFailed");
            }
        }
        catch {
            setErrorKey("profilePicture.failed");
        }
        finally {
            setIsSubmitting(false);
        }

    }

    if (!user) return null;

    return (
        <div className="mt-6 border-t border-outline pt-5">
            <h3 className="text-base font-semibold">
                {t("profilePicture.title")}
            </h3>

            <form onSubmit={handleUpload} className="mt-3">
                <fieldset disabled={isSubmitting} className="min-w-0 space-y-3">
                    <div>
                        <label htmlFor="profile-picture-file" className="sr-only">
                            {t("profilePicture.choose")}
                        </label>

                        <input id="profile-picture-file" name="file" type="file" accept="image/png, image/jpeg" required aria-describedby="profile-picture-hint"
                            className="block w-full min-w-0 rounded text-sm text-muted
                                file:mr-3 file:min-h-11 file:rounded file:border file:border-outline file:bg-surface file:px-3 file:py-2 file:text-sm file:font-medium file:text-ink
                                focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                        />

                        <p id="profile-picture-hint" className="mt-2 text-sm text-muted">
                            {t("profilePicture.hint")}
                        </p>
                    </div>

                    <div className="flex flex-col gap-3 sm:flex-row">
                        <button type="submit" className={buttonClass}>
                            {t(isSubmitting ? "profilePicture.loading" : "profilePicture.upload")}
                        </button>

                        {user?.profile_picture_url && (
                            <button type="button"
                                className={buttonClass}
                                onClick={handleDelete}>
                                {t("profilePicture.remove")}
                            </button>
                        )}
                    </div>
                </fieldset>
            </form>

            {errorKey && (
                <p role="alert" className="mt-3 text-sm">
                    {t(errorKey)}
                </p>
            )}

            {successKey && (
                <p role="status" className="mt-3 text-sm">
                    {t(successKey)}
                </p>
            )}
        </div>
    )
}
