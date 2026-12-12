import time
from copy import deepcopy
from dataclasses import dataclass, field
from itertools import groupby
from typing import Callable, List, ParamSpec, TypeVar, Optional
from uuid import uuid4

from pywebio import start_server, config
from pywebio.input import input_group, actions, checkbox, radio, select
from pywebio.io_ctrl import Output
from pywebio.output import put_collapse, put_html, put_text, remove, put_table, put_markdown, put_button, use_scope, clear, put_scope, popup, \
    close_popup, toast, put_error, put_buttons
from urllib.parse import urlencode
from pywebio.session import local as session_data, ThreadBasedSession, run_js, register_thread, defer_call, get_current_session
from pywebio_battery import get_query

from chessmaker.chess.base.board import Board
from chessmaker.chess.base.game import Game, AfterTurnChangeEvent, AfterGameEndEvent
from chessmaker.chess.base.move_option import MoveOption
from chessmaker.chess.base.piece import Piece, AfterMoveEvent
from chessmaker.chess.base.player import Player
from chessmaker.chess.base.position import Position
from chessmaker.chess.base.square import Square
import base64
import os
from pathlib import Path

from chessmaker.chess.pieces import King
from guerrero import create_game
from piezas import PIEZAS
from iconos import svg, css_icono
from tablero_js import JS as TABLERO_JS
import threading
from bot import NIVELES, legales_de_tablero, en_jaque, opcion_rapida, desde_chessmaker
import json
from avatares import avatar, plantillas, nombre_bot, CSS as CSS_AVATARES
import revision
from inicio_css import CSS as CSS_INICIO
from navidad import NAVIDAD, ARBOL, CHIP as CHIP_NAVIDAD, CSS as CSS_NAVIDAD, JS as JS_NAVIDAD
from reloj import Reloj, TIEMPOS, VALORES, ETIQUETAS, texto_corto
from chessmaker.events import EventPriority

