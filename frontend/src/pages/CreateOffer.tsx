import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Link, useNavigate } from "react-router";
import { useTranslation } from "react-i18next";
import { useAuth } from "../contexts/AuthContext";
import { RemoteLevel } from "../types/jobOffer";
import { inputClass, primaryClass, secondaryClass } from "../components/authStyles";

// ============================================================================
// 1. Types des options chargées depuis le backend
// ============================================================================

export interface SelectOption {
    value: string;
    label: string;
}

export interface CompanyOption {
    id: number;
    name: string;
    url_website: string | null;
    url_logo: string | null;
}

export interface SelectedSkill {
    id: number;
    name: string;
    is_necessary: boolean;
}

// ============================================================================
// 2. État du formulaire côté React (ce que l'utilisateur saisit)
// ============================================================================

export interface JobOfferFormData {
    title: string;
    description: string;
    application_url: string;
    start_date: string; // "YYYY-MM-DD"
    expires_at: string; // "YYYY-MM-DD"

    // Gestion de l'entreprise : existante ou nouvelle
    isNewCompany: boolean;
    companyId: string;
    newCompanyName: string;
    newCompanyWebsite: string;
    newCompanySiren: string;

    // Relations optionnelles (IDs en string pour les balises <select>)
    contract_type_id: string;
    location_id: string;
    experience_id: string;
    remote_level: string; // "", "0", "1", "2"

    // Salaires
    salary_min: string;
    salary_max: string;

    // Compétences sélectionnées
    skills: SelectedSkill[];
}

// ============================================================================
// 3. Contrat d'envoi JSON vers le backend (JobOfferIn FastAPI)
// ============================================================================

export interface JobOfferInPayload {
    title: string;
    description: string;
    application_url: string;
    start_date: string;
    expires_at?: string | null;

    company:
    | { id: number }
    | {
        name: string;
        url_website?: string | null;
        siren?: string | null;
    };

    location?: { id: number } | null;
    contract_type?: { id: number } | null;
    experience?: { id: number } | null;
    remote_level?: RemoteLevel | null;
    salary_min?: number | null;
    salary_max?: number | null;

    skills: Array<{
        skill: { id: number };
        is_necessary: boolean;
    }>;
}

export const initialFormData: JobOfferFormData = {
    title: "",
    description: "",
    application_url: "",
    start_date: "",
    expires_at: "",
    isNewCompany: false,
    companyId: "",
    newCompanyName: "",
    newCompanyWebsite: "",
    newCompanySiren: "",
    contract_type_id: "",
    location_id: "",
    experience_id: "",
    remote_level: "",
    salary_min: "",
    salary_max: "",
    skills: [],
};

interface FormFieldProps {
    label: string;
    id: string;
    required?: boolean;
    error?: string;
    hint?: string;
    children: React.ReactNode;
}

function FormField({ label, id, required, error, hint, children }: FormFieldProps) {
    return (
        <div>
            <label
                htmlFor={id}
                className="flex items-center justify-between text-sm font-medium text-ink"
            >
                <span>
                    {label} {required && <span className="text-red-500">*</span>}
                </span>
                {hint && <span className="text-xs font-normal text-muted">{hint}</span>}
            </label>
            {children}
            {error && <p className="text-xs font-medium text-red-500">{error}</p>}
        </div>
    );
}

export default function CreateOffer() {
    const { t } = useTranslation();
    const navigate = useNavigate();
    const { user } = useAuth();

    const [formData, setFormData] = useState<JobOfferFormData>(initialFormData);
    const [errors, setErrors] = useState<Record<string, string>>({});
    const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
    const [submitError, setSubmitError] = useState<string | null>(null);

    const [contracts, setContracts] = useState<SelectOption[]>([]);
    const [skillsList, setSkillsList] = useState<SelectOption[]>([]);
    const [experiences, setExperiences] = useState<SelectOption[]>([]);
    const [companies, setCompanies] = useState<CompanyOption[]>([]);
    const [loadingOptions, setLoadingOptions] = useState<boolean>(true);
    const [loadError, setLoadError] = useState<string | null>(null);

    // Recherche de localisation (autocomplétion /api/locations?q=...)
    const [locationQuery, setLocationQuery] = useState("");
    const [locationResults, setLocationResults] = useState<SelectOption[]>([]);
    const [selectedLocationLabel, setSelectedLocationLabel] = useState<string>("");
    const [isSearchingLocation, setIsSearchingLocation] = useState(false);

    // Compétence en cours de sélection avant ajout
    const [selectedSkillInput, setSelectedSkillInput] = useState<string>("");

    const tomorrowDate = (() => {
        const d = new Date();
        d.setDate(d.getDate() + 1);
        return d.toISOString().split("T")[0];
    })();
}