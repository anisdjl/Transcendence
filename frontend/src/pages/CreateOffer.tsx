import { useEffect, useState } from "react";
import type { FormEvent } from "react";
import { Link, useNavigate } from "react-router";
import { useTranslation } from "react-i18next";
import { RemoteLevel } from "../types/jobOffer";
import { inputClass, primaryClass, secondaryClass } from "../components/authStyles";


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

export interface JobOfferFormData {
    title: string;
    description: string;
    application_url: string;
    start_date: string;
    expires_at: string;

    isNewCompany: boolean;
    companyId: string;
    newCompanyName: string;
    newCompanyWebsite: string;
    newCompanySiren: string;

    contract_type_id: string;
    location_id: string;
    experience_id: string;
    remote_level: string;

    // Salaires
    salary_min: string;
    salary_max: string;

    // Compétences sélectionnées
    skills: SelectedSkill[];
}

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

    const contractOptions: SelectOption[] = [
        { value: "CDI", label: t("analyticsUi.contractTypes.cdi") },
        { value: "CDD", label: t("analyticsUi.contractTypes.cdd") },
        { value: "STAGE", label: t("analyticsUi.contractTypes.stage") },
        { value: "ALTERNANCE", label: t("analyticsUi.contractTypes.alternance") },
        { value: "AUTRE", label: t("analyticsUi.contractTypes.autre") },
    ];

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

    const [selectedSkillInput, setSelectedSkillInput] = useState<string>("");

    const tomorrowDate = (() => {
        const d = new Date();
        d.setDate(d.getDate() + 1);
        return d.toISOString().split("T")[0];
    })();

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
        if (locationQuery.trim().length < 2) {
            setLocationResults([]);
            return;
        }

        const timer = setTimeout(async () => {
            setIsSearchingLocation(true);
            try {
                const res = await fetch(
                    `/api/locations?q=${encodeURIComponent(locationQuery.trim())}`,
                    { credentials: "include" }
                );
                if (res.ok) {
                    const data = await res.json();
                    setLocationResults(data);
                }
            } catch {

            } finally {
                setIsSearchingLocation(false);
            }
        }, 300);

        return () => clearTimeout(timer);
    }, [locationQuery]);

    const handleSelectLocation = (loc: SelectOption) => {
        setFormData((prev) => ({ ...prev, location_id: loc.value }));
        setSelectedLocationLabel(loc.label);
        setLocationQuery("");
        setLocationResults([]);
    };

    const handleClearLocation = () => {
        setFormData((prev) => ({ ...prev, location_id: "" }));
        setSelectedLocationLabel("");
        setLocationQuery("");
        setLocationResults([]);
    };

    const handleSubmit = async (e: FormEvent) => {
        e.preventDefault();
        setSubmitError(null);

        // Validation côté client
        const newErrors: Record<string, string> = {};

        if (!formData.title.trim()) {
            newErrors.title = t("createOffer.titleRequired");
        }

        if (!formData.isNewCompany) {
            if (!formData.companyId) {
                newErrors.companyId = t("createOffer.companyRequired");
            }
        } else {
            if (!formData.newCompanyName.trim()) {
                newErrors.newCompanyName = t("createOffer.newCompanyNameRequired");
            }
            if (
                formData.newCompanySiren.trim() &&
                !/^[0-9]{9}$/.test(formData.newCompanySiren.trim())
            ) {
                newErrors.newCompanySiren = t("createOffer.sirenInvalid");
            }
        }

        if (!formData.start_date) {
            newErrors.start_date = t("createOffer.startDateRequired");
        } else if (new Date(formData.start_date) <= new Date()) {
            newErrors.start_date = t("createOffer.startDateFuture");
        }

        if (formData.expires_at && new Date(formData.expires_at) <= new Date()) {
            newErrors.expires_at = t("createOffer.expiresAtFuture");
        }

        if (!formData.application_url.trim()) {
            newErrors.application_url = t("createOffer.urlRequired");
        } else {
            try {
                const url = new URL(formData.application_url.trim());
                if (url.protocol !== "http:" && url.protocol !== "https:") {
                    newErrors.application_url = t("createOffer.urlHttp");
                }
            } catch {
                newErrors.application_url = t("createOffer.urlInvalid");
            }
        }

        const minSal = formData.salary_min ? Number(formData.salary_min) : null;
        const maxSal = formData.salary_max ? Number(formData.salary_max) : null;
        if (minSal !== null && maxSal !== null && maxSal < minSal) {
            newErrors.salary_max = t("createOffer.salaryRangeInvalid");
        }

        if (!formData.description.trim()) {
            newErrors.description = t("createOffer.descriptionRequired");
        }

        if (Object.keys(newErrors).length > 0) {
            setErrors(newErrors);
            window.scrollTo({ top: 0, behavior: "smooth" });
            return;
        }

        setIsSubmitting(true);

        try {
            const payload: JobOfferInPayload = {
                title: formData.title.trim(),
                description: formData.description.trim(),
                application_url: formData.application_url.trim(),
                start_date: new Date(formData.start_date).toISOString(),
                expires_at: formData.expires_at
                    ? new Date(formData.expires_at).toISOString()
                    : null,
                company: formData.isNewCompany
                    ? {
                          name: formData.newCompanyName.trim(),
                          url_website: formData.newCompanyWebsite.trim() || null,
                          siren: formData.newCompanySiren.trim() || null,
                      }
                    : { id: Number(formData.companyId) },
                contract_type: formData.contract_type_id
                    ? { id: Number(formData.contract_type_id) }
                    : null,
                experience: formData.experience_id
                    ? { id: Number(formData.experience_id) }
                    : null,
                location: formData.location_id
                    ? { id: Number(formData.location_id) }
                    : null,
                remote_level:
                    formData.remote_level !== ""
                        ? (Number(formData.remote_level) as RemoteLevel)
                        : null,
                salary_min: minSal,
                salary_max: maxSal,
                skills: formData.skills.map((s) => ({
                    skill: { id: s.id },
                    is_necessary: s.is_necessary,
                })),
            };

            const response = await fetch("/api/offers/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                credentials: "include",
                body: JSON.stringify(payload),
            });

            if (response.status === 201) {
                navigate("/offers");
                return;
            }

            const errorData = await response.json().catch(() => null);
            if (errorData?.detail) {
                if (Array.isArray(errorData.detail)) {
                    setSubmitError(
                        errorData.detail
                            .map((d: any) => `${d.loc?.join(".")}: ${d.msg}`)
                            .join(" | ")
                    );
                } else {
                    setSubmitError(String(errorData.detail));
                }
            } else {
                setSubmitError(t("createOffer.serverError"));
            }
            window.scrollTo({ top: 0, behavior: "smooth" });
        } catch (err) {
            setSubmitError(
                err instanceof Error ? err.message : t("createOffer.networkError")
            );
            window.scrollTo({ top: 0, behavior: "smooth" });
        } finally {
            setIsSubmitting(false);
        }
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
                    throw new Error(t("createOffer.loadError"));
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
                    setLoadError(
                        err instanceof Error ? err.message : t("createOffer.loadError")
                    );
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
                    {t("createOffer.title")}
                </h1>
                <p className="mt-1 text-sm text-muted">
                    {t("createOffer.subtitle")}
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

            <form className="flex flex-col gap-6" onSubmit={handleSubmit}>
                {/* ========================================================== */}
                {/* Bloc 1 : Informations générales                             */}
                {/* ========================================================== */}
                <section className="flex flex-col gap-4 rounded-lg border border-outline bg-surface p-6 shadow-sm">
                    <h2 className="border-b border-outline pb-2 text-lg font-semibold text-ink">
                        {t("createOffer.sectionGeneral")}
                    </h2>

                    <FormField
                        label={t("createOffer.jobTitle")}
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
                            placeholder={t("createOffer.jobTitlePlaceholder")}
                            value={formData.title}
                            onChange={handleChange}
                            className={inputClass}
                            disabled={loadingOptions || isSubmitting}
                            required
                        />
                    </FormField>

                    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                        <FormField
                            label={t("createOffer.contractType")}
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
                                <option value="">{t("createOffer.selectContract")}</option>
                                {contracts.map((c) => (
                                    <option key={c.value} value={c.value}>
                                        {contractOptions.find(
                                            (option) => option.value === c.label.trim().toUpperCase()
                                        )?.label ?? c.label}
                                    </option>
                                ))}
                            </select>
                        </FormField>

                        <FormField
                            label={t("createOffer.experienceLevel")}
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
                                <option value="">{t("createOffer.selectExperience")}</option>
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
                        <h2 className="text-lg font-semibold text-ink">
                            {t("createOffer.sectionCompany")}
                        </h2>
                        <label className="flex cursor-pointer items-center gap-2 text-sm font-medium text-ink">
                            <input
                                type="checkbox"
                                name="isNewCompany"
                                checked={formData.isNewCompany}
                                onChange={handleChange}
                                className="h-4 w-4 rounded accent-primary"
                                disabled={isSubmitting}
                            />
                            {t("createOffer.newCompanyCheckbox")}
                        </label>
                    </div>

                    {!formData.isNewCompany ? (
                        <FormField
                            label={t("createOffer.existingCompany")}
                            id="companyId"
                            required
                            error={errors.companyId}
                            hint={t("createOffer.companiesListed", {
                                count: companies.length,
                            })}
                        >
                            <select
                                id="companyId"
                                name="companyId"
                                value={formData.companyId}
                                onChange={handleChange}
                                className={inputClass}
                                disabled={loadingOptions || isSubmitting}
                            >
                                <option value="">{t("createOffer.selectCompany")}</option>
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
                                label={t("createOffer.newCompanyName")}
                                id="newCompanyName"
                                required
                                error={errors.newCompanyName}
                            >
                                <input
                                    id="newCompanyName"
                                    name="newCompanyName"
                                    type="text"
                                    maxLength={120}
                                    placeholder={t("createOffer.newCompanyNamePlaceholder")}
                                    value={formData.newCompanyName}
                                    onChange={handleChange}
                                    className={inputClass}
                                    disabled={isSubmitting}
                                    required
                                />
                            </FormField>

                            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                                <FormField
                                    label={t("createOffer.newCompanyWebsite")}
                                    id="newCompanyWebsite"
                                    error={errors.newCompanyWebsite}
                                    hint={t("createOffer.optional")}
                                >
                                    <input
                                        id="newCompanyWebsite"
                                        name="newCompanyWebsite"
                                        type="url"
                                        placeholder={t("createOffer.newCompanyWebsitePlaceholder")}
                                        value={formData.newCompanyWebsite}
                                        onChange={handleChange}
                                        className={inputClass}
                                        disabled={isSubmitting}
                                    />
                                </FormField>

                                <FormField
                                    label={t("createOffer.newCompanySiren")}
                                    id="newCompanySiren"
                                    error={errors.newCompanySiren}
                                    hint={t("createOffer.sirenHint")}
                                >
                                    <input
                                        id="newCompanySiren"
                                        name="newCompanySiren"
                                        type="text"
                                        maxLength={9}
                                        pattern="[0-9]{9}"
                                        placeholder={t("createOffer.newCompanySirenPlaceholder")}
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

                {/* ========================================================== */}
                {/* Bloc 3 : Lieu, Modalités & Dates                           */}
                {/* ========================================================== */}
                <section className="flex flex-col gap-4 rounded-lg border border-outline bg-surface p-6 shadow-sm">
                    <h2 className="border-b border-outline pb-2 text-lg font-semibold text-ink">
                        {t("createOffer.sectionLocationDates")}
                    </h2>

                    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                        {/* Ville / Localisation avec recherche */}
                        <div className="relative flex flex-col gap-1.5">
                            <FormField
                                label={t("createOffer.location")}
                                id="location_search"
                                error={errors.location_id}
                                hint={t("createOffer.optional")}
                            >
                                {selectedLocationLabel ? (
                                    <div className="flex min-h-11 items-center justify-between rounded border border-outline bg-surface px-3 py-2 text-sm text-ink">
                                        <span>📍 {selectedLocationLabel}</span>
                                        <button
                                            type="button"
                                            onClick={handleClearLocation}
                                            className="ml-2 px-1 text-xs font-bold text-muted hover:text-red-500"
                                            disabled={isSubmitting}
                                            title={t("createOffer.clearLocation")}
                                        >
                                            ✕
                                        </button>
                                    </div>
                                ) : (
                                    <input
                                        id="location_search"
                                        type="text"
                                        placeholder={t("createOffer.locationPlaceholder")}
                                        value={locationQuery}
                                        onChange={(e) => setLocationQuery(e.target.value)}
                                        className={inputClass}
                                        disabled={isSubmitting}
                                    />
                                )}
                            </FormField>

                            {/* Menu des résultats d'autocomplétion */}
                            {!selectedLocationLabel && locationResults.length > 0 && (
                                <ul className="absolute top-full z-10 mt-1 max-h-48 w-full overflow-y-auto rounded-md border border-outline bg-surface shadow-lg">
                                    {locationResults.map((loc) => (
                                        <li
                                            key={loc.value}
                                            onClick={() => handleSelectLocation(loc)}
                                            className="cursor-pointer px-3 py-2 text-sm text-ink hover:bg-subtle"
                                        >
                                            📍 {loc.label}
                                        </li>
                                    ))}
                                </ul>
                            )}
                            {isSearchingLocation && (
                                <span className="text-xs text-muted">
                                    {t("createOffer.searchingLocation")}
                                </span>
                            )}
                        </div>

                        {/* Télétravail */}
                        <FormField
                            label={t("createOffer.remotePolicy")}
                            id="remote_level"
                            error={errors.remote_level}
                        >
                            <select
                                id="remote_level"
                                name="remote_level"
                                value={formData.remote_level}
                                onChange={handleChange}
                                className={inputClass}
                                disabled={isSubmitting}
                            >
                                <option value="">{t("createOffer.notSpecified")}</option>
                                <option value="0">{t("createOffer.onSite")}</option>
                                <option value="1">{t("createOffer.hybrid")}</option>
                                <option value="2">{t("createOffer.fullRemote")}</option>
                            </select>
                        </FormField>
                    </div>

                    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                        {/* Date de début */}
                        <FormField
                            label={t("createOffer.startDate")}
                            id="start_date"
                            required
                            error={errors.start_date}
                            hint={t("createOffer.startDateHint")}
                        >
                            <input
                                id="start_date"
                                name="start_date"
                                type="date"
                                min={tomorrowDate}
                                value={formData.start_date}
                                onChange={handleChange}
                                className={inputClass}
                                disabled={isSubmitting}
                                required
                            />
                        </FormField>

                        {/* Date d'expiration de l'offre */}
                        <FormField
                            label={t("createOffer.expirationDate")}
                            id="expires_at"
                            error={errors.expires_at}
                            hint={t("createOffer.optional")}
                        >
                            <input
                                id="expires_at"
                                name="expires_at"
                                type="date"
                                min={formData.start_date || tomorrowDate}
                                value={formData.expires_at}
                                onChange={handleChange}
                                className={inputClass}
                                disabled={isSubmitting}
                            />
                        </FormField>
                    </div>
                </section>

                {/* ========================================================== */}
                {/* Bloc 4 : Rémunération & Candidature                        */}
                {/* ========================================================== */}
                <section className="flex flex-col gap-4 rounded-lg border border-outline bg-surface p-6 shadow-sm">
                    <h2 className="border-b border-outline pb-2 text-lg font-semibold text-ink">
                        {t("createOffer.sectionSalaryApp")}
                    </h2>

                    <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                        <FormField
                            label={t("createOffer.salaryMin")}
                            id="salary_min"
                            error={errors.salary_min}
                            hint={t("createOffer.optional")}
                        >
                            <input
                                id="salary_min"
                                name="salary_min"
                                type="number"
                                min={0}
                                step={500}
                                placeholder={t("createOffer.salaryMinPlaceholder")}
                                value={formData.salary_min}
                                onChange={handleChange}
                                className={inputClass}
                                disabled={isSubmitting}
                            />
                        </FormField>

                        <FormField
                            label={t("createOffer.salaryMax")}
                            id="salary_max"
                            error={errors.salary_max}
                            hint={t("createOffer.salaryMaxHint")}
                        >
                            <input
                                id="salary_max"
                                name="salary_max"
                                type="number"
                                min={0}
                                step={500}
                                placeholder={t("createOffer.salaryMaxPlaceholder")}
                                value={formData.salary_max}
                                onChange={handleChange}
                                className={inputClass}
                                disabled={isSubmitting}
                            />
                        </FormField>
                    </div>

                    <FormField
                        label={t("createOffer.applicationUrl")}
                        id="application_url"
                        required
                        error={errors.application_url}
                        hint={t("createOffer.applicationUrlHint")}
                    >
                        <input
                            id="application_url"
                            name="application_url"
                            type="url"
                            placeholder={t("createOffer.applicationUrlPlaceholder")}
                            value={formData.application_url}
                            onChange={handleChange}
                            className={inputClass}
                            disabled={isSubmitting}
                            required
                        />
                    </FormField>
                </section>

                {/* ========================================================== */}
                {/* Bloc 5 : Compétences recherchées                           */}
                {/* ========================================================== */}
                <section className="flex flex-col gap-4 rounded-lg border border-outline bg-surface p-6 shadow-sm">
                    <h2 className="border-b border-outline pb-2 text-lg font-semibold text-ink">
                        {t("createOffer.sectionSkills")}
                    </h2>

                    <div className="flex flex-col gap-2">
                        <label htmlFor="skill_select" className="text-sm font-medium text-ink">
                            {t("createOffer.addSkillLabel")}
                        </label>
                        <div className="flex gap-2">
                            <select
                                id="skill_select"
                                value={selectedSkillInput}
                                onChange={(e) => setSelectedSkillInput(e.target.value)}
                                className={inputClass}
                                disabled={loadingOptions || isSubmitting}
                            >
                                <option value="">{t("createOffer.selectSkill")}</option>
                                {skillsList
                                    .filter(
                                        (sk) =>
                                            !formData.skills.some(
                                                (s) => s.id === Number(sk.value)
                                            )
                                    )
                                    .map((sk) => (
                                        <option key={sk.value} value={sk.value}>
                                            {sk.label}
                                        </option>
                                    ))}
                            </select>
                            <button
                                type="button"
                                onClick={() => {
                                    if (selectedSkillInput) {
                                        handleAddSkill(selectedSkillInput);
                                        setSelectedSkillInput("");
                                    }
                                }}
                                disabled={!selectedSkillInput || isSubmitting}
                                className={secondaryClass}
                            >
                                {t("createOffer.addSkillButton")}
                            </button>
                        </div>
                    </div>

                    {/* Liste des badges de compétences sélectionnées */}
                    {formData.skills.length > 0 ? (
                        <div className="flex flex-col gap-2 pt-2">
                            <span className="text-xs text-muted">
                                {t("createOffer.toggleSkillHint")}
                            </span>
                            <div className="flex flex-wrap gap-2">
                                {formData.skills.map((s) => (
                                    <div
                                        key={s.id}
                                        className={`flex items-center gap-2 rounded-full border px-3 py-1 text-xs transition-colors ${
                                            s.is_necessary
                                                ? "border-primary/40 bg-primary/20 font-semibold text-ink"
                                                : "border-outline bg-surface text-muted"
                                        }`}
                                    >
                                        <button
                                            type="button"
                                            onClick={() => handleToggleSkillNecessary(s.id)}
                                            className="flex items-center gap-1.5 hover:underline"
                                            title="Toggle"
                                        >
                                            <span>{s.name}</span>
                                            <span className="text-[10px] uppercase tracking-wide opacity-75">
                                                (
                                                {s.is_necessary
                                                    ? t("createOffer.mandatory")
                                                    : t("createOffer.niceToHave")}
                                                )
                                            </span>
                                        </button>
                                        <button
                                            type="button"
                                            onClick={() => handleRemoveSkill(s.id)}
                                            className="ml-1 font-bold text-muted hover:text-red-500"
                                            title={t("createOffer.removeSkill")}
                                        >
                                            ✕
                                        </button>
                                    </div>
                                ))}
                            </div>
                        </div>
                    ) : (
                        <p className="text-xs italic text-muted">
                            {t("createOffer.noSkillsYet")}
                        </p>
                    )}
                </section>

                {/* ========================================================== */}
                {/* Bloc 6 : Description du poste                              */}
                {/* ========================================================== */}
                <section className="flex flex-col gap-4 rounded-lg border border-outline bg-surface p-6 shadow-sm">
                    <h2 className="border-b border-outline pb-2 text-lg font-semibold text-ink">
                        {t("createOffer.sectionDescription")}
                    </h2>

                    <FormField
                        label={t("createOffer.descriptionLabel")}
                        id="description"
                        required
                        error={errors.description}
                        hint={t("createOffer.charCount", {
                            current: formData.description.length,
                            max: 2000,
                        })}
                    >
                        <textarea
                            id="description"
                            name="description"
                            rows={8}
                            maxLength={2000}
                            placeholder={t("createOffer.descriptionPlaceholder")}
                            value={formData.description}
                            onChange={handleChange}
                            className={inputClass}
                            disabled={isSubmitting}
                            required
                        />
                    </FormField>
                </section>

                {/* ========================================================== */}
                {/* Bloc 7 : Actions                                           */}
                {/* ========================================================== */}
                <div className="flex items-center justify-end gap-4 pt-2">
                    <Link to="/offers" className={secondaryClass}>
                        {t("createOffer.cancel")}
                    </Link>

                    <button
                        type="submit"
                        disabled={isSubmitting || loadingOptions}
                        className={primaryClass}
                    >
                        {isSubmitting
                            ? t("createOffer.submitting")
                            : t("createOffer.submit")}
                    </button>
                </div>
            </form>
        </div>
    );
}