CSS = """
:root {--sq: min(70px, 10.5vw);}
.espera {text-align:center; font-weight:600; font-size:1.1em; padding:10px; margin:6px 0 10px;
         background:#fff4e5; border:1px solid #f0c27b; border-radius:8px;}
.espera .dots span {display:inline-block; animation: parpadeo 1.4s infinite both; font-size:1.5em; line-height:0.5;}
.espera .dots span:nth-child(2) {animation-delay:.2s;}
.espera .dots span:nth-child(3) {animation-delay:.4s;}
@keyframes parpadeo {0% {opacity:.15;} 20% {opacity:1;} 100% {opacity:.15;}}
/* Fondo general */
body {
  background:
    radial-gradient(ellipse at top, rgba(255,214,140,0.18), transparent 60%),
    repeating-conic-gradient(rgba(255,255,255,0.035) 0% 25%, transparent 0% 50%) 0 0 / 120px 120px,
    linear-gradient(160deg, #1d2b24 0%, #2f2418 55%, #120d08 100%) fixed;
  min-height: 100vh;
}
.container, #output-container {background: transparent;}
.pywebio {background: transparent;}
#output-container > *, #input-container .card {position: relative;}
.markdown-body, .pywebio-scope-ROOT {color: #222;}
#output-container:has(#pywebio-scope-board) {
  background: rgba(255,255,255,0.96); border-radius: 16px; padding: 18px 14px 10px;
  box-shadow: 0 18px 50px rgba(0,0,0,0.45); margin-top: 18px; margin-bottom: 18px;
}
img {background: transparent !important; box-shadow: none !important;}
footer {background: transparent !important;}
#input-container .card {border-radius: 16px; box-shadow: 0 18px 50px rgba(0,0,0,0.45);}
footer {color: rgba(255,255,255,0.5);}
footer a {color: rgba(255,255,255,0.7);}
.bot-info {text-align:center; margin:4px 0 10px; padding:8px; border-radius:8px; background:#eef6ee; border:1px solid #b9dcb9;}


/* Pantalla de inicio */
#input-container, #input-cards, #input-container .container {background: transparent !important; box-shadow: none !important;}
.hero {text-align:center; margin: 22px 0 14px; animation: aparecer .8s ease both;}
.hero-icono {width:86px; height:86px; margin:0 auto 8px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  background: radial-gradient(circle at 35% 30%, #fff8e6, #e9c98b 70%, #b88a3e); box-shadow: 0 0 0 4px rgba(240,194,123,.35), 0 10px 30px rgba(0,0,0,.5);}
.hero-icono img {width:58px; height:58px;}
.hero-titulo {color:#f6e7c8; font-size: clamp(1.7em, 7vw, 2.4em); font-weight:800; letter-spacing:2px; text-transform:uppercase; text-shadow:0 3px 14px rgba(0,0,0,.7);}
.hero-sub {color:#d9c39a; font-size:.95em; margin-top:2px;}
#input-container .card {border:none; overflow:hidden; max-width:520px; margin:0 auto 20px; background:#fffdf8;}
#input-container .card-header {background: linear-gradient(135deg, #2f2418, #4a3622); color:#f6e7c8; font-weight:700;
  letter-spacing:1px; text-align:center; text-transform:uppercase; font-size:1em; padding:14px; border:none;}
#input-container .card-body {padding: 18px 18px 8px;}
#input-container .form-group > label, #input-container .form-group > .col-form-label {font-weight:700; color:#4a3622; font-size:.9em;
  text-transform:uppercase; letter-spacing:1px; margin-bottom:8px;}
#input-container .form-check {padding:0; margin-bottom:8px;}
#input-container .form-check-label {display:flex; align-items:center; gap:10px; width:100%; cursor:pointer; padding:12px 14px;
  border:2px solid #eadfcb; border-radius:12px; background:#fff; font-weight:600; color:#2f2418; transition: all .15s ease;}
#input-container .form-check-label:hover {border-color:#d4a85a; transform: translateY(-1px); box-shadow:0 4px 12px rgba(0,0,0,.08);}
#input-container .form-check-input {position:static; margin:0; accent-color:#b88a3e; width:18px; height:18px;}
#input-container .form-check:has(input:checked) .form-check-label {border-color:#b88a3e; background:linear-gradient(135deg,#fff6e3,#fbe8c2);
  box-shadow:0 4px 14px rgba(184,138,62,.25);}
#input-container .form-check-inline {flex:1; margin-right:8px;}
#input-container .form-check-inline:last-child {margin-right:0;}
#input-container .form-group:has(input[name="color"]) > div:not(.invalid-feedback):not(.valid-feedback) {display:flex;}
#input-container .bootstrap-select .dropdown-toggle {border:2px solid #eadfcb; border-radius:12px; background:#fff; padding:10px 14px; font-weight:600;}
#input-container .form-text {color:#8a7454 !important;}
/* Nivel y color solo cuando se elige el bot */
#input-container form:not(:has(input[name="mode"][idx="3"]:checked)) .form-group:has(select[name="nivel"]),
#input-container form:not(:has(input[name="mode"][idx="3"]:checked)) .form-group:has(input[name="color"]) {display:none;}
#input-container .form-group:has(select[name="nivel"]), #input-container .form-group:has(input[name="color"]) {animation: aparecer .35s ease both;}
#input-container button[name="action"], #input-container .btn-primary {width:100%; padding:13px; font-size:1.15em; font-weight:800; letter-spacing:1px;
  text-transform:uppercase; border:none; border-radius:12px; color:#2f2418; background:linear-gradient(135deg,#f0c27b,#e0a54c);
  box-shadow:0 6px 18px rgba(224,165,76,.45); transition: transform .15s ease, box-shadow .15s ease;}
#input-container .btn-primary:hover {transform: translateY(-2px); box-shadow:0 10px 24px rgba(224,165,76,.55); color:#2f2418;}
#input-container button[name="public_games"] {width:100%; border-radius:12px; font-weight:700;}


/* Botones de la partida y fin */
#pywebio-scope-acciones {display:flex; justify-content:center; margin:12px 0 4px;}
#pywebio-scope-acciones > div {display:flex; gap:10px; flex-wrap:wrap; justify-content:center;}
#pywebio-scope-acciones .btn, .modal .btn {border-radius:12px; padding:10px 18px; font-weight:700; border:none;
  box-shadow:0 4px 12px rgba(0,0,0,.15); transition: transform .15s ease;}
#pywebio-scope-acciones .btn:hover, .modal .btn:hover {transform: translateY(-2px);}
.btn-warning {background:linear-gradient(135deg,#f0c27b,#e0a54c) !important; color:#2f2418 !important;}
.btn-dark {background:linear-gradient(135deg,#3a2a17,#1b140c) !important; color:#f6e7c8 !important;}
.btn-danger {background:linear-gradient(135deg,#d9534f,#b52b27) !important;}
.btn-secondary {background:linear-gradient(135deg,#6c7a89,#4b5663) !important;}
.modal-content {border-radius:18px; border:none; overflow:hidden; box-shadow:0 20px 60px rgba(0,0,0,.5);}
.modal-header {background:linear-gradient(135deg,#2f2418,#4a3622); color:#f6e7c8; border:none;}
.modal-header .close {color:#f6e7c8; opacity:.8;}
.fin {text-align:center; padding:8px 0 16px;}
.fin-icono {font-size:3.2em; animation: aparecer .5s ease both;}
.fin-texto {font-size:1.3em; font-weight:800; color:#2f2418; margin-top:4px;}


/* Pantalla de partida: panel oscuro */
#output-container:has(#pywebio-scope-board) {
  background: linear-gradient(160deg, rgba(62,45,25,.94), rgba(24,18,11,.96)) !important;
  border: 1px solid rgba(240,194,123,.35); box-shadow: 0 24px 60px rgba(0,0,0,.6), inset 0 1px 0 rgba(255,235,200,.08);
}
#output-container:has(#pywebio-scope-board) h1 {color:#f6e7c8; border-bottom-color: rgba(240,194,123,.25); text-shadow: 0 2px 10px rgba(0,0,0,.6);}
#output-container:has(#pywebio-scope-board) h1 img {filter: drop-shadow(0 0 6px rgba(255,205,120,.7));}
#pywebio-scope-board table {background: transparent !important; margin: 0 auto; border-collapse: separate; border-spacing: 0;}
#pywebio-scope-board th, #pywebio-scope-board td {background: transparent !important; border: none !important; color: #e9d5ad; font-weight: 700;}
#pywebio-scope-board table tr:not(:first-child) td:not(:first-child) {box-shadow: none;}
#pywebio-scope-board table {filter: drop-shadow(0 10px 22px rgba(0,0,0,.55));}
#output-container:has(#pywebio-scope-board) .bot-info {background: rgba(240,194,123,.12); border-color: rgba(240,194,123,.4); color:#f6e7c8;}
#output-container:has(#pywebio-scope-board) .espera {background: rgba(240,194,123,.15); border-color: rgba(240,194,123,.5); color:#f6e7c8;}
#output-container:has(#pywebio-scope-board) .card {background: rgba(255,255,255,.05); border: 1px solid rgba(240,194,123,.25); border-radius: 12px; color:#e9d5ad;}
#output-container:has(#pywebio-scope-board) .card-header {background: transparent; border: none; color:#f6e7c8; font-weight:700;}
#output-container:has(#pywebio-scope-board) .card .markdown-body, #output-container:has(#pywebio-scope-board) .card p,
#output-container:has(#pywebio-scope-board) .card li, #output-container:has(#pywebio-scope-board) .card strong {color:#e9d5ad !important;}
#output-container:has(#pywebio-scope-board) .card a {color:#f0c27b;}
#output-container:has(#pywebio-scope-board) .card + .card {margin-top: 8px;}
footer {display: none !important;}
#pywebio-scope-buttons {justify-content:center !important; margin-bottom:8px;}
#pywebio-scope-buttons .btn {border:none; border-radius:12px; padding:10px 18px; font-weight:800; color:#2f2418;
  background:linear-gradient(135deg,#f0c27b,#e0a54c); box-shadow:0 6px 18px rgba(224,165,76,.35);}
#pywebio-scope-board tr, #pywebio-scope-board tbody {background: transparent !important; border: none !important;}
#output-container:has(#pywebio-scope-board) details {background: rgba(255,255,255,.05); border: 1px solid rgba(240,194,123,.25);
  border-radius: 12px; padding: 8px 12px; margin-top: 8px; color:#e9d5ad;}
#output-container:has(#pywebio-scope-board) summary {color:#f6e7c8; font-weight:700; cursor:pointer;}
#output-container:has(#pywebio-scope-board) details p, #output-container:has(#pywebio-scope-board) details li,
#output-container:has(#pywebio-scope-board) details strong, #output-container:has(#pywebio-scope-board) details em {color:#e9d5ad !important;}
#output-container:has(#pywebio-scope-board) details a {color:#f0c27b;}


/* Movilidad: resaltados y arrastre */
#pywebio-scope-board td > div {touch-action: pan-y pinch-zoom; user-select: none; -webkit-user-select: none;}
#pywebio-scope-board button {touch-action: pan-y pinch-zoom; -webkit-tap-highlight-color: transparent;}
#pywebio-scope-board button:focus {box-shadow: none !important; outline: none;}
.ag-ultima {box-shadow: inset 0 0 0 999px rgba(255, 210, 70, .42);}
.ag-sel {box-shadow: inset 0 0 0 999px rgba(110, 190, 80, .5);}
.ag-jaque {background-image: radial-gradient(circle, rgba(255,40,30,.95) 0%, rgba(230,30,20,.55) 40%, transparent 72%) !important;
  animation: ag-jaque-pulso 1.1s ease-in-out infinite;}
@keyframes ag-jaque-pulso {50% {filter: brightness(1.25);}}
.ag-capturada {position:absolute; inset:0; pointer-events:none; background-size:100%; background-repeat:no-repeat; background-position:center;
  animation: ag-comida .35s ease-in forwards;}
@keyframes ag-comida {to {transform: scale(.4) rotate(-12deg); opacity: 0;}}
.ag-pre {box-shadow: inset 0 0 0 999px rgba(214, 72, 58, .5) !important;}
#pywebio-scope-board [id$="-move-option"] button:hover {box-shadow: inset 0 0 0 4px rgba(255,255,255,.55) !important;}


/* Pistas de jugada y movimiento instantaneo */
#pywebio-scope-board td > div[id^="pywebio-scope-"] {position: relative;}
.ag-hint, .ag-optimista {position: absolute; inset: 0; pointer-events: none;}
.ag-punto {background: radial-gradient(circle, rgba(20,15,10,.3) 24%, transparent 25.5%);}
.ag-anillo {background: radial-gradient(circle, transparent 62%, rgba(20,15,10,.32) 63%);}
.ag-hint[data-etq]::after {content: attr(data-etq); position: absolute; bottom: 2px; left: 0; right: 0; text-align: center;
  font-size: 10px; font-weight: 800; color: #2f2418; text-shadow: 0 0 3px #fff, 0 0 3px #fff;}
.ag-optimista {background-size: 100%; background-repeat: no-repeat; background-position: center;}
#pywebio-scope-board button {width: var(--sq); height: var(--sq); padding: 0; border: none; border-radius: 0; display: block;}
#pywebio-scope-acciones {flex-wrap: wrap; gap: 10px;}
.btn-sonido {display:inline-flex; align-items:center; gap:.45em; border:none; border-radius:12px; padding:10px 16px; font-weight:700;
  color:#f6e7c8; background: rgba(255,255,255,.08); border:1px solid rgba(240,194,123,.35); box-shadow:0 4px 12px rgba(0,0,0,.15);}
.btn-sonido.apagado {opacity:.65;}
.btn-sonido:hover {color:#fff;}


/* Relojes */
.ag-reloj {display:flex; justify-content:space-between; align-items:center; margin:8px auto; max-width:calc(var(--sq) * 8 + 30px);
  padding:6px 8px 6px 14px; border-radius:12px; background:rgba(0,0,0,.28); border:1px solid rgba(240,194,123,.18); color:#e9dcc3;}
.ag-reloj-nombre {display:flex; align-items:center; gap:8px; font-weight:700; font-size:15px;}
.ag-reloj-nombre i {width:12px; height:12px; border-radius:50%; display:inline-block; border:1px solid rgba(0,0,0,.4);}
.ag-pieza-w {background:#f4ead7;} .ag-pieza-b {background:#2a211a; border-color:rgba(255,255,255,.35) !important;}
.ag-reloj-t {font: 800 24px/1 ui-monospace, "SF Mono", Menlo, Consolas, monospace; padding:8px 14px; border-radius:9px;
  min-width:104px; text-align:right; background:rgba(255,255,255,.07); color:#bfb19a; letter-spacing:.5px;}
.ag-reloj.activo .ag-reloj-t {background:#f4ead7; color:#1d1712; box-shadow:0 0 0 2px rgba(240,194,123,.55);}
.ag-reloj.activo .ag-reloj-nombre {color:#fff;}
.ag-reloj.poco .ag-reloj-t {background:#c0392b; color:#fff;}
.ag-reloj.activo.poco .ag-reloj-t {animation: ag-latido 1s infinite;}
@keyframes ag-latido {50% {background:#e74c3c;}}


/* Jugadores en linea y conexion */
.ag-cola-sep {margin:0 6px; opacity:.5;}
.ag-cola-ico {width:14px; height:14px; margin-right:4px; display:inline-block;}
.ag-online.cola .ag-cola-n {color:#f0c27b;}
.ag-cola-badge {margin-left:auto; font-size:12px; font-weight:800; padding:2px 9px; border-radius:20px;
  background:#efe3cc; color:#7a5a2c; white-space:nowrap;}
.ag-cola-badge.hay {background:#4cd964; color:#0f3d18;}

#pywebio-scope-ag-sync {display:none !important;}
.ag-online {display:flex; align-items:center; justify-content:center; gap:4px; margin:10px auto 0; font-size:14px; color:#d9c39a;}
h1 + .ag-online, .ag-online {width:fit-content; padding:4px 12px; border-radius:20px; background:rgba(0,0,0,.25);}
.ag-online-punto {width:9px; height:9px; border-radius:50%; background:#7a7a7a; margin-right:5px; display:inline-block;}
.ag-online.hay .ag-online-punto {background:#4cd964; box-shadow:0 0 0 0 rgba(76,217,100,.6); animation: ag-pulso 2s infinite;}
.ag-online b {color:#fff3d6;}
@keyframes ag-pulso {70% {box-shadow:0 0 0 7px rgba(76,217,100,0);} 100% {box-shadow:0 0 0 0 rgba(76,217,100,0);}}
#ag-desconectado {position:fixed; inset:0; z-index:100000; display:none; align-items:center; justify-content:center;
  background:rgba(10,7,4,.78); backdrop-filter: blur(3px);}
#ag-desconectado.ver {display:flex;}
#ag-desconectado .caja {background:#2b2118; border:1px solid rgba(240,194,123,.4); border-radius:16px; padding:24px 22px; max-width:320px;
  text-align:center; color:#f6e7c8; box-shadow:0 20px 50px rgba(0,0,0,.6);}
#ag-desconectado .caja b {display:block; font-size:18px; margin-bottom:8px;}
#ag-desconectado .caja p {color:#d9c39a; font-size:14px; margin:0 0 16px;}
#ag-desconectado button {border:none; border-radius:12px; padding:10px 18px; font-weight:800; color:#2b1d0e;
  background:linear-gradient(135deg,#f0c27b,#e0a44a); cursor:pointer;}


/* Revision de la partida */
.rv {color:#2a2018;}
.rv-cargando {display:flex; flex-direction:column; align-items:center; gap:14px; padding:30px 10px; font-weight:700; color:#5a4430;}
.rv-spin {width:42px; height:42px; border-radius:50%; border:4px solid #eadcc2; border-top-color:#c98a2e; animation:bav-gira 0.9s linear infinite;}
.rv-barra {width:80%; max-width:320px; height:8px; border-radius:8px; background:#eadcc2; overflow:hidden;}
.rv-barra div {height:100%; width:0; background:linear-gradient(90deg,#f0c27b,#c98a2e); transition:width .3s ease;}
.rv-precision {display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-bottom:14px;}
.rv-p {display:flex; flex-direction:column; align-items:center; padding:14px 8px; border-radius:14px; font-weight:700;}
.rv-p.w {background:#f7f1e6; border:1px solid #e4d6bd;} .rv-p.b {background:#2b2118; color:#f6e7c8;}
.rv-p b {font-size:34px; line-height:1.1; font-variant-numeric:tabular-nums;} .rv-p small {opacity:.7; font-weight:600;}
.rv-tabla {width:100%; border-collapse:collapse; margin-bottom:16px; font-size:14px;}
.rv-tabla th {font-size:12px; text-transform:uppercase; letter-spacing:.5px; color:#8a7356; padding:4px; text-align:center;}
.rv-tabla td {padding:5px 4px; border-top:1px solid #efe5d3;}
.rv-tabla td.n {width:22%; text-align:center; font-weight:800; font-size:16px; font-variant-numeric:tabular-nums;}
.rv-tabla td.c {display:flex; align-items:center; gap:10px; font-weight:700;}
.rv-ins {display:inline-flex; align-items:center; justify-content:center; width:24px; height:24px; border-radius:50%; flex:none;
  background:var(--k); color:#fff; font-size:12px; font-weight:900; letter-spacing:-.5px; box-shadow:0 2px 4px rgba(0,0,0,.2);}
.rv-ins.p {width:22px; height:22px; font-size:11px;}
.rv-ins {letter-spacing:-1.5px;}
.rv-lista {display:flex; flex-direction:column; gap:4px; max-height:46vh; overflow:auto; padding-right:4px; margin-bottom:14px;}
.rv-fila {display:grid; grid-template-columns:30px 1fr 1fr; gap:6px; align-items:stretch;}
.rv-num {color:#8a7356; font-weight:800; padding-top:8px; text-align:right;}
.rv-j {display:flex; align-items:flex-start; gap:8px; padding:6px 8px; border-radius:10px; background:#f7f1e6; min-width:0;}
.rv-j div {display:flex; flex-direction:column; min-width:0;}
.rv-j b {font-size:14px;} .rv-j em {font-style:normal; font-size:11px; font-weight:800;}
.rv-j small {font-size:11px; color:#7a6a55;}
.rv-j.brillante {background:#dff4f2;} .rv-j.genial {background:#e3ecf4;} .rv-j.grave {background:#f8e1e0;}
.rv-j.error {background:#fbeedd;} .rv-j.imprecision {background:#fcf4d9;}
.rv-j.vacia {background:transparent;}
.modal .btn-info {background:linear-gradient(135deg,#3fb8b0,#1b8f88); border:none; color:#fff;}
#pywebio-scope-acciones .btn-info {background:linear-gradient(135deg,#3fb8b0,#1b8f88); border:none; color:#fff;}

/* Pantalla de carga */
#splash {
  position: fixed; inset: 0; z-index: 99999; display: flex; flex-direction: column;
  align-items: center; justify-content: center; gap: 18px;
  background:
    radial-gradient(circle at 50% 40%, rgba(255,200,110,0.35), transparent 55%),
    repeating-conic-gradient(rgba(255,255,255,0.06) 0% 25%, transparent 0% 50%) 50% 50% / 90px 90px,
    linear-gradient(160deg, #1b2a22, #3a2a17 60%, #0d0905);
  animation: splash-fuera .7s ease 2.6s forwards;
}
#splash .pieza {
  width: 150px; height: 150px; filter: drop-shadow(0 0 22px rgba(255,205,120,.85));
  animation: flotar 2.2s ease-in-out infinite, aparecer .9s ease both;
}
#splash h1 {
  border: none !important; width: 100%; text-align: center; padding: 0 10px;
  color: #f6e7c8; font-size: clamp(1.6em, 8vw, 2.6em); letter-spacing: 2px; margin: 0; text-transform: uppercase;
  text-shadow: 0 3px 14px rgba(0,0,0,.7); animation: aparecer 1.1s ease .2s both;
}
#splash .sub {color: #d9c39a; letter-spacing: 2px; animation: aparecer 1.1s ease .4s both;}
#splash .barra {width: 220px; height: 6px; border-radius: 6px; background: rgba(255,255,255,.15); overflow: hidden;}
#splash .barra div {height: 100%; width: 0; background: linear-gradient(90deg, #f0c27b, #fff1c9); animation: cargar 2.4s ease forwards;}
@keyframes flotar {0%,100% {transform: translateY(0) rotate(-3deg);} 50% {transform: translateY(-12px) rotate(3deg);}}
@keyframes aparecer {from {opacity: 0; transform: translateY(14px) scale(.96);} to {opacity: 1;}}
@keyframes cargar {to {width: 100%;}}
@keyframes splash-fuera {to {opacity: 0; visibility: hidden; pointer-events: none;}}

.pywebio {padding-top: 0} .markdown-body table {display:table; width:250px; margin:10px auto;}
.markdown-body table th {padding:0;}
.markdown-body p {margin:0;}
.markdown-body table td {font-weight:bold; padding:0; line-height:var(--sq); border: 0}
.markdown-body table tr {border: 0}
td>div {width:var(--sq); height:var(--sq)}.btn-light {background-color:#d3d6da;}
@media (max-width: 435px) {.btn{padding:0.375rem 0.5rem;}}
@media (max-width: 355px) {.btn{padding:0.375rem 0.4rem;}}
div[id="pywebio-scope-board"] .btn {width: var(--sq); height: var(--sq);}
.pywebio {min-height:calc(100vh - 50px);}
div[id$="-move-option"] button {color: #bdc6c8; display: inline-flex; align-item: flex-start;
 vertical-align: top; padding: 0px; line-height: 0.75; font-style: italic; font-size: 11px;
 white-space: nowrap;}
"""

