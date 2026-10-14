from urllib.parse import quote,urlparse

DEFAULT_LOGO : str = ""

def GetLogoViaName(name:str) -> str:
    name = name.strip()

    if not name:
        return DEFAULT_LOGO

    return f"https://img.logo.dev/name/{quote(name, safe='')}"

def GetLogoViaWebsite(website_url: str) -> str:
    domain = urlparse(website_url).hostname
    if (domain is None):
        raise ValueError("Invalid website URL")
    domain = domain.removeprefix("www.")
    return f"https://img.logo.dev/{domain}"

def GetLogoUrl(name:str, website_url: str| None) -> str:
    if (website_url == None):
        return (GetLogoViaName(name))
    return (GetLogoViaWebsite(website_url))
    