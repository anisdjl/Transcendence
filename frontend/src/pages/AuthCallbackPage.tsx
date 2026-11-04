/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   AuthCallbackPage.tsx                               :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/03 20:30:03 by arouland          #+#    #+#             */
/*   Updated: 2026/11/03 20:30:43 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useTranslation } from "react-i18next";

export default function AuthCallbackPage()
{
    const { t } = useTranslation();

    return <p role="status">{t("common.underConstruction")}</p>;
}
