/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ApplicationConfirmModal.tsx                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/10 19:29:55 by arouland          #+#    #+#             */
/*   Updated: 2026/11/10 20:00:34 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useEffect, useId, useRef } from "react";
import { useTranslation } from "react-i18next";

type Props = {
	applying: boolean;
	failed: boolean;
	onConfirm: () => void;
	onClose: () => void;
}

export default function ApplicationConfirmModal({
	applying, failed, onConfirm, onClose
} : Props)
{
	const { t } = useTranslation();
	const dialogRef = useRef<HTMLDialogElement | null>(null);
	const titleId = useId();

	useEffect(() => {
		const dialog = dialogRef.current;
		if (!dialog) return;

		const previousFocus = document.activeElement;
		const previousOverflow = document.body.style.overflow;

		dialog.showModal();
		document.body.style.overflow = "hidden";

		return () => {
			dialog.close();
			document.body.style.overflow = previousOverflow;

			if (previousFocus instanceof HTMLElement && previousFocus.isConnected)
				previousFocus.focus();
		}
	},[]);

	const buttonClass = `inline-flex min-h-10 items-center justify-center
        rounded border px-4 py-2 text-sm font-medium
        focus-visible:outline-2 focus-visible:outline-offset-2
        focus-visible:outline-accent
        disabled:cursor-wait disabled:opacity-60`;

	return (
		<dialog
			ref={dialogRef}
			aria-labelledby={titleId}
			aria-busy={applying}
			onCancel={event => {
				event.preventDefault();

				if (!applying)
					onClose();
			}}
			className="fixed inset-0 m-auto rounded-md border border-outline
				bg-surface p-5 text-ink shadow-xl
				backdrop:bg-black/20 backdrop:backdrop-blur-sm
				max-h-[calc(100dvh_-_2rem)]
				w-[calc(100%_-_2rem)] max-w-lg overflow-y-auto"
		>
			<button type="button" aria-label={t("offerDetails.applicationClose")} disabled={applying}
				onClick={onClose}
				className="absolute right-3 top-3 inline-flex size-8 items-center justify-center rounded border border-outline bg-surface text-ink
					focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent
					disabled:cursor-wait disabled:opacity-60"
			>
				<span aria-hidden="true">×</span>
			</button>

			<h2 id={titleId} className="px-8 text-center text-xl font-semibold">
				{t("offerDetails.applicationConfirm")}
			</h2>

			<div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2">
				<button type="button" disabled={applying} onClick={onConfirm}
					className={`${buttonClass} border-primary bg-primary text-white`}
				>
					{t(applying ? "offerDetails.applicationSaving" : "offerDetails.applicationConfirmYes")}
				</button>

				<button type="button" autoFocus disabled={applying} onClick={onClose}
					className={`${buttonClass} border-outline bg-surface text-ink`}
				>
					{t("offerDetails.applicationCancel")}
				</button>
			</div>

			{failed && (
				<p role="alert" className="mt-4 text-center text-sm">
					{t("offerDetails.applicationError")}
				</p>
			)}
		</dialog>
	)
}