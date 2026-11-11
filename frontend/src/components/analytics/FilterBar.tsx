import { useTranslation } from "react-i18next";
import type { FilterOption } from "../SearchBar";
import DropMenu from "./DropMenu";

type AnalyticsFilters = {
  days: number;
  campus: string;
  contractTypeId: string;
};

type FilterBarProps = {
  filters: AnalyticsFilters;
  campuses: string[];
  contractOptions: FilterOption[];
  trigger: (filters: AnalyticsFilters) => void;
};

export default function FilterBar({filters, campuses, contractOptions, trigger}: FilterBarProps)
{
  const { t } = useTranslation();
  const periods = [7, 30, 90];

  const periodOptions = [
    { value: 0, name: t("analyticsUi.filters.allPeriods") },
    ...periods.map((days) => ({
      value: days,
      name: t("analyticsUi.filters.lastDays", { count: days }),
    })),
  ];

  const campusOptions = [
    { value: "", name: t("analyticsUi.filters.allCampuses") },
    ...campuses.map((campus) => ({ value: campus, name: campus })),
  ];

  const contracts = [
    { value: "", name: t("analyticsUi.filters.allContracts") },
    ...contractOptions.map(({ value, label }) => ({
      value,
      name: t(`analyticsUi.contractTypes.${label.trim().toLowerCase()}`, { defaultValue: label }),
    })),
  ];

  return (
    <div className="flex min-w-0 flex-wrap items-center gap-2">
      <fieldset className="w-full min-w-0 lg:w-[180px] lg:shrink-0">
        <legend className="mb-1 text-xs font-medium text-muted">{t("analyticsUi.filters.period")}</legend>
        <DropMenu
          value={filters.days}
          options={periodOptions}
          Trigger={(days) => trigger({ ...filters, days })}
        />
      </fieldset>
      <fieldset className="w-full min-w-0 lg:w-[180px] lg:shrink-0">
        <legend className="mb-1 text-xs font-medium text-muted">{t("analyticsUi.filters.campus")}</legend>
        <DropMenu
          value={filters.campus}
          options={campusOptions}
          Trigger={(campus) => trigger({ ...filters, campus })}
        />
      </fieldset>
      <fieldset className="w-full min-w-0 lg:w-[180px] lg:shrink-0">
        <legend className="mb-1 text-xs font-medium text-muted">{t("offersUi.contract")}</legend>
        <DropMenu
          value={filters.contractTypeId}
          options={contracts}
          Trigger={(contractTypeId) => trigger({ ...filters, contractTypeId })}
        />
      </fieldset>
    </div>
  );
}
