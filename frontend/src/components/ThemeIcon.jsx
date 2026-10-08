/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ThemeIcon.jsx                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/08 15:53:05 by arouland          #+#    #+#             */
/*   Updated: 2026/10/08 16:34:30 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

export default function ThemeIcon({src, alt = '', width = 18, height = 18, className = ''}) 
{
  return (
    <span
      role={alt ? 'img' : undefined}
      aria-label={alt || undefined}
      aria-hidden={alt ? undefined : true}
      className={`theme-icon shrink-0 ${className}`}
      style={{
        width,
        height,
        maskImage: `url("${src}")`,
        WebkitMaskImage: `url("${src}")`,
      }}
    />
  )
}
