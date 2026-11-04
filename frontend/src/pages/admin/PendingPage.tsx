import { useEffect, useId, useState } from "react";
import { useTranslation } from "react-i18next";
import SearchBar from "../../components/SearchBar"
import type {OfferSearch} from "../../components/SearchBar"
import JobCardPending from "../../components/JobCardPending";
import { contractOptions, locationOptions, skillOptions, experienceOptions } from "../../utils/TEMPofferFilterOptions";
import type { JobOfferAdmin } from "../../types/jobOffer";
import { getPendingOffers } from "../../api/PendingOffers";


const PAGE_SIZES = [5, 10, 20, 50];

const focusStyle = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

export default function PendingPage()
{
    const { t } = useTranslation();
  const [offers, setOffers] = useState<JobOfferAdmin[]>([]);
    const [search, setSearch] = useState<OfferSearch>({
        query: "",
        contractTypeIds: [],
        locationIds: [],
        skillIds: [],
        experienceLevels: [],
    });
    const pageSizeId = useId();
    const [page, setPage] = useState(1);
    const [pageSize, setPageSize] = useState(10);

    const [totalOffers, setTotalOffers] = useState(0);
    const [pageCount, setPageCount] = useState(1);
  useEffect(() =>
  {
    getPendingOffers().then((data) =>
    {
        setOffers(data.items);
        setTotalOffers(data.total);
        setPageCount(data.total_pages);
    }).catch((error) =>
    {
                console.error("Offers not recuperable", error);
    });
    }, []);
    const currentPage = Math.min(Math.max(1, page), pageCount);
    const startIndex = (currentPage - 1) * pageSize;
    const visibleOffers = offers.slice(startIndex, startIndex + pageSize);

    const firstOffer = totalOffers === 0 ? 0 : startIndex + 1;
    const lastOffer = Math.min(startIndex + pageSize, totalOffers);

    function handleSearch(criterias : OfferSearch)
    {
        setSearch(criterias);
        setPage(1);
        console.log("Recherche validée : ", criterias);
        // ICI FUTURE REQUETE DES OFFRES -> ON FETCHERA LA ROUTE
    }
    function handlePageSizeChange(value: number)
    {
        setPageSize(value);
        setPage(1);
		}
    function handleSaveSearch(criterias: OfferSearch)
    {
        console.log("recherche à sauvegarder:", criterias);
    }

    async function reviewOffer(id: number, action: "accept" | "reject")
    {
        const response = await fetch(`/api/admin/offers/${id}/${action}`, {
            method: "PATCH",
            credentials: "include",
        });

        if (!response.ok)
        {
            throw new Error(`Impossible de ${action === "accept" ? "accepter" : "rejeter"} l'offre (${response.status})`);
        }

        setOffers((current) => current.filter((offer) => offer.id !== id));
        setTotalOffers((current) => Math.max(0, current - 1));
        setPageCount(Math.max(1, Math.ceil(Math.max(0, totalOffers - 1) / pageSize)));
    }

    function handleAccept(id: number)
    {
        reviewOffer(id, "accept").catch((error) =>
        {
            console.error("Offer acceptance failed", error);
        });
    }

    function handleReject(id: number)
    {
        reviewOffer(id, "reject").catch((error) =>
        {
            console.error("Offer rejection failed", error);
        });
    }
    return (
        <>        
            <header className="flex min-h-12 flex-wrap items-center justify-between gap-4">
                <h1 className="text-[32px] leading-[45px] font-semibold">
                    {t("pages.pendingOffers")}
                </h1>
                
                <button type="button" className="flex h-10 w-[294px] max-w-full items-center justify-center rounded-[4px] border border-outline bg-surface px-3 text-sm leading-5 font-medium">
                    {t("search.savedSearches")}
                    {/* ON FERA ICI LE FETCH POUR LES RECHERCHES SAUVEGARDEES */}
                </button>
            </header>
            
            <SearchBar search={search} onChange={setSearch} onSearch={handleSearch} onSaveSearch={handleSaveSearch}
                contractOptions={contractOptions} locationOptions={locationOptions} skillOptions={skillOptions} experienceOptions={experienceOptions} />
            
            <section aria-label={t("pages.pendingOffers")} className="flex min-w-0 flex-col gap-4">
                <p role="status" className="text-sm font-medium text-ink">
                    {t("offersUi.available", {count: totalOffers})}
                </p>
                {totalOffers === 0 ? (
                    <div className="rounded border border-outline bg-surface px-4 py-10 text-center">
                        <p className="font-medium text-ink">
                            {t("offersUi.emptyTitle")}
                        </p>
                        <p className="mt-2 text-sm text-muted">
                            {t("offersUi.emptyDescription")}
                        </p>
                    </div>
                ) : (
                    <ul aria-label={t("pages.offers")} className="flex min-w-0 flex-col gap-3">
                        {visibleOffers.map((offer) => (
                            <li key={offer.id} className="min-w-0">
                                <JobCardPending
                                    offer={offer}
                                    onAccept={handleAccept}
                                    onReject={handleReject}
                                />
                            </li>
                        ))}
                    </ul>
                )}
                <footer className="flex min-w-0 flex-col gap-4 border-t border-outline pt-4 lg:flex-row lg:flex-wrap lg:items-center lg:justify-between">
                    <div className="flex flex-wrap items-center gap-x-6 gap-y-3">
                        <p className="text-sm text-muted">
                            {t("offersUi.range", {first: firstOffer, last: lastOffer, total: totalOffers})}
                        </p>
                    </div>
                    <div className="flex items-center gap-2">
                        <label htmlFor={pageSizeId} className="text-sm text-muted">
                            {t("offersUi.perPage")}
                        </label>
                        <select id={pageSizeId} value={pageSize}
                            onChange={(event) => handlePageSizeChange(Number(event.target.value))}
                            className={`h-10 border border-outline bg-surface px-3 text-sm text-ink ${focusStyle}`}>
                            {PAGE_SIZES.map((size) => (
                                <option key={size} value={size}>{size}</option>
                            ))}    
                        </select>
                    </div>

                    <nav aria-label={t("offersUi.pagination")} className="flex flex-wrap items-center gap-2 self-end lg:ml-auto">
                        <button type="button" disabled={currentPage === 1}
                            onClick={() => setPage(currentPage -1)}
                            className={`inline-flex min-h-10 items-center justify-center rounded border border-outline bg-surface px-3 text-sm font-medium text-ink 
                                enabled:hover:bg-subtle disabled:cursor-not-allowed disabled:opacity-40 ${focusStyle}`}>
                            {t("offersUi.previous")}
                        </button>
                        
                        <span aria-current="page" className="px-1 text-sm text-muted">
                            {t("offersUi.page", {current: currentPage, total: pageCount,})}
                        </span>

                        <button type="button" disabled={currentPage === pageCount}
                            onClick={() => setPage(currentPage + 1)}
                            className={`inline-flex min-h-10 items-center justify-center rounded border border-outline bg-surface px-3 text-sm font-medium text-ink 
                                enabled:hover:bg-subtle disabled:cursor-not-allowed disabled:opacity-40 ${focusStyle}`}>
                                {t("offersUi.next")}
                        </button>
                    </nav>

                </footer>
            </section>

        </>
    )
}
