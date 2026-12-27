(() => {
'use strict';
const D = window.DATI, S = D.serie, F = D.fonti, ULT = D.anni[D.anni.length - 1], PRI = D.anni[0];
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
const esc = s => String(s).replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
const fmt = (v, d = 2) => new Intl.NumberFormat('it-IT', {minimumFractionDigits: d, maximumFractionDigits: d}).format(v).replace('-', '−');
const perc = (v, d = 1) => fmt(v * 100, d) + '%';
const segno = (t, v) => (v > 0 ? '+' : '') + t;
const col = n => { let s = ''; while (n) { const r = (n - 1) % 26; s = String.fromCharCode(65 + r) + s; n = (n - 1 - r) / 26; } return s; };
const MACRO = Object.fromEntries(D.macro.map(m => [m.id, {...m, figli: D.micro.filter(i => S[i].macro === m.id)}]));
const ORD = D.macro.map(m => m.id);

/* ---------- registro: da un codice al dato completo, con la sua origine ---------- */
const extra = {};
function get(id) {
  if (extra[id]) return extra[id];
  const p = id.split(':');
  if (p[0] === 's') {
    const s = S[p[1]], j = +p[2] - PRI, v = s.v[j];
    return {v, nome: s.nome, anno: p[2], u: 'Gt CO₂eq', fonte: 'F1', tipo: 'Pubblicato', perim: s.desc || 'Mondo, tutti i settori',
      dove: `Foglio «${s.foglio}», riga «${s.voce}», cella ${col(s.col0 + j)}${s.riga}`, estratto: s.estratto, ipcc: s.ipcc};
  }
  if (p[0] === 'm') {
    const m = MACRO[p[1]], inp = m.figli.map(f => `s:${f}:${p[2]}`);
    if (inp.length === 1) return get(inp[0]);
    return {v: inp.reduce((a, i) => a + get(i).v, 0), nome: m.nome, anno: p[2], u: 'Gt CO₂eq', fonte: 'F1', tipo: 'Calcolato: somma delle voci qui sotto', perim: m.desc, inp};
  }
  if (p[0] === 'q') {
    const i = id.slice(2), a = get(i), t = `s:g_tot:${a.anno}`;
    return {v: a.v / get(t).v, stima: a.stima, nome: a.nome + ', quota del totale', anno: a.anno, u: '%', fonte: a.fonte, tipo: 'Calcolato: prima voce divisa per la seconda', inp: [i, t]};
  }
  if (p[0] === 'v' || p[0] === 'x') {
    const [, b, k, a0, a1] = p, i1 = `${b}:${k}:${a1}`, i0 = `${b}:${k}:${a0}`, x = get(i1), y = get(i0), r = p[0] === 'v';
    return {v: r ? x.v / y.v - 1 : x.v - y.v, nome: x.nome + ', variazione', anno: `${a0}–${a1}`, u: r ? '%' : 'Gt CO₂eq', pm: 1, fonte: 'F1', tipo: r ? 'Calcolato: prima voce divisa per la seconda, meno 1' : 'Calcolato: prima voce meno la seconda', inp: [i1, i0]};
  }
  if (p[0] === 'i') {
    const s = S[p[1]];
    return {v: s.inc.v, nome: s.nome + ', incertezza', anno: '2025', u: 'Gt CO₂eq', fonte: 'F1', tipo: 'Pubblicato', dove: `File «appendix-uncertainties», foglio «data», cella ${s.inc.cella}`, estratto: s.inc.estratto, url: s.inc.url, perim: 'Intervallo intorno alla stima centrale'};
  }
  return D.dati[p[1]];
}
const calc = (id, nome, anno, u, f, inp, tipo, x = {}) => { extra[id] = {v: f(...inp.map(i => get(i).v)), nome, anno, u, inp, tipo: 'Calcolato: ' + tipo, fonte: get(inp[0]).fonte, ...x}; return id; };
const minimo = (d, dec) => !d.pm && d.v > 0 && (d.u === '%' ? d.v < .0005 : (dec ?? 2) === 2 && d.v < .005);
const testo = (d, dec) => minimo(d, dec) ? (d.u === '%' ? '<0,1%' : '<0,01') : d.u === '%' ? (d.pm ? segno(perc(d.v, dec ?? 0), d.v) : perc(d.v, dec ?? 1)) : d.pm ? segno(fmt(d.v, dec ?? 2), d.v) : fmt(d.v, dec ?? 2);
const url = d => d.url || F[d.fonte].url;
const num = (id, dec, pre = '', post = '') => { const d = get(id); if (d.stima && !minimo(d, dec)) pre = '≈' + pre; return d.v == null ? '–' : `<button type="button" class="n" data-n="${id}" aria-label="${esc(d.nome)}, ${esc(d.anno)}: ${testo(d, dec)}. Vedi l'origine">${pre}${testo(d, dec)}${post}</button>`; };
const chip = id => { const d = get(id), f = F[d.fonte]; return `<a class="chip" href="${esc(url(d))}" target="_blank" rel="noopener" aria-label="Apri la fonte: ${esc(f.breve)}" title="${esc(f.titolo)}${d.dove ? ' – ' + esc(d.dove) : ''}"><span class="cb">${esc(f.breve)} </span>↗</a>`; };
const q = c => `<span class="q" style="background:${c}"></span>`;

/* ---------- scheda del dato ---------- */
const sch = $('#scheda');
function apri(id) {
  const d = get(id), f = F[d.fonte], fonti = [...new Set((function giu(x) { return x.inp ? x.inp.flatMap(i => giu(get(i))) : [x.fonte]; })(d))];
  sch.innerHTML = `<h2 id="sch-t">${esc(d.nome)}</h2>
  <div class="grande">${d.stima ? '≈ ' : ''}${testo(d, d.u === '%' ? 1 : 3)}${d.u === '%' ? '' : ` <small>${esc(d.u)}</small>`}</div>
  <dl><dt>Anno</dt><dd>${esc(d.anno)}</dd><dt>Tipo</dt><dd>${esc(d.tipo)}</dd>
  ${d.perim ? `<dt>Cosa misura</dt><dd>${esc(d.perim)}</dd>` : ''}${d.ipcc ? `<dt>Codici IPCC</dt><dd>${esc(d.ipcc)}</dd>` : ''}
  <dt>Fonte</dt><dd>${fonti.map(k => esc(F[k].ente + ', ' + F[k].titolo)).join('<br>')}</dd>
  ${d.dove ? `<dt>Dove</dt><dd>${esc(d.dove)}</dd>` : ''}<dt>Metrica</dt><dd>${fonti.map(k => esc(F[k].gwp)).join('; ')}</dd></dl>
  ${d.inp ? `<h3>Da questi dati</h3><ul class="compon">${d.inp.map(i => `<li><span>${esc(get(i).nome)}, ${esc(get(i).anno)}</span><span>${num(i, 3)}</span></li>`).join('')}</ul><br>` : ''}
  <div class="azioni">${d.inp ? fonti.map(k => `<a class="bott p" href="${esc(F[k].url)}" target="_blank" rel="noopener">Apri ${esc(F[k].breve)} ↗</a>`).join('') : `<a class="bott p" href="${esc(url(d))}" target="_blank" rel="noopener">Apri la fonte originale ↗</a>`}
  ${d.estratto ? `<a class="bott" href="${esc(d.estratto)}" target="_blank" rel="noopener">Vedi la riga ↗</a>` : ''}<button class="bott" type="button" data-chiudi>Chiudi</button></div>`;
  if (!sch.open) sch.showModal();
  sch.scrollTop = 0;
}
document.addEventListener('click', e => {
  const n = e.target.closest('[data-n]');
  if (n) { apri(n.dataset.n); return; }
  if (e.target.closest('[data-chiudi]') || e.target === sch) sch.close();
});

/* ---------- suggerimento al passaggio ---------- */
const tip = $('#tip');
function mostra(e, html) { tip.innerHTML = html; tip.style.opacity = 1; const w = tip.offsetWidth, h = tip.offsetHeight; tip.style.left = Math.max(6, Math.min(innerWidth - w - 6, e.clientX + 14)) + 'px'; tip.style.top = (e.clientY + h + 24 > innerHeight ? e.clientY - h - 12 : e.clientY + 16) + 'px'; }
const via = () => { tip.style.opacity = 0; };

/* ---------- barre ---------- */
function barre(righe, {max, min = 0, colore = () => 'var(--neutro)', dec = 2, fontiCol = true} = {}) {
  max = max ?? Math.max(...righe.map(r => get(r.id).v)); min = Math.min(0, min);
  const w = max - min, z = -min / w * 100;
  return `<div class="barre">${righe.map(r => { const d = get(r.id), v = d.v, a = Math.abs(v) / w * 100;
    return `<div class="barra"><div>${r.nome || esc(d.nome)}</div><div class="t">${min < 0 ? `<s style="left:${z}%"></s>` : ''}<i style="width:${a}%;left:${v < 0 ? z - a : z}%;background:${colore(r, v)};border-radius:${v < 0 ? '4px 0 0 4px' : '0 4px 4px 0'}"></i></div><div class="val">${num(r.id, dec)}</div>${fontiCol ? chip(r.id) : '<span></span>'}</div>`; }).join('')}</div>`;
}

/* ================= OGGI ================= */
function oggi() {
  const Y = ULT, tot = `s:g_tot:${Y}`;
  $('#p-oggi').innerHTML = `
  <div class="blocco">
    <div class="eroe">${num(tot, 1)}<span class="u">Gt di CO₂ equivalente nel ${Y}, ${num('i:g_tot', 1, '±')}</span>${chip(tot)}</div>
    <p class="nota">Tutti i gas serra di origine umana, mondo intero. Tocca uno spicchio interno per esploderlo, uno esterno per vederne l'origine. I colori indicano i settori, i grigi i gas.</p>
    <div class="scelte" id="modi" role="group" aria-label="Come dividere la torta"><button type="button" data-modo="set" aria-pressed="true">Per settore, poi per gas</button><button type="button" data-modo="gas" aria-pressed="false">Per gas, poi per settore</button></div>
    <div class="due"><div><div class="torta" id="torta"></div><div class="legenda leggas" id="leggas"></div></div><div id="pannello" aria-live="polite"></div></div>
  </div>
  <div class="blocco"><h2>Tutti i ${D.micro.length} sottosettori</h2><p class="nota">Valori in Gt CO₂eq. Sommati danno esattamente il totale pubblicato.</p>
    <div class="scorri"><table><thead><tr><th>Sottosettore</th><th class="r">${Y}</th><th class="r">Quota</th><th class="r">Dal 2016</th><th class="d">Cosa comprende</th><th>Fonte</th></tr></thead><tbody>
    ${ORD.flatMap(m => MACRO[m].figli.map(i => `<tr><td><span class="nm">${q(`var(--${m})`)}<span>${esc(S[i].nome)}</span></span></td><td class="r">${num(`s:${i}:${Y}`)}</td><td class="r">${num(`q:s:${i}:${Y}`)}</td><td class="r">${num(`v:s:${i}:2016:${Y}`)}</td><td class="d">${esc(S[i].desc)}</td><td>${chip(`s:${i}:${Y}`)}</td></tr>`)).join('')}
    <tr class="tot"><td>Totale</td><td class="r">${num(tot)}</td><td></td><td class="r">${num(`v:s:g_tot:2016:${Y}`)}</td><td class="d"></td><td>${chip(tot)}</td></tr></tbody></table></div></div>
  <div class="blocco"><h2>Per gas</h2><p class="nota">Gt CO₂eq nel ${Y}, con l'intervallo di incertezza.</p>
    <div class="scorri"><table><thead><tr><th>Gas</th><th class="r">${Y}</th><th class="r">Incertezza</th><th class="r">Quota</th><th class="d">Da dove viene soprattutto</th><th>Fonte</th></tr></thead><tbody>
    ${D.gas.map(i => `<tr${i === 'g_tot' ? ' class="tot"' : ''}><td>${esc(S[i].nome)}</td><td class="r">${num(`s:${i}:${Y}`)}</td><td class="r">${num(`i:${i}`, 1, '±')}</td><td class="r">${i === 'g_tot' ? '' : num(`q:s:${i}:${Y}`)}</td><td class="d">${esc(D.gasDesc[i])}</td><td>${chip(`s:${i}:${Y}`)}</td></tr>`).join('')}</tbody></table></div></div>
  <div class="blocco"><h2>Ogni sottosettore, gas per gas</h2><p>Gt CO₂eq nel ${Y}. I numeri senza segno vengono da valori pubblicati; quelli con ≈ sono stime, perché la fonte pubblica i gas per settore e non per ogni sottosettore. Tocca un numero per vedere come è ottenuto.</p>
    <div class="scorri"><table class="inc"><thead><tr><th>Sottosettore</th>${GAS4.map(g => `<th class="r">${GN[g]}</th>`).join('')}<th>Fonte</th></tr></thead><tbody>
    ${D.incrocio.slice().sort((a, b) => ORD.indexOf(a.macro) - ORD.indexOf(b.macro)).map(b => `<tr><td><span class="nm">${q(`var(--${b.macro})`)}<span>${esc(b.nome)}</span></span></td>${GAS4.map(g => `<td class="r">${b.gas.includes(g) ? num(`d:x_${b.id}_${g}`) : '<span class="nota">–</span>'}</td>`).join('')}<td>${chip(`d:x_${b.id}_${b.gas[b.gas.length - 1]}`)}</td></tr>`).join('')}
    <tr class="tot"><td>Totale UNEP</td><td class="r">${num(calc('c:co2tot', 'CO₂, fossile e da uso del suolo', String(Y), 'Gt CO₂eq', (a, b) => a + b, [`s:g_co2:${Y}`, `s:g_luc:${Y}`], 'somma delle due voci'))}</td><td class="r">${num(`s:g_ch4:${Y}`)}</td><td class="r">${num(`s:g_n2o:${Y}`)}</td><td class="r">${num(`s:g_fg:${Y}`)}</td><td>${chip(tot)}</td></tr></tbody></table></div></div>
  <div class="blocco"><h2>Per prodotto e per mezzo</h2><p>Gli inventari spezzano acciaio e cemento tra combustione e processo. La IEA li ricompone. Gt di sola CO₂ nel 2024, elettricità esclusa: non sommare queste voci alla torta.</p>
    ${barre(Object.keys(D.dati).filter(k => D.dati[k].gruppo === 'prod').sort((a, b) => D.dati[b].v - D.dati[a].v).map(k => ({id: 'd:' + k})))}</div>
  <div class="blocco"><h2>Se l'elettricità si attribuisce a chi la usa</h2><p>Stesse emissioni, due modi di contarle. Ultimo dato IPCC: 2019, Gt CO₂eq.</p>
    <div class="legenda"><span>${q('var(--neutro)')}Emesse sul posto</span><span>${q('var(--neutro2)')}Aggiunta di elettricità e calore acquistati</span></div>
    <div class="scorri"><table><thead><tr><th>Settore</th><th style="width:38%"></th><th class="r">Sul posto</th><th class="r">Con elettricità</th><th>Fonte</th></tr></thead><tbody>
    ${[['ind', 'Industria (con i rifiuti)'], ['bui', 'Edifici'], ['tra', 'Trasporti']].map(([k, n]) => { const a = get('d:ip_d_' + k).v, b = get('d:ip_t_' + k).v; return `<tr><td>${n}</td><td><div style="display:flex;gap:2px;height:18px"><i style="width:${a / 20.1 * 100}%;background:var(--neutro)"></i><i style="width:${(b - a) / 20.1 * 100}%;background:var(--neutro2);border-radius:0 4px 4px 0"></i></div></td><td class="r">${num('d:ip_d_' + k, 1)}</td><td class="r">${num('d:ip_t_' + k, 1)}</td><td>${chip('d:ip_t_' + k)}</td></tr>`; }).join('')}
    </tbody></table></div></div>`;
  torta('set');
  $$('#modi button').forEach(b => b.addEventListener('click', () => { $$('#modi button').forEach(x => x.setAttribute('aria-pressed', x === b)); torta(b.dataset.modo); }));
}

/* ---------- torta a cerchi concentrici ---------- */
const GAS4 = ['CO2', 'CH4', 'N2O', 'F'], GN = {CO2: 'CO₂', CH4: 'Metano', N2O: 'N₂O', F: 'Gas fluorurati'};
const CORTO = {ELE: 'Elettricità', IND: 'Industria', TRA: 'Trasporti', AGR: 'Agricolt.', COM: 'Combust.', LUL: 'Suolo', EDI: 'Edifici', RIF: 'Rifiuti', g_co2: 'CO₂ fossile', g_luc: 'CO₂ suolo', g_ch4: 'Metano', g_n2o: 'N₂O', g_fg: 'Fluor.'};
const BREVE = {fgas: 'Gas refrigeranti e altro', edi: 'Case e uffici', suo: 'Suoli e riso', lul: 'Uso del suolo', comb: 'Combustione in fabbrica', n2o: 'N₂O indiretto', chi: 'Chimica', cem: 'Cemento', met: 'Metalli', car: 'Carbone', oil: 'Petrolio e gas', acq: 'Acque reflue', ele: 'Elettricità e calore'};
const mista = (c, k) => `color-mix(in oklab, ${c} ${k}%, var(--piano))`;
const cgas = g => g === 'F' ? 'url(#tratti)' : `var(--g${g})`;
const qgas = g => `<span class="q g${g}"></span>`;
function livelli(modo) {
  const Y = ULT;
  if (modo === 'set') return ORD.map(id => { const f = MACRO[id].figli; return {id, nome: MACRO[id].nome, num: `m:${id}:${Y}`, col: `var(--${id})`, scuro: ['ELE', 'LUL', 'EDI', 'RIF'].includes(id), desc: MACRO[id].desc,
    figli: f.map((i, k) => ({id: i, nome: S[i].nome, breve: BREVE[i] || S[i].nome, num: `s:${i}:${Y}`, desc: S[i].desc, col: mista(`var(--${id})`, f.length === 1 ? 72 : 82 - k * (52 / Math.max(3, f.length - 1)))}))}; });
  const G = {g_co2: ['CO2', b => b.id !== 'lul'], g_luc: ['CO2', b => b.id === 'lul'], g_ch4: ['CH4', () => 1], g_n2o: ['N2O', () => 1], g_fg: ['F', () => 1]};
  return Object.entries(G).map(([id, [g, ok]]) => { const vis = {};
    const bl = D.incrocio.filter(b => b.gas.includes(g) && ok(b)).sort((a, b) => ORD.indexOf(a.macro) - ORD.indexOf(b.macro) || get(`d:x_${b.id}_${g}`).v - get(`d:x_${a.id}_${g}`).v);
    return {id, nome: S[id].nome, num: `s:${id}:${Y}`, col: cgas(g), gas: g, scuro: g === 'CH4', desc: 'Da dove viene: ' + D.gasDesc[id].toLowerCase() + '.',
      figli: bl.map(b => { const k = vis[b.macro] = (vis[b.macro] ?? -1) + 1; return {id: b.id, nome: b.nome, breve: b.id === 'acq' ? 'Rifiuti e reflui' : BREVE[b.id] || b.nome, num: `d:x_${b.id}_${g}`, col: mista(`var(--${b.macro})`, 84 - Math.min(k, 4) * 14)}; })}; });
}
function torta(modo) {
  const NS = 'http://www.w3.org/2000/svg', box = $('#torta'), pan = $('#pannello'), Y = ULT, set = modo === 'set';
  const stretto = box.clientWidth < 520, W = 770, H = 560, cx = W / 2, cy = H / 2;
  const [R0, R1, R2, R3] = set ? [72, 124, 174, 208] : [78, 144, 208, 208];
  const M = livelli(modo), foglie = [], terza = [];
  const T = M.reduce((a, m) => a + get(m.num).v, 0);
  let c = 0;
  M.forEach(m => { m.a = c / T; m.figli.forEach(l => { const v = get(l.num).v; l.m = m.id; l.a = c / T; c += v; l.b = c / T; foglie.push(l); }); m.b = c / T; });
  if (set) D.incrocio.forEach(b => { let k = foglie.find(l => l.id === b.micro[0]).a; b.gas.forEach(g => { const i = `d:x_${b.id}_${g}`, w = get(i).v / T; terza.push({m: b.macro, g, nome: b.nome, num: i, a: k, b: k + w}); k += w; }); });
  const lato = R3 + 4;
  box.innerHTML = `<svg viewBox="${stretto ? `${cx - lato} ${cy - lato} ${2 * lato} ${2 * lato}` : `0 0 ${W} ${H}`}" role="group" aria-label="${set ? `Torta a tre cerchi: settori, sottosettori, gas` : 'Torta a due cerchi: gas, sottosettori'}. Gli stessi valori sono nelle tabelle sotto."><defs><pattern id="tratti" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" style="fill:var(--piano)"/><rect width="2.4" height="5" style="fill:var(--gCH4)"/></pattern></defs></svg>`;
  $('#leggas').innerHTML = `<span>${set ? 'Cerchio esterno:' : 'Cerchio interno:'}</span>` + GAS4.map(g => `<span>${qgas(g)}${GN[g]}</span>`).join('') + (set ? '' : '<span>Fuori, i colori dei settori</span>');
  const svg = $('svg', box), el = (t, a = {}, p = svg) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); p.appendChild(e); return e; };
  const gArc = el('g'), gLab = el('g'), gIn = el('g'), gC = el('g', {class: 'centro'});
  const pt = (r, t) => [cx + r * Math.sin(t * 2 * Math.PI), cy - r * Math.cos(t * 2 * Math.PI)];
  const arco = (r0, r1, a, b) => { b = Math.min(b, a + .99995); if (b - a < 1e-5) return ''; const g = b - a > .5 ? 1 : 0, [x0, y0] = pt(r1, a), [x1, y1] = pt(r1, b), [x2, y2] = pt(r0, b), [x3, y3] = pt(r0, a); return `M${x0},${y0}A${r1},${r1} 0 ${g} 1 ${x1},${y1}L${x2},${y2}A${r0},${r0} 0 ${g} 0 ${x3},${y3}Z`; };
  const quota = i => { const d = get('q:' + i); return (d.stima && !minimo(d) ? '≈' : '') + testo(d); };
  M.forEach(m => { m.el = el('path', {tabindex: 0, role: 'button', 'aria-label': `${m.nome}: ${quota(m.num)}. ${m.figli.length > 1 ? 'Esplodi' : 'Dettagli'}`}, gArc); m.el.style.fill = m.col; });
  foglie.forEach(l => { l.el = el('path', {tabindex: 0, role: 'button', 'aria-label': `${l.nome}: ${quota(l.num)}. Vedi l'origine`}, gArc); l.el.style.fill = l.col; });
  terza.forEach(z => { z.el = el('path', {class: 'gas', tabindex: -1, role: 'button', 'aria-label': `${z.nome}, ${GN[z.g]}: ${quota(z.num)}. Vedi l'origine`}, gArc); z.el.style.fill = cgas(z.g); });
  let fuoco = null, vista = [0, 1], anim;
  const mappa = t => Math.max(0, Math.min(1, (t - vista[0]) / (vista[1] - vista[0])));
  function disegna(fine) {
    M.forEach(m => m.el.setAttribute('d', arco(R0, R1, mappa(m.a), mappa(m.b))));
    foglie.forEach(l => l.el.setAttribute('d', arco(R1 + 2, R2, mappa(l.a), mappa(l.b))));
    terza.forEach(z => z.el.setAttribute('d', arco(R2 + 3, R3, mappa(z.a), mappa(z.b))));
    gLab.innerHTML = ''; gIn.innerHTML = '';
    if (!fine) return;
    const vis = foglie.map(l => ({l, a: mappa(l.a), b: mappa(l.b)})).filter(x => x.b - x.a > (fuoco ? .006 : .0072));
    const lati = [[], []];
    vis.forEach(x => { x.t = (x.a + x.b) / 2; if (vis.length === 1) x.t = .25; const [px, py] = pt(R3 + 12, x.t); x.y = py; x.s = px >= cx ? 1 : 0; lati[x.s].push(x); });
    if (!stretto) lati.forEach((L, s) => {
      L.sort((a, b) => a.y - b.y); const g = 20;
      for (let i = 1; i < L.length; i++) if (L[i].y < L[i - 1].y + g) L[i].y = L[i - 1].y + g;
      const over = L.length ? L[L.length - 1].y - (H - 12) : 0;
      if (over > 0) { L[L.length - 1].y -= over; for (let i = L.length - 2; i >= 0; i--) if (L[i].y > L[i + 1].y - g) L[i].y = L[i + 1].y - g; }
      L.forEach(x => {
        const [ax, ay] = pt(R3 + 2, x.t), [bx] = pt(R3 + 12, x.t), k = Math.sqrt(Math.max(0, (R3 + 14) ** 2 - (x.y - cy) ** 2)) + 4;
        const xx = s ? Math.max(bx + 6, cx + R3 * .5, cx + k) : Math.min(bx - 6, cx - R3 * .5, cx - k);
        el('path', {class: 'guida', d: `M${ax},${ay}L${xx},${x.y}`}, gLab);
        const t = el('text', {class: 'etich', x: xx + (s ? 4 : -4), y: x.y + 4, 'text-anchor': s ? 'start' : 'end', 'data-n': x.l.num}, gLab);
        t.innerHTML = `${esc(x.l.breve)} <tspan style="font-weight:600">${quota(x.l.num)}</tspan>`;
      });
    });
    M.forEach(m => { const a = mappa(m.a), b = mappa(m.b); if (b - a < .05 || (fuoco && b - a > .99)) return; const [x, y] = pt((R0 + R1) / 2, (a + b) / 2);
      const t = el('text', {class: 'in', x, y: y + 4, 'text-anchor': 'middle'}, gIn); t.textContent = CORTO[m.id]; t.style.fontSize = (['COM', 'AGR', 'ELE'].includes(m.id) ? 11 : 12) + 'px'; t.style.fill = m.gas ? (m.scuro ? 'var(--piano)' : 'var(--ink)') : m.scuro ? '#fff' : '#191919'; });
    gC.innerHTML = ''; gC.setAttribute('class', 'centro' + (fuoco ? ' att' : ''));
    if (fuoco) { gC.setAttribute('role', 'button'); gC.setAttribute('tabindex', 0); gC.setAttribute('aria-label', 'Torna al totale'); } else ['role', 'tabindex', 'aria-label'].forEach(k => gC.removeAttribute(k));
    el('circle', {cx, cy, r: R0 - 3, fill: 'transparent'}, gC);
    const d = get(fuoco ? M.find(m => m.id === fuoco).num : `s:g_tot:${Y}`);
    el('text', {x: cx, y: cy + 4, class: 'g'}, gC).textContent = fmt(d.v, 1);
    el('text', {x: cx, y: cy + 24, class: 's'}, gC).textContent = 'Gt CO₂eq';
    if (fuoco) el('text', {x: cx, y: cy + 44, class: 's'}, gC).textContent = '← tutto';
  }
  function vai(id) {
    const m = M.find(x => x.id === id);
    fuoco = m && m.figli.length > 1 ? id : null;
    const a = [...vista], b = fuoco ? [m.a, m.b] : [0, 1];
    cancelAnimationFrame(anim); pannello(m);
    [...M, ...foglie, ...terza].forEach(x => { const k = x.m || x.id; x.el.classList.toggle('off', !!id && !fuoco && k !== id); if (!terza.includes(x)) x.el.setAttribute('tabindex', !fuoco || k === fuoco ? 0 : -1); });
    if (matchMedia('(prefers-reduced-motion:reduce)').matches) { vista = b; disegna(true); return; }
    const t0 = performance.now();
    (function passo(t) { const k = Math.max(0, Math.min(1, (t - t0) / 480)), e = 1 - (1 - k) ** 3; vista = [a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e]; disegna(k >= 1); if (k < 1) anim = requestAnimationFrame(passo); })(t0);
  }
  const pal = m => m.gas ? qgas(m.gas) : q(m.col);
  const gasDi = l => { const b = D.incrocio.find(x => x.micro.includes(l.id)); return b.micro.length > 1 && b.micro[0] !== l.id ? '' : `<span class="gasdi">${b.micro.length > 1 ? esc(b.nome) + ': ' : ''}${b.gas.map(g => `${GN[g]} ${num(`d:x_${b.id}_${g}`)}`).join(' · ')}</span>`; };
  function pannello(m) {
    if (!m) {
      pan.innerHTML = `<h2>${set ? 'Settori' : 'Gas'}</h2><ul class="lista">${M.map(m => `<li>${pal(m)}<button class="nome" type="button" data-m="${m.id}">${esc(m.nome)}</button><span class="val">${num(m.num)}<span class="quota">${num('q:' + m.num)}</span></span></li>`).join('')}</ul><p class="nota" style="margin-top:12px">Gt CO₂eq e quota del totale. ${chip(`s:g_tot:${Y}`)}</p>`;
      return;
    }
    const uno = m.figli.length === 1, [t, k] = m.num.split(':');
    pan.innerHTML = `<button class="indietro" type="button" data-m="">← ${set ? 'Tutti i settori' : 'Tutti i gas'}</button><h2>${pal(m)} ${esc(m.nome)}</h2>
      <p>${num(m.num)} Gt CO₂eq, ${num('q:' + m.num)} del totale. Dal 2016: ${num(`v:${t}:${k}:2016:${Y}`)}. ${chip(set ? m.figli[0].num : m.num)}</p><p class="nota">${esc(m.desc)}</p>
      ${uno ? (m.figli[0].id === 'lul' ? `<p>I flussi che compongono questo saldo sono in <a href="#cibo">Cibo e suolo</a>.</p>` : `<p>${gasDi(m.figli[0])}</p><p>La fonte non divide oltre questa voce. Più sotto trovi chi usa l'elettricità.</p>`)
        : `<ul class="lista">${m.figli.slice().sort((a, b) => set ? 0 : get(b.num).v - get(a.num).v).map(l => `<li><span class="q" style="background:${l.col}"></span><span>${esc(l.nome)}</span><span class="val">${num(l.num)}<span class="quota">${num('q:' + l.num)}</span></span>${set ? `<span class="sotto">${esc(l.desc)} ${gasDi(l)} ${chip(l.num)}</span>` : ''}</li>`).join('')}</ul><p class="nota" style="margin-top:10px">Le quote sono sul totale mondiale. Il segno ≈ indica una stima. ${set ? '' : chip(m.figli[0].num)}</p>`}`;
  }
  pan.onclick = e => { const b = e.target.closest('[data-m]'); if (b) vai(b.dataset.m || null); };
  const att = (n, f) => { n.addEventListener('click', f); n.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); f(); } }); };
  const sopra = (n, nome, i) => { n.addEventListener('pointermove', e => mostra(e, `${esc(nome)}<br><b>${get(i).stima ? '≈' : ''}${fmt(get(i).v)}</b> Gt CO₂eq · <b>${quota(i)}</b>`)); n.addEventListener('pointerleave', via); };
  M.forEach(m => { att(m.el, () => vai(fuoco === m.id ? null : m.id)); sopra(m.el, m.nome, m.num); });
  foglie.forEach(l => { att(l.el, () => { via(); apri(l.num); }); sopra(l.el, l.nome, l.num); });
  terza.forEach(z => { att(z.el, () => { via(); apri(z.num); }); sopra(z.el, `${z.nome}: ${GN[z.g]}`, z.num); });
  att(gC, () => { if (fuoco) vai(null); });
  disegna(true); pannello(null);
}

/* ================= TREND ================= */
const COLGAS = {g_co2: 'var(--ELE)', g_luc: 'var(--IND)', g_ch4: 'var(--TRA)', g_n2o: 'var(--AGR)', g_fg: 'var(--COM)'};
function area(box, chiavi, onAnno) {
  const W = 1080, H = 400, l = 40, r = 190, t = 14, b = 28, X = a => l + (a - PRI) / (ULT - PRI) * (W - l - r), Yy = v => H - b - v / 60 * (H - t - b);
  const cum = D.anni.map(() => 0), st = chiavi.map(k => { const v = D.anni.map(a => get(k.id(a)).v), lo = [...cum], hi = v.map((x, i) => (cum[i] += x)); return {k, v, lo, hi}; });
  let ult = 1e9;
  const eti = st.map(s => ({s, y: Yy((s.lo[35] + s.hi[35]) / 2)}));
  for (let i = 0; i < eti.length; i++) { if (eti[i].y > ult - 17) eti[i].y = ult - 17; ult = eti[i].y; }
  box.innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Area impilata ${PRI}–${ULT}, Gt CO₂eq. Valori per anno qui sotto e in tabella.">
  ${[0, 20, 40, 60].map(v => `<line x1="${l}" x2="${W - r}" y1="${Yy(v)}" y2="${Yy(v)}" stroke="var(--riga)"/><text x="${l - 8}" y="${Yy(v) + 4}" text-anchor="end">${v}</text>`).join('')}
  ${st.map(s => `<path d="M${D.anni.map((a, i) => X(a) + ',' + Yy(s.hi[i])).join('L')}L${[...D.anni].reverse().map(a => X(a) + ',' + Yy(s.lo[a - PRI])).join('L')}Z" style="fill:${s.k.c};stroke:var(--piano);stroke-width:2"/>`).join('')}
  ${eti.map(e => `<text class="e" x="${W - r + 10}" y="${e.y + 4}">${esc(e.s.k.n)}</text>`).join('')}
  ${[1990, 1995, 2000, 2005, 2010, 2015, 2020, 2025].map(a => `<text x="${X(a)}" y="${H - 8}" text-anchor="middle">${a}</text>`).join('')}
  <line class="cur" y1="${t}" y2="${H - b}" style="stroke:var(--ink);stroke-width:1.5"/></svg>`;
  const svg = $('svg', box), cur = $('.cur', svg), set = a => { cur.setAttribute('x1', X(a)); cur.setAttribute('x2', X(a)); };
  const an = e => { const q = svg.getBoundingClientRect(), x = (e.clientX - q.left) / q.width * W; return Math.max(PRI, Math.min(ULT, Math.round(PRI + (x - l) / (W - l - r) * (ULT - PRI)))); };
  svg.addEventListener('pointermove', e => { const a = an(e); mostra(e, `<b>${a}</b><br>` + [...st].reverse().map(s => `${esc(s.k.n)} <b>${fmt(s.v[a - PRI])}</b>`).join('<br>')); });
  svg.addEventListener('pointerleave', via); svg.addEventListener('click', e => onAnno(an(e)));
  return set;
}
function trend() {
  const cresc = D.micro.map(i => ({id: `x:s:${i}:2016:${ULT}`, nome: `<span class="nm">${q(`var(--${S[i].macro})`)}<span>${esc(S[i].nome)}</span></span>`})).sort((a, b) => get(b.id).v - get(a.id).v);
  const vv = cresc.map(r => get(r.id).v), anniT = [1990, 2000, 2010, 2016, 2019, 2024, 2025];
  $('#p-trend').innerHTML = `
  <div class="blocco"><h2>Dal ${PRI} al ${ULT}</h2><p>Le emissioni sono passate da ${num('s:g_tot:1990', 1)} a ${num(`s:g_tot:${ULT}`, 1)} Gt CO₂eq (${num(`v:s:g_tot:1990:${ULT}`)}). Dal 2024 al 2025 sono quasi ferme (${num('v:s:g_tot:2024:2025', 1)}), una variazione più piccola dell'incertezza. ${chip(`s:g_tot:${ULT}`)}</p>
    <div class="scelte" role="group" aria-label="Dividi per"><button type="button" data-v="set" aria-pressed="true">Per settore</button><button type="button" data-v="gas" aria-pressed="false">Per gas</button></div>
    <div class="graf scorri" id="area"></div>
    <div class="anno"><label for="an">Anno</label><input id="an" type="range" min="${PRI}" max="${ULT}" value="${ULT}"><output id="ano" for="an">${ULT}</output></div>
    <div class="valanno" id="valanno"></div></div>
  <div class="blocco"><h2>Chi è cresciuto e chi no dal 2016</h2><p class="nota">Differenza ${ULT}–2016 in Gt CO₂eq. Il calo dell'uso del suolo è la voce più incerta.</p>
    ${barre(cresc, {max: Math.max(...vv), min: Math.min(...vv), colore: (r, v) => v < 0 ? 'var(--meno)' : 'var(--piu)'})}</div>
  <div class="blocco"><h2>Tabella</h2><p class="nota">Gt CO₂eq. ${chip(`s:g_tot:${ULT}`)}</p><div class="scorri"><table><thead><tr><th>Sottosettore</th>${anniT.map(a => `<th class="r">${a}</th>`).join('')}</tr></thead><tbody>
    ${ORD.flatMap(m => MACRO[m].figli.map(i => `<tr><td><span class="nm">${q(`var(--${m})`)}<span>${esc(S[i].nome)}</span></span></td>${anniT.map(a => `<td class="r">${num(`s:${i}:${a}`)}</td>`).join('')}</tr>`)).join('')}
    <tr class="tot"><td>Totale</td>${anniT.map(a => `<td class="r">${num(`s:g_tot:${a}`)}</td>`).join('')}</tr></tbody></table></div></div>`;
  const viste = {set: [...ORD].map(m => ({n: MACRO[m].nome, c: `var(--${m})`, id: a => `m:${m}:${a}`})), gas: D.gas.filter(g => g !== 'g_tot').map(g => ({n: S[g].nome, c: COLGAS[g], id: a => `s:${g}:${a}`}))};
  let v = 'set', a = ULT, cur;
  const val = () => { cur(a); $('#an').value = a; $('#ano').textContent = a; $('#valanno').innerHTML = viste[v].map(k => `<div><span>${q(k.c)}${esc(k.n)}</span><span>${num(k.id(a))}</span></div>`).join('') + `<div><span><b>Totale</b></span><span>${num(`s:g_tot:${a}`)}</span></div>`; };
  const dis = () => { cur = area($('#area'), viste[v], x => { a = x; val(); }); val(); };
  $('#an').addEventListener('input', e => { a = +e.target.value; val(); });
  $$('.scelte button', $('#p-trend')).forEach(b => b.addEventListener('click', () => { v = b.dataset.v; $$('.scelte button', $('#p-trend')).forEach(x => x.setAttribute('aria-pressed', x === b)); dis(); }));
  dis();
}

