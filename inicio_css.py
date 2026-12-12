"""Estilos de la pantalla de inicio (tema oscuro con dorado)."""

CSS = """
/* los avisos flotantes nunca tapan clics (antes bloqueaban la fila de arriba del tablero) */
.toastify {pointer-events: none !important;}

/* ===== Tablero grande y adaptable ===== */
:root {--sq: min(72px, calc((100vw - 26px) / 8));}
html, body {overflow-x: clip;}
#pywebio-scope-board table {margin: 0 auto !important; border-collapse: collapse; border-radius: 6px; overflow: hidden;
  box-shadow: 0 10px 28px rgba(0,0,0,.45); display: table !important; width: auto !important;}
#pywebio-scope-board table tr, #pywebio-scope-board table td {border: 0 !important; padding: 0 !important; background: transparent;}
#pywebio-scope-board table tr:nth-child(2n) {background: transparent !important;}
#pywebio-scope-board thead, #pywebio-scope-board tr:has(> th) {display: none !important;}
#pywebio-scope-board td > div[id^="pywebio-scope-"]::before, #pywebio-scope-board td > div[id^="pywebio-scope-"]::after {
  position: absolute; z-index: 1; pointer-events: none; font: 800 calc(var(--sq) * .22)/1 system-ui, sans-serif;}
#pywebio-scope-board td > div[id^="pywebio-scope-"]::before {content: var(--rk, ""); top: 3%; left: 5%;}
#pywebio-scope-board td > div[id^="pywebio-scope-"]::after {content: var(--fl, ""); bottom: 3%; right: 6%;}
#pywebio-scope-board td > div[style*="#f0d9b5"]::before, #pywebio-scope-board td > div[style*="#f0d9b5"]::after {color: #b58863;}
#pywebio-scope-board td > div[style*="#b58863"]::before, #pywebio-scope-board td > div[style*="#b58863"]::after {color: #f0d9b5;}
.ag-reloj {max-width: calc(var(--sq) * 8) !important;}
/* la pagina se puede desplazar con el dedo desde cualquier punto, tambien sobre el tablero y sus piezas */
#pywebio-scope-board, #pywebio-scope-board *, #pywebio-scope-board td > div.ag-mov, #pywebio-scope-board td > div.ag-mov button {
  touch-action: pan-y pinch-zoom !important;}
@media (max-width: 600px) {
  .container {padding-left: 4px !important; padding-right: 4px !important; max-width: 100% !important;}
  #output-container:has(#pywebio-scope-board) {padding: 10px 5px 8px !important; margin-top: 6px !important; border-radius: 12px !important;}
  #output-container:has(#pywebio-scope-board) h1 {font-size: 1.35em !important; margin: 2px 0 8px !important; padding-bottom: 6px !important;}
  .bot-info {margin: 2px 0 6px !important; padding: 4px 6px !important; font-size: .9em;}
  .ag-reloj {margin: 5px auto !important; padding: 4px 6px 4px 10px !important;}
  .ag-reloj-t {font-size: 20px !important; padding: 6px 10px !important; min-width: 88px !important;}
  #pywebio-scope-acciones .btn, .btn-sonido {padding: 9px 12px !important; font-size: .92em;}
}

/* casilla bajo la pieza que se arrastra */
.ag-sobre {box-shadow: inset 0 0 0 4px rgba(255,255,255,.85), inset 0 0 0 999px rgba(255,255,255,.12) !important;}
#pywebio-scope-board td > div[id^="pywebio-scope-"] > div, #pywebio-scope-board button {transition: transform .12s ease;}

/* ===== Inicio de calidad ===== */
/* el panel del formulario siempre en el flujo normal de la pagina (nunca fijo abajo) */
#input-container.fixed {position:static !important; height:auto !important; padding:0 !important; box-shadow:none !important; margin-bottom:40px !important;}
#end-space {display:none !important;}
html {background:#120d08;}
body {background-attachment:fixed !important;}
body:has(#pywebio-scope-inicio)::before {
  content:""; position:fixed; inset:-20%; z-index:-1; pointer-events:none;
  background:
    radial-gradient(40% 35% at 20% 15%, rgba(255,196,110,.20), transparent 70%),
    radial-gradient(35% 30% at 85% 30%, rgba(90,170,140,.14), transparent 70%),
    radial-gradient(45% 40% at 50% 95%, rgba(255,140,60,.12), transparent 70%);
  animation: ini-luces 18s ease-in-out infinite alternate;}
@keyframes ini-luces {to {transform: translate(3%, -2%) rotate(4deg) scale(1.05);}}

.hero {text-align:center; margin:26px 0 18px; animation:none;}
.hero > * {animation: ini-sube .8s cubic-bezier(.2,.8,.25,1) both;}
.hero > *:nth-child(2) {animation-delay:.08s;} .hero > *:nth-child(3) {animation-delay:.16s;}
.hero > *:nth-child(4) {animation-delay:.24s;} .hero > *:nth-child(5) {animation-delay:.32s;}
@keyframes ini-sube {from {opacity:0; transform:translateY(16px) scale(.98);}}
.hero-emblema {display:flex; justify-content:center; margin:18px auto 22px;}
.hero-titulo {font-size:clamp(2em, 9vw, 3.1em); font-weight:900; letter-spacing:3px; text-transform:uppercase; line-height:1.05;
  background:linear-gradient(100deg, #f6e7c8 0%, #ffd77a 30%, #fff6dc 45%, #e9b45a 60%, #f6e7c8 100%);
  background-size:250% 100%; -webkit-background-clip:text; background-clip:text; color:transparent;
  filter:drop-shadow(0 4px 14px rgba(0,0,0,.6)); animation: ini-sube .8s both, ini-oro 6s linear infinite;}
.hero-titulo span:last-child {display:inline-block;}
@keyframes ini-oro {to {background-position:-250% 0;}}
.hero-sub {color:#e3cfa6; font-size:1em; margin:8px auto 0; max-width:420px; padding:0 12px; line-height:1.4;}
.hero-chips {display:flex; flex-wrap:wrap; justify-content:center; gap:8px; margin:16px 10px 4px;}
.hero-chips span {display:inline-flex; align-items:center; gap:6px; padding:6px 12px; border-radius:30px; font-size:13px; font-weight:700;
  color:#f6e7c8; background:rgba(255,255,255,.06); border:1px solid rgba(240,194,123,.28); backdrop-filter:blur(4px);}
.hero-chips svg {width:15px; height:15px; color:#f0c27b;}
.hero .ag-online {margin-top:12px;}

/* tarjeta del formulario: vidrio oscuro con borde dorado */
#input-container .card {background:linear-gradient(180deg, rgba(43,33,24,.92), rgba(22,16,11,.94)) !important;
  border:1px solid rgba(240,194,123,.35) !important; backdrop-filter:blur(10px);
  box-shadow:0 30px 70px rgba(0,0,0,.55), inset 0 1px 0 rgba(255,255,255,.06) !important;
  animation: ini-sube .9s cubic-bezier(.2,.8,.25,1) .35s both;}
#input-container .card-header {background:linear-gradient(90deg, transparent, rgba(240,194,123,.18), transparent) !important;
  color:#ffd98f !important; letter-spacing:4px !important; font-size:.95em !important; border-bottom:1px solid rgba(240,194,123,.25) !important;}
#input-container .card-body {padding:20px 18px 10px !important;}
#input-container .form-group > label, #input-container .form-group > .col-form-label {color:#c9a66b !important; font-size:.78em !important; letter-spacing:2px !important;}
#input-container .form-text {color:#9c8462 !important;}

/* opciones (modo y color) */
#input-container .form-check-label {background:rgba(255,255,255,.04) !important; border:1.5px solid rgba(240,194,123,.18) !important;
  color:#f3e4c6 !important; border-radius:14px !important; padding:13px 14px !important;
  transition:transform .18s cubic-bezier(.3,.7,.4,1.3), border-color .18s, background .18s, box-shadow .18s !important;}
#input-container .form-check-label:hover {background:rgba(255,255,255,.07) !important; border-color:rgba(240,194,123,.45) !important;
  transform:translateY(-2px) !important; box-shadow:0 8px 20px rgba(0,0,0,.3) !important;}
#input-container .form-check:has(input:checked) .form-check-label {
  background:linear-gradient(135deg, rgba(240,194,123,.22), rgba(240,194,123,.06)) !important; border-color:#f0c27b !important;
  box-shadow:0 0 0 3px rgba(240,194,123,.15), 0 10px 24px rgba(0,0,0,.35) !important;}
#input-container .form-check-label::before {color:#f0c27b !important;}
#input-container .form-check:has(input:checked) .form-check-label::before {color:#ffd98f !important;}
#input-container .form-check-input {accent-color:#f0c27b !important;}
.op-txt {display:flex; flex-direction:column; gap:2px; min-width:0; text-align:left;}
.op-txt b {font-weight:800; font-size:1em;}
.op-txt small {font-weight:500; font-size:.8em; color:#b39c78; line-height:1.25;}
.form-check:has(input:checked) .op-txt small {color:#e3cfa6;}
#input-container .form-check {animation: ini-sube .6s cubic-bezier(.2,.8,.25,1) both;}
#input-container .form-check:nth-child(2) {animation-delay:.45s;} #input-container .form-check:nth-child(3) {animation-delay:.5s;}
#input-container .form-check:nth-child(4) {animation-delay:.55s;} #input-container .form-check:nth-child(1) {animation-delay:.4s;}
.ag-cola-badge {background:rgba(255,255,255,.1); color:#d9c39a;}

/* selector de tiempo */
#input-container select[name="tiempo"].tc-oculto {display:none;}
.tc {display:flex; flex-direction:column; gap:10px; margin:2px 0 4px;}
.tc-grupo {display:grid; grid-template-columns:96px 1fr; align-items:center; gap:8px;}
.tc-cab {display:flex; align-items:center; gap:7px; color:#e3cfa6; font-weight:800; font-size:.88em;}
.tc-cab svg {width:17px; height:17px; color:#f0c27b;}
.tc-chips {display:grid; grid-template-columns:repeat(3, 1fr); gap:6px;}
.tc-chip {border:1.5px solid rgba(240,194,123,.2); background:rgba(255,255,255,.05); color:#f3e4c6; border-radius:10px;
  padding:9px 4px; font-weight:800; font-size:.95em; cursor:pointer; font-variant-numeric:tabular-nums;
  transition:transform .15s cubic-bezier(.3,.7,.4,1.4), background .15s, border-color .15s;}
.tc-chip:hover {transform:translateY(-2px); background:rgba(255,255,255,.09); border-color:rgba(240,194,123,.5);}
.tc-chip.activo {background:linear-gradient(135deg, #f0c27b, #d99a3f); color:#2b1d0e; border-color:#ffd98f;
  box-shadow:0 6px 16px rgba(224,165,76,.35);}

/* boton jugar con destello */
#input-container .btn-primary, #input-container button[name="action"] {position:relative; overflow:hidden; padding:15px !important;
  font-size:1.2em !important; letter-spacing:3px !important; border-radius:14px !important;
  background:linear-gradient(135deg, #ffd98f, #f0b45a 45%, #d98e2f) !important; color:#2b1d0e !important;
  box-shadow:0 10px 26px rgba(224,150,60,.45), inset 0 1px 0 rgba(255,255,255,.5) !important;
  animation: ini-pulso 2.6s ease-in-out infinite;}
#input-container .btn-primary::after {content:""; position:absolute; inset:0; transform:translateX(-120%);
  background:linear-gradient(110deg, transparent 35%, rgba(255,255,255,.65) 50%, transparent 65%); animation: ini-destello 3.2s ease-in-out infinite;}
@keyframes ini-destello {0%, 60% {transform:translateX(-120%);} 100% {transform:translateX(120%);}}
@keyframes ini-pulso {50% {box-shadow:0 12px 34px rgba(240,170,70,.65), inset 0 1px 0 rgba(255,255,255,.5);}}
#input-container button[name="public_games"] {background:rgba(255,255,255,.06) !important; color:#f3e4c6 !important;
  border:1.5px solid rgba(240,194,123,.35) !important;}

/* como se juega */
.cj {max-width:520px; margin:6px auto 30px; padding:0 2px; animation: ini-sube .9s cubic-bezier(.2,.8,.25,1) .6s both;}
.cj-titulo {text-align:center; color:#c9a66b; font-size:.78em; font-weight:800; letter-spacing:3px; text-transform:uppercase; margin-bottom:10px;}
.cj-grid {display:grid; grid-template-columns:repeat(3, 1fr); gap:10px;}
.cj-tarjeta {background:rgba(255,255,255,.04); border:1px solid rgba(240,194,123,.2); border-radius:14px; padding:12px 10px;
  color:#f3e4c6; text-align:center; display:flex; flex-direction:column; align-items:center; gap:8px;}
.cj-tarjeta b {color:#ffd98f; font-size:.95em;}
.cj-tarjeta p {margin:0; font-size:.78em; color:#b39c78; line-height:1.3;}
.cj-guerrero img {width:44px; height:44px; filter:drop-shadow(0 0 8px rgba(255,211,77,.6)); animation: bav-flota 3s ease-in-out infinite;}
.cj-diagrama {display:flex; flex-direction:column; align-items:center; gap:2px;}
.cj-fila {display:flex; border-radius:4px; overflow:hidden; box-shadow:0 2px 6px rgba(0,0,0,.3);}
.cj-c {width:18px; height:18px; background:#f0d9b5; display:flex;} .cj-c.o {background:#b58863;}
.cj-c img {width:100%; height:100%;}
.cj-flecha {color:#f0c27b; font-size:12px; line-height:1; transform:rotate(90deg);}
@media (max-width:420px) {.cj-grid {grid-template-columns:1fr 1fr 1fr; gap:6px;} .cj-tarjeta {padding:10px 6px;} .cj-c {width:15px; height:15px;}
  .tc-grupo {grid-template-columns:82px 1fr;}}
"""
