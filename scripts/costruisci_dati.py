"""Genera data/dati.js e data/estratti/*.csv dai file originali.

Uso:
  python scripts/costruisci_dati.py CARTELLA_REPO_UNEP CARTELLA_REPO_IPCC FILE_EDGAR_XLSX CARTELLA_IGCC CARTELLA_AR6_CAP7

FILE_EDGAR_XLSX e' EDGAR_2026_GHG_booklet_2026.xlsx, da https://edgar.jrc.ec.europa.eu/report_2026
CARTELLA_IGCC: https://github.com/ClimateIndicator/data
CARTELLA_AR6_CAP7: https://github.com/chrisroadmap/ar6
Gli altri due repository sono:
  https://github.com/lambwf/UNEP-Gap-Report-2026-Chapter-2
  https://github.com/mcc-apsis/AR6-Emissions-trends-and-drivers
I valori letti da PDF (IEA, FAO GLEAM, Global Carbon Budget) sono scritti qui sotto, con pagina e riga.
"""
import csv, json, sys
from pathlib import Path
import openpyxl
from openpyxl.utils import get_column_letter as L

UNEP, IPCC, EDGAR, IGCC, AR6 = (Path(a) for a in sys.argv[1:6])
QUI = Path(__file__).resolve().parent.parent
EST = QUI / "data" / "estratti"
REPO = "https://github.com/FrancescoBo/gwp/blob/main/data/estratti/"
CU = "d273168c9ed09e9507be892cf7b291908f426a59"
CI = "e1bd56082ac033efffb675d467a9f2428523ad75"
GU = f"https://github.com/lambwf/UNEP-Gap-Report-2026-Chapter-2/blob/{CU}/"
GI = f"https://github.com/mcc-apsis/AR6-Emissions-trends-and-drivers/blob/{CI}/"
F_GLOB = "results/UNEP-Gap-Report-2026-Chapter-2-Data-Global.xlsx"
F_INC = "results/standard/UNEP-EGR-2026-appendix-uncertainties.xlsx"
F_FAO = "sources/FAO_Emissions_Totals_E_All_Data_NOFLAG_2025_10_08.csv"
F_IPCC18 = "R/Analysis and figures for ESSD paper/Results/Data/ipcc_ar6_gas_data_2021-11-12.xlsx"
F_IPCC = "Results/Plot data/ipcc_ar6_figure_direct_indirect_emissions.xlsx"
WEO = "https://iea.blob.core.windows.net/assets/9753df19-0a71-422a-b725-012c555763b3/WorldEnergyOutlook2025.pdf"
GCB = "https://essd.copernicus.org/preprints/essd-2026-895/essd-2026-895.pdf"
ANNI = list(range(1990, 2026))


def fogli(p):
    wb = openpyxl.load_workbook(p, read_only=True, data_only=True)
    out = {}
    for ws in wb:
        ws.reset_dimensions()
        out[ws.title] = [list(r) for r in ws.iter_rows(values_only=True)]
    return out


