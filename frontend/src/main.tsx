/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.tsx                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/06 12:40:28 by arouland          #+#    #+#             */
/*   Updated: 2026/11/23 19:28:50 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import React from "react";
import { createRoot } from "react-dom/client";
import { RouterProvider } from "react-router";
import { router } from "./app/router";
import { i18nReady } from "./utils/i18n/index";
import { AuthProvider } from "./contexts/AuthContext";
import { PresenceProvider } from "./contexts/PresenceContext";
import { NotificationsProvider } from "./contexts/NotificationsContext";
import ServerStatusGate from "./components/ServerStatusGate";
import getInitialTheme from "./utils/theme";
import "./styles.css";

document.documentElement.dataset.theme = getInitialTheme();
const rootElement = document.getElementById("root");
if (!rootElement) {
  throw new Error("#root element not found");
}

i18nReady.then(() => {
  createRoot(rootElement).render(
    <React.StrictMode>
      <ServerStatusGate>
        <AuthProvider>
          <NotificationsProvider>
            <PresenceProvider>
              <RouterProvider router={router} />
            </PresenceProvider>
          </NotificationsProvider>
        </AuthProvider>
      </ServerStatusGate>
    </React.StrictMode>,
  );
});
