/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   vite.config.js                                     :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/23 14:24:40 by arouland          #+#    #+#             */
/*   Updated: 2026/10/23 14:25:45 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from "@tailwindcss/vite"

export default defineConfig({
  plugins: [
    react(), 
    tailwindcss(),
  ],
  server: {
    host: '0.0.0.0',
    port: 5173,
    strictPort: true,
    allowedHosts: [process.env.DOMAIN_NAME || 'transcendance.fr'],
    proxy: {
      "/api": {
        target: process.env.API_PROXY_TARGET || "https://localhost:5443",
        changeOrigin: true,
        secure: false,
      },
    },
    watch: {
      usePolling: true,
    },
	headers: {
      'Cache-Control': 'no-store',
    },
  },
})
