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
        <div className="flex flex-col gap-1.5">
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

    // ========================================================================
    // Handlers de mise à jour des champs
    // ========================================================================

    const handleChange = (
        e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement | HTMLTextAreaElement>
    ) => {
        const target = e.target;
        const name = target.name;
        const value =
            target.type === "checkbox" ? (target as HTMLInputElement).checked : target.value;

        setFormData((prev) => ({
            ...prev,
            [name]: value,
        }));

        if (errors[name]) {
            setErrors((prev) => {
                const next = { ...prev };
                delete next[name];
                return next;
            });
        }
    };

    const handleAddSkill = (skillIdStr: string) => {
        const skillId = Number(skillIdStr);
        if (!skillId) return;

        if (formData.skills.some((s) => s.id === skillId)) return;

        const found = skillsList.find((s) => s.value === skillIdStr);
        if (!found) return;

        setFormData((prev) => ({
            ...prev,
            skills: [
                ...prev.skills,
                { id: skillId, name: found.label, is_necessary: false },
            ],
        }));
    };

    const handleRemoveSkill = (skillId: number) => {
        setFormData((prev) => ({
            ...prev,
            skills: prev.skills.filter((s) => s.id !== skillId),
        }));
    };

    const handleToggleSkillNecessary = (skillId: number) => {
        setFormData((prev) => ({
            ...prev,
            skills: prev.skills.map((s) =>
                s.id === skillId ? { ...s, is_necessary: !s.is_necessary } : s
            ),
        }));
    };

    useEffect(() => {
        let isMounted = true;

        async function fetchOptions() {
            setLoadingOptions(true);
            setLoadError(null);

            try {
                const [optionsRes, companiesRes] = await Promise.all([
                    fetch("/api/offer-filter-options", { credentials: "include" }),
                    fetch("/api/companies", { credentials: "include" }),
                ]);

                if (!optionsRes.ok || !companiesRes.ok) {
                    throw new Error("Impossible de charger les options du formulaire.");
                }

                const optionsData = await optionsRes.json();
                const companiesData = await companiesRes.json();

                if (isMounted) {
                    setContracts(optionsData.contractOptions || []);
                    setSkillsList(optionsData.skillOptions || []);
                    setExperiences(optionsData.experienceOptions || []);
                    setCompanies(companiesData || []);
                }
            } catch (err) {
                if (isMounted) {
                    setLoadError(err instanceof Error ? err.message : "Erreur de chargement");
                }
            } finally {
                if (isMounted) {
                    setLoadingOptions(false);
                }
            }
        }

        fetchOptions();

        return () => {
            isMounted = false;
        };
    }, []);

    return (
        <div className="mx-auto flex w-full max-w-4xl flex-col gap-6 p-6">
            <div>
                <h1 className="text-2xl font-bold text-ink">
                    {t("pages.submit", "Proposer une offre d'emploi")}
                </h1>
                <p className="mt-1 text-sm text-muted">
                    Remplissez les informations ci-dessous pour soumettre une nouvelle offre.
                    Elle sera examinée par l'équipe avant sa publication officielle.
                </p>
            </div>

            {loadError && (
                <div className="rounded border border-red-500/40 bg-red-500/10 p-4 text-sm text-red-500">
                    {loadError}
                </div>
            )}

            {submitError && (
                <div className="rounded border border-red-500/40 bg-red-500/10 p-4 text-sm text-red-500">
                    {submitError}
                </div>
            )}

            <form className="flex flex-col gap-6" onSubmit={(e) => e.preventDefault()}>
                {/* ========================================================== */}
                {/* Bloc 1 : Informations générales                             */}
                {/* ========================================================== */}
                <section className="flex flex-col gap-4 rounded-lg border border-outline bg-surface p-6 shadow-sm">
                    <h2 className="border-b border-outline pb-2 text-lg font-semibold text-ink">
                        1. Informations générales
                    </h2>

                    <FormField
                        label="Intitulé du poste"
                        id="title"
                        required
                        error={errors.title}
                        hint={`${formData.title.length}/120`}
                    >
                        <input
                            id="title"
                            name="title"
                            type="text"
                            maxLength={120}
                            placeholder="ex. : Développeur Full Stack React / Python"
                            value={formData.title}
                            onChange={handleChange}
                            className={inputClass}
                            disabled={loadingOptions || isSubmitting}
                            required
                        />
                    </FormField>

                    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                        <FormField
                            label="Type de contrat"
                            id="contract_type_id"
                            error={errors.contract_type_id}
                        >
                            <select
                                id="contract_type_id"
                                name="contract_type_id"
                                value={formData.contract_type_id}
                                onChange={handleChange}
                                className={inputClass}
                                disabled={loadingOptions || isSubmitting}
                            >
                                <option value="">Sélectionner un type de contrat...</option>
                                {contracts.map((c) => (
                                    <option key={c.value} value={c.value}>
                                        {c.label}
                                    </option>
                                ))}
                            </select>
                        </FormField>

                        <FormField
                            label="Niveau d'expérience"
                            id="experience_id"
                            error={errors.experience_id}
                        >
                            <select
                                id="experience_id"
                                name="experience_id"
                                value={formData.experience_id}
                                onChange={handleChange}
                                className={inputClass}
                                disabled={loadingOptions || isSubmitting}
                            >
                                <option value="">Sélectionner un niveau d'expérience...</option>
                                {experiences.map((exp) => (
                                    <option key={exp.value} value={exp.value}>
                                        {exp.label}
                                    </option>
                                ))}
                            </select>
                        </FormField>
                    </div>
                </section>

                {/* ========================================================== */}
                {/* Bloc 2 : Entreprise                                        */}
                {/* ========================================================== */}
                <section className="flex flex-col gap-4 rounded-lg border border-outline bg-surface p-6 shadow-sm">
                    <div className="flex items-center justify-between border-b border-outline pb-2">
                        <h2 className="text-lg font-semibold text-ink">2. Entreprise</h2>
                        <label className="flex cursor-pointer items-center gap-2 text-sm font-medium text-ink">
                            <input
                                type="checkbox"
                                name="isNewCompany"
                                checked={formData.isNewCompany}
                                onChange={handleChange}
                                className="h-4 w-4 rounded accent-primary"
                                disabled={isSubmitting}
                            />
                            Créer une nouvelle entreprise
                        </label>
                    </div>

                    {!formData.isNewCompany ? (
                        <FormField
                            label="Entreprise existante"
                            id="companyId"
                            required
                            error={errors.companyId}
                            hint={`${companies.length} entreprises répertoriées`}
                        >
                            <select
                                id="companyId"
                                name="companyId"
                                value={formData.companyId}
                                onChange={handleChange}
                                className={inputClass}
                                disabled={loadingOptions || isSubmitting}
                            >
                                <option value="">Sélectionner une entreprise...</option>
                                {companies.map((c) => (
                                    <option key={c.id} value={c.id}>
                                        {c.name}
                                    </option>
                                ))}
                            </select>
                        </FormField>
                    ) : (
                        <div className="flex flex-col gap-4">
                            <FormField
                                label="Nom de la nouvelle entreprise"
                                id="newCompanyName"
                                required
                                error={errors.newCompanyName}
                            >
                                <input
                                    id="newCompanyName"
                                    name="newCompanyName"
                                    type="text"
                                    maxLength={120}
                                    placeholder="ex. : Acme SAS"
                                    value={formData.newCompanyName}
                                    onChange={handleChange}
                                    className={inputClass}
                                    disabled={isSubmitting}
                                    required
                                />
                            </FormField>

                            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                                <FormField
                                    label="Site Web officiel"
                                    id="newCompanyWebsite"
                                    error={errors.newCompanyWebsite}
                                    hint="Optionnel"
                                >
                                    <input
                                        id="newCompanyWebsite"
                                        name="newCompanyWebsite"
                                        type="url"
                                        placeholder="https://exemple.fr"
                                        value={formData.newCompanyWebsite}
                                        onChange={handleChange}
                                        className={inputClass}
                                        disabled={isSubmitting}
                                    />
                                </FormField>

                                <FormField
                                    label="Numéro SIREN"
                                    id="newCompanySiren"
                                    error={errors.newCompanySiren}
                                    hint="9 chiffres (optionnel)"
                                >
                                    <input
                                        id="newCompanySiren"
                                        name="newCompanySiren"
                                        type="text"
                                        maxLength={9}
                                        pattern="[0-9]{9}"
                                        placeholder="123456789"
                                        value={formData.newCompanySiren}
                                        onChange={handleChange}
                                        className={inputClass}
                                        disabled={isSubmitting}
                                    />
                                </FormField>
                            </div>
                        </div>
                    )}
                </section>
            </form>
        </div>
    );
}
