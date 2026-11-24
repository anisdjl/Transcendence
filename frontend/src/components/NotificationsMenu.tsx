/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   NotificationsMenu.tsx                              :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/23 19:29:28 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 12:08:59 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { useContext, useEffect, useId, useRef, useState } from "react";
import { useTranslation } from "react-i18next";
import { NotificationsContext } from "../contexts/NotificationsContext"
import ThemeIcon from "./ThemeIcon";

export default function NotificationsMenu()
{
    const { t, i18n } = useTranslation();

    const context = useContext(NotificationsContext);
    if (context === null)
    {
        throw new Error("useNotifications must be used inside NotificationsProvider");
    }

    const { notifications, unreadCount, markAllAsRead, clearNotifications } = context;

    const [isOpen, setIsOpen] = useState(false);

    const containerRef = useRef<HTMLDivElement>(null);
    const buttonRef = useRef<HTMLButtonElement>(null);
    const panelId = useId();

    useEffect(() => {
        if (!isOpen) return;

        function handleOutsideClick(event: PointerEvent)
        {
            if (event.target instanceof Node && !containerRef.current?.contains(event.target))
            {
                setIsOpen(false);
            }
        }

        function handleEscape(event: KeyboardEvent)
        {
            if (event.key === "Escape")
            {
                setIsOpen(false);
                buttonRef.current?.focus();
            }
        }

        document.addEventListener("pointerdown", handleOutsideClick);
        document.addEventListener("keydown", handleEscape);

        return (() => {
            document.removeEventListener("pointerdown", handleOutsideClick);
            document.removeEventListener("keydown", handleEscape);
        });
    }, [isOpen]);

    function formatDate(value: string)
    {
        return new Date(value).toLocaleString(i18n.resolvedLanguage, {
            day: "2-digit",
            month: "2-digit",
            hour: "2-digit",
            minute: "2-digit",
        })
    }

    const actionClass =
        `min-h-11 rounded px-2 text-sm text-ink
            hover:bg-subtle
            focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent`;

    return (
        <div ref={containerRef} className="relative"
            onBlur={event => {
                if (!event.currentTarget.contains(event.relatedTarget))
                {
                    setIsOpen(false);
                }
            }}
        >
            <button ref={buttonRef} type="button"
                onClick={() => setIsOpen(previous => !previous)}
                aria-label={t("notifications.button", {
                    count: unreadCount,
                })}
                aria-expanded={isOpen}
                aria-controls={isOpen ? panelId : undefined}
                className="relative flex size-11 items-center justify-center rounded
                    hover:bg-subtle
                    focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-accent"
            >
                <ThemeIcon src="/icons/bell.svg" width={20} height={20} className="text-muted" />

                {unreadCount > 0 && (
                    <span aria-hidden="true"
                        className="absolute right-0 top-0 flex min-w-5 items-center justify-center rounded-full bg-primary px-1 text-xs font-semibold leading-5 text-[#182824]">
                        {unreadCount}
                    </span>
                )}
            </button>

            <p role="status" className="sr-only">
                {t("notifications.button", { count: unreadCount })}
            </p>

            {isOpen && (
                <section id={panelId} aria-labelledby={`${panelId}-title`}
                    className="absolute right-0 top-full z-50 mt-2 w-80 max-w-[calc(100vw-2rem)] overflow-hidden rounded-lg border border-outline bg-surface text-ink shadow-lg">
                        <div className="border-b border-outline p-4">
                            <h2 id={`${panelId}-title`} className="font-semibold">
                                {t("common.notifications")}
                            </h2>

                            {notifications.length > 0 && (
                                <div className="mt-2 flex flex-wrap gap-1">
                                    {unreadCount > 0 && (
                                        <button type="button"
                                            onClick={markAllAsRead}
                                            className={actionClass}
                                        >
                                            {t("notifications.markAllRead")}
                                        </button>
                                    )}

                                    <button type="button"
                                        onClick={clearNotifications}
                                        className={actionClass}
                                    >
                                        {t("notifications.clear")}
                                    </button>
                                </div>
                            )}
                        </div>

                        {notifications.length === 0 ? (
                            <p className="p-4 text-sm text-muted">
                                {t("notifications.empty")}
                            </p>
                        ) : (
                            <ul className="max-h-80 overflow-y-auto divide-y divide-outline">
                                {notifications.map(notification => (
                                    <li key={notification.id}
                                        className={`p-4 ${notification.read ? "bg-surface" : "bg-tint"}`}
                                    >
                                        <div className="flex items-start gap-2">
                                            {!notification.read && (
                                                <>
                                                    <span aria-hidden="true" className="mt-1.5 size-2 shrink-0 rounded-full bg-primary" />
                                                    <span className="sr-only">
                                                        {t("notifications.unread")}
                                                    </span>
                                                </>
                                            )}

                                            <div className="min-w-0">
                                                <p className="break-words text-sm">
                                                    {t(notification.messageKey)}
                                                </p>

                                                <time dateTime={notification.createdAt}
                                                    className="mt-1 block text-xs text-muted">
                                                        {formatDate(notification.createdAt)}
                                                </time>
                                            </div>
                                        </div>
                                    </li>
                                ))}
                            </ul>
                        )}
                </section>
            )}
        </div>
    );
}
