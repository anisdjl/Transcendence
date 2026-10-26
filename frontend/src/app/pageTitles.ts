/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   pageTitles.ts                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/10 12:23:10 by arouland          #+#    #+#             */
/*   Updated: 2026/10/10 12:24:57 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { resources } from "../utils/i18n/resources";

export type PageTitleKey = `pages.${keyof typeof resources.en.translation.pages}`;

export type PageHandle = {
    titleKey: PageTitleKey;
}

export function pageHandle(titleKey: PageTitleKey) : PageHandle { return {titleKey} };

export function isPageHandle(value: unknown): value is PageHandle {
  if (
    typeof value !== "object" ||
    value === null ||
    !("titleKey" in value)
  ) {
    return false;
  }

  const key = value.titleKey;

  return (
    typeof key === "string" &&
    key.startsWith("pages.") &&
    Object.prototype.hasOwnProperty.call(
      resources.en.translation.pages,
      key.slice("pages.".length),
    )
  );
}