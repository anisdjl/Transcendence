/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   SearchBar.tsx                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/08 17:26:46 by arouland          #+#    #+#             */
/*   Updated: 2026/10/10 12:22:04 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import {useId, useState} from "react"
import ThemeIcon from "./ThemeIcon"
import { useTranslation } from "react-i18next";
import type { FormEvent } from "react";

type SearchBarProps = {
    onSearch : (query : string) => void;    
}

export default function SearchBar({ onSearch } : SearchBarProps)
{
    const inputId = useId();
    const [draftQuery, setDraftQuery] = useState("");
    const { t } = useTranslation();

    function handleSubmit(event :  FormEvent<HTMLFormElement>) {
        event.preventDefault();
        onSearch(draftQuery.trim());
    }

    return (
        <form role="search" aria-label={t("search.label")} onSubmit={handleSubmit}
            className="flex flex-col rounded-[4px] border border-outline bg-surface sm:flex-row">
                <div className="flex h-12 min-w-0 flex-1 items-center gap-3 px-3">
                    <ThemeIcon src="/icons/search-field.svg" width={20} height={20} className="text-muted" />
                    <label htmlFor={inputId} className="sr-only">{t("search.placeholder")}</label>
                    <input id={inputId} name="query" type="search" value={draftQuery} 
                        onChange={(event) => setDraftQuery(event.target.value)}
                        placeholder={t("search.placeholder")}
                        className="h-full min-w-0 flex-1 rounded-[2px] bg-transparent text-sm leading-5 text-ink
                            placeholder:text-muted
                            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"/>
                </div>
                <button type="submit" className="flex h-12 w-full shrink-0 cursor-pointer items-center justify-center rounded-[4px] bg-primary px-3 text-sm leading-5 font-medium text-white
                    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent sm:w-[182px]">
                    {t("search.submit")}
                </button>
            </form>
    )
}