/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   PreferencesForm.tsx                                :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/22 19:43:31 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 12:19:00 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useId, useState, useContext } from "react";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";
import { NotificationsContext } from "../contexts/NotificationsContext";

import type { FormEvent } from "react";
import type { FilterOption } from "./SearchBar";

export default function PreferencesForm()
{
    const { t } = useTranslation();
    const { user, refreshProfile, clearSession } = useAuth();
    const formId = useId();

    const [isOpen, setIsOpen] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    const [isSubmitting, setIsSubmitting] = useState(false);

    const [contractOptions, setContractOptions] = useState<FilterOption[]>([]);
    const [errorKey, setErrorKey] = useState<string | null>(null);
    const [saved, setSaved] = useState(false);

    const buttonClass =
        `min-h-11 rounded border border-outline bg-surface
        px-4 py-2 text-sm font-medium text-ink
        enabled:hover:bg-subtle disabled:cursor-wait disabled:opacity-60
        focus-visible:outline-2 focus-visible:outline-offset-2
        focus-visible:outline-accent`;

    const checkboxClass =
        `h-4 w-4 shrink-0 accent-accent
        focus-visible:outline-2 focus-visible:outline-offset-2
        focus-visible:outline-accent`;


     const remoteOptions = [
        { value: 0, label: t("offerDetails.onSite") },
        { value: 1, label: t("offerDetails.hybrid") },
        { value: 2, label: t("offerDetails.fullRemote") },
    ];

    const notificationsContext = useContext(NotificationsContext);

    if (notificationsContext === null)
    {
        throw new Error("NotificationsProvider is missing");
    }

    const { addNotification } = notificationsContext;

    async function handleOpen()
    {
        if (!user?.student_profile || isLoading || isSubmitting) return;

        setErrorKey(null);
        setSaved(false);
        setIsLoading(true);

        try {
            const response = await fetch("/api/offer-filter-options", {
                credentials: "same-origin",
            });

            if (response.status === 401)
            {
                clearSession();
                return;
            }

            if (!response.ok)
            {
                setErrorKey("profilePreferences.loadFailed");
                return;
            }

            const data: { contractOptions: FilterOption[] } =
                await response.json();

            setContractOptions(data.contractOptions);
            setIsOpen(true);
        }
        catch {
            setErrorKey("profilePreferences.loadFailed");
        }
        finally {
            setIsLoading(false);
        }
    }

    async function handleSubmit(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();

        if (!user?.student_profile || isSubmitting) return;

        setErrorKey(null);
        setSaved(false);

        const formData = new FormData(event.currentTarget);
        const desiredRoles = String(formData.get("desired-roles") ?? "").split("\n").map((role) => role.trim()).filter((role) => role !== "");
        
        if (desiredRoles.some((role) => role.length > 120))
        {
            setErrorKey("profilePreferences.roleTooLong");
            return;
        }

        const contractTypeIds = formData.getAll("contract_type_ids").map((value) => Number(value));
        const remoteLevels = formData.getAll("accepted_remote_levels").map((value) => Number(value));

        setIsSubmitting(true);

        try {
            const response = await fetch("/api/profile/edit", {
                method: "PATCH",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    student_update: {
                        desired_roles: desiredRoles,
                        contract_type_ids: contractTypeIds,
                        accepted_remote_levels: remoteLevels,
                    },
                }),
            });

            if (response.status === 401)
            {
                clearSession();
                return;
            }

            if (response.status === 400 || response.status === 422)
            {
                setErrorKey("profilePreferences.invalidFields");
                return;
            }

            if (!response.ok)
            {
                setErrorKey("profilePreferences.failed");
                return;
            }

            addNotification("notifications.preferencesUpdated");
            setIsOpen(false);

            try {
                await refreshProfile();
                setSaved(true);
            }
            catch {
                setErrorKey("profilePreferences.refreshFailed");
            }
        }
        catch {
            setErrorKey("profilePreferences.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    if (!user?.student_profile) return null;

    return (
        <div className="mt-4">
            {!isOpen ? (
                <button type="button" onClick={handleOpen} disabled={isLoading || isSubmitting}
                    className={`${buttonClass} w-full`}
                >
                    {t(isLoading ? "profilePreferences.loading" : "profilePreferences.edit")}
                </button>
            ) : (
                <form onSubmit={handleSubmit} className="rounded-lg border border-outline bg-surface p-4">
                    <fieldset disabled={isSubmitting} className="min-w-0 space-y-5">
                        <div>
                            <label htmlFor={`${formId}-roles`} className="mb-2 block text-sm font-medium">
                                {t("profileOverview.desiredRoles")}
                            </label>
                            <textarea id={`${formId}-roles`} name="desired-roles" defaultValue={user?.student_profile.desired_roles?.join("\n") ?? ""}
                                rows={4} autoFocus
                                className="w-full min-w-0 resize-y rounded border border-outline bg-surface px-3 py-2 text-sm text-ink
                                    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                            />

                            <p id={`${formId}-roles-hint`} className="mt-2 text-sm text-muted">
                                {t("profilePreferences.rolesHint")}
                            </p>
                        </div>

                        <fieldset className="min-w-0">
                            <legend className="mb-2 text-sm font-medium">
                                {t("profileOverview.contractTypes")}
                            </legend>

                            {contractOptions.length === 0 ? (
                                <p className="text-sm text-muted">
                                    {t("profilePreferences.noContracts")}
                                </p>
                            ) : (
                                <div className="space-y-1">
                                    {contractOptions.map((option) => (
                                        <label key={option.value}
                                            className="flex min-h-11 cursor-pointer items-center gap-3 rounded px-2 py-2 text-sm hover:bg-subtle">
                                                <input type="checkbox" name="contract_type_ids" value={option.value}
                                                    defaultChecked={user?.student_profile?.contract_types.some((item) => item.contract_type.id === Number(option.value))}
                                                    className={checkboxClass}
                                                />

                                                <span className="min-w-0 break-words">
                                                    {option.label}
                                                </span>
                                        </label>
                                    ))}
                                </div>
                            )}
                        </fieldset>

                        <fieldset className="min-w-0">
                            <legend className="mb-2 text-sm font-medium">
                                {t("profileOverview.remoteLevels")}
                            </legend>
                            
                            <div className="space-y-1">
                                {remoteOptions.map((option) => (
                                    <label key={option.value}
                                        className="flex min-h-11 cursor-pointer items-center gap-3 rounded px-2 py-2 text-sm hover:bg-subtle">
                                        <input type="checkbox" name="accepted_remote_levels" value={option.value}
                                            defaultChecked={user?.student_profile?.accepted_remote_levels.includes(option.value)}
                                            className={checkboxClass}
                                        />

                                        <span className="min-w-0 break-words">
                                            {option.label}
                                        </span>
                                    </label>
                                ))}
                            </div>
                        </fieldset>

                        <div className="flex flex-wrap justify-end gap-3">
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
                    {t("profilePreferences.saved")}
                </p>
            )}
        </div>
    );
}