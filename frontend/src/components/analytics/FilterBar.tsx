import { useTranslation } from "react-i18next";
import type { FilterOption } from "../SearchBar";
import DropMenu from "./DropMenu";
import { MultiSelectFilter } from "../SearchBar"

export type AnalyticsFilters = {
  days: number;
  campus: string[];
  contractTypes: string[];
};

type FilterBarProps = {
  filters: AnalyticsFilters;
  campuses: string[];
  trigger: (filters: AnalyticsFilters) => void;
};

export default function FilterBar({filters, campuses, trigger}: FilterBarProps)
{
  const { t } = useTranslation();
  const periods = [7, 30, 90];

  const contractOptions: FilterOption[] = [
    { value: "CDI", label: t("analyticsUi.contractTypes.cdi") },
    { value: "CDD", label: t("analyticsUi.contractTypes.cdd") },
    { value: "Stage", label: t("analyticsUi.contractTypes.stage") },
    { value: "Alternance", label: t("analyticsUi.contractTypes.alternance") },
    { value: "Freelance", label: t("analyticsUi.contractTypes.freelance") },
  ];

  const periodOptions = [
    { value: 0, name: t("analyticsUi.filters.allPeriods") },
    ...periods.map((days) => ({
      value: days,
      name: t("analyticsUi.filters.lastDays", { count: days }),
    })),
  ];

  const campusOptions: FilterOption[] = [
    ...campuses.map((campus) => ({ value: campus, label: campus })),
  ];

  return (
    <div className="flex min-w-0 flex-wrap items-center gap-2">
      <fieldset className="w-full min-w-0 lg:w-[180px] lg:shrink-0">
        {/*<legend className="mb-1 text-xs font-medium text-muted">{t("analyticsUi.filters.period")}</legend>*/}
        <DropMenu
          value={filters.days}
          options={periodOptions}
          Trigger={(days) => trigger({ ...filters, days })}
        />
      </fieldset>
      <fieldset className="w-full min-w-0 lg:w-[180px] lg:shrink-0">
        {/*<legend className="mb-1 text-xs font-medium text-muted">{t("analyticsUi.filters.campus")}</legend>*/}
        <MultiSelectFilter
          label={t("analyticsUi.filters.campus")}
          options={campusOptions}
          selectedValues={filters.campus}
          onChange={(campus) => trigger({ ...filters, campus})}
        />
      </fieldset>
      <fieldset className="w-full min-w-0 lg:w-[180px] lg:shrink-0">
        {/*<legend className="mb-1 text-xs font-medium text-muted">{t("offersUi.contract")}</legend>*/}
        <MultiSelectFilter
          label={t("offersUi.contract")}
          options={contractOptions}
          selectedValues={filters.contractTypes}
          onChange={(contractTypes) => trigger({ ...filters, contractTypes })}
        />
      </fieldset>
    </div>
  );
}
