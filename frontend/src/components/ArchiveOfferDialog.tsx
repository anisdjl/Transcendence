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

export default function ArchiveOfferDialog({ action, Close, Success }: Props)
{
    const { t } = useTranslation();
    const dialogRef = useRef<HTMLDialogElement>(null);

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

  
    return (
        <dialog ref={dialogRef}
            className="fixed inset-0 m-auto rounded-md border border-outline
                bg-surface p-5 text-ink shadow-xl
                backdrop:bg-black/20 backdrop:backdrop-blur-sm
                max-h-[calc(100dvh_-_2rem)] w-[calc(100%_-_2rem)] max-w-2xl overflow-y-auto">

        </dialog>
    );
}