def scrivi_csv(nome, righe):
    with open(EST / nome, "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(righe)


FONTI = {
    "F1": dict(ente="UNEP", breve="UNEP 2026", titolo="Emissions Gap Report 2026, capitolo 2: dati globali per gas e settore",
               base="Dati EDGAR 2026 (JRC) e Global Carbon Budget, elaborati da W. F. Lamb, autore del capitolo", gwp="GWP100, AR6",
               letto="File dati originale (xlsx), versione del 2 novembre 2026", url=GU + F_GLOB, licenza="Non indicata nel repository; citare UNEP e l'autore",
               altri=[["Rapporto (pdf)", "https://wedocs.unep.org/server/api/core/bitstreams/3b59cfb3-7b48-404e-9dbb-3774aaa4876d/content"], ["Repository dei dati", "https://github.com/lambwf/UNEP-Gap-Report-2026-Chapter-2"], ["EDGAR 2026", "https://edgar.jrc.ec.europa.eu/report_2026"]]),
    "F2": dict(ente="IPCC", breve="IPCC AR6", titolo="Sesto rapporto di valutazione, Gruppo di lavoro III, capitolo 2: emissioni dirette e indirette 2019",
               base="Dati EDGAR v6 dietro la figura 2.12", gwp="GWP100, AR6", letto="File dati originale (xlsx) della figura", url=GI + F_IPCC.replace(" ", "%20"),
               licenza="Citare IPCC", altri=[["Capitolo 2", "https://www.ipcc.ch/report/ar6/wg3/chapter/chapter-2/"], ["Figura 2.12", "https://www.ipcc.ch/report/ar6/wg3/figures/chapter-2/figure-2-12"]]),
    "F3": dict(ente="IEA", breve="IEA WEO 2025", titolo="World Energy Outlook 2025, Annex A, tabella A.4a", base="CO₂ da combustione e processi industriali", gwp="Solo CO₂",
               letto="Tabella letta dal testo del PDF; valori 2024 ricontrollati sulla tabella A.4b (p. 425), identici", url=WEO + "#page=418",
               licenza="CC BY 4.0, con i termini d'uso IEA", altri=[["Termini IEA", "https://www.iea.org/terms"]]),
    "F4": dict(ente="FAO", breve="FAOSTAT", titolo="FAOSTAT, Emissions Totals", base="Area World, metodo FAO Tier 1", gwp="GWP100, AR5",
               letto="File dati originale (csv) dell'8 ottobre 2025, dalla copia nel repository della fonte UNEP", url="https://www.fao.org/faostat/en/#data/GT",
               licenza="CC BY 4.0", altri=[["Nota FAO 2001–2023", "https://openknowledge.fao.org/server/api/core/bitstreams/7278290b-334e-457e-a589-439a971ecc84/content"]]),
    "F5": dict(ente="FAO", breve="FAO GLEAM", titolo="Pathways towards lower emissions, modello GLEAM 3", base="Analisi del ciclo di vita dell'allevamento", gwp="GWP100, AR6",
               letto="Testo del PDF, p. 4", url="https://doi.org/10.4060/cc9029en", licenza="CC BY-NC-SA 3.0 IGO",
               altri=[["Comunicato FAO", "https://www.fao.org/newsroom/detail/new-fao-report-maps-pathways-towards-lower-livestock-emissions/"]]),
    "F6": dict(ente="Global Carbon Project", breve="GCB 2026", titolo="Global Carbon Budget 2026", base="Modelli bookkeeping dell'uso del suolo", gwp="Solo CO₂",
               letto="Testo del PDF (preprint ESSD), sezione 3.2.2, pp. 33–34", url=GCB + "#page=33", licenza="CC BY 4.0 (Copernicus)",
               altri=[["Sito del progetto", "https://globalcarbonbudget.org/"]]),
    "F7": dict(ente="JRC, Commissione europea", breve="EDGAR 2026", titolo="GHG emissions of all world countries, 2026 Report: file dati EDGAR_2026_GHG", base="Emissioni mondiali per gas e per settore. È la stessa banca dati da cui parte UNEP",
               gwp="GWP100, AR5; qui convertito in AR6", letto="File dati originale (xlsx), foglio «GHG_by_sector_and_country», letto dalla copia integrale nel repository datasets/ghg-emissions-by-country",
               url="https://edgar.jrc.ec.europa.eu/report_2026", licenza="CC BY 4.0; la CO₂ IEA-EDGAR è CC BY-NC-ND 4.0",
               altri=[["File dati (xlsx)", "https://edgar.jrc.ec.europa.eu/booklet/EDGAR_2026_GHG_booklet_2026.xlsx"], ["Copia su GitHub", "https://github.com/datasets/ghg-emissions-by-country/tree/38aeec60e70cf62d46b9cbf1d95047f53e85424d/archive/edgar"]]),
    "F8": dict(ente="JRC, Commissione europea", breve="Solazzo 2021", titolo="Uncertainties in the EDGAR emission inventory of greenhouse gases (Atmos. Chem. Phys., 21, 5655–5683)", base="Analisi dal basso dell'incertezza di EDGAR, anno 2015. Serve solo da confronto",
               gwp="Intervallo al 95%", letto="Testo del PDF, tabella 6, p. 5675", url="https://doi.org/10.5194/acp-21-5655-2021", licenza="CC BY 4.0", altri=[["PDF", "https://acp.copernicus.org/articles/21/5655/2021/acp-21-5655-2021.pdf"]]),
    "F9": dict(ente="IGCC", breve="IGCC 2025", titolo="Indicators of Global Climate Change 2025: forzante radiativa effettiva dal 1750", base="Aggiornamento annuale degli indicatori con i metodi dell'AR6 (Forster et al., 2026)", gwp="W/m²",
               letto="File dati originali (csv)", url="https://github.com/ClimateIndicator/data/tree/d9726573dccd9381652432b58b38f670af493c1c/data/base", licenza="CC BY 4.0", altri=[["Articolo", "https://essd.copernicus.org/articles/18/3889/2026/"]]),
    "F10": dict(ente="IPCC", breve="IPCC AR6 WG1", titolo="AR6, Gruppo di lavoro I, capitolo 7, tabella 7.SM.7: metriche di emissione", base="AGWP: forzante accumulata in 20 o 100 anni da un chilogrammo emesso", gwp="AGWP e GWP, AR6",
               letto="File dati originale (csv) dell'autore del capitolo; valori della CO₂ ricontrollati sul PDF", url="https://www.ipcc.ch/report/ar6/wg1/downloads/report/IPCC_AR6_WGI_Chapter07_SM.pdf", licenza="Citare IPCC",
               altri=[["File dati (csv)", "https://github.com/chrisroadmap/ar6/blob/24f279260fc2d1ebd09b2bd4114f2be11859e925/data_output/7sm/metrics_supplement_cleaned.csv"]]),
    "F11": dict(ente="Agenzia europea dell'ambiente", breve="EEA", titolo="Atmospheric greenhouse gas concentrations", base="Concentrazione totale in CO₂ equivalente, aerosol compresi", gwp="ppm di CO₂ equivalente", letto="Testo della pagina",
               url="https://www.eea.europa.eu/en/analysis/indicators/atmospheric-greenhouse-gas-concentrations", licenza="CC BY 4.0", altri=[]),
    "F12": dict(ente="Jenkins et al.", breve="Jenkins 2018", titolo="Framing Climate Goals in Terms of Cumulative CO2-Forcing-Equivalent Emissions (Geophys. Res. Lett.)", base="Emissioni «forcing-equivalent», aerosol compresi", gwp="CO₂-fe", letto="Abstract",
               url="https://doi.org/10.1002/2017GL076173", licenza="Citare gli autori", altri=[]),
    "F13": dict(ente="npj Climate and Atmospheric Science", breve="npj 2021", titolo="Quantifying non-CO2 contributions to remaining carbon budgets", base="Contributo degli aerosol al bilancio di carbonio residuo", gwp="CO₂-fe", letto="Testo dell'articolo",
               url="https://www.nature.com/articles/s41612-021-00203-9", licenza="CC BY 4.0", altri=[]),
    "F14": dict(ente="Lee et al.", breve="Lee 2021", titolo="The contribution of global aviation to anthropogenic climate forcing for 2000 to 2018 (Atmos. Environ., 244, 117834)", base="Scie degli aerei in CO₂eq; serve da verifica del metodo", gwp="GWP100", letto="Tabella 5, dal testo di un PDF che la riproduce",
               url="https://doi.org/10.1016/j.atmosenv.2020.117834", licenza="CC BY 4.0", altri=[]),
}

# ------------------------------------------------------------------ F1: serie
g = fogli(UNEP / F_GLOB)
settori, gas = g["total_by_sector"], g["total_by_gas"]
scrivi_csv("unep2026_total_by_sector.csv", settori)
scrivi_csv("unep2026_total_by_gas.csv", [r for r in gas])

MACRO = [
    ("ELE", "Elettricità e calore", "Centrali elettriche e teleriscaldamento. Le emissioni sono attribuite a chi produce la corrente, non a chi la usa."),
    ("IND", "Industria", "Combustibili bruciati nelle fabbriche più emissioni di processo, cioè quelle che nascono dalle reazioni chimiche. UNEP tiene separate le due parti; qui sono unite, come fa l'IPCC."),
    ("TRA", "Trasporti", "Combustibili bruciati da veicoli, navi, aerei e treni. L'elettricità di treni e auto elettriche è in «Elettricità e calore»."),
    ("AGR", "Agricoltura", "Metano e protossido di azoto da animali, risaie e suoli. Non comprende trattori, fertilizzanti prodotti in fabbrica né deforestazione."),
    ("COM", "Produzione di combustibili", "Estrazione, raffinazione e trasporto di carbone, petrolio e gas, comprese le perdite di metano."),
    ("LUL", "Uso del suolo (LULUCF)", "CO₂ netta da deforestazione, ricrescita, gestione forestale e torbiere, secondo i modelli globali."),
    ("EDI", "Edifici", "Combustibili bruciati in case e uffici. L'elettricità usata negli edifici è in «Elettricità e calore»."),
    ("RIF", "Rifiuti", "Discariche, acque reflue, incenerimento senza recupero di energia e alcune voci minori."),
]
MICRO = [
    ("ELE", "ele", "Elettricità e calore", "Energy | Power", "Power", "Centrali elettriche e teleriscaldamento, chiunque consumi la corrente.", "1.A.1.a"),
    ("IND", "comb", "Combustione in fabbrica", "Energy | Industry", "Industry", "Combustibili bruciati in fabbriche e cantieri: acciaio, cemento, chimica, carta, alimentare.", "1.A.2"),
    ("IND", "fgas", "Gas refrigeranti e altri processi", "Industrial processes", "Other (Industrial processes)", "Soprattutto HFC da refrigerazione e condizionamento; poi elettronica, calce, vetro, solventi.", "2.A.2–4, 2.D–G"),
    ("IND", "cem", "Cemento, processo", "Industrial processes", "Cement (excl. carbonation)", "CO₂ liberata dal calcare nella produzione di clinker. Il combustibile dei forni è in «Combustione in fabbrica».", "2.A.1"),
    ("IND", "chi", "Chimica, processo", "Industrial processes", "Chemicals", "Ammoniaca, acido nitrico, petrolchimica e simili.", "2.B"),
    ("IND", "met", "Metalli, processo", "Industrial processes", "Metals", "Emissioni di processo di acciaio, alluminio e altri metalli.", "2.C"),
    ("TRA", "str", "Strada", "Energy | Transport", "Road", "Auto, camion, autobus, moto.", "1.A.3.b"),
    ("TRA", "nav", "Navi, treni e altro", "Energy | Transport", "Other (Transport)", "Navigazione interna e internazionale, ferrovie, condotte.", "1.A.3.c–e"),
    ("TRA", "aer", "Aviazione", "Energy | Transport", "Aviation", "Voli nazionali e internazionali. Non comprende gli effetti diversi dai gas serra, come le scie.", "1.A.3.a"),
    ("AGR", "all", "Allevamento", "Agriculture", "Livestock", "Digestione dei ruminanti e gestione del letame. Non comprende mangimi, pascoli e deforestazione.", "3.A"),
    ("AGR", "suo", "Suoli, riso, residui bruciati", "Agriculture", "Biomass burning, soils and rice", "N₂O da fertilizzanti e letame, metano dalle risaie, bruciatura dei residui, urea e calcitazione.", "3.C"),
    ("COM", "car", "Carbone", "Energy | Fuel production", "Solid fuels", "Metano disperso dalle miniere ed emissioni della trasformazione del carbone.", "1.B.1"),
    ("COM", "oil", "Petrolio e gas", "Energy | Fuel production", "Oil and gas", "Metano disperso o rilasciato e gas bruciato in torcia da pozzi, impianti e gasdotti.", "1.B.2"),
    ("COM", "raf", "Raffinerie e altro", "Energy | Fuel production", "Other (Fuel production)", "Combustibili bruciati per produrre altri combustibili.", "1.A.1.b–c"),
    ("LUL", "lul", "Uso del suolo (LULUCF)", None, "CO2 LULUCF (global bookkeeping)", "Deforestazione, ricrescita, gestione forestale, torbiere. Saldo netto, solo CO₂.", "3.B"),
    ("EDI", "edi", "Case, uffici e combustibili agricoli", "Energy | Buildings & other", "Buildings", "Riscaldamento, cottura, acqua calda. Comprende anche i combustibili di agricoltura e pesca, per esempio i trattori.", "1.A.4"),
    ("EDI", "alt", "Usi non specificati", "Energy | Buildings & other", "Other (Buildings)", "Combustione non attribuita ad altre voci.", "1.A.5"),
    ("RIF", "acq", "Acque reflue", "Waste", "Liquid waste", "Metano e N₂O da depurazione e scarichi.", "4.D"),
    ("RIF", "sol", "Rifiuti solidi", "Waste", "Solid waste", "Metano dalle discariche, compostaggio, incenerimento senza recupero di energia.", "4.A–C"),
    ("RIF", "arf", "Altri rifiuti", "Waste", "Other waste", "Voce residuale.", "4.E"),
    ("RIF", "n2o", "N₂O indiretto e incendi fossili", "Waste", "Other (Indirect N2O and fossil fuel fires)", "N₂O dalla deposizione di azoto; incendi di carbone e petrolio.", "5.A–B"),
]


def serie(tab, foglio, estratto, trova, etichetta):
    h = [str(x) for x in tab[0]]
    c0 = h.index("1990")
    assert h[c0:c0 + 36] == [str(a) for a in ANNI]
    r = next(i for i, x in enumerate(tab) if trova(x))
    return dict(v=tab[r][c0:c0 + 36], foglio=foglio, riga=r + 1, col0=c0 + 1, voce=etichetta, estratto=REPO + f"{estratto}#L{r+1}")


sg = lambda k: serie(gas, "total_by_gas", "unep2026_total_by_gas.csv", lambda x: x[0] == k, k)
SERIE = {}
for m, i, n, l2, l3, d, cod in MICRO:
    s = sg(l3) if l2 is None else serie(settori, "total_by_sector", "unep2026_total_by_sector.csv", lambda x: x[1] == l2 and x[2] == l3, f"{l2} / {l3}")
    SERIE[i] = dict(s, macro=m, nome=n, desc=d, ipcc=cod)
inc = fogli(UNEP / F_INC)["data"]
scrivi_csv("unep2026_uncertainties.csv", inc)
GAS = []
for i, n, k, ki, d in [
    ("co2", "CO₂ fossile e industriale", "CO2 Fossil", "CO2 Fossil", "Carbone, petrolio, gas, cemento"),
    ("luc", "CO₂ da uso del suolo", "CO2 LULUCF (global bookkeeping)", "CO2 LULUCF", "Deforestazione al netto delle ricrescite"),
    ("ch4", "Metano (CH₄)", "CH4", "CH4", "Allevamento, combustibili fossili, rifiuti, riso"),
    ("n2o", "Protossido di azoto (N₂O)", "N2O", "N2O", "Fertilizzanti e letame"),
    ("fg", "Gas fluorurati", "F-gases", "F-gases", "Refrigerazione e industria"),
    ("tot", "Totale", "GHG", "Total", "Tutti i gas serra"),
]:
    r = next(j for j, x in enumerate(inc) if x[1] == ki)
    GAS.append(dict(id="g_" + i, nome=n, desc=d))
    SERIE["g_" + i] = dict(sg(k), nome=n, inc=dict(v=inc[r][4], cella=f"E{r+1}", estratto=REPO + f"unep2026_uncertainties.csv#L{r+1}", url=GU + F_INC))
SERIE["g_inv"] = dict(sg("CO2 LULUCF (national inventory)"), nome="LULUCF secondo gli inventari nazionali")

# ------------------------------------------------------------------ dati singoli
D = {}


def dato(i, nome, v, anno, fonte, dove, perim, u="Gt CO₂eq", tipo="Pubblicato", estratto=None, url=None, gruppo=None, desc=None, inp=None, stima=None, lo=None, hi=None):
    assert i not in D, i
    D[i] = {k: x for k, x in dict(nome=nome, v=v, anno=anno, fonte=fonte, dove=dove, perim=perim, u=u, tipo=tipo, estratto=estratto, url=url, gruppo=gruppo, desc=desc, inp=inp, stima=stima, lo=lo, hi=hi).items() if x is not None}


# F3 IEA (Mt CO2, tabella A.4a, colonna 2024)
P3 = "CO₂ da combustione e processo; esclusa l'elettricità acquistata"
for i, n, mt, riga, gr in [
    ("iea_tot", "Totale CO₂", 38153, "Total CO2", None), ("iea_ele", "Elettricità e calore", 15588, "Electricity and heat sectors", None),
    ("iea_ind", "Industria", 9057, "Industry", None), ("iea_acc", "Acciaio", 2750, "Iron and steel", "prod"), ("iea_cem", "Cemento, processo e combustibile", 2324, "Cement", "prod"),
    ("iea_chi", "Chimica", 1394, "Chemicals", "prod"), ("iea_all", "Alluminio", 251, "Aluminium", "prod"), ("iea_tra", "Trasporti", 8358, "Transport", None),
    ("iea_str", "Strada", 6232, "Road", None), ("iea_aut", "Auto", 3208, "Passenger cars", "prod"), ("iea_cam", "Camion pesanti", 1968, "Heavy-duty trucks", "prod"),
    ("iea_aer", "Aviazione", 1018, "Aviation", "prod"), ("iea_nav", "Navigazione", 847, "Shipping", "prod"), ("iea_edi", "Edifici", 2802, "Buildings", None),
    ("iea_res", "Case, solo combustibili", 1911, "Residential", "prod"), ("iea_ser", "Uffici e servizi, solo combustibili", 891, "Services", "prod")]:
    dato(i, n, mt / 1000, "2024", "F3", f"Tabella A.4a, p. 418, riga «{riga}», colonna 2024: {mt} Mt CO₂", P3, u="Gt CO₂", gruppo=gr)

# F2 IPCC
f2 = fogli(IPCC / F_IPCC)
for t, nome in [("direct emissions", "ipcc_ar6_dirette_2019.csv"), ("indirect emissions", "ipcc_ar6_con_elettricita_2019.csv"), ("indirect emissions - subsectors", "ipcc_ar6_sottosettori_2019.csv")]:
    scrivi_csv(nome, f2[t])


def ipcc(i, nome, foglio, trova, col, est, perim):
    tab = f2[foglio]
    r = next(j for j, x in enumerate(tab) if trova(x))
    dato(i, nome, tab[r][col], "2019", "F2", f"Foglio «{foglio}», cella {L(col+1)}{r+1}", perim, estratto=REPO + est + f"#L{r+1}")


for k, n in [("Industry", "Industria"), ("Buildings", "Edifici"), ("Transport", "Trasporti"), ("Energy systems", "Altra energia")]:
    a = k.split()[0].lower()[:3]
    ipcc("ip_d_" + a, n + ", dirette", "direct emissions", lambda x: x[0] == k, 1, "ipcc_ar6_dirette_2019.csv", "Solo ciò che si emette sul posto")
    ipcc("ip_t_" + a, n + ", con elettricità", "indirect emissions", lambda x: x[0] == k, 3, "ipcc_ar6_con_elettricita_2019.csv", "Dirette più elettricità e calore acquistati")
ipcc("ip_ele", "Elettricità e calore", "direct emissions", lambda x: x[0] == "Electricity & heat", 1, "ipcc_ar6_dirette_2019.csv", "Attribuite a chi produce")
ipcc("ip_riso", "Riso", "indirect emissions - subsectors", lambda x: x[1] == "Rice cultivation (CH4)", 2, "ipcc_ar6_sottosettori_2019.csv", "Metano dalle risaie")

# F4 FAO
righe = []
with open(UNEP / F_FAO, encoding="utf-8", errors="replace", newline="") as f:
    rd = csv.reader(f)
    testa = next(rd)
    ix = {k: testa.index(k) for k in ("Area", "Item", "Element", "Source", "Y2023")}
    for n, r in enumerate(rd, 2):
        if r[ix["Area"]] == "World" and r[ix["Element"]] == "Emissions (CO2eq) (AR5)" and r[ix["Source"]] == "FAO TIER 1":
            righe.append((n, r))
righe.sort(key=lambda x: x[1][ix["Item"]])
scrivi_csv("faostat_world_co2eq_ar5.csv", [["riga_nel_file_originale"] + testa] + [[n] + r for n, r in righe])
FAO = {r[ix["Item"]]: (n, float(r[ix["Y2023"]]) / 1e6, k) for k, (n, r) in enumerate(righe, 2) if r[ix["Y2023"]]}
for gr, voci in {
    "farm": [("fa_ent", "Digestione dei ruminanti", "Enteric Fermentation"), ("fa_ene", "Energia usata in azienda", "On-farm energy use"), ("fa_dre", "Suoli organici drenati", "Drained organic soils"),
             ("fa_pas", "Letame lasciato sui pascoli", "Manure left on Pasture"), ("fa_ris", "Riso", "Rice Cultivation"), ("fa_fer", "Uso di fertilizzanti di sintesi", "Synthetic Fertilizers"),
             ("fa_ges", "Gestione del letame", "Manure Management"), ("fa_sav", "Incendi di savana", "Savanna fires"), ("fa_res", "Residui colturali", "Crop Residues"),
             ("fa_app", "Letame sparso sui campi", "Manure applied to Soils"), ("fa_bru", "Residui colturali bruciati", "Burning - Crop residues")],
    "suolo": [("fa_for", "Conversione netta di foreste", "Net Forest conversion"), ("fa_ior", "Incendi di suoli organici", "Fires in organic soils"), ("fa_itr", "Incendi in foreste tropicali umide", "Fires in humid tropical forests")],
    "filiera": [("fa_rif", "Rifiuti alimentari e reflui", "Agrifood Systems Waste Disposal"), ("fa_dom", "Consumo domestico", "Food Household Consumption"), ("fa_ven", "Vendita al dettaglio", "Food Retail"),
                ("fa_tra", "Trasporto", "Food Transport"), ("fa_tsf", "Trasformazione", "Food Processing"), ("fa_pfe", "Produzione di fertilizzanti", "Fertilizers Manufacturing"),
                ("fa_imb", "Imballaggi", "Food Packaging"), ("fa_pes", "Produzione di pesticidi", "Pesticides Manufacturing")],
    "fao_tot": [("fa_T", "Sistema agroalimentare", "Agrifood systems"), ("fa_Tf", "Dentro l'azienda agricola", "Farm gate"), ("fa_Ts", "Cambio d'uso del suolo", "Land-use change"), ("fa_Tp", "Prima e dopo l'azienda", "Pre- and post-production"),
                ("fa_all", "Allevamento, solo animali e letame", "Emissions from livestock"), ("fa_mon", "Tutti i settori", "All sectors with LULUCF"), ("fa_ipc", "Agricoltura, perimetro IPCC", "IPCC Agriculture"), ("fa_was", "Rifiuti", "Waste")],
}.items():
    for i, n, k in voci:
        rg, v, le = FAO[k]
        dato(i, n, v, "2023", "F4", f"Area World, voce «{k}», elemento «Emissions (CO2eq) (AR5)», riga {rg} del csv, colonna Y2023", "Tutti i gas serra", gruppo=gr, estratto=REPO + f"faostat_world_co2eq_ar5.csv#L{le}")

# F5 GLEAM
dato("gl_tot", "Allevamento, intera filiera", 6.2, "2015", "F5", "p. 4, «Absolute greenhouse gas emissions»", "Mangimi, deforestazione collegata, animali, letame, energia, post-azienda")
for i, n, q in [("bov", "Bovini", 62), ("sui", "Suini", 14), ("pol", "Polli", 9), ("buf", "Bufali", 8), ("ovi", "Ovini e caprini", 7)]:
    dato("gl_" + i, n, 6.2 * q / 100, "2015", "F5", f"p. 4: quota {q}%, applicata al totale di 6,2 Gt della stessa pagina", "Intera filiera dell'allevamento", tipo=f"Calcolato: {q}% × 6,2 Gt", gruppo="specie")

# F6 GCB
RANGE = {k: v for k, v in {'def': (0.9, 1.1), 'ita': (0.8, 1.2), 'leg': (0.1, 0.7), 'tor': (0.2, 0.3), 'veg': (0.2, 0.2), 'tra': (0, 0.1), 'vri': (-0.2, -0.2), 'rim': (-0.7, -0.4), 'itr': (-0.9, -0.7)}.items()}  # GtC/anno, tra parentesi quadre nella fonte
for i, n, c, ri, pg in [
    ("def", "Deforestazione permanente", 1.0, "1108–1109", 33), ("ita", "Agricoltura itinerante, taglio", 1.0, "1110–1111", 33), ("leg", "Prelievo di legno e gestione forestale", .4, "1116–1117", 33),
    ("tor", "Torbiere drenate o bruciate", .2, "1117–1118", 33), ("veg", "Altra vegetazione, conversione", .2, "1110", 33), ("tra", "Passaggi tra campi, pascoli e città", .1, "1119", 34),
    ("vri", "Altra vegetazione, ricrescita", -.2, "1114", 33), ("rim", "Rimboschimento e nuove foreste", -.6, "1112–1113", 33), ("itr", "Agricoltura itinerante, ricrescita", -.8, "1114–1115", 33)]:
    t = str(c).replace(".", ",").replace("-", "−")
    dato("gc_" + i, n, round(c * 3.664, 4), "media 2016–2025", "F6", f"Sezione 3.2.2, p. {pg}, righe {ri}: {t} GtC/anno", "Solo CO₂, modelli bookkeeping", u="Gt CO₂", tipo=f"Calcolato: {t} GtC × 3,664 (da carbonio a CO₂)", gruppo="flussi", lo=round(RANGE[i][0] * 3.664, 4), hi=round(RANGE[i][1] * 3.664, 4), url=GCB + f"#page={pg}")

# ------------------------------------------------------------------ incrocio sottosettore x gas, 2025
e = fogli(EDGAR)["GHG_by_sector_and_country"]
ce = [str(x) for x in e[0]].index("2025")
K = {"CH4": (27.9, 28), "N2O": (273, 265)}
GN = {"CO2": "CO₂", "CH4": "metano", "N2O": "N₂O", "F": "gas fluorurati"}
SET = {"ele": "Power Industry", "ind": "Industrial Combustion", "edi": "Buildings", "tra": "Transport", "agr": "Agriculture", "com": "Fuel Production", "pro": "Processes", "rif": "Waste"}
SETN = {"ele": "Elettricità e calore", "ind": "Combustione in fabbrica", "edi": "Edifici", "tra": "Trasporti", "agr": "Agricoltura", "com": "Produzione di combustibili", "pro": "Processi industriali", "rif": "Rifiuti"}
righe = [(n, x) for n, x in enumerate(e, 1) if len(x) > ce and x[2] == "GLOBAL TOTAL" and (x[0].endswith(("CH4", "N2O", "F-gases")) or (x[0] == "CO2" and x[1] in ("Agriculture", "Processes")))]
scrivi_csv("edgar2026_mondo_per_settore_e_gas.csv", [["riga_nel_file_originale"] + list(e[0])] + [[n] + list(x) for n, x in righe])
EG = {}
for le, (n, x) in enumerate(righe, 2):
    g = {"CH": "CH4", "N2": "N2O", "F-": "F", "CO": "CO2"}[x[0].replace("GWP_100_AR5_", "")[:2]]
    k = next(a for a, b in SET.items() if b == x[1])
    EG[g, k] = x[ce] / 1000
    dato(f"eg_{g}_{k}", f"{SETN[k]}, {GN[g]}", x[ce] / 1000, "2025", "F7", f"Foglio «GHG_by_sector_and_country», cella {L(ce+1)}{n}, in Mt", "Mondo, compresi trasporti internazionali" + ("" if g == "CO2" else "; GWP100 AR5"),
         estratto=REPO + f"edgar2026_mondo_per_settore_e_gas.csv#L{le}", url="https://edgar.jrc.ec.europa.eu/booklet/EDGAR_2026_GHG_booklet_2026.xlsx")
A6 = lambda g, k: EG[g, k] * K[g][0] / K[g][1]
CONV = {"CH4": "convertito da AR5 (28) ad AR6 (27,9)", "N2O": "convertito da AR5 (265) ad AR6 (273)"}

p18 = fogli(IPCC / F_IPCC18)["sectors_2018"]
scrivi_csv("ipcc_ar6_gas_per_sottosettore_2018.csv", p18)
I18 = {}
def ipcc18(sub, g):
    i = f"i18_{sub}_{g}"
    if i not in D:
        n, x = next((n, x) for n, x in enumerate(p18, 1) if x[3] == sub and x[6] == {"F": "Fgas"}.get(g, g))
        dato(i, f"{x[4].strip()}, {GN[g]}", x[7], "2018", "F2", f"Foglio «sectors_2018», cella H{n}", "Serve solo a ripartire i gas dentro il settore", estratto=REPO + f"ipcc_ar6_gas_per_sottosettore_2018.csv#L{n}", url=GI + F_IPCC18.replace(" ", "%20"))
    return D[i]["v"], "d:" + i

U = {k: x["v"][-1] for k, x in SERIE.items()}
s25 = lambda k: f"s:{k}:2025"
X = {}
def x(b, g, v, tipo, inp, stima=False, fonte="F7"):
    X[b, g] = v
    dato(f"x_{b}_{g}", f"{BL[b][0]}: {GN[g]}", v, "2025", fonte, None, "Parte di questa voce dovuta a questo gas", tipo=("Stimato: " if stima else "Calcolato: ") + tipo, inp=inp, stima=1 if stima else None)
BL = {}
for m, i, n, *_ in MICRO:
    BL[i] = (n, [i])
BL["edi"] = ("Edifici, tutte le voci", ["edi", "alt"]); del BL["alt"]
BL["acq"] = ("Acque reflue, rifiuti solidi e altri", ["acq", "sol", "arf"]); del BL["sol"], BL["arf"]
def resto(b, stima=False):
    gg = [g for g in ("CH4", "N2O", "F") if (b, g) in X]
    v = sum(U[i] for i in BL[b][1]) - sum(X[b, g] for g in gg)
    x(b, "CO2", v, "totale della voce meno gli altri gas" if gg else "la voce contiene solo CO₂", [s25(i) for i in BL[b][1]] + [f"d:x_{b}_{g}" for g in gg], stima, "F7" if gg else "F1")

# settori che coincidono con una voce: nessuna stima
for b, k in (("ele", "ele"), ("comb", "ind"), ("edi", "edi"), ("acq", "rif")):
    for g in ("CH4", "N2O"):
        x(b, g, A6(g, k), CONV[g], [f"d:eg_{g}_{k}"])
    resto(b)
resto("cem"); resto("lul")
# trasporti: metano e N2O del settore ripartiti con le proporzioni IPCC 2018
TR = {"str": [10.2], "nav": [10.3, 10.4, 10.7], "aer": [10.1, 10.6]}
for g in ("CH4", "N2O"):
    q = {b: [ipcc18(k, g) for k in ks] for b, ks in TR.items()}
    den = sum(v for l in q.values() for v, _ in l)
    for b, l in q.items():
        x(b, g, A6(g, "tra") * sum(v for v, _ in l) / den, "totale dei trasporti ripartito con le proporzioni IPCC del 2018", [f"d:eg_{g}_tra"] + [i for w in q.values() for _, i in w], True)
for b in TR: resto(b, True)
# agricoltura
n2, i1 = ipcc18(7.2, "N2O"); c2, i2 = ipcc18(7.2, "CH4"); c1, i3 = ipcc18(7.1, "CH4")
x("all", "N2O", U["all"] * n2 / (n2 + c2 + c1), "quota di N₂O nell'allevamento, IPCC 2018, applicata al 2025", [s25("all"), i1, i2, i3], True)
x("all", "CH4", U["all"] - X["all", "N2O"], "totale della voce meno N₂O", [s25("all"), "d:x_all_N2O"], True)
x("suo", "CO2", EG["CO2", "agr"], "tutta la CO₂ agricola, da urea e calcitazione", ["d:eg_CO2_agr"])
x("suo", "CH4", A6("CH4", "agr") - X["all", "CH4"], "metano agricolo (AR6) meno quello dell'allevamento", ["d:eg_CH4_agr", "d:x_all_CH4"], True)
x("suo", "N2O", U["suo"] - X["suo", "CO2"] - X["suo", "CH4"], "totale della voce meno CO₂ e metano", [s25("suo"), "d:x_suo_CO2", "d:x_suo_CH4"], True)
# processi industriali
f1, j1 = ipcc18(11.2, "F"); f2_, j2 = ipcc18(11.1, "F")
x("chi", "F", f1, "come nel 2018, ultimo dato per sottosettore", [j1], True, "F2")
x("met", "F", f2_, "come nel 2018, ultimo dato per sottosettore", [j2], True, "F2")
x("fgas", "F", U["g_fg"] - f1 - f2_, "totale mondiale dei gas fluorurati meno chimica e metalli", [s25("g_fg"), "d:x_chi_F", "d:x_met_F"], True, "F1")
x("chi", "CH4", A6("CH4", "pro"), "metano di tutti i processi industriali, attribuito alla chimica", ["d:eg_CH4_pro"], True)
PRO = ["fgas", "cem", "chi", "met"]
x("chi", "N2O", sum(U[i] for i in PRO) - EG["CO2", "pro"] - X["chi", "CH4"] - U["g_fg"], "totale dei processi meno CO₂, metano e gas fluorurati, attribuito alla chimica (comprende piccoli usi medici)", [s25(i) for i in PRO] + ["d:eg_CO2_pro", "d:x_chi_CH4", s25("g_fg")], True)
for b in ("fgas", "chi", "met"): resto(b, True)
# N2O indiretto: cio' che EDGAR mette in agricoltura e processi e UNEP separa
x("n2o", "N2O", A6("N2O", "agr") + A6("N2O", "pro") - X["all", "N2O"] - X["suo", "N2O"] - X["chi", "N2O"], "N₂O che EDGAR conta in agricoltura e processi e UNEP tiene a parte", ["d:eg_N2O_agr", "d:eg_N2O_pro", "d:x_all_N2O", "d:x_suo_N2O", "d:x_chi_N2O"])
resto("n2o")
# combustibili
o1, k1 = ipcc18(6.2, "CO2"); o4, k4 = ipcc18(6.2, "CH4")
x("oil", "CH4", U["oil"] * o4 / (o1 + o4), "quota di metano nelle perdite di petrolio e gas, IPCC 2018, applicata al 2025", [s25("oil"), k1, k4], True)
x("raf", "N2O", A6("N2O", "com"), "N₂O di tutto il settore, attribuito alle raffinerie", ["d:eg_N2O_com"], True)
alt = [b for b in BL if (b, "CH4") in X]
x("car", "CH4", U["g_ch4"] - sum(X[b, "CH4"] for b in alt), "metano mondiale UNEP meno quello di tutte le altre voci", [s25("g_ch4")] + [f"d:x_{b}_CH4" for b in alt], True)
for b in ("oil", "raf", "car"): resto(b, True)
# percentuali di incertezza per gas (convenzione IPCC AR6, usata da UNEP)
for i, k in (("CO2", "CO2 Fossil"), ("LUC", "CO2 LULUCF"), ("CH4", "CH4"), ("N2O", "N2O"), ("F", "F-gases")):
    n, z = next((n, z) for n, z in enumerate(inc, 1) if z[1] == k)
    dato("pc_" + i, "Incertezza, " + {"CO2": "CO₂ fossile", "LUC": "CO₂ da uso del suolo", "CH4": "metano", "N2O": "N₂O", "F": "gas fluorurati"}[i], z[3], "2025", "F1", f"File «appendix-uncertainties», foglio «data», cella D{n}",
         "Intervallo al 90% intorno al valore centrale", u="%", estratto=REPO + f"unep2026_uncertainties.csv#L{n}", url=GU + F_INC)
# confronto: Solazzo et al. 2021, tabella 6
for i, n, su, giu in (("ene", "Energia", 15.9, 12.8), ("pro", "Processi industriali", 22.1, 21.9), ("agr", "Agricoltura", 118.1, 90.2), ("rif", "Rifiuti", 86.2, 82.4), ("tot", "Totale, senza uso del suolo", 19.6, 15.4)):
    for z, v, t in (("su", su, "margine superiore"), ("giu", -giu, "margine inferiore")):
        dato(f"so_{i}_{z}", f"{n}, {t}", v / 100, "2015", "F8", f"Tabella 6, p. 5675, riga «{n}»", "Intervallo al 95%, CO₂, metano e N₂O", u="%")
        D[f"so_{i}_{z}"]["pm"] = 1
INCROCIO = [dict(id=b, nome=n, micro=mm, macro=SERIE[mm[0]]["macro"], gas=[g for g in ("CO2", "CH4", "N2O", "F") if X.get((b, g), 0) > 1e-9]) for b, (n, mm) in BL.items()]
for g, u in (("CO2", U["g_co2"] + U["g_luc"]), ("CH4", U["g_ch4"]), ("N2O", U["g_n2o"]), ("F", U["g_fg"])):
    t = sum(v for (b, h), v in X.items() if h == g)
    assert abs(t - u) < 0.0006, (g, t, u)
assert min(X.values()) > 0, X
for b, (n, mm) in BL.items():
    assert abs(sum(v for (c, h), v in X.items() if c == b) - sum(U[i] for i in mm)) < 1e-9, b

# ------------------------------------------------------------------ bilancio netto: forzanti non-gas
def righe_csv(p):
    with open(p, encoding="utf-8-sig", newline="") as f:
        return list(csv.reader(f))

EB = "data/base/effective_radiative_forcing/"
GG = "https://github.com/ClimateIndicator/data/blob/d9726573dccd9381652432b58b38f670af493c1c/"
ERF = {}
tab = {k: righe_csv(IGCC / EB / f"ERF_{k}_aggregates.csv") for k in ("best", "p05", "p95")}
for k, t in tab.items():
    scrivi_csv(f"igcc2025_ERF_{k}_aggregates.csv", t)
for i, c, n, d in (("aer", "aerosol", "Aerosol", "Solfati, nitrati, particolato organico, fuliggine: effetto diretto e sulle nuvole"), ("sci", "contrails", "Scie e cirri degli aerei", "Nubi sottili formate dalle scie"),
                   ("nev", "BC_on_snow", "Fuliggine su neve e ghiaccio", "Superfici scurite che assorbono più sole"),
                   ("co2", "CO2", "Anidride carbonica (CO₂)", "Aumento della concentrazione dal 1750"), ("ch4", "CH4", "Metano (CH₄)", "Solo il metano presente in aria; l'ozono che ne deriva è contato a parte"),
                   ("n2o", "N2O", "Protossido di azoto (N₂O)", "Aumento della concentrazione dal 1750"), ("alo", "halogen", "Gas alogenati", "CFC, HCFC, HFC, PFC, SF₆, NF₃ e altri"),
                   ("o3", "O3", "Ozono", "Ozono nella bassa atmosfera e in stratosfera"), ("h2o", "H2O_stratospheric", "Vapore acqueo in stratosfera", "Prodotto soprattutto dall'ossidazione del metano"),
                   ("suo", "land_use", "Uso del suolo", "Superfici più chiare dopo il disboscamento, e irrigazione"), ("ari", "aerosol-radiation_interactions", "Aerosol, effetto diretto", "Particelle che riflettono o assorbono la luce del sole"),
                   ("aci", "aerosol-cloud_interactions", "Aerosol, effetto sulle nuvole", "Nuvole rese più luminose dalle particelle"), ("tot", "anthro", "Totale di origine umana", "Tutte le cause umane, escluse sole e vulcani"),
                   ("sol", "solar", "Sole", "Variazioni dell'attività solare"), ("vul", "volcanic", "Vulcani", "Rispetto alla media di lungo periodo")):
    j = tab["best"][0].index(c)
    r0 = next(n_ for n_, z in enumerate(tab["best"]) if z[0] == "1990.5")
    assert [z[0] for z in tab["best"][r0:r0 + 36]] == [f"{a}.5" for a in ANNI]
    assert all(tab[k][0] == tab["best"][0] and tab[k][r0][0] == "1990.5" for k in tab)
    ERF[i] = dict(nome=n, desc=d, colonna=c, riga0=r0 + 1, v=[float(z[j]) for z in tab["best"][r0:r0 + 36]], lo=[float(z[j]) for z in tab["p05"][r0:r0 + 36]], hi=[float(z[j]) for z in tab["p95"][r0:r0 + 36]],
                  url=GG + EB + "ERF_best_aggregates.csv", estratto=REPO + "igcc2025_ERF_best_aggregates.csv")
VOCI = ["co2", "ch4", "n2o", "alo", "o3", "h2o", "nev", "sci", "suo", "ari", "aci"]
for a in range(36):
    assert abs(sum(ERF[k]["v"][a] for k in VOCI) - ERF["tot"]["v"][a]) < 1e-6, ANNI[a]
    assert abs(ERF["ari"]["v"][a] + ERF["aci"]["v"][a] - ERF["aer"]["v"][a]) < 1e-6
sp = righe_csv(IGCC / "data/base/anthropogenic_warming_by_species/ERF_relative_to_1750.csv")
scrivi_csv("igcc2025_ERF_per_sostanza.csv", sp)
for i, k, n in (("ch4", "CH4", "Metano emesso"), ("so2", "SO2", "Anidride solforosa (SO₂)"), ("oc", "Organic carbon", "Carbonio organico"), ("nh3", "Ammonia", "Ammoniaca (NH₃)"), ("bc", "Black carbon", "Fuliggine (black carbon)"), ("nox", "NOx", "Ossidi di azoto (NOx)")):
    m = next(m for m, z in enumerate(sp) if z[0] == k)
    dato("sp_" + i, n + ", forzante", float(sp[m][2]), "2025", "F9", f"File ERF_relative_to_1750.csv, riga {m+1}, colonna Total_p50", "Forzante dal 1750 dovuta alle emissioni di questa sostanza, effetti indiretti compresi", u="W/m²",
         estratto=REPO + f"igcc2025_ERF_per_sostanza.csv#L{m+1}", url=GG + "data/base/anthropogenic_warming_by_species/ERF_relative_to_1750.csv", lo=float(sp[m][1]), hi=float(sp[m][3]), gruppo="sost")
me = righe_csv(AR6 / "data_output/7sm/metrics_supplement_cleaned.csv")
scrivi_csv("ipcc_ar6_wg1_7sm7_metriche.csv", me)
for i, nome, col, n, u, f in (("ag_100", "Carbon dioxide", "AGWP100 (W m-2 yr kg-1)", "CO₂: forzante accumulata in 100 anni", "W/m² anno per Gt", 1e12), ("ag_20", "Carbon dioxide", "AGWP20 (W m-2 yr kg-1)", "CO₂: forzante accumulata in 20 anni", "W/m² anno per Gt", 1e12),
                             ("gm_100", "Methane", "GWP100", "Metano, GWP a 100 anni", "kg CO₂eq per kg", 1), ("gm_20", "Methane", "GWP20", "Metano, GWP a 20 anni", "kg CO₂eq per kg", 1)):
    m = next(m for m, z in enumerate(me) if z[0] == nome)
    dato(i, n, float(me[m][me[0].index(col)]) * f, "AR6", "F10", f"Tabella 7.SM.7, riga «{nome}», colonna {col}", "Fattore di conversione", u=u, estratto=REPO + f"ipcc_ar6_wg1_7sm7_metriche.csv#L{m+1}")
dato("ee_net", "Concentrazione netta, aerosol compresi", 486, "2024", "F11", "Messaggio principale della pagina", "Tutti i gas serra e le altre forzanti, compresi gli aerosol che raffreddano. L'edizione precedente della pagina riportava 481 ppm per il 2023", u="ppm CO₂eq")
dato("je_fe", "Emissioni nette «forcing-equivalent»", 67, "2015", "F12", "Abstract", "Emissioni di CO₂ che darebbero la stessa forzante totale, aerosol compresi", u="Gt CO₂-fe/anno", lo=57.5, hi=76.5)
dato("np_aer", "Aerosol, dal 2020 al picco di riscaldamento", 290, "dal 2020", "F13", "Bilancio dello scenario P3", "Effetto della riduzione degli aerosol in uno scenario compatibile con 1,5 °C", u="Gt CO₂-fe")
dato("le_sci", "Scie degli aerei, CO₂eq a 100 anni", .652, "2018", "F14", "Tabella 5, «Contrail cirrus», GWP100: 652 Tg", "Valore pubblicato", u="Gt CO₂eq")

out = dict(erf=ERF, aggiornato="27 dicembre 2026", anni=ANNI, fonti=FONTI, macro=[dict(id=a, nome=b, desc=c) for a, b, c in MACRO], micro=[m[1] for m in MICRO], incrocio=INCROCIO, gas=[x["id"] for x in GAS], gasDesc={x["id"]: x["desc"] for x in GAS}, serie=SERIE, dati=D)
# controlli: ci si ferma se qualcosa non quadra
for j, a in enumerate(ANNI):
    s = sum(SERIE[m[1]]["v"][j] for m in MICRO)
    assert abs(s - SERIE["g_tot"]["v"][j]) < 1e-6, (a, s)
for t, gr in [("fa_Tf", "farm"), ("fa_Ts", "suolo"), ("fa_Tp", "filiera")]:
    assert abs(sum(x["v"] for x in D.values() if x.get("gruppo") == gr) - D[t]["v"]) < 0.002, gr
assert abs(D["fa_Tf"]["v"] + D["fa_Ts"]["v"] + D["fa_Tp"]["v"] - D["fa_T"]["v"]) < 0.001
(QUI / "data" / "dati.js").write_text("// Generato da scripts/costruisci_dati.py: non modificare a mano\nwindow.DATI = " + json.dumps(out, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
print(len(SERIE), "serie,", len(D), "dati singoli; controlli superati")
