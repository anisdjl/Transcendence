/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   SkillsForm.tsx                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/22 17:45:10 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 12:18:12 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useId, useState, useContext } from "react";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";
import { NotificationsContext } from "../contexts/NotificationsContext";

import type { FormEvent } from "react";
import type { FilterOption } from "./SearchBar";

export default function SkillsForm()
{
    const { t } = useTranslation();
    const { user, refreshProfile, clearSession } = useAuth();

    const formId = useId();

    const [isOpen, setIsOpen] = useState(false);
    const [isLoading, setIsLoading] = useState(false);
    const [isSubmitting, setIsSubmitting] = useState(false);

    const [options, setOptions] = useState<FilterOption[]>([]);
    const [selectedIds, setSelectedIds] = useState<string[]>([]);
    const [query, setQuery] = useState("");

    const [errorKey, setErrorKey] = useState<string | null>(null);
    const [saved, setSaved] = useState(false);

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
                setErrorKey("profileSkills.loadFailed");
                return;
            }

            const data: { skillOptions: FilterOption[] } =
                await response.json();

            setOptions(data.skillOptions);
            setSelectedIds(user.student_profile.skills.map(({skill}) => String(skill.id)));
            setQuery("");
            setIsOpen(true);
        }
        catch {
            setErrorKey("profileSkills.loadFailed");
        }
        finally {
            setIsLoading(false);
        }
    }
    

    function toggleSkill(id: string)
    {
        setSelectedIds((currentIds) => {
            if (currentIds.includes(id))
                return currentIds.filter((currentId) => currentId !== id);

            return [...currentIds, id];
        })
    }

    async function handleSubmit(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();

        if (!user?.student_profile || isSubmitting) return;

        setErrorKey(null);
        setSaved(false);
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
                        skill_ids: selectedIds.map((id) => Number(id)),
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
                setErrorKey("profileSkills.invalidSelection");
                return;
            }

            if (!response.ok)
            {
                setErrorKey("profileSkills.failed");
                return;
            }

            addNotification("notifications.skillsUpdated");
            setIsOpen(false);

            try {
                await refreshProfile();
                setSaved(true);
            }
            catch {
                setErrorKey("profileSkills.refreshFailed");
            }
        }
        catch {
            setErrorKey("profileSkills.failed");
        }
        finally {
            setIsSubmitting(false);
        }
    }

    if (!user?.student_profile) return null;

    const visibleOptions = options.filter((option) =>
        option.label.toLowerCase().includes(query.trim().toLowerCase())
    );

    return (
        <div className="mt-4">
            {!isOpen ? (
                <button type="button" onClick={handleOpen} disabled={isLoading || isSubmitting}
                    className={`${buttonClass} w-full`}
                >
                    {t(isLoading ? "profileSkills.loading" : "profileSkills.edit")}
                </button>
            ) : (
                <form onSubmit={handleSubmit}
                    className="rounded-lg border border-outline bg-subtle p-4"
                >
                    <fieldset disabled={isSubmitting} className="min-w-0">
                        <label htmlFor={`${formId}-search`} className="mb-2 block text-sm font-medium">
                            {t("profileSkills.search")}
                        </label>

                        <input id={`${formId}-search`} type="search" value={query}
                            onChange={(event) => {
                                setQuery(event.currentTarget.value);
                            }}
                            autoFocus
                            className="min-h-11 w-full min-w-0 rounded border border-outline bg-surface px-3 py-2 text-sm text-ink
                                focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                        />

                        <p className="mt-3 text-sm text-muted">
                            {t("profileSkills.selected", {
                                count: selectedIds.length,
                            })}
                        </p>

                         <div className="mt-3 max-h-64 overflow-y-auto rounded border border-outline bg-surface p-2">
                            {visibleOptions.length === 0 ? (
                                <p className="p-2 text-sm text-muted">
                                    {t("profileSkills.noResults")}
                                </p>
                            ) : (
                                <ul className="space-y-1">
                                    {visibleOptions.map((option) => (
                                        <li key={option.value}>
                                            <label className="flex min-h-11 cursor-pointer items-center gap-3 rounded px-2 py-2 text-sm hover:bg-subtle">
                                                <input type="checkbox" checked={selectedIds.includes(option.value)}
                                                    onChange={() => {
                                                        toggleSkill(option.value);
                                                    }}
                                                    className="h-4 w-4 shrink-0 accent-accent
                                                        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent" 
                                                />

                                                <span className="min-w-0 break-words">
                                                    {option.label}
                                                </span>
                                            </label>
                                        </li>
                                    ))}
                                </ul>
                            )}
                        </div>

                        <div className="mt-4 flex flex-wrap justify-end gap-3">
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
                    {t("profileSkills.saved")}
                </p>
            )}
        </div>
    )
}