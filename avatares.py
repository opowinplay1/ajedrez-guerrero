"""Avatares de los bots: una pieza dentro de un medallon con un aura que crece con el nivel."""

# (hasta_nivel, nombre, pieza, color del aura, frase)
TIERS = [
    (300, "Recluta", "Pawn", "#a7b0b5", "Recién llegado al tablero. Aún confunde el empuje con el arrastre."),
    (600, "Escudero", "Knight", "#5fd38a", "Salta con entusiasmo, pero deja piezas colgando."),
    (900, "Monje", "Bishop", "#4aa8ff", "Juega tranquilo por las diagonales. Ya ve algunas tácticas."),
    (1200, "Centinela", "Rook", "#a66bff", "Sólido y difícil de romper. Castiga los errores claros."),
    (1500, "Reina Sombra", "Queen", "#ff4fa3", "Ataca desde todas partes y maneja bien a sus Guerreros."),
    (1900, "Rey de Hierro", "King", "#ff8a2a", "Calcula profundo. Cada maniobra del Guerrero tiene un plan."),
    (9999, "Guerrero", "Guerrero", "#ffd34d", "Sólo jugadas brillantes. Siempre su mejor movimiento."),
]


def _num(nivel: str) -> int:
    return 2000 if nivel == "Guerrero" else int(nivel)


def tier(nivel: str):
    n = _num(nivel)
    for t in TIERS:
        if n <= t[0]:
            return t
    return TIERS[-1]


def fuerza(nivel: str) -> float:
    """0.05 (100) .. 1.0 (2000 / Guerrero)"""
    return round(min(1.0, max(0.05, _num(nivel) / 2000)), 3)


def nombre_bot(nivel: str) -> str:
    return tier(nivel)[1]


def avatar(nivel: str, piece_urls: dict, tam: int = 64) -> str:
    _, nombre, pieza, color, _ = tier(nivel)
    f = fuerza(nivel)
    img = piece_urls[pieza][0].strip("'")
    clases = "bav"
    if f >= 0.8:
        clases += " fuego"
    if f >= 1.0:
        clases += " max"
    chispas = "".join(f'<i style="--i:{i}"></i>' for i in range(6)) if f >= 0.8 else ""
    return (f'<div class="{clases}" style="--c:{color};--f:{f};--s:{tam}px">'
            f'<div class="bav-aura"></div><div class="bav-anillo"></div>'
            f'<div class="bav-chispas">{chispas}</div>'
            f'<div class="bav-disco"><img src="{img}" alt="{nombre}"></div></div>')


def tarjeta(nivel: str, piece_urls: dict) -> str:
    _, nombre, _, color, frase = tier(nivel)
    etiqueta = "2000 · máximo" if nivel == "Guerrero" else nivel
    return (f'<div class="bav-tarjeta" style="--c:{color}">{avatar(nivel, piece_urls, 72)}'
            f'<div class="bav-texto"><b>{nombre}</b><span class="bav-elo">Elo {etiqueta}</span>'
            f'<span class="bav-frase">{frase}</span></div></div>')


def plantillas(niveles, piece_urls) -> str:
    """HTML oculto que el selector de bots usa en el navegador."""
    partes = []
    for n in niveles:
        partes.append(f'<div data-nivel="{n}"><div class="mini">{avatar(n, piece_urls, 44)}</div>'
                      f'<div class="grande">{tarjeta(n, piece_urls)}</div></div>')
    return '<div id="bav-plantillas" hidden>' + "".join(partes) + "</div>"


CSS = """
/* Avatares de bots */
.bav {position:relative; width:var(--s); height:var(--s); flex:none; isolation:isolate;}
.bav-aura {position:absolute; inset:calc(var(--s) * -0.32 * var(--f)); border-radius:50%; z-index:-1;
  background:radial-gradient(circle, var(--c) 0%, transparent 66%); opacity:calc(.25 + .6 * var(--f));
  filter:blur(calc(2px + 7px * var(--f))); animation:bav-pulso calc(3.2s - 1.8s * var(--f)) ease-in-out infinite;}
.bav-anillo {position:absolute; inset:-3px; border-radius:50%; opacity:calc(var(--f) * 1.1);
  background:conic-gradient(from 0deg, transparent, var(--c), transparent 35%, var(--c), transparent 70%, var(--c), transparent);
  -webkit-mask:radial-gradient(circle, transparent 62%, #000 64%); mask:radial-gradient(circle, transparent 62%, #000 64%);
  animation:bav-gira calc(7s - 5s * var(--f)) linear infinite;}
.bav-disco {position:absolute; inset:0; border-radius:50%; display:flex; align-items:center; justify-content:center;
  background:radial-gradient(circle at 35% 30%, #54402c, #160f09 75%); border:2px solid var(--c);
  box-shadow:0 0 calc(3px + 20px * var(--f)) var(--c), inset 0 0 calc(4px + 14px * var(--f)) rgba(0,0,0,.6);}
.bav-disco img {width:70%; height:70%; filter:drop-shadow(0 0 calc(1px + 6px * var(--f)) var(--c));}
.bav.max .bav-disco {background:radial-gradient(circle at 35% 30%, #6b4f1d, #1d1405 75%);}
.bav.max .bav-disco img {animation:bav-latido 1.6s ease-in-out infinite;}
.bav-chispas {position:absolute; inset:0; pointer-events:none;}
.bav-chispas i {position:absolute; bottom:15%; left:calc(18% + var(--i) * 12%); width:calc(var(--s) * .07); height:calc(var(--s) * .07);
  border-radius:50%; background:var(--c); box-shadow:0 0 6px var(--c); opacity:0;
  animation:bav-sube 1.8s ease-in infinite; animation-delay:calc(var(--i) * .3s);}
@keyframes bav-pulso {50% {transform:scale(1.12); opacity:calc(.35 + .65 * var(--f));}}
@keyframes bav-gira {to {transform:rotate(360deg);}}
@keyframes bav-latido {50% {transform:scale(1.08);}}
@keyframes bav-sube {0% {opacity:0; transform:translateY(0) scale(1);} 20% {opacity:1;}
  100% {opacity:0; transform:translateY(calc(var(--s) * -1.1)) scale(.3);}}

.bav-picker {display:grid; grid-template-columns:repeat(auto-fill, minmax(58px, 1fr)); gap:10px 6px; margin:10px 0 4px;
  padding:14px 8px 8px; border-radius:14px; background:#1d1610;}
.bav-op {display:flex; flex-direction:column; align-items:center; gap:7px; cursor:pointer; padding:6px 0 4px; border-radius:10px;
  color:#d9c39a; font-size:12px; font-weight:800; border:1px solid transparent; transition:background .15s;}
.bav-op:hover {background:rgba(255,255,255,.06);}
.bav-op.activo {background:rgba(240,194,123,.16); border-color:rgba(240,194,123,.6); color:#fff3d6;}
.bav-tarjeta {display:flex; align-items:center; gap:18px; padding:16px 16px 16px 20px; border-radius:14px; margin-top:4px;
  background:linear-gradient(135deg, #2b2118, #16100b); border:1px solid var(--c); color:#f6e7c8;}
.bav-texto {display:flex; flex-direction:column; gap:2px; min-width:0;}
.bav-texto b {font-size:18px; color:var(--c);}
.bav-elo {font-size:13px; font-weight:700; color:#f0c27b;}
.bav-frase {font-size:13px; color:#d9c39a; line-height:1.3;}
#input-container select[name="nivel"].bav-oculto {display:none;}
.bot-info .bav {margin:6px 8px 6px 4px;}
.ag-reloj-nombre .bav {margin-right:4px;}
"""