STATIC = Path(__file__).parent / "static"
PIECE_TYPES = {"Pawn": "P", "Rook": "R", "Knight": "N", "Bishop": "B", "Queen": "Q", "King": "K", "Guerrero": "G"}
REPO_URL = os.environ.get("REPO_URL", "")


def _data_uri(file_name: str) -> str:
    clave = file_name.removesuffix(".svg")
    if NAVIDAD and clave + "_navidad" in PIEZAS:
        clave += "_navidad"          # en Navidad el Guerrero lleva gorro
    data = base64.b64encode(PIEZAS[clave].encode()).decode()
    return f"'data:image/svg+xml;base64,{data}'"


PIECE_URLS: dict[str, tuple[str, ...]] = {}
for piece, piece_type in PIECE_TYPES.items():
    PIECE_URLS[piece] = (_data_uri(f"w{piece_type}.svg"), _data_uri(f"b{piece_type}.svg"))

PROMO_NAMES = {"Queen": "Dama", "Rook": "Torre", "Bishop": "Alfil", "Knight": "Caballo"}

# ---------------------------------------------------------------- iconos de la interfaz
def _imagen_css(selector: str, url: str, tam: str = "1.7em") -> str:
    return (f'{selector}{{content:"";display:inline-block;width:{tam};height:{tam};flex:none;'
            f'background:url({url}) center/contain no-repeat;}}')


CSS += "\n".join([
    css_icono('#input-container .form-check-label:has(input[name="mode"][idx="0"])::before', "usuarios", "1.35em"),
    css_icono('#input-container .form-check-label:has(input[name="mode"][idx="1"])::before', "enlace", "1.35em"),
    css_icono('#input-container .form-check-label:has(input[name="mode"][idx="2"])::before', "mundo", "1.35em"),
    css_icono('#input-container .form-check-label:has(input[name="mode"][idx="3"])::before', "bot", "1.35em"),
    _imagen_css('#input-container .form-check-label:has(input[name="color"][idx="0"])::before', PIECE_URLS["King"][0]),
    _imagen_css('#input-container .form-check-label:has(input[name="color"][idx="1"])::before', PIECE_URLS["King"][1]),
    css_icono('#pywebio-scope-acciones .btn-secondary::before', "balanza"),
    css_icono('#pywebio-scope-acciones .btn-danger::before, .modal .btn-danger::before', "bandera"),
    css_icono('#pywebio-scope-acciones .btn-warning::before, #pywebio-scope-fin-botones .btn-warning::before', "reiniciar"),
    css_icono('#pywebio-scope-acciones .btn-dark::before, #pywebio-scope-fin-botones .btn-dark::before', "casa"),
    css_icono('#input-container button[name="public_games"]::before', "espadas"),
    css_icono('#pywebio-scope-acciones .btn-info::before, #pywebio-scope-fin-botones .btn-info::before', "estrella"),
    css_icono('.btn-sonido .ag-ico-sonido::before', "sonido"),
    css_icono('.ag-cola-ico::before', "espadas", "14px"),
    css_icono('.btn-sonido.apagado .ag-ico-sonido::before', "silencio"),
    _imagen_css('.espera-pieza::before', PIECE_URLS["Guerrero"][0], "1.3em"),
    """
#input-container .form-check-label .form-check-input {order:-2;}
#input-container .form-check-label::before {order:-1; color:#b88a3e;}
#input-container .form-check:has(input:checked) .form-check-label::before {color:#7a5524;}
#pywebio-scope-acciones .btn, #pywebio-scope-fin-botones .btn, .modal .btn, .ag-ico-sonido, #input-container button[name="public_games"] {
  display:inline-flex; align-items:center; justify-content:center; gap:.5em;}
#pywebio-scope-fin-botones > div {display:flex; gap:10px; justify-content:center; flex-wrap:wrap;}
.btn-light {background:#f3ece0 !important; color:#4a3622 !important;}
.fin-icono {width:76px; height:76px; margin:0 auto 6px; border-radius:50%; display:flex; align-items:center; justify-content:center;
  color:#7a5524; background: radial-gradient(circle at 35% 30%, #fff8e6, #e9c98b 70%, #b88a3e);
  box-shadow: 0 0 0 4px rgba(240,194,123,.35), 0 10px 26px rgba(0,0,0,.25); font-size:1em;}
.fin-icono svg {width:40px; height:40px;}
.bot-info {display:flex; align-items:center; justify-content:center; gap:.5em;}
.bot-info .ic svg {width:1.35em; height:1.35em; display:block; color:#f0c27b;}
.espera {display:flex; align-items:center; justify-content:center; gap:.5em;}
.espera-pieza {display:inline-flex; animation: girar 2.4s ease-in-out infinite;}
@keyframes girar {0%,40% {transform: rotate(0);} 50%,90% {transform: rotate(180deg);} 100% {transform: rotate(360deg);}}
""",
])

