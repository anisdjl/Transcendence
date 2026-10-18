/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   SearchBar.tsx                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/08 17:26:46 by arouland          #+#    #+#             */
/*   Updated: 2026/10/18 16:34:24 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import {useEffect, useId, useRef, useState} from "react"
import type { FormEvent } from "react";
import { useTranslation } from "react-i18next";

import ThemeIcon from "./ThemeIcon"

export type OfferSearch = {
    query: string;
    contractTypeIds: string[];
    locationIds: string[];
    skillIds: string[];
    experienceLevels: string[];
};

export type FilterOption = {
    value: string;
    label: string;
}

type SearchBarProps = {
    search: OfferSearch;
    onChange: (search: OfferSearch) => void;
    onSearch: (search : OfferSearch) => void;    
    
    contractOptions: FilterOption[];
    locationOptions: FilterOption[];
    skillOptions: FilterOption[];
    experienceOptions: FilterOption[];
};

type MultiSelectFilterProps = {
    label: string;
    options: FilterOption[];
    selectedValues: string[];
    onChange: (values: string[]) => void;
    searchable?: boolean;
};

const focusStyle = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

function MultiSelectFilter({label, options, selectedValues, onChange, searchable = false} : MultiSelectFilterProps)
{
    const { t } = useTranslation();
    const [optionQuery, setOptionQuery] = useState("");
    const detailsRef = useRef<HTMLDetailsElement>(null);
    const summaryRef = useRef<HTMLElement>(null);

    useEffect(() => {
        function handlePointerDown(event: PointerEvent) 
        {
            const details = detailsRef.current;

            if (details && event.target instanceof Node && !details.contains(event.target))
            {
                details.open = false;
            }
        }

        document.addEventListener("pointerdown", handlePointerDown);

        return () => {
            document.removeEventListener("pointerdown", handlePointerDown);
        };
    }, []);

    function normalize(text: string)
    {
        return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
    }

    const visibleOptions = options.filter((option) => normalize(option.label).includes(normalize(optionQuery.trim())),);

    function toggle(value: string)
    {
        const nextValues = selectedValues.includes(value) ? selectedValues.filter((item) => item !== value) : [...selectedValues, value];
        onChange(nextValues);
    }

    return (
        <div className="min-w-0">
            <details ref={detailsRef} className="relative" 
                onToggle={(event) => 
                {
                    if (!event.currentTarget.open)
                        setOptionQuery("");
                }}
                // onBlur={(event) => 
                // {
                //     if (!event.currentTarget.contains(event.relatedTarget))
                //         event.currentTarget.open = false;
                // }}
                // onKeyDown={(event) => 
                // {
                    
                // }}
                >
                <summary ref={summaryRef} 
                    className={`flex`}
                >
                    <span>
                        {label}
                        {selectedValues.length > 0 && `(${selectedValues.length})`}
                    </span>
                    <span aria-hidden="true">▾</span>
                </summary>

                <div className="absolute left-0 top-full z-20 mt-2 w-full rounded border border-outline bg-surface p-2 shadow-lg">
                    {searchable && (
                        <input type="search" value={optionQuery} aria-label={t("offersUi.findOption", {label})} placeholder={t("offersUi.findOption", {label})}
                            onChange={(event) => {
                                setOptionQuery(event.target.value)
                            }}
                            onKeyDown={(event) => {
                                if (event.key === "Enter")
                                {
                                    event.preventDefault();
                                }
                            }}
                            className={`mb-2`}
                        />)}
                        
                        <fieldset className="max-h-60 overflow-y-auto">
                            <legend className="sr-only">{label}</legend>
                            {visibleOptions.length === 0 && (<p className="p-2 text-sm text-muted">{t("offersUi.noOptions")}</p>)}
                            {visibleOptions.map((option) => (
                                <label key={option.value} 
                                    className={`flex cursor-pointer items-center gap-2 rounded p-2 text-sm
                                        ${selectedValues.includes(option.value) ? "bg-tint text-accent" : "text-int hover:bg-subtle"}`}>
                                    <input type="checkbox" checked={selectedValues.includes(option.value)}
                                        onChange={() => toggle(option.value)}
                                        className={`size-4 shrink-0 accent-accent ${focusStyle}`} />
                                    <span className="min-w-0 [overflow-wrap:anywhere]">{option.label}</span>
                                </label>
                            ))}
                        </fieldset>
                </div>
            </details>
            
        </div>
    )
};

export default function SearchBar({ search, onChange, onSearch, contractOptions, locationOptions, skillOptions, experienceOptions } : SearchBarProps)
{
    const inputId = useId();
    const { t } = useTranslation();

    function handleSubmit(event :  FormEvent<HTMLFormElement>) {
        event.preventDefault();
        
        onSearch({
            ...search, query: search.query.trim(),
        });

        event.currentTarget.querySelectorAll("details").forEach((item) => {item.open = false});
        // pour fermer les volets de détails
    }

    const filters = [
        {
            key: "contractTypeIds",
            label: t("offersUi.contract"),
            options: contractOptions,
            width: "sm:w-[164px]"
        },
        {
            key: "locationIds",
            label: t("offersUi.location"),
            options: locationOptions,
            width: "sm:w-[150px]"
        },
        {
            key: "skillIds",
            label: t("offersUi.skills"),
            options: contractOptions,
            width: "sm:w-[164px]"
        },
    ] as const;

    return (
        <form role="search" aria-label={t("search.label")} onSubmit={handleSubmit}
            className="flex min-w-0 flex-col gap-3">
                <div className="flex flex-col rounded border border-outline bg-surface sm:flex-row">
                    <div className="flex h-12 min-w-0 flex-1 items-center gap-3 px-3">
                        <ThemeIcon src="/icons/search-field.svg" width={20} height={20} className="text-muted" />
                    </div>
                    <label htmlFor={inputId} className="sr-only">{t("search.placeholder")}</label>
                    <input id={inputId} name="query" type="search" value={draft.query} 
                        onChange={(event) => setDraft((current) => ({...current, query:event.target.value}))}
                        placeholder={t("search.placeholder")}
                        className="h-full min-w-0 flex-1 rounded-[2px] bg-transparent text-sm leading-5 text-ink
                            placeholder:text-muted
                            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"/>
                    <button type="submit" className="flex h-12 w-full shrink-0 cursor-pointer items-center justify-center rounded-[4px] bg-primary px-3 text-sm leading-5 font-medium text-white
                        focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent sm:w-[182px]">
                        {t("search.submit")}
                    </button>
                </div>

                <div className="flex flex-wrap items-center gap-2">
                    {filters.map((filter) => (
                        <MultiSelectFilter key={filter.key} label={filter.label} options={filter.options}
                            selectedValues={draft[filter.key] widthClassName={filter.width}}
                    ))}
                </div>

            </form>
    )
}