/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   SearchBar.tsx                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: ymoumene <ymoumene@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/08 17:26:46 by arouland          #+#    #+#             */
/*   Updated: 2026/11/12 22:59:12 by ymoumene         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import {useEffect, useId, useRef, useState} from "react"
import type { FormEvent } from "react";
import { useTranslation } from "react-i18next";

import ThemeIcon from "./ThemeIcon"
import { ChevronDown } from "lucide-react";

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

    onLocationQueryChange: (query: string) => void;
    locationLoading: boolean;
    locationFailed: boolean;
};

type MultiSelectFilterProps = {
    label: string;
    options: FilterOption[];
    selectedValues: string[];
    onChange: (values: string[]) => void;
    searchable?: boolean;

    onQueryChange?: (query: string) => void
    loading?: boolean;
    failed?: boolean;
};

const focusStyle = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

export function MultiSelectFilter({label, options, selectedValues, onChange, searchable = false, onQueryChange, loading = false, failed = false,} : MultiSelectFilterProps)
{
    const { t } = useTranslation();
    const [query, setQuery] = useState("");
    const detailsRef = useRef<HTMLDetailsElement>(null);
    const summaryRef = useRef<HTMLElement>(null);

    useEffect(() => {
       function closeOutside(event: PointerEvent)
       {
            const details = detailsRef.current;
            if (details && event.target instanceof Node && !details.contains(event.target))
                details.open = false;
        }
        document.addEventListener("pointerdown", closeOutside);
        return () => {document.removeEventListener("pointerdown", closeOutside)};
    }, []);

    function normalize(text: string)
    {
        return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "").toLowerCase();
    }

    const visibleOptions = onQueryChange ? options : options.filter((option) => normalize(option.label).includes(normalize(query.trim())),);

    function toggle(value: string)
    {
        const nextValues = selectedValues.includes(value) ? selectedValues.filter((item) => item !== value) : [...selectedValues, value];
        onChange(nextValues);
    }

    return (
        <div className="w-full min-w-0 lg:w-[180px] lg:shrink-0 ">
            <details ref={detailsRef} className="relative group"
                onToggle={(event) =>
                {
                    if (!event.currentTarget.open)
                    {
                        setQuery("");
                        onQueryChange?.("");
                    }

                }}
                onKeyDown={(event) =>
                {
                    if (event.key === "Escape")
                    {
                        event.preventDefault();
                        if (detailsRef.current)
                            detailsRef.current.open = false;
                        summaryRef.current?.focus();
                    }
                }}
                >
                <summary ref={summaryRef}
                    className={`flex h-11 w-full sm:h-10 cursor-pointer list-none items-center justify-between gap-2 rounded border px-3 text-sm
                    [&::-webkit-details-marker]:hidden ${focusStyle} ${selectedValues.length > 0 ? "border-accent bg-tint text-accent" : "border-outline bg-surface text-ink"}`}
                >
                    <span className="min-w-0 truncate">
                        {label}
                    </span>
                        <ChevronDown className="size-4 shrink-0 text-muted group-open:rotate-180" />
                </summary>

                <div className="absolute left-0 top-full z-20 mt-2 w-full rounded border border-outline bg-surface p-2 shadow-lg">
                    {searchable && (
                        <input type="search" value={query} aria-label={t("offersUi.findOption", {label})} placeholder={t("offersUi.findOption", {label})}
                            onChange={(event) => {
                                setQuery(event.target.value)
                                onQueryChange?.(event.target.value);
                            }}
                            onKeyDown={(event) => {
                                if (event.key === "Enter")
                                {
                                    event.preventDefault();
                                }
                            }}
                            className={`mb-2 h-10 w-full min-w-0 rounded border border-outline bg-page px-2 text-sm text-ink ${focusStyle}`}
                        />)}

                        <fieldset className="max-h-60 overflow-y-auto">
                            <legend className="sr-only">{label}</legend>
                            {loading ? (
                                <p role="status" className="p-2 text-sm text-muted">
                                    {t("offersUi.loading", {
                                        defaultValue: "Loading...",
                                    })}
                                </p>
                                ) : failed ? (
                                    <p role="alert" className="p-2 text-sm text-muted">
                                        {t("offersUi.locationsError", {
                                            defaultValue: "Unable to load locations. Try another search."
                                        })}
                                    </p>
                                ) : onQueryChange && query.trim().length < 2 ? (
                                    <p className="p-2 text-sm text-muted">
                                        {t("offersUi.locationHint", {
                                            defaultValue: "Enter at least 2 characters: city or postcode.",
                                        })}
                                    </p>
                                        ) : visibleOptions.length === 0 ? (
                                            <p className="p-2 text-sm text-muted">
                                                {t("offersUi.noOptions")}
                                            </p>
                                        ) : (
                                            visibleOptions.map(option => (
                                            <label key={option.value}
                                                className={`flex cursor-pointer items-center gap-2 rounded p-2 text-sm
                                                    ${selectedValues.includes(option.value) ? "bg-tint text-accent" : "text-ink hover:bg-subtle"}`}
                                            >
                                                <input type="checkbox" checked={selectedValues.includes(option.value)}
                                                        onChange={() => toggle(option.value)}
                                                        className={`size-4 shrink-0 accent-accent ${focusStyle}`}
                                                />
                                                <span className="min-w-0 [overflow-wrap:anywhere]">
                                                    {option.label}
                                                </span>

                                            </label>
                                        ))

                                )}
                        </fieldset>
                </div>
            </details>

        </div>
    )
};

export default function SearchBar({ search, onChange, onSearch, contractOptions, locationOptions, skillOptions, experienceOptions, onLocationQueryChange, locationLoading, locationFailed } : SearchBarProps)
{
    const { t } = useTranslation();
    const inputId = useId();

    function closeMenus(form: HTMLFormElement)
    {
        form.querySelectorAll("details").forEach(menu => {menu.open = false;});
    }

    function handleSubmit(event :  FormEvent<HTMLFormElement>) {
        event.preventDefault();

        onSearch({
            ...search, query: search.query.trim(),
        });

        closeMenus(event.currentTarget);
    }

    function handleReset(event : FormEvent<HTMLFormElement>)
    {
        event.preventDefault();
        onChange({
            query: "",
            contractTypeIds: [],
            locationIds: [],
            skillIds: [],
            experienceLevels: [],
        });

        onLocationQueryChange("");
        closeMenus(event.currentTarget);;
    }

    return (
        <form role="search" aria-label={t("search.label")} onSubmit={handleSubmit} onReset={handleReset} className="flex min-w-0 flex-col gap-3">
            <div className="flex flex-col rounded border border-outline bg-surface sm:flex-row">
                <div className="flex h-12 min-w-0 flex-1 items-center gap-3 px-3">
                    <ThemeIcon src="/icons/search-field.svg" width={20} height={20} className="shrink-0 text-muted" />
                    <label htmlFor={inputId} className="sr-only">{t("search.placeholder")}</label>
                    <input id={inputId} type="search" value={search.query}
                        onChange={(event) => onChange({...search, query: event.target.value})}
                        placeholder={t("search.placeholder")}
                        className={`h-full min-w-0 flex-1 rounded bg-transparent text-sm text-ink placeholder:text-muted ${focusStyle}`}
                    />
                </div>

                <button type="submit" className={`h-12 w-full shrink-0 rounded bg-primary px-4 text-sm font-semibold
                    text-[#182824] sm:w-[182px] ${focusStyle}`}>
                    {t("search.submit")}
                </button>

            </div>

            <div className="flex min-w-0 flex-wrap items-center gap-2">

                <MultiSelectFilter label={t("offersUi.contract")} options={contractOptions} selectedValues={search.contractTypeIds}
                    onChange={(values) => onChange({...search, contractTypeIds: values})}
                />

                <MultiSelectFilter label={t("offersUi.location")} options={locationOptions} selectedValues={search.locationIds}
                    onChange={(values) => onChange({...search, locationIds: values})}
                    searchable
                    onQueryChange={onLocationQueryChange}
                    loading={locationLoading}
                    failed={locationFailed}
                />

                <MultiSelectFilter label={t("offersUi.skills")} options={skillOptions} selectedValues={search.skillIds}
                    onChange={(values) => onChange({...search, skillIds: values})}
                    searchable
                />

                <MultiSelectFilter label={t("offersUi.experience")} options={experienceOptions} selectedValues={search.experienceLevels}
                    onChange={(values) => onChange({...search, experienceLevels: values})}
                />

                <button type="reset" className={`inline-flex h-11 w-auto shrink-0 items-center justify-center rounded border border-outline bg-tint px-3 text-sm font-medium text-accent hover:border-accent sm:h-10 ${focusStyle}`}>
                    {t("offersUi.reset")}
                </button>

                {/*
                BOUTON POUR SAUVEGARDER LA RECHERCHE -> A REMETTRE PLUS TARD ?
                <button type="button" onClick={() => onSaveSearch(structuredClone({...search, query: search.query.trim(),}),)}
                    className={`flex h-10 max-w-full items-center justify-center rounded border border-outline bg-surface px-3 text-sm text-ink hover:bg-subtle sm:ml-auto ${focusStyle}`}>
                    <span className="truncate">
                        {t("offersUi.saveSearch")}
                    </span>
                </button> */}

            </div>
        </form>
    )

}
