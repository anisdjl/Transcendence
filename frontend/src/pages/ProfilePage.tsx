/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ProfilePage.tsx                                    :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/27 14:46:46 by arouland          #+#    #+#             */
/*   Updated: 2026/10/27 16:52:58 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";

export default function ProfilePage()
{
    const { t } = useTranslation();
    const { user } = useAuth();

    if (!user)
    {
        return null;
    }

    let role = user.role;
    if (user.role === "student")
        role = t("roles.student");
    else if (user.role === "staff")
        role = t("roles.staff");
    else if (user.role === "admin")
        role = t("roles.admin");

    return (
        <section className="w-full max-w-3xl">
            <h1 className="mb-6 text-3xl font-semibold">
                {t("pages.profile")}
            </h1>

            <dl className="grid grid-cols-1 gap-6 rounded-lg border border-outline bg-surface p-4 sm:grid-cols-2 sm:p-6">
                {user.student_profile && (
                    <>
                        <div>
                            <dt className="text-sm text-muted">
                                {t("profile.firstName")}
                            </dt>
                            <dd className="mt-1 break-words font-medium">
                                {user.student_profile.first_name}
                            </dd>
                        </div>

                        <div>
                            <dt className="text-sm text-muted">
                                {t("profile.lastName")}
                            </dt>
                            <dd className="mt-1 break-words font-medium">
                                {user.student_profile.last_name}
                            </dd>
                        </div>
                    </>
                )}

                <div>
                    <dt className="text-sm text-muted">
                        {t("profile.username")}
                    </dt>
                    <dd className="mt-1 break-words font-medium">
                        {user.login}
                    </dd>
                </div>

                <div>
                    <dt className="text-sm text-muted">
                        {t("profile.email")}
                    </dt>
                    <dd className="mt-1 break-words font-medium">
                        {user.email}
                    </dd>
                </div>

                <div>
                    <dt className="text-sm text-muted">
                        {t("profile.role")}
                    </dt>
                    <dd className="mt-1 font-medium">
                        {role}
                    </dd>
                </div>

            </dl>
        </section>
    )
}