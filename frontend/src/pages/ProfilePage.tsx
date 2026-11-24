/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ProfilePage.tsx                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/27 14:46:46 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 11:52:01 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useTranslation } from "react-i18next";
import { useState } from "react";
import { useAuth } from "../contexts/AuthContext";
import { useContext } from "react";
import ChangePasswordForm from "../components/ChangePasswordForm";
import TwoFactorSettings from "../components/TwoFactorSettings";
import ProfilePictureForm from "../components/ProfilePictureForm";
import ExperienceForm from "../components/ExperienceForm";
import SkillsForm from "../components/SkillsForm";
import PreferencesForm from "../components/PreferencesForm";
import CvForm from "../components/CvForm";
import DeleteAccountRequest from "../components/DeleteAccountRequest";
import { NotificationsContext } from "../contexts/NotificationsContext";
import EducationForm from "../components/EducationForm";
import ThemeIcon from "../components/ThemeIcon";

import type { FormEvent } from "react";

const AVAILABLE_BADGES = [
    {
        code: "FIRST_APPLY",
        src: "/icons/badges/first-apply.svg",
        darkSrc: "/icons/dark/first-apply.svg",
        titleKey: "badges.FIRST_APPLY.title",
        descKey: "badges.FIRST_APPLY.description",
    },
    {
        code: "FIRST_SAVE",
        src: "/icons/badges/first-save.svg",
        darkSrc: "/icons/dark/first-save.svg",
        titleKey: "badges.FIRST_SAVE.title",
        descKey: "badges.FIRST_SAVE.description",
    },
] as const;

