"""Edicion de Navidad: se activa sola del 1 de diciembre al 6 de enero."""
import datetime


def es_navidad(hoy=None) -> bool:
    hoy = hoy or datetime.date.today()
    return (hoy.month == 12) or (hoy.month == 1 and hoy.day <= 6)


NAVIDAD = es_navidad()

COPO = ('<svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round">'
        '<path d="M12 2v20M3.3 7l17.4 10M3.3 17L20.7 7M9 4l3 2 3-2M9 20l3-2 3 2M4 10.5l1-3.4-3.4-1M20 13.5l-1 3.4 3.4 1M4 13.5l1 3.4-3.4 1M20 10.5l-1-3.4 3.4-1"/></svg>')

CHIP = f'<span class="nav-chip">{COPO}Edición de Navidad</span>'

CSS = """
/* ===== Edicion de Navidad ===== */
#ag-nieve {position: fixed; inset: 0; pointer-events: none; z-index: -1;}
/* el fondo pasa al html para que la nieve quede entre el fondo y el contenido */
html {background:
    radial-gradient(ellipse at top, rgba(255,214,140,0.18), transparent 60%),
    repeating-conic-gradient(rgba(255,255,255,0.035) 0% 25%, transparent 0% 50%) 0 0 / 120px 120px,
    linear-gradient(160deg, #1d2b24 0%, #2f2418 55%, #120d08 100%) !important; background-attachment: fixed !important;}
body {background: transparent !important;}
#splash #ag-nieve-splash {position: absolute; inset: 0; pointer-events: none;}
#splash .navidad {color: #ff6b6b; font-weight: 900; letter-spacing: 3px; text-transform: uppercase; font-size: 1.05em;
  text-shadow: 0 0 12px rgba(255,80,80,.6); animation: aparecer 1.1s ease .3s both;}
.nav-chip {display: inline-flex; align-items: center; gap: 6px; padding: 6px 14px; border-radius: 30px; font-size: 13px; font-weight: 800;
  color: #fff; background: linear-gradient(135deg, #c62828, #8e1b1b); border: 1px solid rgba(255,255,255,.35);
  box-shadow: 0 4px 14px rgba(198,40,40,.45); margin-top: 14px; animation: ini-sube .8s cubic-bezier(.2,.8,.25,1) .1s both;}
.nav-chip svg {color: #fff;}
.hero-chips span:nth-child(2n) svg {color: #7bd88f;}
/* guirnalda de luces sobre el formulario y el tablero */
.guirnalda {position: relative; height: 18px; margin: -6px 0 6px; pointer-events: none; overflow: hidden;}
.guirnalda::before {content: ""; position: absolute; left: 0; right: 0; top: 2px; height: 8px;
  border-top: 2px solid rgba(40,70,40,.9); border-radius: 50%;}
.guirnalda i {position: absolute; top: 6px; width: 8px; height: 11px; border-radius: 50% 50% 45% 45%;
  box-shadow: 0 0 8px currentColor, 0 0 2px currentColor; background: currentColor; animation: luz 1.6s ease-in-out infinite;}
@keyframes luz {0%, 100% {opacity: 1; filter: brightness(1.2);} 50% {opacity: .35; filter: brightness(.7);}}
#input-container .card-header {position: relative;}
"""

JS = r"""
(function () {
  // copos de nieve en un canvas (no bloquea clics)
  function nieve(lienzo, cantidad, grande) {
    const ctx = lienzo.getContext('2d'); let copos = [], w = 0, h = 0, vivo = true;
    function medir() {
      const dpr = Math.min(2, window.devicePixelRatio || 1);
      w = lienzo.clientWidth; h = lienzo.clientHeight;
      lienzo.width = w * dpr; lienzo.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    }
    function nuevo(arriba) {
      const r = (grande ? 1.4 : 1) * (Math.random() * 2.6 + 0.8);
      return { x: Math.random() * w, y: arriba ? -10 - Math.random() * h * 0.3 : Math.random() * h, r,
               v: 0.35 + r * 0.32, f: Math.random() * Math.PI * 2, a: 0.45 + Math.random() * 0.5 };
    }
    medir(); for (let i = 0; i < cantidad; i++) copos.push(nuevo(false));
    window.addEventListener('resize', medir);
    let antes = performance.now();
    function cuadro(t) {
      if (!vivo || !lienzo.isConnected) return;
      const dt = Math.min(50, t - antes) / 16.7; antes = t;
      ctx.clearRect(0, 0, w, h);
      for (const c of copos) {
        c.f += 0.012 * dt; c.y += c.v * dt; c.x += Math.sin(c.f) * 0.45 * dt;
        if (c.y > h + 8) Object.assign(c, nuevo(true));
        ctx.beginPath(); ctx.fillStyle = 'rgba(255,255,255,' + c.a + ')';
        ctx.shadowColor = 'rgba(255,255,255,.8)'; ctx.shadowBlur = c.r * 2;
        ctx.arc(c.x, c.y, c.r, 0, Math.PI * 2); ctx.fill();
      }
      requestAnimationFrame(cuadro);
    }
    requestAnimationFrame(cuadro);
  }
  function lienzo(id, padre) {
    const c = document.createElement('canvas'); c.id = id; c.style.width = '100%'; c.style.height = '100%';
    padre.appendChild(c); return c;
  }
  function guirnaldas() {
    const colores = ['#ff3b3b', '#ffd23f', '#3ddc84', '#3fa7ff', '#ff7ad9'];
    const sitios = [document.querySelector('#input-container .card-header'),
                    document.querySelector('#output-container:has(#pywebio-scope-board) h1')];
    sitios.forEach(s => {
      if (!s || s.nextElementSibling && s.nextElementSibling.classList.contains('guirnalda')) return;
      const g = document.createElement('div'); g.className = 'guirnalda';
      const n = 14;
      for (let i = 0; i < n; i++) {
        const b = document.createElement('i');
        b.style.left = (3 + i * (94 / (n - 1))) + '%';
        b.style.color = colores[i % colores.length];
        b.style.animationDelay = (i % 3) * 0.5 + 's';
        g.appendChild(b);
      }
      s.insertAdjacentElement('afterend', g);
    });
  }
  function iniciar() {
    if (!document.getElementById('ag-nieve')) {
      const fondo = document.createElement('div'); fondo.id = 'ag-nieve'; document.body.appendChild(fondo);
      const movil = innerWidth < 600;
      nieve(lienzo('ag-nieve-c', fondo), movil ? 45 : 90, false);
    }
    const sp = document.getElementById('splash');
    if (sp && !document.getElementById('ag-nieve-splash')) {
      const c = lienzo('ag-nieve-splash', sp); c.style.position = 'absolute'; c.style.inset = '0';
      nieve(c, innerWidth < 600 ? 120 : 220, true);
    }
    guirnaldas();
  }
  setInterval(iniciar, 400);
  if (document.readyState !== 'loading') iniciar(); else document.addEventListener('DOMContentLoaded', iniciar);
})();
"""