MOVE_LABELS = {"empuje": "Empuje", "arrastre": "Arrastre", "en_passant": "Al paso", "promote": "Corona",
               "castle": "Enroque"}


@dataclass
class ClientGame:
    game: Game
    options: list[str]
    sessions: List[ThreadBasedSession] = field(default_factory=list)
    colors: dict[str, str] = field(default_factory=dict)
    piece_urls: dict[str, tuple[str, ...]] = field(default_factory=lambda: PIECE_URLS)


@dataclass
class SharedPosition:
    board: Board
    get_result: Callable[[Board], str | None]
    options: list[str]
    piece_urls: dict[str, tuple[str, ...]] = field(default_factory=lambda: PIECE_URLS)


MODES = ["Dos jugadores en este dispositivo", "Online: invitar a un amigo", "Online: partida abierta",
         "Contra el bot"]

REGLAS = """
**Ajedrez Guerrero** · Reglamento de David Fano Ramos

Ajedrez normal con dos **Guerreros** por bando (b2 y g2, b7 y g7). El Guerrero se mueve, captura y corona como un peón y además puede:
- **Empuje**: mover un peón propio que tenga al lado una casilla hacia afuera y ocupar su lugar.
- **Arrastre**: moverse una casilla hacia el lado y arrastrar al peón propio del otro costado a la casilla que deja.

Condiciones: solo peones propios, sin capturar, la casilla nueva debe estar libre, al terminar no puede haber ninguna pieza en las casillas horizontales contiguas al par, no se puede hacer estando en jaque ni dejando al rey en jaque.

Para jugar: toca una pieza y luego la casilla resaltada. Las maniobras aparecen marcadas como *Empuje* o *Arrastre*.
"""


def put_splash():
    icono = PIECE_URLS["Guerrero"][0].strip("'")
    put_html(
        (f'<div id="splash"><div class="escena">{ARBOL}<img class="pieza pieza-junto" src="{icono}" alt="Guerrero"></div>'
         if NAVIDAD else f'<div id="splash"><img class="pieza" src="{icono}" alt="Guerrero">') +
        '<h1>Ajedrez Guerrero</h1>' + ('<div class="navidad">¡Feliz Navidad!</div>' if NAVIDAD else '') +
        '<div class="sub">Preparando el tablero...</div>'
        '<div class="barra"><div></div></div></div>'
    )


# ---------------------------------------------------------------- jugadores en linea y latido
SESIONES = set()
SESIONES_LOCK = threading.Lock()
ONLINE_HTML = ('<div class="ag-online"><span class="ag-online-punto"></span>'
               '<b class="ag-online-n">0</b>&nbsp;<span class="ag-online-txt">jugadores en línea</span>'
               '<span class="ag-cola-sep">·</span><span class="ag-cola-ico"></span>'
               '<b class="ag-cola-n">0</b>&nbsp;<span class="ag-cola-txt">en cola</span></div>')


def partidas_en_cola() -> list:
    """Partidas abiertas que siguen esperando rival (la mas antigua primero). Limpia las que ya no sirven."""
    vivas = []
    for game_id, (creada, cg) in list(public_games.items()):
        try:
            creador_fuera = not cg.sessions or cg.sessions[0].closed()
        except Exception:
            creador_fuera = True
        if creador_fuera or len(cg.sessions) >= 2 or cg.game.result is not None or time.time() - creada > 15 * 60:
            public_games.pop(game_id, None)
            continue
        vivas.append((creada, game_id, cg))
    vivas.sort(key=lambda t: t[0])
    return vivas


def contar_online() -> int:
    """Otras personas conectadas (sin contarte a ti)."""
    with SESIONES_LOCK:
        return max(0, len(SESIONES) - 1)


def latido(sesion):
    """Cada pocos segundos manda la cuenta de jugadores en linea; tambien sirve para saber si sigue conectado."""
    while True:
        try:
            if sesion.closed():
                return
            ver, mio = -1, 0
            game = session_data.game
            if game is not None and game.result is None:
                ver = len(getattr(game, "historia", []))
                mio = 1 if turno_mio() else 0
                revisar_bot()
            run_js(f"AG.online({contar_online()}, {len(partidas_en_cola())}, {ver}, {mio})")
        except Exception:
            return
        time.sleep(4)


def registrar_sesion():
    sesion = get_current_session()
    with SESIONES_LOCK:
        SESIONES.add(sesion)

    def salir():
        with SESIONES_LOCK:
            SESIONES.discard(sesion)
    defer_call(salir)
    hilo = threading.Thread(target=latido, args=(sesion,), daemon=True)
    register_thread(hilo)
    hilo.start()


def html_tiempos() -> str:
    """Plantilla del selector de tiempo estilo chess.com (la arma el navegador)."""
    grupos = [("Bala", "bala", ["1+0", "2+1"]), ("Blitz", "rayo", ["3+0", "3+2", "5+0"]),
              ("Rápida", "reloj", ["10+0", "15+10"]), ("Clásica", "corona", ["30+0"]), ("Sin límite", "infinito", ["0"])]
    partes = []
    for nombre, icono, valores in grupos:
        chips = "".join(f'<button type="button" class="tc-chip" data-label="{ETIQUETAS[v]}">{texto_corto(v) if v != "0" else "Libre"}</button>'
                        for v in valores)
        partes.append(f'<div class="tc-grupo"><div class="tc-cab">{svg(icono)}<span>{nombre}</span></div><div class="tc-chips">{chips}</div></div>')
    return '<div id="tc-plantilla" hidden>' + "".join(partes) + "</div>"


def html_como_se_juega() -> str:
    g, p = PIECE_URLS["Guerrero"][0].strip("'"), PIECE_URLS["Pawn"][0].strip("'")

    def fila(celdas):
        return '<div class="cj-fila">' + "".join(
            f'<span class="cj-c {"o" if k % 2 else ""}">' + (f'<img src="{g if c == "G" else p}">' if c != "." else "") + "</span>"
            for k, c in enumerate(celdas)) + "</div>"

    def tarjeta(titulo, texto, antes, despues):
        return (f'<div class="cj-tarjeta"><b>{titulo}</b><div class="cj-diagrama">{fila(antes)}<span class="cj-flecha">→</span>{fila(despues)}</div>'
                f'<p>{texto}</p></div>')
    return ('<div id="ag-como" class="cj"><div class="cj-titulo">¿Cómo se juega?</div><div class="cj-grid">'
            f'<div class="cj-tarjeta"><b>El Guerrero</b><div class="cj-guerrero"><img src="{g}"></div>'
            '<p>Juega como un peón, pero además mueve a sus peones de lado.</p></div>'
            + tarjeta("Empuje", "Avanza de lado y empuja al peón que tiene al lado.", ".GP.", "..GP")
            + tarjeta("Arrastre", "Se aparta de lado y arrastra al peón que tiene detrás.", "PG.", ".PG")
            + '</div></div>')


def put_hero():
    put_scope("inicio")
    put_html(scope="inicio", html=
        '<div class="hero">'
        f'<div class="hero-emblema">{avatar("Guerrero", PIECE_URLS, 104)}</div>'
        '<div class="hero-titulo"><span>Ajedrez</span> <span>Guerrero</span></div>'
        + (CHIP_NAVIDAD if NAVIDAD else '') +
        '<div class="hero-sub">El ajedrez clásico, con una pieza que empuja y arrastra peones</div>'
        '<div class="hero-chips"><span>' + svg("espadas") + 'Empuje y arrastre</span><span>' + svg("bot") +
        '21 bots, de 100 a 2000</span><span>' + svg("mundo") + 'Online y con amigos</span></div>'
        + ONLINE_HTML + '</div>' + plantillas(NIVELES, PIECE_URLS) + html_tiempos() + html_como_se_juega()
    )


def put_header():
    icono = PIECE_URLS["Guerrero"][0].strip("'")
    put_html(
        f'<h1 style="text-align:center; display:flex; align-items:center; justify-content:center; gap:8px;">'
        f'<img src="{icono}" alt="Guerrero" style="height:1.4em;">Ajedrez Guerrero</h1>' + ONLINE_HTML
    )


def put_footer():
    put_collapse("Reglas", put_markdown(REGLAS))
    source = f"[Código fuente]({REPO_URL}) · " if REPO_URL else ""
    # Los creditos quedan disponibles (lo exigen las licencias AGPL y CC BY-SA) pero plegados.
    put_collapse("Créditos", put_markdown(
        f"{source}Basado en [ChessMaker](https://github.com/WolfDWyc/ChessMaker) (AGPL-3.0). "
        "Piezas clásicas: Colin M.L. Burnett (CC BY-SA 3.0). Reglamento: David Fano Ramos."
    )).style("font-size:.85em; opacity:.75;")


public_games: dict[str, tuple[float, ClientGame]] = {}
JUGADOR_CREADOR: dict = {}
client_games: dict[str, ClientGame] = {}
shared_positions: dict[str, SharedPosition] = {}

PS = ParamSpec("PS")
RT = TypeVar("RT")


