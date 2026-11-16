import { useEffect, useId, useState } from "react";
import { useTranslation } from "react-i18next";
import ArchiveOfferDialog, { type ArchiveAction } from "../../components/ArchiveOfferDialog";
import JobCardArchived from "../../components/JobCardArchived";
import JobCardPending from "../../components/JobCardPending";
import type { JobOfferAdmin } from "../../types/jobOffer";
import { buttonClass } from "../OffersPage";


const PAGE_SIZES = [5, 10, 20, 50];

const focusStyle = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent";

type Mode = "pending" | "archived";

async function getPendingOffers(page: number, size: number, mode : Mode)
{
  const response = await fetch(`/api/offers-admin?page=${page}&page_size=${size}&mode=${mode}`,{ credentials: "same-origin" });
  if (!response.ok)
    throw new Error(`HTTP ${response.status}`);
  const data = await response.json();
  return data;
}

export default function PendingPage()
{
    const { t } = useTranslation();
    const [offers, setOffers] = useState<JobOfferAdmin[]>([]);
    const pageSizeId = useId();
    const [page, setPage] = useState(1);
    const [pageSize, setPageSize] = useState(10);
    const [totalOffers, setTotalOffers] = useState(0);
    const [pageCount, setPageCount] = useState(1);
    const [refresh, setRefresh] = useState(1)
    const [mode, setMode] = useState<Mode>("pending");
    const [archiveAction, setArchiveAction] = useState<ArchiveAction | null>(null);

    useEffect(() =>
    {
      getPendingOffers(page, pageSize, mode).then((data) =>
      {
          setOffers(data.items);
          setTotalOffers(data.total);
          setPageCount(data.total_pages);
      }).catch((error) =>
      {
                  console.error("Offers not recuperable", error);
      });
    }, [page, pageSize, refresh, mode]);
    const currentPage = Math.min(Math.max(1, page), pageCount);
    const startIndex = (currentPage - 1) * pageSize;

    const firstOffer = totalOffers === 0 ? 0 : startIndex + 1;
    const lastOffer = Math.min(startIndex + pageSize, totalOffers);
    const showPending = mode === "pending";
    const visibleOffers = offers.filter(offer => offer.active === showPending);

    function changeMode(nextMode: Mode) {
        if (nextMode === mode) return;
    
        setMode(nextMode);
        setPage(1);
    }
    function handlePageSizeChange(value: number)
    {
        setPageSize(value);
        setPage(1);
		}
    async function reviewOffer(id: number, action: "accept" | "reject")
    {
        const response = await fetch(`/api/admin/offers/${id}/${action}`, {
            method: "POST",
            credentials: "include",
        });
        if (!response.ok)
            throw new Error(`Impossible to ${action === "accept" ? "accept" : "reject"} the offer (${response.status})`);
        setRefresh(refresh * -1)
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
            <header className="flex min-h-12 flex-wrap items-center justify-between gap-4 mb-4">
                <h1 className="text-[32px] leading-[45px] font-semibold">
                    {t("pages.pendingOffers")}
                </h1>
            </header>
        
            
        <section className="flex min-w-0 flex-col gap-4">
          <div role="group" className="flex flex-wrap gap-2">
            <button type="button" aria-pressed={mode === "pending"}
                onClick={() => changeMode("pending")}
                className={`${buttonClass} ${mode === "pending" ? "!border-accent !bg-tint !text-accent" : ""}`}
            >
                {t("pages.pendingOffers")}
          </button>
              <button type="button" aria-pressed={mode === "archived"}
                  onClick={() => changeMode("archived")}
                  className={`${buttonClass} ${mode === "archived" ? "!border-accent !bg-tint !text-accent" : ""}`}
              >
                  {t("pages.archivedOffers")}
            </button>
          </div>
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
                    <ul className="flex min-w-0 flex-col gap-3">
                        {visibleOffers.map((offer) => (
                            <li key={offer.id} className="min-w-0">
                                {showPending ? (<JobCardPending offer={offer} Accept={handleAccept} Reject={handleReject} />
                                ) : (<JobCardArchived
                                        offer={offer}
                                        Restore={() => setArchiveAction({ type: "restore", offer })}
                                        Delete={() => setArchiveAction({ type: "delete", offer })}
                                    />
                                )}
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
            {archiveAction && (<ArchiveOfferDialog
                    action={archiveAction}
                    Close={() => setArchiveAction(null)}
                    Success={() => {
                        setArchiveAction(null);
                        setRefresh(refresh * -1);
                    }}
                />
            )}
        </>
    )
}
