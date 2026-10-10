/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.jsx                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/06 12:40:28 by arouland          #+#    #+#             */
/*   Updated: 2026/10/09 19:14:05 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import React from 'react'
import { createRoot } from 'react-dom/client'
import { RouterProvider } from 'react-router'
import { router } from './app/router.jsx'
import { i18nReady } from './utils/i18n/index.js'
import './styles.css'

i18nReady.then(() => {
  createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>,
)});