def for_all_game_sessions(func: Callable[PS, RT]) -> Callable[PS, RT]:
    game_id = session_data.game_id

    def wrapper(*args, **kwargs):
        game = client_games[game_id]
        for session in game.sessions:
            func_id = str(uuid4())

            def inner(_):
                func(*args, **kwargs)

            session.callbacks[func_id] = (inner, False)
            session.callback_mq.put({"task_id": func_id, "data": None})

    return wrapper


def clear_move_options():
    board: Board = session_data.game.board
    if session_data.shown_move_options is not None:
        for move_option in session_data.shown_move_options:
            position = move_option.position
            clear(str(position))
            with use_scope(str(position), clear=True):
                put_scope(str(uuid4()), square_content(board[position], position))
        session_data.shown_move_options = None
        session_data.clicked_position = None
    run_js("AG.marcar('ag-sel', [])")


def get_piece_url(piece: Piece):
    client_game = client_games[session_data.game_id]
    player_index = list(client_game.colors.keys()).index(piece.player.name)
    return client_game.piece_urls[piece.name][player_index]


def move_piece(piece: Piece, move_option: MoveOption):
    if session_data.clicked_position is None:
        return
    session_data.clicked_position = None
    piece.move(move_option)


def show_multiple_move_options(piece: Piece, move_options: List[MoveOption]):
    with popup("Elige una opción"):
        for move_option in move_options:
            def on_click(_move_option=deepcopy(move_option)):
                move_piece(piece, _move_option)
                close_popup()

            if move_option.extra:
                text = ", ".join([f"{MOVE_LABELS.get(key, key)}: {PROMO_NAMES.get(value, value)}"
                                  for key, value in move_option.extra.items()])
            else:
                text = "Mover"

            button = put_button(text, onclick=on_click)
            button.style("width: 100%")


@use_scope("board")
def show_move_options(position: Position):
    clear_move_options()
    board: Board = session_data.game.board
    piece = board[position].piece

    sorted_move_options = sorted(piece.get_move_options(), key=lambda move_option: move_option.position)
    grouped_move_options = groupby(sorted_move_options, key=lambda move_option: move_option.position)

    for move_option_position, position_move_options in grouped_move_options:
        position_move_options = list(position_move_options)

        with use_scope(str(move_option_position), clear=True):
            with use_scope(f"{move_option_position}-move-option"):

                text = ""
                if len(position_move_options) == 1:
                    move_option = position_move_options[0]
                    on_click = lambda _move_option=move_option: move_piece(piece, _move_option)
                    if move_option.extra:
                        key = list(move_option.extra.keys())[0]
                        text = MOVE_LABELS.get(key, key)
                else:
                    on_click = lambda _move_options=position_move_options: show_multiple_move_options(piece,
                                                                                                      _move_options)
                    text = "Opciones"

                content = put_button(text, color="transparent", onclick=on_click)

                move_option_position_piece = board[move_option_position].piece
                if move_option_position_piece is not None:
                    # captura: anillo alrededor de la pieza rival
                    content.style(f"background-image: url({get_piece_url(move_option_position_piece)}), "
                                  "radial-gradient(circle, transparent 62%, rgba(20,15,10,.32) 63%);")
                else:
                    # casilla libre: punto al centro
                    content.style("background-image: radial-gradient(circle, rgba(20,15,10,.3) 24%, transparent 25.5%);")

                content.style("width:var(--sq)")
                content.style("height:var(--sq)")
                content.style("background-size: 100%;")
                content.style("background-repeat: no-repeat; background-position: center;")
                content.style("background-color: transparent")
                content.style("border: none; border-radius: 0; padding: 0; box-shadow: none;")
                content.style("display: flex; align-items: flex-end; justify-content: center;")
                content.style("font-size: 10px; font-weight: 800; color: #2f2418; line-height: 1.1;")
                if text:
                    content.style("text-shadow: 0 0 3px #fff, 0 0 3px #fff;")

    session_data.shown_move_options = sorted_move_options
    session_data.clicked_position = position
    run_js(f"AG.marcar('ag-sel', [[{position.x}, {position.y}]])")


# ---------------------------------------------------------------- jugadas rapidas
def turno_mio() -> bool:
    game = session_data.game
    if game is None or game.result is not None:
        return False
    if not session_data.player:  # mismo dispositivo
        return True
    if game.board.current_player != session_data.player:
        return False
    return bool(session_data.vs_bot) or len(client_games[session_data.game_id].sessions) >= 2


