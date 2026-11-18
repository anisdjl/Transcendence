import json
from pathlib import Path
from urllib.parse import urlparse

# Liste complète : CAC 40 + GAFAM / Géants US (filiales FR) + French Tech & ESN
COMPANIES_RAW = [
    # ==========================================
    # 1. GAFAM & GÉANTS DE LA TECH AMÉRICAINE (Filiales officielles en France)
    # ==========================================
    {"name": "Google", "siren": "443061841", "website": "https://about.google"},
    {"name": "Apple", "siren": "322989641", "website": "https://apple.com"},
    {"name": "Microsoft", "siren": "327733184", "website": "https://microsoft.com"},
    {"name": "Amazon", "siren": "428741001", "website": "https://amazon.fr"},
    {"name": "Meta (Facebook)", "siren": "499478931", "website": "https://meta.com"},
    {"name": "Netflix", "siren": "880757943", "website": "https://netflix.com"},
    {"name": "Nvidia", "siren": "519782577", "website": "https://nvidia.com"},
    {"name": "Tesla", "siren": "524950367", "website": "https://tesla.com"},
    {"name": "Twitter / X", "siren": "789218682", "website": "https://x.com"},
    {"name": "IBM", "siren": "552118465", "website": "https://ibm.com"},
    {"name": "Oracle", "siren": "380387431", "website": "https://oracle.com"},
    {"name": "Salesforce", "siren": "483983221", "website": "https://salesforce.com"},
    {"name": "Cisco", "siren": "394944946", "website": "https://cisco.com"},
    {"name": "Intel", "siren": "662052026", "website": "https://intel.com"},
    {"name": "Uber", "siren": "537505275", "website": "https://uber.com"},
    {"name": "Airbnb", "siren": "750373243", "website": "https://airbnb.com"},
    {"name": "Adobe", "siren": "350868840", "website": "https://adobe.com"},
    {"name": "Spotify", "siren": "504781444", "website": "https://spotify.com"},
    {"name": "PayPal", "siren": "481577900", "website": "https://paypal.com"},
    {"name": "SAP", "siren": "342939949", "website": "https://sap.com"},
    {"name": "Dell", "siren": "351528401", "website": "https://dell.com"},
    {"name": "HP", "siren": "448694133", "website": "https://hp.com"},

    # ==========================================
    # 2. TOUT LE CAC 40 AU COMPLET (40 entreprises)
    # ==========================================
    {"name": "Air Liquide", "siren": "552096281", "website": "https://airliquide.com"},
    {"name": "Airbus", "siren": "383474814", "website": "https://airbus.com"},
    {"name": "Alstom", "siren": "389058447", "website": "https://alstom.com"},
    {"name": "ArcelorMittal", "siren": "562091983", "website":
    "https://corporate.arcelormittal.com"},
    {"name": "AXA", "siren": "572093920", "website": "https://axa.com"},
    {"name": "BNP Paribas", "siren": "662042449", "website": "https://group.bnpparibas"},
    {"name": "Bouygues", "siren": "572015246", "website": "https://bouygues.com"},
    {"name": "Capgemini", "siren": "330703844", "website": "https://capgemini.com"},
    {"name": "Carrefour", "siren": "652014051", "website": "https://carrefour.com"},
    {"name": "Crédit Agricole", "siren": "784608416", "website": "https://credit-agricole.com"},
    {"name": "Danone", "siren": "552032534", "website": "https://danone.com"},
    {"name": "Dassault Systèmes", "siren": "322306440", "website": "https://3ds.com"},
    {"name": "Edenred", "siren": "527945398", "website": "https://edenred.com"},
    {"name": "Eiffage", "siren": "709804553", "website": "https://eiffage.com"},
    {"name": "Engie", "siren": "542107651", "website": "https://engie.com"},
    {"name": "EssilorLuxottica", "siren": "712049618", "website":
    "https://essilorluxottica.com"},
    {"name": "Eurofins Scientific", "siren": "390848810", "website": "https://eurofins.com"},
    {"name": "Hermès", "siren": "572076396", "website": "https://hermes.com"},
    {"name": "Kering", "siren": "552075020", "website": "https://kering.com"},
    {"name": "L'Oréal", "siren": "632012100", "website": "https://loreal.com"},
    {"name": "Legrand", "siren": "582005336", "website": "https://legrandgroup.com"},
    {"name": "LVMH", "siren": "775670417", "website": "https://lvmh.fr"},
    {"name": "Michelin", "siren": "855200887", "website": "https://michelin.com"},
    {"name": "Orange", "siren": "380129866", "website": "https://orange.com"},
    {"name": "Pernod Ricard", "siren": "582041943", "website": "https://pernod-ricard.com"},
    {"name": "Publicis Groupe", "siren": "542080601", "website": "https://publicisgroupe.com"},
    {"name": "Renault", "siren": "441639465", "website": "https://renaultgroup.com"},
    {"name": "Safran", "siren": "562082909", "website": "https://safran-group.com"},
    {"name": "Saint-Gobain", "siren": "542039532", "website": "https://saint-gobain.com"},
    {"name": "Sanofi", "siren": "395030844", "website": "https://sanofi.fr"},
    {"name": "Schneider Electric", "siren": "542048574", "website": "https://se.com"},
    {"name": "Société Générale", "siren": "552120222", "website":
    "https://societegenerale.com"},
    {"name": "Stellantis", "siren": "542065479", "website": "https://stellantis.com"},
    {"name": "STMicroelectronics", "siren": "395079361", "website": "https://st.com"},
    {"name": "Teleperformance", "siren": "342940251", "website": "https://teleperformance.com"},
    {"name": "Thales", "siren": "552059024", "website": "https://thalesgroup.com"},
    {"name": "TotalEnergies", "siren": "542051180", "website": "https://totalenergies.com"},
    {"name": "Unibail-Rodamco-Westfield", "siren": "682024096", "website": "https://urw.com"},
    {"name": "Veolia", "siren": "403210032", "website": "https://veolia.com"},
    {"name": "Vinci", "siren": "552037806", "website": "https://vinci.com"},

    # ==========================================
    # 3. LICORNES & STARTUPS FRANÇAISES (Next 40 / FT120)
    # ==========================================
    {"name": "Doctolib", "siren": "801454556", "website": "https://doctolib.fr"},
    {"name": "Deezer", "siren": "538965858", "website": "https://deezer.com"},
    {"name": "BlaBlaCar", "siren": "491904546", "website": "https://blablacar.fr"},
    {"name": "OVHcloud", "siren": "424761419", "website": "https://ovhcloud.com"},
    {"name": "Back Market", "siren": "807758794", "website": "https://backmarket.fr"},
    {"name": "Swile", "siren": "824012977", "website": "https://swile.co"},
    {"name": "Ledger", "siren": "808637078", "website": "https://ledger.com"},
    {"name": "Qonto", "siren": "819489626", "website": "https://qonto.com"},
    {"name": "Payfit", "siren": "814681649", "website": "https://payfit.com"},
    {"name": "Alan", "siren": "818373796", "website": "https://alan.com"},
    {"name": "Mirakl", "siren": "538466170", "website": "https://mirakl.com"},
    {"name": "ManoMano", "siren": "752979930", "website": "https://manomano.fr"},
    {"name": "Contentsquare", "siren": "539655615", "website": "https://contentsquare.com"},
    {"name": "Voodoo", "siren": "792497796", "website": "https://voodoo.io"},
    {"name": "Lydia", "siren": "539626863", "website": "https://lydia-app.com"},
    {"name": "Pennylane", "siren": "881618821", "website": "https://pennylane.com"},
    {"name": "Spendesk", "siren": "821893260", "website": "https://spendesk.com"},
    {"name": "Malt Community", "siren": "791354899", "website": "https://malt.fr"},
    {"name": "OpenClassrooms", "siren": "493561363", "website": "https://openclassrooms.com"},
    {"name": "Criteo", "siren": "484786413", "website": "https://criteo.com"},
    {"name": "Dailymotion", "siren": "483487849", "website": "https://dailymotion.com"},
    {"name": "Sorare", "siren": "844358291", "website": "https://sorare.com"},
    {"name": "Vestiaire Collective", "siren": "517838836", "website":
    "https://vestiairecollective.com"},
    {"name": "Meero", "siren": "819583717", "website": "https://meero.com"},
    {"name": "Algolia", "siren": "789721792", "website": "https://algolia.com"},
    {"name": "Dataiku", "siren": "790076046", "website": "https://dataiku.com"},
    {"name": "Brevo (Sendinblue)", "siren": "498019298", "website": "https://brevo.com"},
    {"name": "Younited Credit", "siren": "517586376", "website": "https://younited-credit.com"},
    {"name": "Ivalua", "siren": "428800924", "website": "https://ivalua.com"},

    # ==========================================
    # 4. ESN, TÉLÉCOMS, TRANSPORTS, RETAIL & SERVICES
    # ==========================================
    {"name": "Ubisoft", "siren": "347956385", "website": "https://ubisoft.com"},
    {"name": "Atos", "siren": "542097902", "website": "https://atos.net"},
    {"name": "Sopra Steria", "siren": "326827508", "website": "https://soprasteria.com"},
    {"name": "Worldline", "siren": "378901946", "website": "https://worldline.com"},
    {"name": "Iliad (Free)", "siren": "342376332", "website": "https://iliad.fr"},
    {"name": "SFR", "siren": "343059564", "website": "https://sfr.fr"},
    {"name": "Bouygues Telecom", "siren": "397633565", "website": "https://bouyguestelecom.fr"},
    {"name": "SNCF", "siren": "808332670", "website": "https://sncf.com"},
    {"name": "RATP", "siren": "775663438", "website": "https://ratp.fr"},
    {"name": "Air France-KLM", "siren": "552043002", "website": "https://airfranceklm.com"},
    {"name": "CMA CGM", "siren": "562024422", "website": "https://cma-cgm.com"},
    {"name": "EDF", "siren": "552081317", "website": "https://edf.fr"},
    {"name": "La Poste", "siren": "356000000", "website": "https://laposte.fr"},
    {"name": "Auchan", "siren": "410409460", "website": "https://auchan-retail.com"},
    {"name": "Decathlon", "siren": "306138900", "website": "https://decathlon.fr"},
    {"name": "Fnac Darty", "siren": "055800267", "website": "https://fnacdarty.com"},
    {"name": "Leroy Merlin", "siren": "384560942", "website": "https://leroymerlin.fr"},
    {"name": "Dassault Aviation", "siren": "712042456", "website":
    "https://dassault-aviation.com"},
    {"name": "Crédit Mutuel", "siren": "588505503", "website": "https://creditmutuel.fr"},
    {"name": "BPCE", "siren": "493455042", "website": "https://groupebpce.com"}
]

def build_logo_url(website: str) -> str:
    """Extrait le nom de domaine pour logo.dev comme dans app.api.logo."""
    domain = urlparse(website).hostname or ""
    domain = domain.removeprefix("www.")
    return f"https://img.logo.dev/{domain}"

def main():
    final_companies = []
    seen_sirens = set()

    for comp in COMPANIES_RAW:
        siren = str(comp["siren"]).zfill(9)  # Vérifie les 9 chiffres
        if siren in seen_sirens:
            continue
        seen_sirens.add(siren)

        website = comp["website"]
        logo_url = build_logo_url(website)

        final_companies.append({
            "name": comp["name"],
            "siren": siren,
            "url_website": website,
            "url_logo": logo_url
        })

    # Dossier de destination : backend/src/app/data/
    target_dir = Path("backend/src/app/data")
    target_dir.mkdir(parents=True, exist_ok=True)
    target_file = target_dir / "companies.json"

    with open(target_file, "w", encoding="utf-8") as f:
        json.dump(final_companies, f, ensure_ascii=False, indent=2)

    print(f"✅ {len(final_companies)} entreprises générées avec succès dans {target_file}")

if __name__ == "__main__":
    main()