type LogoProps = {
    name: string;
    url_logo: string | null;
};


export default function Logo({name, url_logo} : LogoProps)
{
  const cdn = import.meta.env.VITE_LOGO_CDN
  const logoUrl = url_logo && cdn ? new URL(url_logo) : null;
  if (logoUrl)
  {
     
    logoUrl.searchParams.set("token", cdn);
    logoUrl.searchParams.set("format", "png");
    if (document.documentElement.dataset.theme == "dark")
      logoUrl.searchParams.set("theme", "dark");
  }
  return (<>
    <div aria-hidden="true"
                  className={`flex size-11 shrink-0 items-center justify-center rounded ${logoUrl ? "bg-transparent" : "bg-tint"} text-[22px] leading-[31px] font-semibold text-accent`}>
                              {logoUrl ? (<img src={logoUrl.href} alt={name} className="size-full object-contain"/>) : (name.trim().slice(0, 1).toLocaleLowerCase())}
    </div>
  </>
  )
 
}