def enviar_legales():
    mapa_js, mapa = {}, {}
    if turno_mio():
        _, jugadas = legales_de_tablero(session_data.game.board)
        for j in jugadas:
            a, d = j[0], j[1]
            origen = (a % 8, a // 8)
            mapa.setdefault(origen, []).append(j)
            mapa_js.setdefault(f"{origen[0]},{origen[1]}", []).append([d % 8, d // 8, j[2], j[3]])
    session_data.legales = mapa
    session_data.sel = None
    # pre-move: mientras juega el rival, el cliente puede dejar preparada una jugada con estas piezas
    premov = []
    game = session_data.game
    if not mapa and game is not None and game.result is None and session_data.player:
        premov = [[p.position.x, p.position.y] for p in game.board.get_player_pieces(session_data.player)]
    ver = len(getattr(game, "historia", [])) if game is not None else -1
    run_js(f"AG.setLegales({json.dumps(mapa_js)}, {json.dumps(premov)}, {ver})")


def on_square_click(position: Position):
    if position is None:
        return
    if not turno_mio():
        run_js("if (document.querySelector('.ag-optimista')) AG.pedirSync()")
        return
    legales = session_data.legales or {}
    destino = (position.x, position.y)
    sel = session_data.sel
    if sel is not None:
        jugadas = [j for j in legales.get(sel, []) if j[1] == destino[1] * 8 + destino[0]]
        if jugadas:
            session_data.sel = None
            if len(jugadas) == 1:
                ejecutar_jugada(jugadas[0])
            else:
                elegir_coronacion(jugadas)
            return
    if sel is not None and destino not in legales:
        run_js("if (document.querySelector('.ag-optimista')) AG.pedirSync()")
    if destino in legales and destino != sel:
        session_data.sel = destino
    else:
        session_data.sel = None


def candado(game):
    """Un candado por partida: nunca se procesan dos jugadas a la vez (humano y bot, o dos jugadores)."""
    lk = getattr(game, "_candado", None)
    if lk is None:
        lk = game._candado = threading.RLock()
    return lk


def ejecutar_jugada(jugada):
    game = session_data.game
    ok = False
    with candado(game):
        try:
            if game.result is None and turno_mio():
                _, legales = legales_de_tablero(game.board)
                if jugada in legales:
                    pieza, opcion = opcion_rapida(game.board, jugada)
                    if opcion is not None:
                        pieza.move(opcion)
                        ok = True
        except Exception as error:
            print("Jugada rechazada:", repr(error))
    if not ok:
        resincronizar()


def resincronizar():
    """Vuelve a dibujar el tablero desde el servidor (por si la pantalla quedo desfasada)."""
    clear("board")
    initialize_board()
    enviar_reloj()


def elegir_coronacion(jugadas):
    nombres = {"Q": "Dama", "R": "Torre", "B": "Alfil", "N": "Caballo"}

    def elegir(jugada):
        close_popup()
        ejecutar_jugada(jugada)

    popup("Coronar", [
        put_html('<div class="fin"><div class="fin-texto">¿En qué pieza se convierte?</div></div>'),
        put_scope("coronar-botones", [put_buttons(
            [{"label": nombres[j[3]], "value": i, "color": "warning"} for i, j in enumerate(jugadas)],
            onclick=lambda i: elegir(jugadas[i]))]),
    ], closable=False)


def on_piece_click(position: Position):
    board: Board = session_data.game.board
    if session_data.game.result is not None:
        return
    if session_data.clicked_position == position:
        clear_move_options()
        return

    current_player: Player = board.current_player
    if current_player != board[position].piece.player:
        return

    if session_data.player != "":
        if session_data.player != current_player:
            return
        if len(client_games[session_data.game_id].sessions) < 2 and not session_data.vs_bot:
            toast("En espera de oponente...", position="top", duration=3)
            return

    show_move_options(position)


@use_scope("board")
def square_content(square: Square, position: Position = None):
    if square is None:
        content = put_text(" ")
        content = content.style("background-color: #ffffff")
        content = content.style("width:var(--sq)")
        content = content.style("height:var(--sq)")
        return content
    piece = square.piece
    pos = position if position is not None else (piece.position if piece is not None else None)
    content = put_button("", color="transparent", onclick=lambda: on_square_click(pos))
    content.style("white-space: nowrap;")
    if piece is not None:
        content.style(f"background-image: url({get_piece_url(piece)});")
        content.style("background-size: 100%;")
    return content


def get_board_strings(board: Board) -> dict[Position, Optional[str]]:
    board_strings = {}
    for y in range(board.size[1]):
        for x in range(board.size[0]):
            square = board[Position(x, y)]
            if square is None:
                board_strings[Position(x, y)] = None
            else:
                board_strings[Position(x, y)] = str(id(square.piece))
    return board_strings


def on_after_move(event: AfterMoveEvent):
    if os.environ.get("SIMULAR_LENTO"):
        time.sleep(float(os.environ["SIMULAR_LENTO"]))   # solo para pruebas: imita un servidor lento
    clear_move_options()
    board: Board = session_data.game.board
    last_board_pieces = session_data.last_board_pieces
    board_pieces = get_board_strings(board)

    for position, piece in board_pieces.items():
        last_piece = last_board_pieces.get(position)
        if piece != last_piece:
            clear(str(position))
            with use_scope(str(position), clear=True):
                put_scope(str(uuid4()), square_content(board[position], position))

    session_data.last_board_pieces = board_pieces
    antes = {pid: pos for pos, pid in last_board_pieces.items() if pid not in (None, str(id(None)))}
    ahora = {pid: pos for pos, pid in board_pieces.items() if pid not in (None, str(id(None)))}
    movs = [[antes[pid].x, antes[pid].y, pos.x, pos.y] for pid, pos in ahora.items()
            if pid in antes and antes[pid] != pos]
    cambiadas = [[p.x, p.y] for p in board_pieces if board_pieces[p] != last_board_pieces.get(p)]
    run_js(f"AG.marcar('ag-ultima', {cambiadas}); AG.animar({movs});")
    estado = desde_chessmaker(board)
    hay_jaque = en_jaque(estado)
    captura = len([v for v in board_pieces.values() if v not in (None, str(id(None)))]) < \
        len([v for v in last_board_pieces.values() if v not in (None, str(id(None)))])
    extra = getattr(event, "move_option", None)
    extra = extra.extra if extra is not None else {}
    tipo = "jaque" if hay_jaque else "captura" if captura else \
        "especial" if any(k in extra for k in ("empuje", "arrastre", "castle")) else "mover"
    if session_data.game.result is None or not session_data.game.result.startswith("¡Jaque mate"):
        run_js(f"AG.sonido('{tipo}', true)")
    if hay_jaque:
        rey = estado.b.index("K" if estado.turno == "w" else "k")
        run_js(f"AG.jaque([{rey % 8}, {rey // 8}])")
        toast("¡Jaque!", position="top", duration=2, color="error")
    else:
        run_js("AG.jaque(null)")


def on_after_turn_change(event: AfterTurnChangeEvent):
    if session_data.player is None and not session_data.own_game:
        session_data.player = event.player
    enviar_legales()
    enviar_reloj()


def on_game_end(event: AfterGameEndEvent):
    texto = event.result
    enviar_reloj()
    run_js("AG.setLegales({}); AG.deseleccionar(); AG.sonido('" + ("tablas" if texto.startswith("Tablas") else "mate") + "')")
    icono = svg("balanza") if texto.startswith("Tablas") else svg("trofeo")
    popup("Fin de la partida", [
        put_html(f'<div class="fin"><div class="fin-icono">{icono}</div><div class="fin-texto">{texto}</div></div>'),
        put_scope("fin-botones", [put_buttons([{"label": "Revisión de la partida", "value": "revision", "color": "info"},
                                               {"label": "Nueva partida", "value": "nueva", "color": "warning"},
                                               {"label": "Volver al inicio", "value": "inicio", "color": "dark"}],
                                              onclick=fin_accion)]),
    ])
    with use_scope("acciones", clear=True):
        put_buttons([{"label": "Revisión", "value": "revision", "color": "info"},
                     {"label": "Nueva partida", "value": "nueva", "color": "warning"},
                     {"label": "Volver al inicio", "value": "inicio", "color": "dark"}], onclick=fin_accion)


def fin_accion(valor: str):
    if valor == "revision":
        ver_revision()
    else:
        ir_a(valor)


# ---------------------------------------------------------------- revision de la partida
def registrar_historia(game: Game):
    game.historia = [desde_chessmaker(game.board)]
    game.revision = None
    game.revision_lock = threading.Lock()

    def anotar(_event=None):
        e = desde_chessmaker(game.board)
        ult = game.historia[-1]
        if e.b != ult.b:
            game.historia.append(e)

    game.board.subscribe(AfterTurnChangeEvent, anotar, EventPriority.VERY_HIGH)
    game.subscribe(AfterGameEndEvent, anotar, EventPriority.VERY_HIGH)


def insignia(clase: str, tam: str = "") -> str:
    nombre, simbolo, color = revision.CLASES[clase]
    return f'<span class="rv-ins {tam}" style="--k:{color}" title="{nombre}">{simbolo}</span>'


def nombres_bandos():
    jugador = session_data.player
    if session_data.vs_bot:
        nivel = session_data.config.get("nivel", "600")
        bot = nombre_bot(nivel)
        return ("Tú", bot) if jugador.name == "white" else (bot, "Tú")
    if jugador:
        return ("Tú", "Rival") if jugador.name == "white" else ("Rival", "Tú")
    return ("Blancas", "Negras")


def ver_revision():
    game = session_data.game
    if game is None or len(getattr(game, "historia", [])) < 2:
        toast("No hay jugadas para revisar.", position="top", color="warn")
        return
    close_popup()
    popup("Revisión de la partida", [put_scope("revision", [put_html(
        '<div class="rv-cargando"><div class="rv-spin"></div><div>Analizando la partida...</div>'
        '<div class="rv-barra"><div id="rv-prog"></div></div></div>')])], size="large")

    def avance(i, n):
        run_js(f"var p=document.getElementById('rv-prog'); if(p) p.style.width='{100 * i // max(1, n)}%';")

    with game.revision_lock:
        if game.revision is None:
            from calculo import analizar
            game.revision = revision.revisar(game.historia, avance=avance, presupuesto=25.0, analizador=analizar)
    mostrar_revision(game.revision)


def mostrar_revision(rv):
    blancas, negras = nombres_bandos()
    res = rv["resumen"]
    tarjetas = (f'<div class="rv-precision"><div class="rv-p w"><span>{blancas}</span><b>{res["w"]["precision"]}</b><small>precisión</small></div>'
                f'<div class="rv-p b"><span>{negras}</span><b>{res["b"]["precision"]}</b><small>precisión</small></div></div>')
    filas = "".join(
        f'<tr><td class="n">{res["w"]["conteo"][c]}</td><td class="c">{insignia(c)}<span>{revision.CLASES[c][0]}</span></td>'
        f'<td class="n">{res["b"]["conteo"][c]}</td></tr>' for c in revision.ORDEN)
    tabla = f'<table class="rv-tabla"><tr><th>{blancas}</th><th></th><th>{negras}</th></tr>{filas}</table>'
    lineas, por_num = [], {}
    for m in rv["jugadas"]:
        por_num.setdefault(m["num"], {})[m["color"]] = m

    def celda(m):
        if not m:
            return '<div class="rv-j vacia"></div>'
        nombre = revision.CLASES[m["clase"]][0]
        mejor = f'<small>Mejor era {m["mejor"]}</small>' if m["mejor"] and m["clase"] in ("imprecision", "error", "grave", "buena") else ""
        return (f'<div class="rv-j {m["clase"]}">{insignia(m["clase"], "p")}<div><b>{m["san"]}</b>'
                f'<em style="color:{revision.CLASES[m["clase"]][2]}">{nombre}</em>{mejor}</div></div>')
    for num in sorted(por_num):
        par = por_num[num]
        lineas.append(f'<div class="rv-fila"><span class="rv-num">{num}.</span>{celda(par.get("w"))}{celda(par.get("b"))}</div>')
    with use_scope("revision", clear=True):
        put_html('<div class="rv">' + tarjetas + tabla + '<div class="rv-lista">' + "".join(lineas) + '</div></div>')
        put_buttons([{"label": "Nueva partida", "value": "nueva", "color": "warning"},
                     {"label": "Volver al inicio", "value": "inicio", "color": "dark"}], onclick=ir_a)


def ir_a(destino: str):
    if destino == "nueva" and session_data.config:
        url = "/?" + urlencode({"nueva": 1, **session_data.config})
    else:
        url = "/"
    run_js(f"window.location.href = {url!r};")


# ---------------------------------------------------------------- reloj
def enviar_reloj():
    reloj = getattr(session_data.game, "reloj", None)
    if reloj is not None:
        run_js(f"AG.reloj({json.dumps(reloj.estado())})")


def html_reloj(lado: str, nombre: str) -> str:
    return (f'<div class="ag-reloj" data-lado="{lado}"><span class="ag-reloj-nombre">'
            f'<i class="ag-pieza-{lado}"></i>{nombre}</span><span class="ag-reloj-t">--:--</span></div>')


def nombre_lado(lado: str) -> str:
    """Nombre a mostrar junto a cada reloj."""
    jugador = session_data.player
    color = "Blancas" if lado == "w" else "Negras"
    if session_data.vs_bot:
        humano = "w" if jugador.name == "white" else "b"
        return "Tú" if lado == humano else avatar(session_data.config.get("nivel", "600"), PIECE_URLS, 24) + nombre_bot(session_data.config.get("nivel", "600"))
    if jugador:  # online
        mio = "w" if jugador.name == "white" else "b"
        return "Tú" if lado == mio else "Rival"
    return color


def put_reloj(posicion: str):
    reloj = getattr(session_data.game, "reloj", None)
    if reloj is None:
        return
    abajo = "w" if session_data.own_game else "b"
    lado = abajo if posicion == "abajo" else ("b" if abajo == "w" else "w")
    put_scope(f"reloj-{posicion}", [put_html(html_reloj(lado, nombre_lado(lado)))])


def vigilar_reloj(game: Game):
    """Hilo por partida: termina la partida cuando a alguien se le acaba el tiempo."""
    reloj = game.reloj
    inicio = time.time()
    while game.result is None and not reloj.parado:
        time.sleep(0.1)
        if reloj.desde is None:
            if time.time() - inicio > 3 * 3600:
                return
            continue
        lado = reloj.turno
        if reloj.restante(lado) <= 0:
            perdedor = next(p for p in game.board.players if p.name == lado)
            ganador = rival_de(game, perdedor)
            if solo_rey(game, ganador):
                terminar(game, "Tablas: se acabó el tiempo, pero el rival no tiene material para ganar")
            else:
                terminar(game, f"Se acabó el tiempo. Ganan las {nombre_color(ganador)}")
            return


def solo_rey(game: Game, jugador) -> bool:
    piezas = [p for p in game.board.get_pieces() if p.player == jugador and p.name != "King"]
    return not piezas or (len(piezas) == 1 and piezas[0].name in ("Bishop", "Knight"))


def nombre_color(player) -> str:
    return "Blancas" if player.name == "white" else "Negras"


def rival_de(game: Game, player):
    return next(p for p in game.board.players if p != player)


def terminar(game: Game, texto: str):
    with candado(game):
        if game.result is not None:
            return
        if getattr(game, "reloj", None) is not None:
            game.reloj.detener()
        game.result = texto
        game.publish(AfterGameEndEvent(game, texto))


BOTON_SONIDO = ('<button type="button" class="btn btn-sonido" onclick="AG.alternarSonido(this)">'
                '<i class="ag-ico-sonido"></i><span>Sonido</span></button>')


def put_acciones(esperando: bool = False):
    if not session_data.sync_puesto:
        session_data.sync_puesto = True
        put_scope("ag-sync", [put_button("sync", onclick=resincronizar)]).style("display:none")
    with use_scope("acciones", clear=True):
        if esperando:
            # mientras no llega el oponente solo se puede salir de la busqueda
            put_buttons([{"label": "Salir", "value": "salir", "color": "dark"}], onclick=lambda _: salir_busqueda())
        else:
            put_buttons([{"label": "Ofrecer tablas", "value": "tablas", "color": "secondary"},
                         {"label": "Rendirse", "value": "rendirse", "color": "danger"}], onclick=accion)
        put_html(BOTON_SONIDO)
    run_js("AG.pintarBotonSonido()")


def salir_busqueda():
    """Cancela la busqueda de oponente y vuelve al inicio."""
    game_id = session_data.game_id
    cg = client_games.get(game_id)
    if cg is not None and len(cg.sessions) >= 2:
        return  # el rival justo llego: la partida ya empezo
    public_games.pop(game_id, None)
    JUGADOR_CREADOR.pop(game_id, None)
    game = session_data.game
    if game is not None and game.result is None:
        if getattr(game, "reloj", None) is not None:
            game.reloj.detener()
        game.result = "Búsqueda cancelada"
    ir_a("inicio")


def mi_bando():
    """Jugador que maneja esta pantalla (en modo mismo dispositivo, el que tiene el turno)."""
    game = session_data.game
    return session_data.player if session_data.player else game.board.current_player


def partida_lista() -> bool:
    game = session_data.game
    if game.result is not None:
        return False
    online = session_data.player and not session_data.vs_bot
    if online and len(client_games[session_data.game_id].sessions) < 2:
        toast("En espera de oponente...", position="top", duration=2)
        return False
    return True


def accion(cual: str):
    if not partida_lista():
        return
    if cual == "rendirse":
        popup("¿Rendirse?", [
            put_html(f'<div class="fin"><div class="fin-icono">{svg("bandera")}</div><div class="fin-texto">'
                     f'¿Seguro que las {nombre_color(mi_bando())} se rinden?</div></div>'),
            put_buttons([{"label": "Sí, rendirse", "value": "si", "color": "danger"},
                         {"label": "Seguir jugando", "value": "no", "color": "light"}],
                        onclick=confirmar_rendicion).style("display:flex; gap:10px; justify-content:center;"),
        ])
    else:
        ofrecer_tablas()


def confirmar_rendicion(respuesta: str):
    close_popup()
    if respuesta != "si" or session_data.game.result is not None:
        return
    game = session_data.game
    perdedor = mi_bando()
    ganador = rival_de(game, perdedor)
    terminar(game, f"Se rinden las {nombre_color(perdedor)}. ¡Ganan las {nombre_color(ganador)}!")


def ofrecer_tablas():
    game = session_data.game
    if session_data.vs_bot:
        from bot import desde_chessmaker, evaluar
        e = desde_chessmaker(game.board)
        puntaje_bot = evaluar(e) if game.board.current_player != session_data.player else -evaluar(e)
        if puntaje_bot <= -200:
            terminar(game, "Tablas por acuerdo: el bot aceptó")
        else:
            toast("El bot rechazó las tablas. ¡A seguir jugando!", position="top", duration=3)
        return
    if not session_data.player:
        popup("¿Tablas?", [
            put_html(f'<div class="fin"><div class="fin-icono">{svg("balanza")}</div><div class="fin-texto">'
                     '¿Los dos jugadores aceptan las tablas?</div></div>'),
            put_buttons([{"label": "Sí, tablas", "value": "si", "color": "warning"},
                         {"label": "Seguir jugando", "value": "no", "color": "light"}],
                        onclick=lambda r: (close_popup(), r == "si" and terminar(session_data.game, "Tablas por acuerdo")))
            .style("display:flex; gap:10px; justify-content:center;"),
        ])
        return
    toast("Oferta de tablas enviada a tu oponente", position="top", duration=3)
    for_all_game_sessions(mostrar_oferta_tablas)(session_data.player.name)


def mostrar_oferta_tablas(oferente: str):
    if session_data.player is None or session_data.player.name == oferente:
        return
    quien = "Blancas" if oferente == "white" else "Negras"
    popup("Oferta de tablas", [
        put_html(f'<div class="fin"><div class="fin-icono">{svg("balanza")}</div><div class="fin-texto">'
                 f'Las {quien} te ofrecen tablas</div></div>'),
        put_buttons([{"label": "Aceptar", "value": "si", "color": "warning"},
                     {"label": "Rechazar", "value": "no", "color": "secondary"}],
                    onclick=responder_tablas).style("display:flex; gap:10px; justify-content:center;"),
    ], closable=False)


def responder_tablas(respuesta: str):
    close_popup()
    if respuesta == "si":
        terminar(session_data.game, "Tablas por acuerdo")
    else:
        for_all_game_sessions(avisar_rechazo)(session_data.player.name)


def avisar_rechazo(quien_rechaza: str):
    if session_data.player is not None and session_data.player.name != quien_rechaza:
        toast("Tu oponente rechazó las tablas", position="top", duration=3)


def share_position():
    board = session_data.game.board.clone()
    get_result = deepcopy(session_data.game._get_result)
    options = client_games[session_data.game_id].options
    piece_urls = client_games[session_data.game_id].piece_urls

    position_id = str(uuid4())
    shared_positions[position_id] = SharedPosition(board, get_result, options, piece_urls)

    run_js("navigator.clipboard.writeText(window.location.href.split('?')[0] + '?position_id=' + position_id);",
           position_id=position_id)
    toast("Enlace de la posición copiado")


def invite():
    game_id = session_data.game_id
    run_js("navigator.clipboard.writeText(window.location.href.split('?')[0] + '?game_id=' + game_id);", game_id=game_id)
    toast("Enlace de invitación copiado: envíaselo a tu rival")


def initialize_board():
    board: Board = session_data.game.board
    options = client_games[session_data.game_id].options
    if options:
        pass

    with use_scope("board"):
        grid: list[list[Output | None]] = [[None for _ in range(board.size[0])] for _ in range(board.size[1])]

        for y in range(board.size[1]):
            for x in range(board.size[0]):
                position = Position(x, y)
                square = board[position]

                scope = put_scope(str(position), content=square_content(square, position))

                if square is not None:
                    if (position[0] + position[1]) % 2 == 0:
                        scope.style("background-color: #f0d9b5")
                    else:
                        scope.style("background-color: #b58863")

                if session_data.own_game:
                    grid[y][x] = scope
                else:
                    # Negras: tablero girado 180 grados (como al sentarse del otro lado).
                    grid[board.size[1] - y - 1][board.size[0] - x - 1] = scope

        # coordenadas dentro de las casillas del borde (como en chess.com): ganan espacio en el celular
        for fila in range(board.size[1]):
            for col in range(board.size[0]):
                celda_ = grid[fila][col]
                if celda_ is None:
                    continue
                if col == 0:
                    numero = board.size[1] - fila if session_data.own_game else fila + 1
                    celda_.style(f'--rk:"{numero}"')
                if fila == board.size[1] - 1:
                    letra = "abcdefgh"[col] if session_data.own_game else "abcdefgh"[board.size[0] - 1 - col]
                    celda_.style(f'--fl:"{letra}"')

        grid.insert(0, [put_text("") for _ in range(board.size[0])])   # put_table usa la 1a fila como encabezado: se oculta
        put_table(grid).style("text-align: center")

    session_data.last_board_pieces = get_board_strings(board)
    enviar_legales()


def join_game(game_id: str):
    client_games[game_id].sessions.append(ThreadBasedSession.get_current_session())
    game = client_games[game_id].game

    session_data.game = game
    session_data.game_id = game_id
    session_data.own_game = False
    reloj = getattr(game, "reloj", None)
    session_data.config = {"modo": 1, "tiempo": reloj.valor if reloj else "0"}
    creador = JUGADOR_CREADOR.get(game_id)
    if creador is not None:
        session_data.player = rival_de(game, creador)

    put_header()
    if reloj is not None:
        put_html(f'<div class="bot-info"><span class="ic">{svg("reloj")}</span><span>Partida de <b>{texto_corto(reloj.valor)}</b></span></div>')
    put_reloj("arriba")
    initialize_board()
    put_reloj("abajo")
    enviar_reloj()
    put_acciones()
    put_footer()

    if len(client_games[game_id].sessions) >= 2:
        for_all_game_sessions(quitar_espera)()


ESPERA_HTML = ('<div class="espera"><span class="espera-pieza"></span>En espera de oponente'
               '<span class="dots"><span>.</span><span>.</span><span>.</span></span></div>')


def quitar_espera():
    try:
        remove("espera")
    except Exception:
        return
    if session_data.own_game:
        toast("¡Tu oponente se unió! Empieza la partida", position="top", duration=4, color="success")
        put_acciones()
    enviar_legales()


def bot_pensando():
    toast("El bot está pensando...", position="top", duration=1)


def mover_bot(game: Game, nivel: str, aviso):
    if getattr(game, "bot_activo", False):
        return                      # ya hay un bot pensando en esta partida
    game.bot_activo = True
    inicio = time.time()
    try:
        aviso()
        tablero = game.board
        with candado(game):          # espera a que termine de procesarse la jugada anterior
            if game.result is not None:
                return
            estado = desde_chessmaker(tablero)
            lado = tablero.current_player.name
        from calculo import jugada_bot
        limite = None
        reloj = getattr(game, "reloj", None)
        if reloj is not None:
            limite = reloj.restante(lado) / 30 + reloj.inc * 0.6
        jugada = jugada_bot(estado, nivel, limite)
        espera = 0.35 - (time.time() - inicio)
        if espera > 0:
            time.sleep(espera)
        with candado(game):
            if jugada is None or game.result is not None:
                return
            if tablero.current_player.name != lado or desde_chessmaker(tablero).b != estado.b:
                return               # la posicion cambio mientras pensaba
            pieza, opcion = opcion_rapida(tablero, jugada)
            if opcion is not None:
                game.bot_activo = False
                pieza.move(opcion)
    except Exception as error:  # el bot nunca debe botar la pagina
        print("Error del bot:", repr(error))
    finally:
        game.bot_activo = False
        game.ultima_actividad = time.time()


def revisar_bot():
    """Si es turno del bot y nadie lo esta moviendo (por ejemplo tras un error), lo vuelve a lanzar."""
    game = session_data.game
    bot_player = session_data.bot_player
    if game is None or bot_player is None or game.result is not None or getattr(game, "bot_activo", False):
        return
    if game.board.current_player != bot_player:
        return
    if time.time() - getattr(game, "ultima_actividad", 0) < 6:
        return
    nivel = session_data.config.get("nivel", "600")
    threading.Thread(target=mover_bot, args=(game, nivel, lambda: None), daemon=True).start()


def new_game(game_factory: Callable[..., Game], options: list[str], mode: str, piece_urls: dict[str, tuple[str, ...]],
             nivel: str = "600", color: str = "Blancas", tiempo: str = "10+0"):
    game: Game = game_factory(**{option: True for option in options})
    game.reloj = Reloj(tiempo) if tiempo in VALORES and tiempo != "0" else None
    game_id = str(uuid4())

    session_data.game = game
    session_data.game_id = game_id

    client_game = ClientGame(game, options, [ThreadBasedSession.get_current_session()], {}, piece_urls)
    colors = ["w", "b"]
    for player in game.board.players:
        client_game.colors[player.name] = colors.pop(0)

    client_games[game_id] = client_game
    if mode == MODES[2]:
        public_games[game_id] = (time.time(), client_game)

    session_data.own_game = True
    session_data.config = {"modo": MODES.index(mode), "nivel": nivel, "color": color, "tiempo": tiempo}
    bot_player = None
    if mode == MODES[3]:
        white, black = game.board.players
        humano, bot_player = (white, black) if color == "Blancas" else (black, white)
        session_data.player = humano
        session_data.vs_bot = True
        # Las negras ven el tablero girado, como en una partida online.
        session_data.own_game = color == "Blancas"
    elif mode != MODES[0]:
        session_data.player = game.board.current_player
        JUGADOR_CREADOR[game_id] = session_data.player
    else:
        session_data.player = ""

    if game.reloj is not None:
        reloj = game.reloj

        def reloj_turno(event):
            reloj.cambio_turno(event.player.name)
            if reloj.desde is not None and not getattr(reloj, "vigilando", False):
                reloj.vigilando = True
                threading.Thread(target=vigilar_reloj, args=(game,), daemon=True).start()

        def reloj_fin(event):
            reloj.detener()

        game.board.subscribe(AfterTurnChangeEvent, reloj_turno, EventPriority.VERY_HIGH)
        game.subscribe(AfterGameEndEvent, reloj_fin, EventPriority.VERY_HIGH)
    registrar_historia(game)
    game.board.subscribe(AfterMoveEvent, for_all_game_sessions(on_after_move), EventPriority.VERY_LOW + 1)
    game.board.subscribe(AfterTurnChangeEvent, for_all_game_sessions(on_after_turn_change))
    game.subscribe(AfterGameEndEvent, for_all_game_sessions(on_game_end))
    if bot_player is not None:
        aviso_pensando = for_all_game_sessions(bot_pensando)

        session_data.bot_player = bot_player

        def turno_bot(event):
            game.ultima_actividad = time.time()
            if event.player == bot_player and game.result is None:
                threading.Thread(target=mover_bot, args=(game, nivel, aviso_pensando), daemon=True).start()

        game.board.subscribe(AfterTurnChangeEvent, turno_bot, EventPriority.VERY_LOW)

    put_header()
    buttons = []
    if mode == MODES[1]:
        buttons.append(put_button("Copiar enlace de invitación", onclick=invite))
    if buttons:
        put_scope("buttons", content=buttons).style("display: flex; justify-content: start; gap: 5px")
    if mode in (MODES[1], MODES[2]):
        put_scope("espera", content=[put_html(ESPERA_HTML)])
    if bot_player is not None:
        put_html(f'<div class="bot-info">{avatar(nivel, PIECE_URLS, 40)}<span>Contra <b>{nombre_bot(nivel)}</b> · Elo {"2000" if nivel == "Guerrero" else nivel} · {texto_corto(tiempo)}</span></div>')

    if game.reloj is not None and bot_player is None:
        put_html(f'<div class="bot-info"><span class="ic">{svg("reloj")}</span><span>Partida de <b>{texto_corto(tiempo)}</b></span></div>')
    put_reloj("arriba")
    initialize_board()
    put_reloj("abajo")
    enviar_reloj()
    put_acciones(esperando=mode in (MODES[1], MODES[2]))
    put_footer()
    if bot_player is not None and game.board.current_player == bot_player:
        threading.Thread(target=mover_bot, args=(game, nivel, for_all_game_sessions(bot_pensando)), daemon=True).start()


def start_pywebio_chess_server(
        game_factory: Callable[..., Game],
        supported_options: List[str] = None,
        piece_urls: dict[str, tuple[str, ...]] = PIECE_URLS,
        remote_access: bool = False,
        port: int = 8000,
        debug: bool = False,
):
    if supported_options is None:
        supported_options = []

    @config(
        title="Ajedrez Guerrero",
        description="Ajedrez Guerrero: ajedrez con Guerreros que empujan y arrastran peones.",
        css_style=CSS + CSS_AVATARES + CSS_INICIO + (CSS_NAVIDAD if NAVIDAD else ""),
        js_code=TABLERO_JS + (JS_NAVIDAD if NAVIDAD else ""),
    )
    def main():
        registrar_sesion()
        if not get_query("p"):
            put_splash()
        partidas_en_cola()

        if get_query("nueva"):
            try:
                modo = MODES[int(get_query("modo") or 0)]
            except (ValueError, IndexError):
                modo = MODES[0]
            nivel = get_query("nivel") if get_query("nivel") in NIVELES else "600"
            color = get_query("color") if get_query("color") in ("Blancas", "Negras") else "Blancas"
            tiempo = get_query("tiempo") if get_query("tiempo") in VALORES else "10+0"
            new_game(game_factory, [], modo, piece_urls, nivel=nivel, color=color, tiempo=tiempo)
            return

        if get_query("game_id"):
            if get_query("game_id") not in client_games:
                popup("Error", put_error("Partida no encontrada"))
            else:
                join_game(get_query("game_id"))
            return

        if get_query("position_id"):
            if get_query("position_id") not in shared_positions:
                popup("Error", put_error("Posición no encontrada"))
            else:
                form_result = input_group("Nueva partida", [
                    radio("Modo", MODES, name="mode", value=MODES[0]),
                    actions("-", [
                        {"label": "Crear partida", "value": "create"},
                    ], name="action"),
                ])
                shared_position = shared_positions[get_query("position_id")]
                new_game(lambda **_: Game(shared_position.board.clone(), deepcopy(shared_position.get_result)),
                         shared_position.options, form_result["mode"], piece_urls)
            return

        put_hero()
        campos = [
            radio("Modo de juego", MODES, name="mode", value=MODES[0]),
            select("Elige tu rival", NIVELES, name="nivel", value="600",
                   help_text="Cuanto más fuerte el bot, más intensa su aura."),
            select("Tiempo", [{"label": e, "value": v} for v, e in TIEMPOS], name="tiempo", value="10+0",
                   help_text="Minutos por jugador | segundos que se suman en cada jugada."),
            radio("Juegas con", ["Blancas", "Negras"], name="color", value="Blancas", inline=True),
        ]
        if public_games:
            campos.append(actions("Partidas abiertas", [
                {"label": "Unirse a partida abierta · " + texto_corto(public_game.game.reloj.valor
                                                                     if getattr(public_game.game, "reloj", None) else "0"),
                 "value": game_id}
                for game_id, (_, public_game) in public_games.items()
            ], name="public_games"))
        campos.append(actions("", [{"label": "Jugar", "value": "create"}], name="action"))
        form_result = input_group("Nueva partida", campos)
        remove("inicio")
        run_js("var c=document.getElementById('ag-como'); if (c) c.remove();")

        if form_result.get("public_games") is not None:
            if form_result["public_games"] in public_games:
                public_games.pop(form_result["public_games"])
                join_game(form_result["public_games"])
                return
            toast("Esa partida ya no está disponible. Te pusimos en la cola.", position="top", color="warn", duration=4)
            form_result["mode"] = MODES[2]

        if form_result["mode"] == MODES[2]:
            cola = partidas_en_cola()
            if cola:
                def tiempo_de(cg):
                    reloj = getattr(cg.game, "reloj", None)
                    return reloj.valor if reloj else "0"
                iguales = [t for t in cola if tiempo_de(t[2]) == form_result["tiempo"]]
                _, game_id, cg = (iguales or cola)[0]   # mismo tiempo si hay; si no, la que lleva mas esperando
                public_games.pop(game_id, None)
                toast(f"¡Rival encontrado! Partida de {texto_corto(tiempo_de(cg))}", position="top", color="success", duration=4)
                join_game(game_id)
                return

        new_game(game_factory, [], form_result["mode"], piece_urls,
                 nivel=form_result["nivel"], color=form_result["color"].split(" ")[-1],
                 tiempo=form_result["tiempo"])

    import calculo
    threading.Thread(target=calculo.precalentar, daemon=True).start()
    start_server(main, port=port, remote_access=remote_access, debug=debug, cdn=False,
                 reconnect_timeout=60, websocket_ping_interval=None)


if __name__ == "__main__":
    start_pywebio_chess_server(create_game, piece_urls=PIECE_URLS, port=int(os.environ.get("PORT", "8000")))
