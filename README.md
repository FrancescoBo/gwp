# Emissioni globali di gas serra

Dashboard delle emissioni climalteranti di origine umana, per settore e sottosettore. Ogni numero rimanda alla sua fonte.

**Pagina:** https://francescobo.github.io/gwp/

## Contenuto

| Percorso | Cosa contiene |
|---|---|
| `index.html`, `assets/` | La pagina. Nessuna libreria esterna |
| `data/dati.js` | I dati, ciascuno con fonte, foglio e cella. Generato: non modificare a mano |
| `data/estratti/` | Copie in csv delle righe originali, per leggerle senza scaricare i file |
| `scripts/costruisci_dati.py` | Genera i dati dai file originali e si ferma se le somme non quadrano |

## Fonti

- UNEP, Emissions Gap Report 2026, cap. 2 (dati EDGAR 2026 e Global Carbon Budget, elaborati da W. F. Lamb): https://github.com/lambwf/UNEP-Gap-Report-2026-Chapter-2
- IPCC, AR6 WGIII, cap. 2: https://github.com/mcc-apsis/AR6-Emissions-trends-and-drivers
- IEA, World Energy Outlook 2025, Annex A (CC BY 4.0)
- FAO, FAOSTAT Emissions Totals (CC BY 4.0)
- FAO, Pathways towards lower emissions, 2023 (CC BY-NC-SA 3.0 IGO)
- JRC, EDGAR 2026: GHG emissions of all world countries, 2026 Report (CC BY 4.0; CO₂ IEA-EDGAR CC BY-NC-ND 4.0): https://edgar.jrc.ec.europa.eu/report_2026
- Solazzo et al. 2021, incertezze di EDGAR (CC BY 4.0): https://doi.org/10.5194/acp-21-5655-2021
- Global Carbon Project, Global Carbon Budget 2026 (preprint ESSD)
- IGCC 2025, forzante radiativa effettiva (CC BY 4.0): https://github.com/ClimateIndicator/data
- IPCC, AR6 WG1, tabella 7.SM.7, metriche di emissione: https://github.com/chrisroadmap/ar6
- Per confronto: EEA, Jenkins et al. 2018, npj Climate and Atmospheric Science 2021, Lee et al. 2021 (link nella pagina)

## Bilancio netto

La scheda «Bilancio netto» mostra prima il bilancio delle forzanti radiative dal 1750 (dati IGCC, metodi IPCC AR6), poi converte in CO₂ equivalente aerosol, scie degli aerei e fuliggine sulla neve: forzante dell'anno divisa per l'AGWP della CO₂ a 100 o 20 anni. La conversione è una stima della pagina, non un dato pubblicato, e non entra nel totale delle altre schede.

## Incertezza

I valori ± seguono la convenzione IPCC usata da UNEP: una percentuale fissa per gas, combinata in quadratura. Per settori e sottosettori sono calcolati dalla pagina e vanno letti come minimo; il confronto con l'analisi di Solazzo et al. (2021) è nella scheda «Fonti e metodo».

## Aggiornamento

UNEP pubblica i dati ogni anno in autunno, finora in un nuovo repository.

1. Clonare i quattro repository GitHub indicati sopra (o la loro nuova edizione) e scaricare `EDGAR_2026_GHG_booklet_2026.xlsx` dal sito EDGAR.
2. In `scripts/costruisci_dati.py` aggiornare nomi dei file, codici di versione, anno finale e valori letti da PDF.
3. Eseguire `python scripts/costruisci_dati.py CARTELLA_UNEP CARTELLA_IPCC FILE_EDGAR_XLSX CARTELLA_IGCC CARTELLA_AR6` (serve `openpyxl`).
