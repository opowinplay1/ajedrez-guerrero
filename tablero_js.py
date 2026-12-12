"""JavaScript del tablero: jugadas instantaneas, arrastrar y soltar, animacion, resaltados y sonidos."""

JS = r"""
window.AG = (function () {
  const celda = (x, y) => document.getElementById('pywebio-scope-' + x + '-' + y);
  const esCelda = (el) => el && el.id && /^pywebio-scope-\d+-\d+$/.test(el.id);
  function celdaDe(el) {
    while (el && el !== document.body) { if (esCelda(el)) return el; el = el.parentElement; }
    return null;
  }
  const xy = (c) => c.id.split('-').slice(-2).map(Number);
  const clave = (x, y) => x + ',' + y;

  let legales = {};          // "x,y" -> [[tx, ty, tipo, corona], ...]
  let sel = null;            // [x, y] seleccionada
  let ultimoLocal = 0;       // momento de la ultima jugada hecha en esta pantalla
  let pasar = false;         // deja pasar un click programado sin procesarlo
  let suprimir = false;
  let premovibles = {};       // casillas con piezas propias mientras juega el rival
  let presel = null;         // pieza elegida para el pre-move
  let premove = null;        // [fx, fy, tx, ty] pendiente

  function imagenDe(c) {
    if (!c) return null;
    for (const el of c.querySelectorAll('button, div')) {
      if (el.classList.contains('ag-hint') || el.classList.contains('ag-optimista')) continue;
      const bg = getComputedStyle(el).backgroundImage;
      if (bg && bg.indexOf('url(') >= 0 && el.style.visibility !== 'hidden') return el;
    }
    return null;
  }
  const boton = (c) => c && c.querySelector('button');

  function marcar(clase, celdas) {
    document.querySelectorAll('.' + clase).forEach(e => e.classList.remove(clase));
    celdas.forEach(([x, y]) => { const c = celda(x, y); if (c) c.classList.add(clase); });
  }

  // ---------------------------------------------------------------- sonidos (sintetizados)
  let ctx = null;
  let sonidoActivo = true;
  try { sonidoActivo = localStorage.getItem('ag-sonido') !== 'off'; } catch (e) {}
  function audio() {
    if (!ctx) { try { ctx = new (window.AudioContext || window.webkitAudioContext)(); } catch (e) { return null; } }
    if (ctx.state === 'suspended') ctx.resume();
    return ctx;
  }
  function tono(f, ini, dur, tipo, vol, fFin) {
    const a = audio(); if (!a) return;
    const t = a.currentTime + ini;
    const o = a.createOscillator(), g = a.createGain();
    o.type = tipo; o.frequency.setValueAtTime(f, t);
    if (fFin) o.frequency.exponentialRampToValueAtTime(fFin, t + dur);
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(vol, t + 0.008);
    g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
    o.connect(g).connect(a.destination); o.start(t); o.stop(t + dur + 0.02);
  }
  function golpe(ini, f, vol) {            // golpe de madera: ruido filtrado corto
    const a = audio(); if (!a) return;
    const t = a.currentTime + ini, n = Math.floor(a.sampleRate * 0.06);
    const buf = a.createBuffer(1, n, a.sampleRate), d = buf.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 4);
    const s = a.createBufferSource(), fil = a.createBiquadFilter(), g = a.createGain();
    s.buffer = buf; fil.type = 'bandpass'; fil.frequency.value = f; fil.Q.value = 3; g.gain.value = vol;
    s.connect(fil).connect(g).connect(a.destination); s.start(t);
  }
  const SONIDOS = {
    mover:   () => { golpe(0, 900, 2.2); tono(220, 0, 0.07, 'sine', 0.18, 140); },
    captura: () => { golpe(0, 1500, 2.8); golpe(0.05, 700, 2.0); tono(330, 0, 0.1, 'triangle', 0.15, 160); },
    especial:() => { golpe(0, 900, 2.0); tono(520, 0.03, 0.12, 'sine', 0.12, 780); tono(780, 0.12, 0.14, 'sine', 0.1); },
    jaque:   () => { golpe(0, 1200, 2.2); tono(880, 0.02, 0.16, 'square', 0.07); tono(660, 0.18, 0.22, 'square', 0.07); },
    mate:    () => { [523, 659, 784, 1046].forEach((f, i) => tono(f, i * 0.14, 0.32, 'triangle', 0.16));
                     tono(1046, 0.6, 0.7, 'sine', 0.12); },
    tablas:  () => { tono(587, 0, 0.3, 'sine', 0.13); tono(587, 0.3, 0.45, 'sine', 0.1, 440); },
  };
  function sonido(tipo, remoto) {
    if (!sonidoActivo || !SONIDOS[tipo]) return;
    if (remoto && (tipo === 'mover' || tipo === 'captura' || tipo === 'especial') && Date.now() - ultimoLocal < 1500) return;
    try { SONIDOS[tipo](); } catch (e) {}
  }
  function alternarSonido(btn) {
    sonidoActivo = !sonidoActivo;
    try { localStorage.setItem('ag-sonido', sonidoActivo ? 'on' : 'off'); } catch (e) {}
    pintarBotonSonido(btn);
    if (sonidoActivo) sonido('mover');
  }
  function pintarBotonSonido(btn) {
    btn = btn || document.querySelector('.btn-sonido');
    if (!btn) return;
    btn.classList.toggle('apagado', !sonidoActivo);
    btn.querySelector('span').textContent = sonidoActivo ? 'Sonido' : 'Silencio';
  }

  // ---------------------------------------------------------------- jugadas
  function limpiarPuntos() {
    document.querySelectorAll('.ag-hint').forEach(e => e.remove());
    marcar('ag-sel', []);
  }
  function deseleccionar() { sel = null; limpiarPuntos(); }
  function mostrar(x, y) {
    limpiarPuntos();
    sel = [x, y];
    marcar('ag-sel', [[x, y]]);
    (legales[clave(x, y)] || []).forEach(([tx, ty, tipo]) => {
      const c = celda(tx, ty); if (!c) return;
      const h = document.createElement('div');
      h.className = 'ag-hint ' + (imagenDe(c) ? 'ag-anillo' : 'ag-punto');
      if (tipo === 'empuje') h.dataset.etq = 'Empuje';
      if (tipo === 'arrastre') h.dataset.etq = 'Arrastre';
      c.appendChild(h);
    });
  }
  function jugadaA(tx, ty) {
    if (!sel) return null;
    return (legales[clave(sel[0], sel[1])] || []).find(m => m[0] === tx && m[1] === ty) || null;
  }
  const DUR = 170;
  // pieza que se desliza de una casilla a otra (sin esperar al servidor)
  function deslizar(bg, desde, hasta, dur) {
    const o = document.createElement('div');
    o.className = 'ag-optimista'; o.style.backgroundImage = bg;
    hasta.appendChild(o);
    if (desde && dur) {
      const ra = desde.getBoundingClientRect(), rb = hasta.getBoundingClientRect();
      o.style.transform = 'translate(' + (ra.left - rb.left) + 'px,' + (ra.top - rb.top) + 'px)';
      o.style.zIndex = 5;
      o.getBoundingClientRect();
      o.style.transition = 'transform ' + dur + 'ms cubic-bezier(.25,.85,.3,1)';
      o.style.transform = 'translate(0,0)';
      setTimeout(() => { o.style.zIndex = ''; }, dur);
    }
    return o;
  }
  function capturada(c) {             // la pieza comida se encoge y se desvanece
    const i = imagenDe(c); if (!i) return;
    const bg = getComputedStyle(i).backgroundImage;
    i.style.visibility = 'hidden';
    const o = document.createElement('div');
    o.className = 'ag-capturada'; o.style.backgroundImage = bg;
    c.appendChild(o);
    setTimeout(() => o.remove(), 400);
  }
  function moverImagen(x0, y0, x1, y1, dur) {
    const a = celda(x0, y0), b = celda(x1, y1);
    const i = imagenDe(a); if (!i || !b) return;
    const bg = getComputedStyle(i).backgroundImage;
    i.style.visibility = 'hidden';
    deslizar(bg, a, b, dur);
  }
  function optimista(fx, fy, tx, ty, jugada, arrastrado) {
    const a = celda(fx, fy), b = celda(tx, ty);
    const ia = imagenDe(a); if (!ia || !b) return;
    const bg = getComputedStyle(ia).backgroundImage;
    const ib = imagenDe(b);
    const tipo = jugada && jugada[2];
    const dur = arrastrado ? 0 : DUR;
    sonido(tipo === 'empuje' || tipo === 'arrastre' || tipo === 'castle' ? 'especial' : (ib || tipo === 'ep') ? 'captura' : 'mover');
    const s = tx > fx ? 1 : -1;
    if (tipo === 'empuje') moverImagen(tx, ty, tx + s, ty, DUR + 40);         // el peon empujado
    else if (tipo === 'castle') moverImagen(tx > fx ? 7 : 0, fy, tx > fx ? 5 : 3, fy, DUR + 40);
    else if (tipo === 'ep') capturada(celda(tx, fy));
    else if (ib && tipo !== 'arrastre') capturada(b);
    ia.style.visibility = 'hidden';
    deslizar(bg, a, b, dur);
    if (tipo === 'arrastre') moverImagen(fx - s, fy, fx, fy, DUR + 40);      // el peon arrastrado
    marcar('ag-ultima', [[fx, fy], [tx, ty]]);
    marcar('ag-jaque', []);
    ultimoLocal = Date.now();
    legales = {};
    relojLocal();
    vigilarOptimista();
  }
  function jaque(pos) { marcar('ag-jaque', pos ? [pos] : []); }
  function clickProgramado(c) {
    const b = boton(c); if (!b) return;
    pasar = true; b.click(); pasar = false;
  }

  function pintarPre() {
    const c = [];
    if (presel) c.push(presel);
    if (premove) c.push([premove[0], premove[1]], [premove[2], premove[3]]);
    marcar('ag-pre', c);
  }
  function cancelarPre() { presel = null; premove = null; pintarPre(); }
  function clicPre(x, y) {           // devuelve true si el click se uso para el pre-move
    if (!Object.keys(premovibles).length) return false;
    if (premove) { cancelarPre(); return true; }
    if (presel) {
      if (presel[0] === x && presel[1] === y) { cancelarPre(); return true; }
      if (premovibles[clave(x, y)]) { presel = [x, y]; pintarPre(); return true; }
      premove = [presel[0], presel[1], x, y]; presel = null; pintarPre(); sonido('mover');
      return true;
    }
    if (premovibles[clave(x, y)]) { presel = [x, y]; pintarPre(); return true; }
    return false;
  }
  function ejecutarPre() {
    const p = premove; cancelarPre();
    const j = (legales[clave(p[0], p[1])] || []).filter(m => m[0] === p[2] && m[1] === p[3]);
    if (!j.length) return;                            // ya no es legal: se descarta
    const a = celda(p[0], p[1]), b = celda(p[2], p[3]);
    sel = [p[0], p[1]];
    clickProgramado(a); clickProgramado(b);
    deseleccionar();
    optimista(p[0], p[1], p[2], p[3], j[0]);
  }

  document.addEventListener('contextmenu', (e) => {
    if ((presel || premove) && celdaDe(e.target)) { e.preventDefault(); cancelarPre(); }
  });

  document.addEventListener('click', (e) => {
    if (pasar) return;
    if (suprimir && e.isTrusted) { e.stopPropagation(); e.preventDefault(); suprimir = false; return; }
    const c = celdaDe(e.target);
    if (!c || !c.closest('#pywebio-scope-board')) return;
    const [x, y] = xy(c);
    const j = jugadaA(x, y);
    if (j) { const [fx, fy] = sel; deseleccionar(); optimista(fx, fy, x, y, j); return; }   // el click sigue al servidor
    if (legales[clave(x, y)]) {
      if (sel && sel[0] === x && sel[1] === y) deseleccionar(); else mostrar(x, y);
      return;
    }
    deseleccionar();
    clicPre(x, y);
  }, true);

  // ---------------------------------------------------------------- arrastrar y soltar
  // Mouse: se arrastra al tiro. Dedo: mantener presionada la pieza un instante (o deslizar de lado) y arrastrar;
  // un gesto vertical rapido sigue bajando la pagina.
  let d = null;
  function puedeArrastrar(c) {
    if (!c || !c.closest('#pywebio-scope-board')) return null;
    const [x, y] = xy(c);
    const pre = !legales[clave(x, y)] && !!premovibles[clave(x, y)];
    if (!legales[clave(x, y)] && !pre) return null;
    const img = imagenDe(c); if (!img) return null;
    return { c, x0: x, y0: y, img, pre };
  }
  function empezar(px, py, tactil) {
    d.drag = true;
    if (d.pre) { premove = null; presel = [d.x0, d.y0]; pintarPre(); }
    else if (!(sel && sel[0] === d.x0 && sel[1] === d.y0)) { mostrar(d.x0, d.y0); clickProgramado(d.c); }
    const r = d.c.getBoundingClientRect();
    const k = tactil ? 1.45 : 1.15;                  // con el dedo la pieza se ve mas grande y por encima del dedo
    d.dy = tactil ? -r.height * 0.75 : 0;
    d.g = document.createElement('div');
    d.g.style.cssText = 'position:fixed;width:' + r.width * k + 'px;height:' + r.height * k + 'px;background:' +
      getComputedStyle(d.img).backgroundImage + ' center/100% no-repeat;z-index:10000;pointer-events:none;' +
      'filter:drop-shadow(0 10px 12px rgba(0,0,0,.5));transform:translate(-50%,-50%) scale(.85);' +
      'transition:transform .12s cubic-bezier(.3,.7,.4,1.4);will-change:left,top;';
    document.body.appendChild(d.g);
    requestAnimationFrame(() => { if (d && d.g) d.g.style.transform = 'translate(-50%,-50%) scale(1)'; });
    d.img.style.opacity = '.3';
    mover(px, py);
    if (tactil && navigator.vibrate) { try { navigator.vibrate(12); } catch (e) {} }
  }
  function mover(px, py) {
    d.g.style.left = px + 'px';
    d.g.style.top = (py + d.dy) + 'px';
    const t = celdaDe(document.elementFromPoint(px, py + d.dy * 0.6));
    const sobre = t && t.closest('#pywebio-scope-board') ? xy(t) : null;
    marcar('ag-sobre', sobre && (d.pre || jugadaA(sobre[0], sobre[1])) ? [sobre] : []);
  }
  function soltar(px, py) {
    const a = d; d = null;
    marcar('ag-sobre', []);
    if (!a || !a.drag) return;
    a.g.remove(); a.img.style.opacity = '';
    suprimir = true; setTimeout(() => suprimir = false, 120);
    const t = celdaDe(document.elementFromPoint(px, py + (a.dy || 0) * 0.6));
    if (!t || !t.closest('#pywebio-scope-board')) return;
    const [x, y] = xy(t);
    if (a.pre) {
      if (x === a.x0 && y === a.y0) return;
      premove = [a.x0, a.y0, x, y]; presel = null; pintarPre(); sonido('mover');
      return;
    }
    const j = jugadaA(x, y);
    if (!j) return;                          // soltada fuera: queda seleccionada
    deseleccionar();
    clickProgramado(t);
    optimista(a.x0, a.y0, x, y, j, true);
  }
  function cancelar() {
    if (d && d.g) { d.g.remove(); d.img.style.opacity = ''; }
    if (d && d.timer) clearTimeout(d.timer);
    marcar('ag-sobre', []);
    d = null;
  }

  // mouse y lapiz
  document.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'touch' || e.button !== 0) return;
    const info = puedeArrastrar(celdaDe(e.target)); if (!info) return;
    d = Object.assign(info, { px: e.clientX, py: e.clientY, drag: false, g: null, dy: 0 });
  });
  document.addEventListener('pointermove', (e) => {
    if (!d || d.tactil) return;
    if (!d.drag) { if (Math.hypot(e.clientX - d.px, e.clientY - d.py) < 5) return; empezar(e.clientX, e.clientY, false); }
    mover(e.clientX, e.clientY);
    e.preventDefault();
  }, { passive: false });
  document.addEventListener('pointerup', (e) => { if (d && !d.tactil) soltar(e.clientX, e.clientY); });
  document.addEventListener('pointercancel', () => { if (d && !d.tactil) cancelar(); });

  // dedo
  document.addEventListener('touchstart', (e) => {
    if (e.touches.length !== 1) { cancelar(); return; }
    const t = e.touches[0];
    const info = puedeArrastrar(celdaDe(e.target)); if (!info) return;
    d = Object.assign(info, { px: t.clientX, py: t.clientY, drag: false, g: null, dy: 0, tactil: true });
    d.timer = setTimeout(() => { if (d && d.tactil && !d.drag) { d.listo = true; d.img.style.transform = 'scale(1.12)'; } }, 160);
  }, { passive: true });
  document.addEventListener('touchmove', (e) => {
    if (!d || !d.tactil) return;
    const t = e.touches[0];
    if (!d.drag) {
      const dx = t.clientX - d.px, dy = t.clientY - d.py, dist = Math.hypot(dx, dy);
      if (dist < 6) return;
      // presionada un instante, o gesto mas horizontal que vertical: arrastrar; si no, bajar la pagina
      if (d.listo || Math.abs(dx) > Math.abs(dy) * 1.2) {
        clearTimeout(d.timer); d.img.style.transform = ''; empezar(t.clientX, t.clientY, true);
      } else { d.img.style.transform = ''; cancelar(); return; }
    }
    e.preventDefault();
    mover(t.clientX, t.clientY);
  }, { passive: false });
  document.addEventListener('touchend', (e) => {
    if (!d || !d.tactil) return;
    clearTimeout(d.timer);
    if (d.img) d.img.style.transform = '';
    if (!d.drag) { d = null; return; }       // fue un toque: lo maneja el click normal
    const t = e.changedTouches[0];
    e.preventDefault();
    soltar(t.clientX, t.clientY);
  }, { passive: false });
  document.addEventListener('touchcancel', () => { if (d && d.tactil) { if (d.img) d.img.style.transform = ''; cancelar(); } });

  // ---------------------------------------------------------------- llamadas desde el servidor
  function animar(movs) {
    if (Date.now() - ultimoLocal < 1500) return;
    movs.forEach(([fx, fy, tx, ty]) => {
      const a = celda(fx, fy), b = celda(tx, ty);
      if (!a || !b) return;
      const el = imagenDe(b); if (!el) return;
      const bg = getComputedStyle(el).backgroundImage;
      const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
      const g = document.createElement('div');
      g.style.cssText = 'position:fixed;left:' + ra.left + 'px;top:' + ra.top + 'px;width:' + rb.width + 'px;height:' + rb.height +
        'px;background:' + bg + ' center/100% no-repeat;z-index:9999;pointer-events:none;transition:transform .2s cubic-bezier(.25,.85,.3,1);filter:drop-shadow(0 6px 6px rgba(0,0,0,.35));';
      document.body.appendChild(g);
      el.style.visibility = 'hidden';
      requestAnimationFrame(() => requestAnimationFrame(() => {
        g.style.transform = 'translate(' + (rb.left - ra.left) + 'px,' + (rb.top - ra.top) + 'px)';
      }));
      setTimeout(() => { g.remove(); el.style.visibility = ''; }, 215);
    });
  }
  function marcarMovibles() {
    document.querySelectorAll('#pywebio-scope-board .ag-mov').forEach(e => e.classList.remove('ag-mov'));
    Object.keys(legales).concat(Object.keys(premovibles)).forEach(k => {
      const [x, y] = k.split(',').map(Number); const c = celda(x, y); if (c) c.classList.add('ag-mov');
    });
  }
  let verCliente = -1, desfases = 0;
  function setLegales(mapa, premov, ver) {
    if (ver !== undefined) verCliente = ver;
    desfases = 0;
    legales = mapa || {};
    premovibles = {};
    (premov || []).forEach(([x, y]) => { premovibles[clave(x, y)] = true; });
    marcarMovibles();
    if (sel && !legales[clave(sel[0], sel[1])]) deseleccionar();
    if (Object.keys(legales).length) {
      presel = null;
      if (premove) setTimeout(ejecutarPre, 30); else pintarPre();
    } else if (!Object.keys(premovibles).length) cancelarPre();
  }

  // ---------------------------------------------------------------- reloj
  let rel = null;   // {w, b, turno, corre, t0}
  function fmt(ms) {
    ms = Math.max(0, ms);
    if (ms < 10000) return (Math.floor(ms / 100) / 10).toFixed(1);
    const s = Math.ceil(ms / 1000), m = Math.floor(s / 60);
    return m + ':' + String(s % 60).padStart(2, '0');
  }
  function valor(lado) {
    if (!rel) return 0;
    let v = rel[lado];
    if (rel.corre && rel.turno === lado) v -= performance.now() - rel.t0;
    return Math.max(0, v);
  }
  function pintarReloj() {
    if (!rel) return;
    document.querySelectorAll('.ag-reloj').forEach(el => {
      const lado = el.dataset.lado, v = valor(lado);
      el.querySelector('.ag-reloj-t').textContent = fmt(v);
      el.classList.toggle('activo', rel.corre && rel.turno === lado);
      el.classList.toggle('poco', v < 20000);
    });
  }
  function reloj(e) { rel = Object.assign({}, e, { t0: performance.now() }); pintarReloj(); }
  function relojLocal() {             // jugada propia: el reloj cambia al instante, el servidor lo corrige despues
    if (!rel) return;
    const lado = rel.turno;
    if (rel.corre) rel[lado] = valor(lado);
    rel.turno = lado === 'w' ? 'b' : 'w';
    rel.corre = true; rel.t0 = performance.now();
    pintarReloj();
  }
  setInterval(pintarReloj, 100);

  // ---------------------------------------------------------------- en linea, latido y reconexion
  let ultimoLatido = 0, avisoMostrado = false;
  function online(n, cola, ver, mio) {
    ultimoLatido = Date.now();
    // autocorreccion: si la pantalla quedo desfasada del servidor, se pide el tablero de nuevo
    if (ver !== undefined && ver >= 0 && !document.querySelector('.modal.show')) {
      const esperando = document.querySelector('.ag-optimista') && Date.now() - ultimoLocal < 4000;
      const vacio = mio && !Object.keys(legales).length && !esperando;
      if (!esperando && (ver !== verCliente || vacio)) { desfases++; if (desfases >= 2) { desfases = 0; pedirSync(); } }
      else desfases = 0;
    }
    cola = cola || 0;
    document.querySelectorAll('.ag-online').forEach(el => {
      el.querySelector('.ag-online-n').textContent = n;
      el.querySelector('.ag-online-txt').textContent = n === 1 ? 'jugador en línea' : 'jugadores en línea';
      el.classList.toggle('hay', n > 0);
      const c = el.querySelector('.ag-cola-n'); if (c) c.textContent = cola;
      el.classList.toggle('cola', cola > 0);
    });
    // etiqueta en la opcion "Online: partida abierta"
    const radio = document.querySelector('#input-container input[name="mode"][idx="2"]');
    const label = radio && radio.closest('label');
    if (label) {
      let b = label.querySelector('.ag-cola-badge');
      if (!b) { b = document.createElement('span'); b.className = 'ag-cola-badge'; label.appendChild(b); }
      b.textContent = cola === 1 ? '1 esperando rival' : cola + ' esperando rival';
      b.classList.toggle('hay', cola > 0);
    }
    if (avisoMostrado) { avisoMostrado = false; const o = document.getElementById('ag-desconectado'); if (o) o.classList.remove('ver'); }
  }
  function aviso() {
    let o = document.getElementById('ag-desconectado');
    if (!o) {
      o = document.createElement('div'); o.id = 'ag-desconectado';
      o.innerHTML = '<div class="caja"><b>Se perdió la conexión</b><p>Reconectando con el servidor... Si no vuelve en unos segundos, toca el botón.</p>' +
        '<button type="button" onclick="location.href=\'/\'">Volver al inicio</button></div>';
      document.body.appendChild(o);
    }
    o.classList.add('ver'); avisoMostrado = true;
  }
  setInterval(() => {
    if (!ultimoLatido || document.visibilityState !== 'visible') return;
    if (Date.now() - ultimoLatido > 14000) aviso();
  }, 3000);
  document.addEventListener('visibilitychange', () => { if (document.visibilityState === 'visible' && ultimoLatido) ultimoLatido = Date.now(); });

  // si una jugada instantanea no la confirma el servidor, se pide el tablero de nuevo
  let syncTimer = null;
  function pedirSync() {
    const b = document.querySelector('#pywebio-scope-ag-sync button');
    if (b) { pasar = true; b.click(); pasar = false; }
  }
  function vigilarOptimista() {
    clearTimeout(syncTimer);
    syncTimer = setTimeout(() => { if (document.querySelector('.ag-optimista')) pedirSync(); }, 4000);
  }

  // ---------------------------------------------------------------- selector de bots con avatares
  function montarPicker() {
    const sel = document.querySelector('#input-container select[name="nivel"]');
    const tpl = document.getElementById('bav-plantillas');
    if (!sel || !tpl || sel.dataset.bav) return;
    sel.dataset.bav = '1';
    sel.classList.add('bav-oculto');
    const caja = sel.closest('.bootstrap-select') || sel;
    caja.style.display = 'none';
    const grid = document.createElement('div'); grid.className = 'bav-picker';
    const vista = document.createElement('div');
    function elegir(v) {
      Array.from(sel.options).forEach(o => { o.selected = (o.textContent.trim() === v); });
      try { if (window.jQuery && jQuery(sel).selectpicker) jQuery(sel).selectpicker('refresh'); } catch (e) {}
      sel.dispatchEvent(new Event('change', { bubbles: true }));
      grid.querySelectorAll('.bav-op').forEach(o => o.classList.toggle('activo', o.dataset.v === v));
      const t = tpl.querySelector('[data-nivel="' + v + '"] .grande');
      vista.innerHTML = t ? t.innerHTML : '';
      const tj = vista.firstElementChild; if (tj) { tj.classList.remove('entra'); void tj.offsetWidth; tj.classList.add('entra'); }
    }
    tpl.querySelectorAll('[data-nivel]').forEach(n => {
      const v = n.dataset.nivel;
      const op = document.createElement('div'); op.className = 'bav-op'; op.dataset.v = v;
      op.innerHTML = n.querySelector('.mini').innerHTML + '<span>' + (v === 'Guerrero' ? 'Guerrero' : v) + '</span>';
      op.addEventListener('click', () => elegir(v));
      grid.appendChild(op);
    });
    caja.insertAdjacentElement('afterend', vista);
    caja.insertAdjacentElement('afterend', grid);
    const actual = sel.options[sel.selectedIndex];
    elegir(actual ? actual.textContent.trim() : '600');
  }
  setInterval(montarPicker, 400);

  // ---------------------------------------------------------------- inicio: tiempo, descripciones y "como se juega"
  const DESCRIPCION = ['Los dos juegan en esta pantalla, por turnos.', 'Crea la partida y envía el enlace a un amigo.',
                       'Te emparejamos con quien esté esperando.', 'Elige entre 21 rivales, de 100 a 2000 de Elo.'];
  function montarInicio() {
    const form = document.querySelector('#input-container form');
    if (!form || form.dataset.ini) return;
    if (!document.getElementById('tc-plantilla')) return;
    form.dataset.ini = '1';
    // descripcion bajo cada modo
    form.querySelectorAll('input[name="mode"]').forEach(inp => {
      const label = inp.closest('label'); if (!label) return;
      const idx = +inp.getAttribute('idx');
      const textos = Array.from(label.childNodes).filter(n => n.nodeType === 3 && n.textContent.trim());
      if (!textos.length) return;
      const t = textos[0];
      const caja = document.createElement('span'); caja.className = 'op-txt';
      caja.innerHTML = '<b></b><small></small>';
      caja.querySelector('b').textContent = t.textContent.trim();
      caja.querySelector('small').textContent = DESCRIPCION[idx] || '';
      t.replaceWith(caja);
    });
    // selector de tiempo
    const sel = form.querySelector('select[name="tiempo"]');
    if (sel) {
      sel.classList.add('tc-oculto');
      const cajaSel = sel.closest('.bootstrap-select') || sel; cajaSel.style.display = 'none';
      const tc = document.createElement('div'); tc.className = 'tc';
      tc.innerHTML = document.getElementById('tc-plantilla').innerHTML;
      cajaSel.insertAdjacentElement('afterend', tc);
      function elegir(label) {
        Array.from(sel.options).forEach(o => { o.selected = (o.textContent.trim() === label); });
        try { if (window.jQuery && jQuery(sel).selectpicker) jQuery(sel).selectpicker('refresh'); } catch (e) {}
        tc.querySelectorAll('.tc-chip').forEach(c => c.classList.toggle('activo', c.dataset.label === label));
      }
      tc.querySelectorAll('.tc-chip').forEach(c => c.addEventListener('click', () => elegir(c.dataset.label)));
      const actual = sel.options[sel.selectedIndex];
      elegir(actual ? actual.textContent.trim() : 'Rápida · 10 min');
    }
    // "como se juega" debajo del formulario
    const como = document.getElementById('ag-como'), card = form.closest('.card');
    if (como && card) card.insertAdjacentElement('afterend', como);
  }
  setInterval(montarInicio, 300);

  // ---------------------------------------------------------------- arreglos de desplazamiento
  setInterval(() => {
    // si una ventana emergente se cerro pero dejo la pagina bloqueada, se desbloquea
    if (!document.querySelector('.modal.show')) {
      if (document.body.classList.contains('modal-open')) {
        document.body.classList.remove('modal-open'); document.body.style.paddingRight = ''; document.body.style.overflow = '';
      }
      document.querySelectorAll('.modal-backdrop').forEach(b => b.remove());
    }
    const sp = document.getElementById('splash');
    if (sp && getComputedStyle(sp).visibility === 'hidden') sp.remove();
  }, 800);

  // ---------------------------------------------------------------- PyWebIO "fija" el formulario abajo y entonces
  // bloquea la rueda y el dedo sobre el (por eso no se podia bajar en el inicio). Se desactiva siempre.
  function sinPanelFijo() {
    const a = document.getElementById('input-container');
    if (!a) return;
    if (a.classList.contains('fixed')) a.classList.remove('fixed');
    if (!a.dataset.agObs) {
      a.dataset.agObs = '1';
      new MutationObserver(() => { if (a.classList.contains('fixed')) a.classList.remove('fixed'); })
        .observe(a, { attributes: true, attributeFilter: ['class'] });
    }
  }
  sinPanelFijo();
  document.addEventListener('DOMContentLoaded', sinPanelFijo);
  setInterval(sinPanelFijo, 500);

  setTimeout(pintarBotonSonido, 500);
  return { estado: () => ({ legales: Object.keys(legales).length, sel, premove, presel, pre: Object.keys(premovibles).length, opt: document.querySelectorAll('.ag-optimista').length }), jaque, online, pedirSync, reloj, marcar, animar, setLegales, sonido, alternarSonido, pintarBotonSonido, deseleccionar };
})();
"""
