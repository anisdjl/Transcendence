/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   index.js                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/09 18:56:54 by arouland          #+#    #+#             */
/*   Updated: 2026/10/09 19:03:25 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import i18n, { init } from "i18next";
import { initReactI18next } from "react-i18next";
import { resources } from "./resources.js";

export const languages = [
    {code:"fr", label:"FR", name:"Français"},
    {code:"en", label:"EN", name:"English"},
    { code: "es", label: "ES", name: "Español" },
];

const storageKey = "language";

function getInitialLanguage()
{
    try {
        const savedLanguage = localStorage.getItem(storageKey);
        if (languages.some((language) => language.code === savedLanguage))
            return savedLanguage;
    }
    catch {
        // si stockage indisponible
    }
    
    return "en";
}

function syncLanguage(language) 
{
    document.documentElement.lang = language;

    try {
        localStorage.setItem(storageKey, language);
    }
    catch {
        
    }

}

i18n.on("languageChanged", syncLanguage);

export const i18nReady = i18n.use(initReactI18next).init({
    resources, 
    lng: getInitialLanguage(), 
    fallbackLng: "en",
    supportedLngs: languages.map((language) => language.code),
    interpolation: {
        escapeValue: false,
    },
});