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
    t = tier(nivel)
    _, nombre, pieza, color, _ = t
    nt = TIERS.index(t)                      # 0 (Recluta) .. 6 (Guerrero)
    f = fuerza(nivel)
    img = piece_urls[pieza][0].strip("'")
    capas = ['<div class="bav-aura"></div>']
    if nt >= 6:
        capas.append('<div class="bav-rayos"></div>')
    if nt >= 4:
        capas.append('<div class="bav-llama"></div><div class="bav-llama b"></div>')
    if nt >= 1:
        capas.append('<div class="bav-anillo"></div>')
    if nt >= 3:
        capas.append('<div class="bav-anillo2"></div>')
    if nt >= 2:
        n_orb = 2 if nt < 4 else 3
        capas.append('<div class="bav-orbita">' + "".join(f'<i style="--i:{i};--n:{n_orb}"></i>' for i in range(n_orb)) + '</div>')
    if nt >= 5:
        capas.append('<div class="bav-chispas">' + "".join(
            f'<i style="--i:{i};--x:{(i * 37) % 70 + 15}%;--d:{1.4 + (i % 3) * .35}s;--w:{(i % 2) * 2 - 1}"></i>'
            for i in range(9)) + '</div>')
    brillo = '<span class="bav-brillo"></span>' if nt >= 3 else ""
    return (f'<div class="bav t{nt}" style="--c:{color};--f:{f};--s:{tam}px">' + "".join(capas) +
            f'<div class="bav-disco"><img src="{img}" alt="{nombre}">{brillo}</div></div>')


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
/* Avatares de bots: capas de aura que se suman con el nivel */
.bav {position:relative; width:var(--s); height:var(--s); flex:none; isolation:isolate;}
.bav > div, .bav-disco {position:absolute; border-radius:50%; pointer-events:none;}
/* 1. resplandor que respira */
.bav-aura {inset:calc(var(--s) * (-.12 - .3 * var(--f))); z-index:-3;
  background:radial-gradient(circle, color-mix(in srgb, var(--c) 85%, white) 0%, var(--c) 22%, transparent 68%);
  opacity:calc(.22 + .6 * var(--f)); filter:blur(calc(3px + 6px * var(--f)));
  animation:bav-respira calc(3.4s - 1.6s * var(--f)) ease-in-out infinite; will-change:transform, opacity;}
