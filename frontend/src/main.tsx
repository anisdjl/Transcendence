/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.tsx                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/06 12:40:28 by arouland          #+#    #+#             */
/*   Updated: 2026/10/24 21:47:13 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import React from 'react'
import { createRoot } from 'react-dom/client'
import { RouterProvider } from 'react-router'
import { router } from './app/router'
import { i18nReady } from './utils/i18n/index'
import { AuthProvider } from './contexts/AuthContext'
import './styles.css'

const rootElement = document.getElementById("root");
if (!rootElement) { throw new Error("#root element not found");}


i18nReady.then(() => {
  createRoot(rootElement).render(
  <React.StrictMode>
    <AuthProvider>
      <RouterProvider router={router} />
    </AuthProvider>
  </React.StrictMode>,
)});

