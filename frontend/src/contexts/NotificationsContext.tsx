/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   NotificationsContext.tsx                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/11/23 18:41:48 by arouland          #+#    #+#             */
/*   Updated: 2026/11/24 11:47:41 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { createContext, useEffect, useState } from "react";
import { useAuth } from "./AuthContext";
import type { ReactNode } from "react";

type Notification = {
    id: string;
    userId: number;
    messageKey: string;
    createdAt: string;
    read: boolean;
};

type NotificationsContextValue = {
    notifications: Notification[];
    unreadCount: number;
    addNotification: (messageKey: string) => void;
    markAllAsRead: () => void;
    clearNotifications: () => void;
};

export const  NotificationsContext = createContext<NotificationsContextValue | null>(null);

export function NotificationsProvider({children}: {children: ReactNode})
{
    const { user } = useAuth();
    const userId = user?.id;

    const [notifications, setNotifications] = useState<Notification[]>([]);

    useEffect(() => {
        setNotifications([]);
    }, [userId]);

    const userNotifications = notifications.filter(notifications => notifications.userId === userId);
    const unreadCount = userNotifications.filter(notifications => !notifications.read).length;
    
    function addNotification(messageKey: string)
    {
        if (userId === undefined) return;

        const notification: Notification = {
            id: crypto.randomUUID(),
            userId,
            messageKey,
            createdAt: new Date().toISOString(),
            read: false,
        };

        setNotifications(prev => [
            notification,
            ...prev,
        ].slice(0, 20));
    }

    function markAllAsRead()
    {
        setNotifications(prev => prev.map(notification => notification.userId === userId ? {...notification, read: true} : notification));
    }

    function clearNotifications()
    {
        setNotifications([]);
    }


    return (
        <NotificationsContext.Provider
            value={{
                notifications: userNotifications,
                unreadCount,
                addNotification,
                markAllAsRead,
                clearNotifications,
            }}
        >
            {children}
        </NotificationsContext.Provider>
    )
}