/* 2. llamas: dos gradientes conicos desenfocados girando en sentidos opuestos */
.bav-llama {inset:calc(var(--s) * -.3); z-index:-2;
  background:conic-gradient(from 0deg, transparent 0 6%, var(--c) 10%, transparent 17%, transparent 26%,
    color-mix(in srgb, var(--c) 70%, white) 31%, transparent 38%, transparent 50%, var(--c) 56%, transparent 63%,
    transparent 74%, var(--c) 80%, transparent 88%);
  -webkit-mask:radial-gradient(circle, transparent 38%, #000 46%, transparent 70%); mask:radial-gradient(circle, transparent 38%, #000 46%, transparent 70%);
  filter:blur(calc(var(--s) * .05)); opacity:.85; animation:bav-gira 3.2s linear infinite, bav-flama .9s ease-in-out infinite alternate;}
.bav-llama.b {animation:bav-gira-r 4.6s linear infinite, bav-flama 1.3s ease-in-out infinite alternate-reverse; opacity:.6;}
/* 3. rayos de luz (solo el maximo) */
.bav-rayos {inset:calc(var(--s) * -.55); z-index:-4;
  background:repeating-conic-gradient(from 0deg, color-mix(in srgb, var(--c) 80%, white) 0 3deg, transparent 3deg 18deg);
  -webkit-mask:radial-gradient(circle, #000 20%, transparent 68%); mask:radial-gradient(circle, #000 20%, transparent 68%);
  opacity:.55; animation:bav-gira 14s linear infinite, bav-respira 2.4s ease-in-out infinite;}
/* 4. anillos de energia */
.bav-anillo {inset:calc(var(--s) * -.06);
  background:conic-gradient(from 0deg, transparent 0 15%, var(--c) 30%, color-mix(in srgb, var(--c) 40%, white) 33%, transparent 48%,
    transparent 65%, var(--c) 80%, color-mix(in srgb, var(--c) 40%, white) 83%, transparent 98%);
  -webkit-mask:radial-gradient(circle, transparent 64%, #000 67%, #000 70%, transparent 73%);
  mask:radial-gradient(circle, transparent 64%, #000 67%, #000 70%, transparent 73%);
  opacity:calc(.45 + .55 * var(--f)); animation:bav-gira calc(6s - 4s * var(--f)) linear infinite;
  filter:drop-shadow(0 0 3px var(--c));}
.bav-anillo2 {inset:calc(var(--s) * -.14);
  background:repeating-conic-gradient(var(--c) 0 4deg, transparent 4deg 14deg);
  -webkit-mask:radial-gradient(circle, transparent 66%, #000 68%, #000 69.5%, transparent 71.5%);
  mask:radial-gradient(circle, transparent 66%, #000 68%, #000 69.5%, transparent 71.5%);
  opacity:.7; animation:bav-gira-r calc(10s - 5s * var(--f)) linear infinite;}
/* 5. esferas en orbita */
.bav-orbita {inset:calc(var(--s) * -.1); animation:bav-gira calc(5s - 2.4s * var(--f)) linear infinite;}
.bav-orbita i {position:absolute; left:50%; top:50%; width:calc(var(--s) * .09); height:calc(var(--s) * .09); margin:calc(var(--s) * -.045);
  border-radius:50%; background:radial-gradient(circle, #fff 0 25%, var(--c) 60%); box-shadow:0 0 8px var(--c), 0 0 2px #fff;
  transform:rotate(calc(360deg / var(--n) * var(--i))) translateY(calc(var(--s) * -.6));}
/* 6. brasas que suben */
.bav-chispas {inset:calc(var(--s) * -.2); overflow:visible;}
.bav-chispas i {position:absolute; left:var(--x); bottom:20%; width:calc(var(--s) * .06); height:calc(var(--s) * .06); border-radius:50%;
  background:radial-gradient(circle, #fff 0 20%, var(--c) 70%); box-shadow:0 0 6px var(--c); opacity:0;
  animation:bav-brasa var(--d) cubic-bezier(.3,.6,.5,1) infinite; animation-delay:calc(var(--i) * -.37s);}
/* 7. medallon con la pieza */
.bav-disco {inset:0; display:flex; align-items:center; justify-content:center; overflow:hidden;
  background:radial-gradient(circle at 35% 28%, color-mix(in srgb, var(--c) 18%, #5a4430), #140d08 72%);
  border:calc(1.5px + 1.5px * var(--f)) solid var(--c);
  box-shadow:0 0 calc(2px + 16px * var(--f)) var(--c), inset 0 0 calc(4px + 12px * var(--f)) color-mix(in srgb, var(--c) 45%, transparent),
    inset 0 -6px 12px rgba(0,0,0,.55);}
.bav-disco img {width:68%; height:68%; position:relative; z-index:1;
  filter:drop-shadow(0 0 calc(1px + 5px * var(--f)) var(--c)) drop-shadow(0 2px 2px rgba(0,0,0,.5));
  animation:bav-flota calc(4s - 1.5s * var(--f)) ease-in-out infinite;}
.bav-brillo {position:absolute; inset:-20%; z-index:2;
  background:linear-gradient(115deg, transparent 40%, rgba(255,255,255,.55) 50%, transparent 60%);
  transform:translateX(-120%); animation:bav-destello calc(5s - 2.5s * var(--f)) ease-in-out infinite;}
.bav.t6 .bav-disco {background:radial-gradient(circle at 35% 28%, #8a6a22, #241704 72%);}
.bav.t6 .bav-disco img {animation:bav-flota 2.4s ease-in-out infinite, bav-latido 1.6s ease-in-out infinite;}

@keyframes bav-respira {0%,100% {transform:scale(.94); opacity:calc(.2 + .55 * var(--f));} 50% {transform:scale(1.1); opacity:calc(.35 + .65 * var(--f));}}
@keyframes bav-gira {to {transform:rotate(360deg);}}
@keyframes bav-gira-r {to {transform:rotate(-360deg);}}
@keyframes bav-flama {from {scale:.96;} to {scale:1.08;}}
@keyframes bav-flota {0%,100% {transform:translateY(2%);} 50% {transform:translateY(-4%);}}
@keyframes bav-latido {0%,100% {scale:1;} 50% {scale:1.07;}}
@keyframes bav-destello {0%,55% {transform:translateX(-120%);} 85%,100% {transform:translateX(120%);}}
@keyframes bav-brasa {0% {opacity:0; transform:translate(0,0) scale(1);} 15% {opacity:1;}
  60% {transform:translate(calc(var(--w) * var(--s) * .12), calc(var(--s) * -.7)) scale(.7);}
  100% {opacity:0; transform:translate(calc(var(--w) * var(--s) * -.05), calc(var(--s) * -1.2)) scale(.2);}}
@media (prefers-reduced-motion: reduce) {.bav *, .bav {animation:none !important;}}

/* Selector de rival */
.bav-picker {display:grid; grid-template-columns:repeat(auto-fill, minmax(60px, 1fr)); gap:14px 6px; margin:10px 0 6px;
  padding:18px 8px 10px; border-radius:16px; background:radial-gradient(ellipse at top, #2c2117, #140e09 80%);
  box-shadow:inset 0 1px 0 rgba(255,255,255,.05), 0 6px 18px rgba(0,0,0,.25);}
.bav-op {display:flex; flex-direction:column; align-items:center; gap:9px; cursor:pointer; padding:8px 0 5px; border-radius:12px;
  color:#cdb58c; font-size:12px; font-weight:800; letter-spacing:.3px; border:1px solid transparent;
  transition:transform .18s cubic-bezier(.3,.7,.4,1.4), background .18s, color .18s;}
.bav-op:hover {transform:translateY(-3px); background:rgba(255,255,255,.05); color:#fff3d6;}
.bav-op:active {transform:scale(.94);}
.bav-op.activo {background:linear-gradient(180deg, rgba(240,194,123,.22), rgba(240,194,123,.06)); border-color:rgba(240,194,123,.7);
  color:#fff3d6; box-shadow:0 0 0 3px rgba(240,194,123,.12);}
.bav-op.activo .bav {animation:bav-elegido .45s cubic-bezier(.3,.7,.4,1.5);}
@keyframes bav-elegido {0% {transform:scale(.8);} 100% {transform:scale(1);}}
.bav-tarjeta {position:relative; overflow:hidden; display:flex; align-items:center; gap:22px; padding:18px 16px 18px 24px; border-radius:16px; margin-top:4px;
  background:radial-gradient(circle at 15% 50%, color-mix(in srgb, var(--c) 22%, transparent), transparent 55%), linear-gradient(135deg, #2b2118, #120c07);
  border:1px solid color-mix(in srgb, var(--c) 70%, transparent); color:#f6e7c8; box-shadow:0 10px 26px rgba(0,0,0,.3);}
.bav-tarjeta.entra {animation:bav-tarjeta .4s cubic-bezier(.25,.85,.3,1);}
.bav-tarjeta.entra .bav-texto > * {animation:bav-texto .45s cubic-bezier(.25,.85,.3,1) both;}
.bav-tarjeta.entra .bav-texto > *:nth-child(2) {animation-delay:.05s;} .bav-tarjeta.entra .bav-texto > *:nth-child(3) {animation-delay:.1s;}
@keyframes bav-tarjeta {from {opacity:.3; transform:translateY(6px) scale(.98);}}
@keyframes bav-texto {from {opacity:0; transform:translateX(10px);}}
.bav-texto {display:flex; flex-direction:column; gap:3px; min-width:0;}
.bav-texto b {font-size:19px; color:var(--c); text-shadow:0 0 12px color-mix(in srgb, var(--c) 50%, transparent);}
.bav-elo {font-size:13px; font-weight:800; color:#f0c27b;}
.bav-frase {font-size:13px; color:#d9c39a; line-height:1.35;}
#input-container select[name="nivel"].bav-oculto {display:none;}
.bot-info .bav {margin:8px 10px 8px 6px;}
.ag-reloj-nombre .bav {margin:0 6px 0 2px;}
"""