/* ================= CIBO E SUOLO ================= */
function cibo() {
  const g = k => Object.keys(D.dati).filter(i => D.dati[i].gruppo === k).sort((a, b) => D.dati[b].v - D.dati[a].v).map(i => ({id: 'd:' + i}));
  calc('c:qcibo', 'Sistema agroalimentare, quota del totale FAO', '2023', '%', (a, b) => a / b, ['d:fa_T', 'd:fa_mon'], 'prima voce divisa per la seconda');
  const max = 2.95, fl = g('flussi'), fv = fl.map(r => get(r.id).v);
  $('#p-cibo').innerHTML = `
  <div class="avviso"><p><b>Queste voci non si sommano alla torta.</b> Il cibo è un taglio trasversale: i trattori stanno anche in «Edifici», i camion frigo in «Trasporti», la deforestazione in «Uso del suolo».</p></div>
  <div class="blocco"><h2>Il sistema agroalimentare</h2><p>Dal campo al piatto ai rifiuti: ${num('d:fa_T', 1)} Gt CO₂eq nel 2023, ${num('c:qcibo', 0)} del totale stimato dalla FAO. ${chip('d:fa_T')}</p>
    ${[['farm', 'Dentro l\'azienda agricola', 'fa_Tf', 'var(--AGR)'], ['filiera', 'Prima e dopo l\'azienda', 'fa_Tp', 'var(--ELE)'], ['suolo', 'Cambio d\'uso del suolo', 'fa_Ts', 'var(--LUL)']].map(([k, n, t, c]) => `<h3 style="margin-top:22px">${n}: ${num('d:' + t, 1)} Gt</h3>${barre(g(k), {max, colore: () => c})}`).join('')}</div>
  <div class="blocco"><h2>Allevamento: due numeri, entrambi corretti</h2><p>Solo animali e letame: ${num('d:fa_all', 1)} Gt nel 2023 ${chip('d:fa_all')}. L'intera filiera, con mangimi e deforestazione collegata: ${num('d:gl_tot', 1)} Gt nel 2015 ${chip('d:gl_tot')}. Qui sotto la filiera per specie, Gt CO₂eq.</p>${barre(g('specie'), {colore: () => 'var(--AGR)'})}</div>
  <div class="blocco"><h2>LULUCF: un saldo piccolo tra flussi grandi</h2><p>Media annua 2016–2025, Gt di sola CO₂. I flussi in blu tolgono CO₂ dall'aria.</p>${barre(fl, {max: Math.max(...fv), min: Math.min(...fv), colore: (r, v) => v < 0 ? 'var(--meno)' : 'var(--piu)'})}
    <p class="nota">La fonte arrotonda i valori a un decimale: i flussi piccoli sono indicativi. ${chip('d:gc_tor')}</p></div>
  <div class="blocco"><h2>Perché il LULUCF ha due segni</h2><p>Nel 2023 i modelli globali vedono una fonte di ${num('s:g_luc:2023', 1)} Gt, la somma degli inventari nazionali un assorbimento di ${num('s:g_inv:2023', 1)} Gt. Gli Stati contano come «umano» anche l'assorbimento extra delle foreste gestite dovuto, per esempio, alla maggiore CO₂ in aria; i modelli lo considerano naturale. La torta usa i modelli. ${chip('s:g_inv:2023')}</p><div class="graf scorri" id="due"></div>
    <details><summary>Valori anno per anno</summary><div class="scorri"><table><thead><tr><th>Anno</th><th class="r">Modelli globali</th><th class="r">Inventari nazionali</th></tr></thead><tbody>${D.anni.filter(a => a >= 2000).map(a => `<tr><td>${a}</td><td class="r">${num(`s:g_luc:${a}`)}</td><td class="r">${num(`s:g_inv:${a}`)}</td></tr>`).join('')}</tbody></table></div></details></div>`;
  const W = 1080, H = 300, l = 40, r = 190, X = a => l + (a - 2000) / 25 * (W - l - r), Yy = v => 16 + (9 - v) / 15 * (H - 46), an = D.anni.filter(a => a >= 2000);
  const lin = k => 'M' + an.filter(a => S[k].v[a - PRI] != null).map(a => X(a) + ',' + Yy(S[k].v[a - PRI])).join('L');
  $('#due').innerHTML = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Due linee 2000–2025: modelli globali sempre sopra lo zero, inventari nazionali sempre sotto. Valori in tabella.">${[8, 4, 0, -4].map(v => `<line x1="${l}" x2="${W - r}" y1="${Yy(v)}" y2="${Yy(v)}" stroke="var(--riga${v ? '' : '2'})"/><text x="${l - 8}" y="${Yy(v) + 4}" text-anchor="end">${fmt(v, 0)}</text>`).join('')}
  <path d="${lin('g_luc')}" style="fill:none;stroke:var(--piu);stroke-width:2.5"/><path d="${lin('g_inv')}" style="fill:none;stroke:var(--meno);stroke-width:2.5"/>
  <text class="e" x="${X(2025) + 8}" y="${Yy(S.g_luc.v[35]) + 4}">Modelli globali</text><text class="e" x="${X(2023) + 8}" y="${Yy(S.g_inv.v[33]) + 4}">Inventari nazionali</text>
  ${[2000, 2005, 2010, 2015, 2020, 2025].map(a => `<text x="${X(a)}" y="${H - 6}" text-anchor="middle">${a}</text>`).join('')}</svg>`;
  const sv = $('#due svg'); sv.addEventListener('pointermove', e => { const q = sv.getBoundingClientRect(), a = Math.max(2000, Math.min(2025, Math.round(2000 + ((e.clientX - q.left) / q.width * W - l) / (W - l - r) * 25))), i = S.g_inv.v[a - PRI]; mostra(e, `<b>${a}</b><br>Modelli globali <b>${fmt(S.g_luc.v[a - PRI])}</b>${i == null ? '' : `<br>Inventari nazionali <b>${fmt(i)}</b>`}`); }); sv.addEventListener('pointerleave', via);
}

/* ================= FONTI ================= */
function fonti() {
  calc('c:agr23', 'Agricoltura UNEP', '2023', 'Gt CO₂eq', (a, b) => a + b, ['s:all:2023', 's:suo:2023'], 'somma delle due voci');
  calc('c:rif23', 'Rifiuti UNEP', '2023', 'Gt CO₂eq', (...x) => x.reduce((a, b) => a + b), MACRO.RIF.figli.map(i => `s:${i}:2023`), 'somma delle voci');
  calc('c:flu', 'LULUCF, somma dei flussi', 'media 2016–2025', 'Gt CO₂', (...x) => x.reduce((a, b) => a + b), Object.keys(D.dati).filter(i => D.dati[i].gruppo === 'flussi').map(i => 'd:' + i), 'somma dei flussi');
  calc('c:lum', 'LULUCF UNEP, media', '2016–2025', 'Gt CO₂eq', (...x) => x.reduce((a, b) => a + b) / x.length, D.anni.filter(a => a >= 2016).map(a => `s:lul:${a}`), 'media dei dieci anni');
  const C = [['Elettricità e calore, 2024', 's:ele:2024', 'd:iea_ele', 'Coerenti: UNEP comprende anche metano e N₂O'], ['Strada, 2024', 's:str:2024', 'd:iea_str', 'Coerenti: UNEP comprende anche metano e N₂O'], ['Aviazione, 2024', 's:aer:2024', 'd:iea_aer', 'Coincidono'],
    ['Agricoltura, 2023', 'c:agr23', 'd:fa_ipc', 'Coincidono, pur con GWP diversi'], ['Rifiuti, 2023', 'c:rif23', 'd:fa_was', 'UNEP comprende qui anche N₂O indiretto e incendi fossili'], ['LULUCF, media 2016–2025', 'c:lum', 'c:flu', 'Coincidono entro gli arrotondamenti'],
    ['Edifici, 2024', 's:edi:2024', 'd:iea_edi', 'Perimetro diverso: UNEP comprende combustibili agricoli e altri gas'], ['Cemento, 2024', 's:cem:2024', 'd:iea_cem', 'Perimetro diverso: UNEP solo processo, IEA anche combustibile'], ['Riso, 2019 e 2023', 'd:ip_riso', 'd:fa_ris', 'Divergono davvero: conviene leggerlo come intervallo']];
  $('#p-fonti').innerHTML = `
  <div class="blocco"><h2>Fonti</h2><p>Sette fonti. Settori, sottosettori e trend usano solo la prima; la divisione per gas aggiunge EDGAR; le altre servono per i tagli che queste non offrono.</p>
  ${Object.values(F).map(f => `<div class="fonte"><h3>${esc(f.ente)}: ${esc(f.titolo)}</h3><dl><dt>Base dati</dt><dd>${esc(f.base)}</dd><dt>Metrica</dt><dd>${esc(f.gwp)}</dd><dt>Come è letta</dt><dd>${esc(f.letto)}</dd><dt>Licenza</dt><dd>${esc(f.licenza)}</dd></dl><div class="azioni"><a class="bott p" href="${esc(f.url)}" target="_blank" rel="noopener">Apri la fonte ↗</a>${f.altri.map(a => `<a href="${esc(a[1])}" target="_blank" rel="noopener">${esc(a[0])} ↗</a>`).join('')}</div></div>`).join('')}</div>
  <div class="blocco"><h2>Le fonti concordano?</h2><p class="nota">La stessa voce letta da due fonti. Gt CO₂eq, o CO₂ per la IEA.</p><div class="scorri"><table><thead><tr><th>Voce</th><th class="r">Prima fonte</th><th></th><th class="r">Seconda fonte</th><th></th><th>Lettura</th></tr></thead><tbody>${C.map(c => `<tr><td>${c[0]}</td><td class="r">${num(c[1])}</td><td>${chip(c[1])}</td><td class="r">${num(c[2])}</td><td>${chip(c[2])}</td><td class="d">${c[3]}</td></tr>`).join('')}</tbody></table></div></div>
  <div class="blocco"><h2>Parole da conoscere</h2><dl class="defin">
  <dt>CO₂ equivalente</dt><dd>Unità che rende confrontabili gas diversi, in base a quanto scaldano rispetto alla CO₂.</dd>
  <dt>GWP100</dt><dd>Il fattore di conversione, calcolato su 100 anni. Su un orizzonte più breve il metano peserebbe molto di più. «AR5» e «AR6» sono il quinto e il sesto rapporto IPCC, con fattori un po' diversi.</dd>
  <dt>LUC</dt><dd>Cambio di destinazione del suolo, per esempio da foresta a pascolo.</dd>
  <dt>LULUCF</dt><dd>LUC più la gestione di ciò che resta com'è: tagli, ricrescita, rimboschimento, torbiere. Qui solo CO₂. Può essere negativo, cioè un assorbimento.</dd>
  <dt>AFOLU</dt><dd>Agricoltura più LULUCF.</dd>
  <dt>Emissioni di processo</dt><dd>Gas che nascono da una reazione chimica e non dalla combustione, per esempio la CO₂ liberata dal calcare quando si fa il cemento.</dd></dl></div>
  <div class="blocco"><h2>Metodo e limiti</h2>
  <p><b>Settori.</b> Gli otto settori della torta sono un raggruppamento dei 21 sottosettori UNEP. Rispetto a UNEP cambia una cosa: «Industria» unisce combustione e processi, come fa l'IPCC.</p>
  <p><b>Gas per sottosettore.</b> EDGAR pubblica i gas per otto settori, UNEP i totali per sottosettore. Dove le due voci coincidono (elettricità, combustione in fabbrica, edifici, rifiuti) la divisione è un semplice calcolo. Dentro trasporti, agricoltura, combustibili e processi industriali è una stima, segnata con ≈: usa le proporzioni IPCC del 2018 e rispetta sempre i totali 2025 di UNEP, sia per voce sia per gas. Le acque reflue e i rifiuti restano insieme, perché nessuna fonte usata qui li separa per gas.</p>
  <p><b>Un punto aperto.</b> Per la produzione di combustibili EDGAR riporta più metano di quanto ne risulti a UNEP. La pagina segue il totale UNEP.</p>
  <p><b>Numeri calcolati.</b> Somme, quote e variazioni sono calcolate dalla pagina. La scheda di ogni numero lo dice ed elenca i dati di partenza.</p>
  <p><b>Cosa non c'è.</b> Aerosol, ozono, scie degli aerei e cambiamenti dell'albedo influenzano il clima ma non sono emissioni di gas serra. I CFC regolati dal Protocollo di Montreal sono di norma esclusi da questi totali.</p>
  <p><b>Letture da PDF.</b> I valori IEA, FAO GLEAM e Global Carbon Budget vengono dal testo dei rapporti, non da file dati. Il Global Carbon Budget 2026 è citato nella versione preprint.</p>
  <p><b>Copie dei dati.</b> Il pulsante «Vedi la riga» apre una copia fedele della riga originale, conservata nel <a href="https://github.com/FrancescoBo/gwp/tree/main/data/estratti" target="_blank" rel="noopener">repository ↗</a>, così si legge senza scaricare il file.</p></div>`;
}

/* ---------- schede ---------- */
const fatte = {}, crea = {oggi, trend, cibo, fonti};
function rotta() {
  const k = crea[location.hash.slice(1)] ? location.hash.slice(1) : 'oggi';
  if (!fatte[k]) { crea[k](); fatte[k] = 1; }
  Object.keys(crea).forEach(x => { $('#p-' + x).hidden = x !== k; $('#t-' + x).setAttribute('aria-selected', x === k); });
  via(); window.scrollTo(0, 0);
}
$('#agg').textContent = D.aggiornato;
addEventListener('hashchange', rotta); addEventListener('scroll', via, {passive: true}); rotta();
window.__get = get;
})();
