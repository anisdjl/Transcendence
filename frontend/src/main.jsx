/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   main.jsx                                           :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/06 12:40:28 by arouland          #+#    #+#             */
/*   Updated: 2026/10/06 12:40:29 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import React from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'
import './styles.css'

createRoot(document.getElementById('root')).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>,
)

