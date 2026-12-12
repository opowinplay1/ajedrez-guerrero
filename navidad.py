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


def _arbol() -> str:
    """Arbol de Navidad dibujado a mano en SVG: capas de ramas, estrella, esferas que brillan, guirnalda y regalos."""
    esferas = [(100, 78, "#ff3b3b"), (78, 98, "#ffd23f"), (122, 102, "#3fa7ff"), (92, 124, "#ff7ad9"),
               (116, 132, "#ff3b3b"), (68, 146, "#3fa7ff"), (138, 150, "#ffd23f"), (100, 160, "#7bffb0"),
               (58, 178, "#ff7ad9"), (84, 186, "#ffd23f"), (122, 184, "#ff3b3b"), (146, 176, "#3fa7ff"),
               (104, 110, "#ffd23f"), (86, 160, "#ff3b3b")]
    bolas = "".join(
        f'<g class="esfera" style="animation-delay:{(i % 5) * .35:.2f}s"><circle cx="{x}" cy="{y}" r="5.2" fill="{c}"/>'
        f'<circle cx="{x - 1.8}" cy="{y - 1.8}" r="1.6" fill="#fff" opacity=".75"/></g>'
        for i, (x, y, c) in enumerate(esferas))
    luces = "".join(
        f'<circle class="foco" cx="{x}" cy="{y}" r="2.3" fill="{c}" style="animation-delay:{(i % 4) * .3:.1f}s"/>'
        for i, (x, y, c) in enumerate([(70, 116, "#fff3a0"), (84, 113, "#fff3a0"), (98, 110, "#fff3a0"), (112, 108, "#fff3a0"),
                                       (126, 106, "#fff3a0"), (60, 166, "#fff3a0"), (76, 162, "#fff3a0"), (92, 158, "#fff3a0"),
                                       (108, 155, "#fff3a0"), (124, 152, "#fff3a0"), (140, 149, "#fff3a0")]))
    return f'''<svg class="arbol" viewBox="0 0 200 250" xmlns="http://www.w3.org/2000/svg" aria-label="Arbol de Navidad">
<defs>
 <linearGradient id="ramas" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3fae5a"/><stop offset="1" stop-color="#1c6b34"/></linearGradient>
 <linearGradient id="ramas2" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#2f9a4c"/><stop offset="1" stop-color="#14532a"/></linearGradient>
 <radialGradient id="brillo"><stop offset="0" stop-color="#fff6b0"/><stop offset=".45" stop-color="#ffd23f" stop-opacity=".7"/><stop offset="1" stop-color="#ffd23f" stop-opacity="0"/></radialGradient>
</defs>
<ellipse cx="100" cy="232" rx="70" ry="9" fill="#000" opacity=".35"/>
<rect x="90" y="200" width="20" height="28" rx="3" fill="#7a4a24"/><rect x="90" y="200" width="8" height="28" rx="3" fill="#94592b"/>
<path d="M100 120 L170 212 Q100 224 30 212 Z" fill="url(#ramas2)"/>
<path d="M100 120 L170 212 Q135 206 100 214 Q65 206 30 212 Z" fill="url(#ramas)" opacity=".85"/>
<path d="M100 74 L152 160 Q100 172 48 160 Z" fill="url(#ramas2)"/>
<path d="M100 74 L152 160 Q126 154 100 162 Q74 154 48 160 Z" fill="url(#ramas)" opacity=".85"/>
<path d="M100 34 L134 104 Q100 114 66 104 Z" fill="url(#ramas2)"/>
<path d="M100 34 L134 104 Q117 99 100 106 Q83 99 66 104 Z" fill="url(#ramas)" opacity=".85"/>
<path d="M62 120 Q100 104 134 104 M52 172 Q100 150 146 146" fill="none" stroke="#ffd98f" stroke-width="2" stroke-dasharray="3 4" opacity=".9"/>
{luces}
{bolas}
<circle class="halo" cx="100" cy="30" r="26" fill="url(#brillo)"/>
<path class="estrella" d="M100 14 L105 26 L118 27 L108 35 L111 48 L100 41 L89 48 L92 35 L82 27 L95 26 Z" fill="#ffd23f" stroke="#fff3a0" stroke-width="1.5"/>
<g transform="translate(32 206)"><rect width="30" height="24" rx="2" fill="#c62828"/><rect x="12" width="6" height="24" fill="#ffd23f"/><rect y="6" width="30" height="5" fill="#ffd23f"/>
 <path d="M15 6 q-8 -10 -12 -2 q4 4 12 2 q8 -10 12 -2 q-4 4 -12 2" fill="#ffd23f"/></g>
<g transform="translate(140 212)"><rect width="26" height="18" rx="2" fill="#1e88e5"/><rect x="10" width="5" height="18" fill="#fff"/><rect y="6" width="26" height="4" fill="#fff"/></g>
</svg>'''


ARBOL = _arbol()

CSS_ARBOL = """
#splash .escena, .escena {position: relative; width: 230px; height: 250px; display: flex; align-items: flex-end; justify-content: center;
  animation: aparecer .9s ease both;}
.escena .arbol {width: 200px; height: 250px; filter: drop-shadow(0 0 18px rgba(255,210,80,.35)); animation: arbol-mece 4s ease-in-out infinite;
  transform-origin: 50% 95%;}
.escena .pieza-junto {position: absolute; right: -6px; bottom: 4px; width: 78px !important; height: 78px !important;
  filter: drop-shadow(0 0 14px rgba(255,205,120,.85)); animation: flotar 2.2s ease-in-out infinite;}
.arbol .estrella {transform-origin: 100px 31px; animation: estrella 1.8s ease-in-out infinite;}
.arbol .halo {transform-origin: 100px 30px; animation: halo 1.8s ease-in-out infinite;}
.arbol .esfera {animation: esfera 2s ease-in-out infinite;}
.arbol .foco {animation: foco 1.2s ease-in-out infinite;}
@keyframes arbol-mece {0%, 100% {transform: rotate(-1.2deg);} 50% {transform: rotate(1.2deg);}}
@keyframes estrella {0%, 100% {transform: scale(1) rotate(0);} 50% {transform: scale(1.15) rotate(8deg);}}
@keyframes halo {0%, 100% {opacity: .55; transform: scale(.9);} 50% {opacity: 1; transform: scale(1.2);}}
@keyframes esfera {0%, 100% {filter: brightness(1);} 50% {filter: brightness(1.5) drop-shadow(0 0 4px #fff);}}
@keyframes foco {0%, 100% {opacity: 1;} 50% {opacity: .25;}}
@media (max-height: 640px) {.escena {transform: scale(.8);}}
"""
CSS += CSS_ARBOL
