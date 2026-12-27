"""Genera data/dati.js e data/estratti/*.csv dai file originali.

Uso:
  python scripts/costruisci_dati.py CARTELLA_REPO_UNEP CARTELLA_REPO_IPCC

I due repository sono:
  https://github.com/lambwf/UNEP-Gap-Report-2026-Chapter-2
  https://github.com/mcc-apsis/AR6-Emissions-trends-and-drivers
I valori letti da PDF (IEA, FAO GLEAM, Global Carbon Budget) sono scritti qui sotto, con pagina e riga.
"""
import csv, json, sys
from pathlib import Path
import openpyxl
from openpyxl.utils import get_column_letter as L

UNEP, IPCC = Path(sys.argv[1]), Path(sys.argv[2])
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
    ("RIF", "n2o", "N₂O indiretto e incendi fossili", "Waste", "Other (Indirect N2O and fossil fuel fires)", "N₂O dalla deposizione di azoto; incendi di carbone e petrolio.", "5.A–B"),
    ("RIF", "arf", "Altri rifiuti", "Waste", "Other waste", "Voce residuale.", "4.E"),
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


def dato(i, nome, v, anno, fonte, dove, perim, u="Gt CO₂eq", tipo="Pubblicato", estratto=None, url=None, gruppo=None, desc=None):
    assert i not in D, i
    D[i] = {k: x for k, x in dict(nome=nome, v=v, anno=anno, fonte=fonte, dove=dove, perim=perim, u=u, tipo=tipo, estratto=estratto, url=url, gruppo=gruppo, desc=desc).items() if x is not None}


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
for i, n, c, ri, pg in [
    ("def", "Deforestazione permanente", 1.0, "1108–1109", 33), ("ita", "Agricoltura itinerante, taglio", 1.0, "1110–1111", 33), ("leg", "Prelievo di legno e gestione forestale", .4, "1116–1117", 33),
    ("tor", "Torbiere drenate o bruciate", .2, "1117–1118", 33), ("veg", "Altra vegetazione, conversione", .2, "1110", 33), ("tra", "Passaggi tra campi, pascoli e città", .1, "1119", 34),
    ("vri", "Altra vegetazione, ricrescita", -.2, "1114", 33), ("rim", "Rimboschimento e nuove foreste", -.6, "1112–1113", 33), ("itr", "Agricoltura itinerante, ricrescita", -.8, "1114–1115", 33)]:
    t = str(c).replace(".", ",").replace("-", "−")
    dato("gc_" + i, n, round(c * 3.664, 4), "media 2016–2025", "F6", f"Sezione 3.2.2, p. {pg}, righe {ri}: {t} GtC/anno", "Solo CO₂, modelli bookkeeping", u="Gt CO₂", tipo=f"Calcolato: {t} GtC × 3,664 (da carbonio a CO₂)", gruppo="flussi", url=GCB + f"#page={pg}")

out = dict(aggiornato="27 dicembre 2026", anni=ANNI, fonti=FONTI, macro=[dict(id=a, nome=b, desc=c) for a, b, c in MACRO], micro=[m[1] for m in MICRO], gas=[x["id"] for x in GAS], gasDesc={x["id"]: x["desc"] for x in GAS}, serie=SERIE, dati=D)
# controlli: ci si ferma se qualcosa non quadra
for j, a in enumerate(ANNI):
    s = sum(SERIE[m[1]]["v"][j] for m in MICRO)
    assert abs(s - SERIE["g_tot"]["v"][j]) < 1e-6, (a, s)
for t, gr in [("fa_Tf", "farm"), ("fa_Ts", "suolo"), ("fa_Tp", "filiera")]:
    assert abs(sum(x["v"] for x in D.values() if x.get("gruppo") == gr) - D[t]["v"]) < 0.002, gr
assert abs(D["fa_Tf"]["v"] + D["fa_Ts"]["v"] + D["fa_Tp"]["v"] - D["fa_T"]["v"]) < 0.001
(QUI / "data" / "dati.js").write_text("// Generato da scripts/costruisci_dati.py: non modificare a mano\nwindow.DATI = " + json.dumps(out, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
print(len(SERIE), "serie,", len(D), "dati singoli; controlli superati")
