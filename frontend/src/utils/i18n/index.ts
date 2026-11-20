/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   index.ts                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/09 18:56:54 by arouland          #+#    #+#             */
/*   Updated: 2026/10/10 12:30:19 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import i18n from "i18next";
import { initReactI18next } from "react-i18next";
import { resources } from "./resources";
import { cgu } from "./cgu";
import { policy } from "./policy";

export const languages = [
    {code:"fr", label:"FR", name:"Français"},
    {code:"en", label:"EN", name:"English"},
    { code: "es", label: "ES", name: "Español" },
];

const storageKey = "language";

function getInitialLanguage() : string
{
    try {
        const savedLanguage = localStorage.getItem(storageKey);
        if (savedLanguage !== null && languages.some((language) => language.code === savedLanguage))
            return savedLanguage;
    }
    catch {
        // si stockage indisponible
    }
    
    return "en";
}

function syncLanguage(language : string) 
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
    resources:{
      fr: { ...resources.fr, cgu: cgu.fr, policy: policy.fr },
      en: { ...resources.en, cgu: cgu.en, policy: policy.en },
      es: { ...resources.es, cgu: cgu.es, policy: policy.es },
    },
    ns: ["translation", "cgu", "policy"],
    defaultNS: "translation",
    lng: getInitialLanguage(), 
    fallbackLng: "en",
    supportedLngs: languages.map((language) => language.code),
    interpolation: {
        escapeValue: false,
    },
});
