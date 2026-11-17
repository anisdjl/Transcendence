import { useEffect, useId, useRef, useState, type FormEvent } from "react";
import { useTranslation } from "react-i18next";
import type { JobOffer } from "../types/jobOffer";

export type ArchiveAction = {
    type: "restore" | "delete";
    offer: JobOffer;
};

type Props = {
    action: ArchiveAction;
    offer: JobOffer;
    Close: () => void;
    Success: () => void;
};

const buttonClass = `inline-flex min-h-10 items-center justify-center
    rounded border px-4 py-2 text-sm font-medium
    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent
    disabled:cursor-wait disabled:opacity-60`;

export default function ArchiveOfferDialog({ action, Close, Success }: Props)
{
    const { t } = useTranslation();
    const dialogRef = useRef<HTMLDialogElement>(null);
    const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const is_restore = action.type === "restore"
  const label = t(is_restore ? "archiveOffers.restore" : "archiveOffers.delete");

  useEffect(() =>
  {
    const dialog = dialogRef.current //obligatoire sinon ts crois que c'est possibleement null
    if (!dialog)
      return;
    dialog.showModal()
    document.body.style.overflow = "hidden";
    return () =>
    {
      dialog.close();
    }
  }, []);


  async function handleAction(formData: FormData)
  {
    let request: RequestInit = { method: "DELETE" };
    if (action.type === "restore")
    {
      const expires_at = new Date(String(formData.get("expires_at"))) ;
      if (expires_at.getTime()<= Date.now())
      {
          setError("invalidExpiry");
          return;
      }
      request = {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ expires_at: expires_at.toISOString() }),
      }; 
    }
    try
    {
      const response = await fetch(`/api/admin/offers/${action.offer.id}/${action.type}`,
        {
          ...request,
          credentials: "same-origin"
        });
      if (!response.ok)
        throw new Error(`HTTP ${response.status}`);
      Success();
    }
    catch
    {
        setError("actionError");
        setSubmitting(false);
    }
  }
    
    return (
        <dialog ref={dialogRef}
            className="fixed inset-0 m-auto rounded-md border border-outline
                bg-surface p-5 text-ink shadow-xl
                backdrop:bg-black/20 backdrop:backdrop-blur-sm
                max-h-[calc(100dvh_-_2rem)] w-[calc(100%_-_2rem)] max-w-2xl overflow-y-auto">


        <button type="button" aria-label={t("offerDetails.applicationClose")} 
				onClick={Close}
				className="absolute right-3 top-3 inline-flex size-8 items-center justify-center rounded border border-outline bg-surface text-ink
					focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent
					disabled:cursor-wait disabled:opacity-60">
				<span aria-hidden="true">×</span>
        </button> 

        <h2  className="px-8 text-center text-xl font-semibold">{label}</h2>
        <div  className="mt-4 break-words text-center">
            <p className="font-medium">{action.offer.title}</p>
            {!is_restore && <p className="mt-2 text-sm text-muted">{t("archiveOffers.deleteWarning")}</p>}
        </div>
        
        <form action={handleAction}>
                {is_restore  && (
                    <div className="mt-5 flex flex-col gap-2">
                        <label  className="text-sm font-medium">{t("archiveOffers.expiresAt")}</label>
                        <input  name="expires_at" type="datetime-local" required autoFocus
                            disabled={submitting} aria-invalid={error === "invalidExpiry"}
                            className="min-h-10 w-full rounded border border-outline bg-surface px-3 text-sm text-ink
                                focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent
                                disabled:cursor-wait disabled:opacity-60"
                        />
                    </div>
                )}
                <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2">
                    <button type="submit" disabled={submitting}
                        className={`${buttonClass} ${is_restore ? "border-primary bg-primary text-white" : "border-red-700 bg-red-700 text-white"}`}>
                        {submitting ? t("offer.saving") : label}
                    </button>
                    <button type="button" autoFocus={!is_restore} disabled={submitting} onClick={Close}
                        className={`${buttonClass} border-outline bg-surface text-ink`}>
                        {t("archiveOffers.cancel")}
                    </button>
                </div>
                {error && <p role="alert" className="mt-4 text-center text-sm">{t(`archiveOffers.${error}`)}</p>}
        </form>
        
        </dialog>
    );
}
