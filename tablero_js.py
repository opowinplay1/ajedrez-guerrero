"""JavaScript del tablero: arrastrar y soltar, animacion de jugadas y resaltados."""

JS = r"""
window.AG = (function () {
  const celda = (x, y) => document.getElementById('pywebio-scope-' + x + '-' + y);
  const esCelda = (el) => el && el.id && /^pywebio-scope-\d+-\d+$/.test(el.id);
  function celdaDe(el) {
    while (el && el !== document.body) { if (esCelda(el)) return el; el = el.parentElement; }
    return null;
  }
  function imagenDe(c) {
    // elemento que dibuja la pieza (el boton o su contenedor, segun como lo pinte la pagina)
    if (!c) return null;
    for (const el of [c.querySelector('button'), ...c.querySelectorAll('div')]) {
      if (!el) continue;
      const bg = getComputedStyle(el).backgroundImage;
      if (bg && bg.indexOf('url(') >= 0) return el;
    }
    return null;
  }
  function botonPieza(c) {
    if (!c || !imagenDe(c)) return null;
    return c.querySelector('button');
  }
  let ultimoArrastre = 0;

  function marcar(clase, celdas) {
    document.querySelectorAll('.' + clase).forEach(e => e.classList.remove(clase));
    celdas.forEach(([x, y]) => { const c = celda(x, y); if (c) c.classList.add(clase); });
  }

  function animar(movs) {
    if (Date.now() - ultimoArrastre < 1500) return;  // si la jugada se hizo arrastrando, no repetirla
    movs.forEach(([fx, fy, tx, ty]) => {
      const a = celda(fx, fy), b = celda(tx, ty);
      if (!a || !b) return;
      const btn = imagenDe(b);
      if (!btn) return;
      const bg = getComputedStyle(btn).backgroundImage.split('), ')[0].replace(/\)?$/, ')');
      const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();
      const g = document.createElement('div');
      g.style.cssText = 'position:fixed;left:' + ra.left + 'px;top:' + ra.top + 'px;width:' + rb.width + 'px;height:' + rb.height +
        'px;background:' + bg + ' center/100% no-repeat;z-index:9999;pointer-events:none;transition:transform .2s cubic-bezier(.2,.8,.2,1);';
      document.body.appendChild(g);
      btn.style.visibility = 'hidden';
      requestAnimationFrame(() => requestAnimationFrame(() => {
        g.style.transform = 'translate(' + (rb.left - ra.left) + 'px,' + (rb.top - ra.top) + 'px)';
      }));
      setTimeout(() => { g.remove(); btn.style.visibility = ''; }, 230);
    });
  }

  // ---- arrastrar y soltar
  let d = null, suprimirClick = false;
  document.addEventListener('pointerdown', (e) => {
    if (e.button !== 0) return;
    const c = celdaDe(e.target);
    if (!c || !c.closest('#pywebio-scope-board')) return;
    const btn = botonPieza(c);
    if (!btn || c.querySelector('[id$="-move-option"]')) return;  // casilla destino, no pieza propia
    d = { c, btn, img: imagenDe(c), x: e.clientX, y: e.clientY, drag: false, g: null };
  });
  document.addEventListener('pointermove', (e) => {
    if (!d) return;
    if (!d.drag) {
      if (Math.hypot(e.clientX - d.x, e.clientY - d.y) < 6) return;
      d.drag = true;
      if (!d.c.classList.contains('ag-sel')) d.btn.click();  // selecciona la pieza y muestra jugadas
      const r = d.c.getBoundingClientRect();
      d.g = document.createElement('div');
      d.g.style.cssText = 'position:fixed;width:' + r.width * 1.15 + 'px;height:' + r.height * 1.15 + 'px;background:' +
        getComputedStyle(d.img).backgroundImage + ' center/100% no-repeat;z-index:10000;pointer-events:none;' +
        'filter:drop-shadow(0 8px 10px rgba(0,0,0,.45));transform:translate(-50%,-50%);';
      document.body.appendChild(d.g);
      d.img.style.opacity = '.3';
    }
    d.g.style.left = e.clientX + 'px';
    d.g.style.top = e.clientY + 'px';
    e.preventDefault();
  }, { passive: false });
  document.addEventListener('pointerup', (e) => {
    if (!d) return;
    const actual = d; d = null;
    if (!actual.drag) return;
    actual.g.remove();
    actual.img.style.opacity = '';
    suprimirClick = true; setTimeout(() => suprimirClick = false, 80);
    const t = celdaDe(document.elementFromPoint(e.clientX, e.clientY));
    if (!t || t === actual.c) return;
    let n = 0;
    const intentar = () => {
      const b = document.querySelector('#' + t.id + '-move-option button');
      if (b) { ultimoArrastre = Date.now(); b.click(); }
      else if (n++ < 30) setTimeout(intentar, 40);
    };
    intentar();
  });
  document.addEventListener('pointercancel', () => {
    if (d && d.g) { d.g.remove(); d.img.style.opacity = ''; }
    d = null;
  });
  document.addEventListener('click', (e) => {
    if (suprimirClick && e.isTrusted) { e.stopPropagation(); e.preventDefault(); suprimirClick = false; }
  }, true);

  return { marcar, animar };
})();
"""
