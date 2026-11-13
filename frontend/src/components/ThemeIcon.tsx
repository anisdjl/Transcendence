/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   ThemeIcon.tsx                                      :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: arouland <arouland@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/10/08 15:53:05 by arouland          #+#    #+#             */
/*   Updated: 2026/10/10 12:20:21 by arouland         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

type ThemeIconProps = {
  src: string;
  alt?: string;
  width?: number;
  height?: number;
  className?: string;
  darkSrc?: string;
}

export default function ThemeIcon({src, alt = '', width = 18, height = 18, className = '', darkSrc} : ThemeIconProps) 
{
  if (darkSrc)
  {
    return (
      <span
        role={alt ? 'img' : undefined}
        aria-label={alt || undefined}
        aria-hidden={alt ? undefined : true}
        className={`theme-icon-pair shrink-0 ${className}`}
        style={{width, height}}
      >
        <img src={src} alt="" aria-hidden="true" className="theme-icon-light" />
        <img src={darkSrc} alt="" aria-hidden="true" className="theme-icon-dark" />
      </span>
    )
  }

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