export default function ProfilePage()
{
    const { t, i18n } = useTranslation();
    const { user, logout, refreshProfile, clearSession } = useAuth();
    const [isLoggingOut, setIsLoggingOut] = useState(false);
    const [logoutError, setLogoutError] = useState(false);

    const [failedPicture, setFailedPicture] = useState<string | null>(null);

    const [isEditing, setIsEditing] = useState(false);
    const [isSaving, setIsSaving] = useState(false);
    const [editError, setEditError] = useState<string | null>(null);
    const [profileSaved, setProfileSaved] = useState(false);

    const cardClass = "min-w-0 rounded-md border border-outline bg-surface p-5 sm:p-6"

    const inputClass = 
        `min-h-11 w-full rounded border border-outline bg-surface px-3 py-2 text-sm text-ink
        placeholder:text-muted
        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

    const buttonClass = 
        `min-h-11 rounded border border-outline bg-surface px-4 py-2 text-sm font-medium text-ink
        enabled:hover:bg-subtle
        disabled:cursor-wait disabled:opacity-60
        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`

    const context = useContext(NotificationsContext);

    if (context === null)
    {
        throw new Error(
            "ProfilePage must be used inside NotificationsProvider"
        );
    }

    const { addNotification } = context;

    async function handleLogout()
    {
        if (isLoggingOut) return;

        setIsLoggingOut(true);
        setLogoutError(false);

        try {
            await logout();
        }
        catch {
            setLogoutError(true);
        }
        finally {
            setIsLoggingOut(false);
        }
    }

    function formatDate(value: string | null)
    {
        if (!value)
            return t("profileOverview.notSpecified");

        const date = new Date(`${value}T00:00:00`);

        if (Number.isNaN(date.getTime()))
            return t("profileOverview.notSpecified");

        return date.toLocaleDateString(i18n.resolvedLanguage, {
            month: "long",
            year: "numeric",
        })
    }

    function formatEarnedDate(value: string | null | undefined)
    {
        if (!value)
            return "";

        const date = new Date(value);
        if (Number.isNaN(date.getTime()))
            return "";

        return date.toLocaleDateString(i18n.resolvedLanguage, {
            day: "numeric",
            month: "short",
            year: "numeric",
        });
    }

    async function handleSaveProfile(event: FormEvent<HTMLFormElement>)
    {
        event.preventDefault();

        if (!user || isSaving) return;

        setEditError(null);
        setProfileSaved(false);

        const formData = new FormData(event.currentTarget);

        const email = String(formData.get("email") ?? "").trim();
        const firstName = String(formData.get("first_name") ?? "").trim();
        const lastName = String(formData.get("last_name") ?? "").trim();
        const phone = String(formData.get("phone") ?? "").trim();
        const bio = String(formData.get("bio") ?? "").trim();

        if (!email || (user.student_profile && (!firstName || !lastName)))
        {
            setEditError("profileEdit.invalidFields");
            return ;
        }

        const body = {
            email,
            ...(user.student_profile ? {
                student_update: {
                    first_name: firstName,
                    last_name: lastName,
                    phone: phone || null,
                    bio: bio || null,
                },
            } : {}),
        };

        setIsSaving(true);

        try {
            const response = await fetch("/api/profile/edit", {
                method: "PATCH",
                credentials: "same-origin",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(body),
            });

            if (response.status === 401)
            {
                clearSession();
                return;
            }

            if (response.status === 409)
            {
                setEditError("profileEdit.emailUsed");
                return ;
            }

            if (response.status === 400 || response.status === 422)
            {
                setEditError("profileEdit.invalidFields")
                return ;
            }

            if (!response.ok)
            {
                setEditError("profileEdit.saveFailed")
                return ;
            }

            addNotification("notifications.profileUpdated");
            setIsEditing(false);

            try {
                await refreshProfile();
                setProfileSaved(true);
            }
            catch {
                setEditError("profileEdit.refreshFailed");
            }
        }
        catch {
            setEditError("profileEdit.saveFailed");
        }
        finally {
            setIsSaving(false);
        }
    }

    if (!user)
    {
        return null;
    }

    const profile = user.student_profile;
    const picture = user.profile_picture_url;
    const gamification = profile?.student_gamification ?? profile?.gamification;
    const xp = gamification?.xp ?? 0;
    const earnedBadges = gamification?.badges ?? [];
    const earnedBadgesMap = new Map(earnedBadges.map((b) => [b.badge_code, b]));

    const fullName = profile ? `${profile.first_name} ${profile.last_name}`.trim() || user.login : user.login;

    const initials = profile ? (
        `${profile.first_name.charAt(0)}${profile.last_name.charAt(0)}` || user.login.slice(0, 2)
    ).toUpperCase() : user.login.slice(0, 2).toUpperCase();

    let role = user.role;
    if (user.role === "student")
        role = t("roles.student");
    else if (user.role === "staff")
        role = t("roles.staff");
    else if (user.role === "admin")
        role = t("roles.admin");

    const remoteLabels: Record<number, string> = {
        0: t("offerDetails.onSite"),
        1: t("offerDetails.hybrid"),
        2: t("offerDetails.fullRemote"),
    };

    return (
        <section className="min-w-0 w-full space-y-4 text-ink">
            <h1 className="mb-6 text-3xl font-semibold">
                {t("pages.profile")}
            </h1>

            <section className={cardClass} aria-labelledby="profile-identity">
                <div className="flex flex-col gap-4 sm:flex-row sm:items-center">
                    <div aria-hidden="true" className="flex size-18 shrink-0 items-center justify-center overflow-hidden bg-primary
                        text-2xl font-semibold text-white">
                            {picture && picture !== failedPicture ? (
                                <img src={picture} alt="" className="size-full object-cover"
                                    onError={() => setFailedPicture(picture)}
                                />
                            ) : (
                                initials
                            )}
                    </div>

                    <div className="min-w-0">
                        <h2 id="profile-identity" className="break-words text-2xl font-semibold">
                            {fullName}
                        </h2>

                        <p className="mt-1 break-words text-sm text-muted">
                            {user.login}
                            {profile?.campus && ` · ${profile.campus}`}
                        </p>

                        <div className="mt-1 flex flex-wrap items-center gap-2">
                            <span className="text-sm text-muted">{role}</span>
                            {profile && (
                                <span className="inline-flex items-center rounded bg-tint px-2 py-0.5 text-xs font-semibold text-accent">
                                    {t("profileOverview.xp", { count: xp })}
                                </span>
                            )}
                        </div>
                    </div>
                </div>

                <div className="mt-6 flex flex-col gap-2 text-sm text-muted sm:flex-row sm:flex-wrap sm:gap-x-6">
                    <p className="break-words">{user.email}</p>

                    {profile?.phone && (
                        <p className="break-words">{profile.phone}</p>
                    )}
                </div>

                {profile?.bio && (
                    <p className="mt-4 whitespace-pre-wrap break-words text-sm leading-6">
                        {profile.bio}
                    </p>
                )}

                {isEditing && <ProfilePictureForm />}

                {!isEditing && (
                    <div className="mt-6 flex justify-end">
                        <button type="button" disabled={isSaving} 
                            className={`${buttonClass} w-full sm:w-auto`}
                            onClick={() => {
                                setEditError(null);
                                setProfileSaved(false);
                                setIsEditing(true);
                            }}
                        >
                            {t("profileEdit.edit")}
                        </button>
                    </div>
                )}

                {isEditing && (
                    <form onSubmit={handleSaveProfile} aria-labelledby="profile-edit-title"
                        className="mt-6 border-t border-outline pt-6">
                        <h3 id="profile-edit-title" className="text-lg font-semibold">
                            {t("profileEdit.edit")}
                        </h3>

                        <fieldset disabled={isSaving} className="mt-4 grid min-w-0 gap-4 sm:grid-cols-2">
                            <div className="min-w-0 sm:col-span-2">
                                <label htmlFor="profile-email" className="mb-2 block text-sm font-medium">{t("profile.email")}</label>
                                <input id="profile-email" name="email" type="email" autoComplete="email" defaultValue={user.email} required className={inputClass}/>
                            </div>

                            {profile && (
                                <>
                                    <div className="min-w-0">
                                        <label htmlFor="profile-first-name" className="mb-2 block text-sm font-medium">
                                            {t("profile.firstName")}
                                        </label>
                                        <input id="profile-first-name" name="first_name" type="text" autoComplete="given-name" defaultValue={profile.first_name}
                                            maxLength={120} required className={inputClass}
                                        />
                                    </div>
                                    
                                    <div className="min-w-0">
                                        <label htmlFor="profile-last-name" className="mb-2 block text-sm font-medium">
                                            {t("profile.lastName")}
                                        </label>
                                        <input id="profile-last-name" name="last_name" type="text" autoComplete="family-name" defaultValue={profile.last_name}
                                            maxLength={120} required className={inputClass}
                                        />
                                    </div>

                                    <div className="min-w-0 sm:col-span-2">
                                        <label htmlFor="profile-phone" className="mb-2 block text-sm font-medium">{t("profileEdit.phone")}</label>
                                        <input id="profile-phone" name="phone" type="tel" autoComplete="tel" defaultValue={profile.phone ?? ""} aria-describedby="profile-phone-hint" className={inputClass} placeholder="+33612345678"/>
                                        <p id="profile-phone-hint" className="mt-2 text-sm text-muted">
                                            {t("profileEdit.phoneHint")}
                                        </p>
                                    </div>

                                    <div className="min-w-0 sm:col-span-2">
                                        <label htmlFor="profile-bio" className="mb-2 block text-sm font-medium">
                                            {t("profileEdit.bio")}
                                        </label>

                                        <textarea id="profile-bio" name="bio" defaultValue={profile.bio ?? ""}
                                            maxLength={500} rows={4} className={`${inputClass} resize-y`}
                                        />
                                    </div>
                                </>
                            )}

                            <div className="flex flex-col gap-3 sm:col-span-2 sm:flex-row sm:justify-end">
                                <button type="button" className={buttonClass}
                                    onClick={() => {
                                        setIsEditing(false);
                                        setEditError(null);
                                    }}
                                >
                                    {t("profileEdit.cancel")}
                                </button>

                                <button type="submit"
                                    className="min-h-11 rounded bg-primary px-4 py-2 text-sm font-semibold text-ink
                                        enabled:hover:opacity-90
                                        disabled:cursor-wait disabled:opacity-60
                                        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                                >
                                    {t(isSaving ? "profileEdit.saving" : "profileEdit.save")}
                                </button>
                            </div>
                        </fieldset>
                    </form>
                )}

                {editError && (
                    <p role="alert" className="mt-4 text-sm">
                        {t(editError)}
                    </p>
                )}

                {profileSaved && (
                    <p role="status" className="mt-4 text-sm text-accent">
                        {t("profileEdit.saved")}
                    </p>
                )}
            </section>

            <div className={profile ? "grid gap-4 xl:grid-cols-3" : ""}>
                {profile && (
                    <div className="min-w-0 space-y-4 xl:col-span-2">
                        <section className={cardClass}>
                            <h2 className="text-xl font-semibold">
                                {t("profileOverview.cv")}
                            </h2>

                            <CvForm />
                        </section>

                        <section className={cardClass}>
                            <h2 className="text-xl font-semibold">
                                {t("profileOverview.experiences")}
                            </h2>

                            <ExperienceForm />

                            {profile.work_experiences.length === 0 ? (
                                <p className="mt-4 text-sm text-muted">
                                    {t("profileOverview.noExperiences")}
                                </p>
                            ) : (
                                <ul className="mt-6 divide-y divide-outline border-t border-outline">
                                    {profile.work_experiences.map((experience) => (
                                        <li key={experience.id} className="py-6 last:pb-0">

                                            <div className="relative min-w-0 border-outline pl-5 sm:pl-6">

                                                <div className="flex flex-wrap items-start justify-between gap-x-5 gap-y-2">
                                                    <div className="min-w-0">
                                                        <h3 className="break-words font-medium">
                                                            {experience.title}
                                                        </h3>
                                                        {experience.organization && (
                                                            <p className="mt-1 break-words text-sm font-medium text-muted">
                                                                {experience.organization}
                                                            </p>
                                                        )}
                                                    </div>

                                                    <p className="text-sm leading-6 text-muted">
                                                        {experience.start_date && (
                                                            <>
                                                                {formatDate(experience.start_date)}
                                                                {" - "}
                                                            </>
                                                        )}

                                                        {experience.end_date ? formatDate(experience.end_date) : t("profileExperience.current")}
                                                    </p>
                                                </div>

                                                {experience.description && (
                                                    <p className="mt-3 whitespace-pre-wrap break-words text-sm leading-6">
                                                        {experience.description}
                                                    </p>
                                                )}
                                                
                                                <ExperienceForm experience={experience} />
                                            </div>

                                        </li>
                                    ))}
                                </ul>
                            )}
                        </section>

                        <section className={cardClass}>
                            <h2 className="text-xl font-semibold">
                                {t("profileOverview.education")}
                            </h2>

                            <EducationForm />

                            {profile.education.length === 0 ? (
                                <p className="mt-4 text-sm text-muted">
                                    {t("profileOverview.noEducation")}
                                </p>
                            ) : (
                                <ul className="mt-6 divide-y divide-outline border-t border-outline">
                                    {profile.education.map((education) => (
                                        <li key={education.id} className="py-6 last:pb-0">
                                            <div className="relative min-w-0 border-outline pl-5 sm:pl-6">

                                                <div className="flex flex-wrap items-start justify-between gap-x-5 gap-y-2">
                                                    <div className="min-w-0">
                                                        <h3 className="break-words text-base font-semibold text-ink">
                                                            {education.title}
                                                        </h3>

                                                        {education.school && (
                                                            <p className="mt-1 break-words text-sm font-medium text-muted">
                                                                {education.school}
                                                            </p>
                                                        )}
                                                    </div>

                                                    <p className="text-sm leading-6 text-muted">
                                                        {education.start_date && (
                                                            <>
                                                                {formatDate(education.start_date)}
                                                                {" — "}
                                                            </>
                                                        )}

                                                        {education.end_date
                                                            ? formatDate(education.end_date)
                                                            : t("profileEducation.current")}
                                                    </p>
                                                </div>

                                                {(education.degree || education.field_of_study) && (
                                                    <p className="mt-3 break-words text-sm text-muted">
                                                        {education.degree}
                                                        {education.degree &&
                                                            education.field_of_study &&
                                                            " · "}
                                                        {education.field_of_study}
                                                    </p>
                                                )}

                                                {education.description && (
                                                    <p className="mt-4 whitespace-pre-wrap break-words text-sm leading-7 text-ink">
                                                        {education.description}
                                                    </p>
                                                )}

                                                <EducationForm education={education} />
                                            </div>
                                        </li>
                                    ))}
                                </ul>
                            )}
                        </section>
                    </div>
                )}

                <div className="min-w-0 space-y-4">
                    {profile && (
                        <>
                            <section className={cardClass}>
                                <div className="flex flex-wrap items-center justify-between gap-2">
                                    <h2 className="text-xl font-semibold">
                                        {t("profileOverview.gamification")}
                                    </h2>
                                    <span className="inline-flex items-center rounded bg-tint px-2.5 py-1 text-sm font-semibold text-accent">
                                        {t("profileOverview.xp", { count: xp })}
                                    </span>
                                </div>

                                <div className="mt-4 flex items-center justify-between border-b border-outline pb-4 text-sm">
                                    <span className="text-muted">{t("profileOverview.xpTitle")}</span>
                                    <span className="font-semibold text-ink">
                                        {t("profileOverview.xp", { count: xp })}
                                    </span>
                                </div>

                                <div className="mt-4">
                                    <h3 className="text-sm font-medium text-muted">
                                        {t("profileOverview.badgesTitle")}
                                    </h3>

                                    <ul className="mt-3 space-y-3">
                                        {AVAILABLE_BADGES.map((badge) => {
                                            const earned = earnedBadgesMap.get(badge.code);
                                            const isUnlocked = Boolean(earned);
                                            const earnedDate = earned?.earned_at ? formatEarnedDate(earned.earned_at) : "";

                                            return (
                                                <li
                                                    key={badge.code}
                                                    className={`flex items-center gap-3.5 rounded border border-outline p-3 ${
                                                        isUnlocked ? "bg-surface" : "bg-subtle/40 opacity-50"
                                                    }`}
                                                >
                                                    <ThemeIcon
                                                        src={badge.src}
                                                        darkSrc={badge.darkSrc}
                                                        width={48}
                                                        height={48}
                                                        alt={t(badge.titleKey)}
                                                        className={isUnlocked ? "" : "grayscale"}
                                                    />

                                                    <div className="min-w-0 flex-1">
                                                        <p className="truncate text-sm font-semibold text-ink">
                                                            {t(badge.titleKey)}
                                                        </p>
                                                        <p className="mt-0.5 text-xs text-muted">
                                                            {t(badge.descKey)}
                                                        </p>
                                                        <p className="mt-1 text-xs font-medium text-accent">
                                                            {isUnlocked
                                                                ? (earnedDate
                                                                    ? `${t("profileOverview.unlocked")} · ${earnedDate}`
                                                                    : t("profileOverview.unlocked"))
                                                                : t("profileOverview.locked")}
                                                        </p>
                                                    </div>
                                                </li>
                                            );
                                        })}
                                    </ul>
                                </div>
                            </section>

                            <section className="min-w-0 rounded-md border border-outline bg-tint p-5 sm:p-6">
                                <h2 className="text-xl font-semibold">
                                    {t("profileOverview.preferences")}
                                </h2>

                                <dl className="mt-4 space-y-4 text-sm">
                                    <div>
                                        <dt className="text-muted">
                                            {t("profileOverview.desiredRoles")}
                                        </dt>
                                        <dd className="mt-1 break-words">
                                            {profile.desired_roles?.join(" · ") || t("profileOverview.notSpecified")}
                                        </dd>
                                    </div>

                                    <div>
                                        <dt className="text-muted">
                                            {t("profileOverview.contractTypes")}
                                        </dt>
                                        <dd className="mt-1 break-words">
                                            {profile.contract_types.map((item) => item.contract_type.name).join(" · ")
                                                || t("profileOverview.notSpecified")}
                                        </dd>
                                    </div>

                                    <div>
                                        <dt className="text-muted">
                                            {t("profileOverview.remoteLevels")}
                                        </dt>
                                        <dd className="mt-1 break-words">
                                            {profile.accepted_remote_levels.map((level) => remoteLabels[level] ?? t("profileOverview.notSpecified")).join(" · ")
                                                || t("profileOverview.notSpecified")}
                                        </dd>
                                    </div>
                                </dl>
                                
                                <PreferencesForm />

                            </section>

                            <section className={cardClass}>
                                <h2 className="text-xl font-semibold">
                                    {t("profileOverview.skills")}
                                </h2>

                                {profile.skills.length === 0 ? (
                                    <p className="mt-4 text-sm text-muted">
                                        {t("profileOverview.noSkills")}
                                    </p>
                                ) : (
                                    <ul className="mt-4 flex flex-wrap gap-2">
                                        {profile.skills.map(({skill}) => (
                                            <li key={skill.id} className="max-w-full break-words rounded bg-tint px-2 py-1 text-sm text-accent">
                                                {skill.name}
                                            </li>
                                        ))}
                                    </ul>
                                )}

                                <SkillsForm />
                            </section>
                        </>
                    )}

                    <ChangePasswordForm />
                    <TwoFactorSettings />

                    <section className={cardClass}>
                        <h2 className="text-lg font-semibold">
                            {t("profileOverview.account")}
                        </h2>

                        <a href="/api/gdpr/export"
                            className="mt-4 inline-flex min-h-11 w-full items-center justify-center rounded border border-outline bg-surface px-4 py-2 text-sm font-medium text-ink
                                hover:bg-subtle focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
                        >
                            {t("profileAccount.export")}
                        </a>

                        <button type="button" onClick={handleLogout} disabled={isLoggingOut}
                            className="mt-4 min-h-11 w-full rounded border border-red-700 bg-red-700 px-4 py-2 text-sm font-medium text-white
                                enabled:hover:border-red-800 enabled:hover:bg-red-800 disabled:cursor-wait disabled:opacity-60
                                focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-red-600"
                        >
                            {t(isLoggingOut ? "login.loggingOut" : "login.logout")}
                        </button>

                        {logoutError && (
                            <p role="alert" className="mt-3 text-sm">
                                {t("login.logoutFailed")}
                            </p>
                        )}

                        <DeleteAccountRequest />
                    </section>
                </div>
            </div>
        </section>
    );
}
