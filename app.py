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
    close_popup, toast, put_error
from pywebio.session import local as session_data, ThreadBasedSession, run_js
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
import threading
from bot import NIVELES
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
    data = base64.b64encode(PIEZAS[file_name.removesuffix(".svg")].encode()).decode()
    return f"'data:image/svg+xml;base64,{data}'"


PIECE_URLS: dict[str, tuple[str, ...]] = {}
for piece, piece_type in PIECE_TYPES.items():
    PIECE_URLS[piece] = (_data_uri(f"w{piece_type}.svg"), _data_uri(f"b{piece_type}.svg"))

PROMO_NAMES = {"Queen": "Dama", "Rook": "Torre", "Bishop": "Alfil", "Knight": "Caballo"}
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
        f'<div id="splash"><img class="pieza" src="{icono}" alt="Guerrero">'
        '<h1>Ajedrez Guerrero</h1><div class="sub">Preparando el tablero...</div>'
        '<div class="barra"><div></div></div></div>'
    )


def put_header():
    icono = PIECE_URLS["Guerrero"][0].strip("'")
    put_html(
        f'<h1 style="text-align:center; display:flex; align-items:center; justify-content:center; gap:8px;">'
        f'<img src="{icono}" alt="Guerrero" style="height:1.4em;">Ajedrez Guerrero</h1>'
    )


def put_footer():
    put_collapse("Reglas", put_markdown(REGLAS))
    source = f"[Código fuente]({REPO_URL}) · " if REPO_URL else ""
    put_markdown(
        f"<small>{source}Basado en [ChessMaker](https://github.com/WolfDWyc/ChessMaker) (AGPL-3.0) · "
        "Piezas: Colin M.L. Burnett (CC BY-SA 3.0)</small>"
    ).style("text-align:center; margin-top:10px")


public_games: dict[str, tuple[float, ClientGame]] = {}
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
                put_scope(str(uuid4()), square_content(board[position]))
        session_data.shown_move_options = None
        session_data.clicked_position = None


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
                    content.style(f"background-image: url({get_piece_url(move_option_position_piece)});")

                content.style("width:var(--sq)")
                content.style("height:var(--sq)")
                content.style("background-size: 100%;")
                content.style("background-color: #3c93f2")  # #4bb543
                content.style("box-sizing: content-box")
                content.style("border: 0.5px solid #aaaaaa")

    session_data.shown_move_options = sorted_move_options
    session_data.clicked_position = position


def on_piece_click(position: Position):
    board: Board = session_data.game.board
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
def square_content(square: Square):
    content = put_text(" ")
    content.style("white-space: nowrap;")
    if square is None:
        content = content.style("background-color: #ffffff")
        content = content.style("width:var(--sq)")
        content = content.style("height:var(--sq)")
    else:
        piece = square.piece
        if piece is not None:
            content = put_button("", color="transparent", onclick=lambda: on_piece_click(piece.position))
            content.style("white-space: nowrap;")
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
    clear_move_options()
    board: Board = session_data.game.board
    last_board_pieces = session_data.last_board_pieces
    board_pieces = get_board_strings(board)

    for position, piece in board_pieces.items():
        last_piece = last_board_pieces.get(position)
        if piece != last_piece:
            clear(str(position))
            with use_scope(str(position), clear=True):
                put_scope(str(uuid4()), square_content(board[position]))

    session_data.last_board_pieces = board_pieces
    mover = "Blancas" if event.piece.player.name == "white" else "Negras"
    en_jaque = any(isinstance(p, King) and p.player != event.piece.player and p.is_attacked()
                   for p in board.get_pieces())
    toast(f"{mover} movieron" + (" · ¡Jaque!" if en_jaque else ""), position="top", duration=2,
          color="error" if en_jaque else "info")


def on_after_turn_change(event: AfterTurnChangeEvent):
    # TODO: What if the second turn is the same player?
    if session_data.player is None and not session_data.own_game:
        session_data.player = event.player


def on_game_end(event: AfterGameEndEvent):
    popup("Fin de la partida", event.result)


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

                scope = put_scope(str(position), content=square_content(square))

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

        for index in range(board.size[1]):
            number = board.size[1] - index if session_data.own_game else index + 1
            grid[index].insert(0, put_text(str(number)))
        files = [chr(index + 65) for index in range(board.size[0])]
        if not session_data.own_game:
            files.reverse()
        grid.insert(0, [put_text()] + [put_text(f) for f in files])

        put_table(grid).style("text-align: center")

    session_data.last_board_pieces = get_board_strings(board)


def join_game(game_id: str):
    client_games[game_id].sessions.append(ThreadBasedSession.get_current_session())
    game = client_games[game_id].game

    session_data.game = game
    session_data.game_id = game_id
    session_data.own_game = False

    put_header()
    initialize_board()
    put_footer()

    if len(client_games[game_id].sessions) >= 2:
        for_all_game_sessions(quitar_espera)()


ESPERA_HTML = ('<div class="espera">⏳ En espera de oponente'
               '<span class="dots"><span>.</span><span>.</span><span>.</span></span></div>')


def quitar_espera():
    try:
        remove("espera")
    except Exception:
        return
    if session_data.own_game:
        toast("¡Tu oponente se unió! Empieza la partida", position="top", duration=4, color="success")


def bot_pensando():
    toast("El bot está pensando...", position="top", duration=1)


def mover_bot(game: Game, nivel: str, aviso):
    inicio = time.time()
    try:
        aviso()
        tablero = game.board
        if game.result is None:
            from bot import desde_chessmaker, elegir_jugada, opcion_chessmaker
            jugada = elegir_jugada(desde_chessmaker(tablero), nivel)
            espera = 0.6 - (time.time() - inicio)
            if espera > 0:
                time.sleep(espera)
            if jugada is not None and game.result is None:
                pieza, opcion = opcion_chessmaker(tablero, jugada)
                if opcion is not None:
                    pieza.move(opcion)
    except Exception as error:  # el bot nunca debe botar la pagina
        print("Error del bot:", repr(error))


def new_game(game_factory: Callable[..., Game], options: list[str], mode: str, piece_urls: dict[str, tuple[str, ...]],
             nivel: str = "600", color: str = "Blancas"):
    game: Game = game_factory(**{option: True for option in options})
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
    else:
        session_data.player = ""

    game.board.subscribe(AfterMoveEvent, for_all_game_sessions(on_after_move), EventPriority.VERY_LOW + 1)
    game.board.subscribe(AfterTurnChangeEvent, for_all_game_sessions(on_after_turn_change))
    game.subscribe(AfterGameEndEvent, for_all_game_sessions(on_game_end))
    if bot_player is not None:
        aviso_pensando = for_all_game_sessions(bot_pensando)

        def turno_bot(event):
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
        put_html(f'<div class="bot-info">🤖 Jugando contra el bot · nivel <b>{nivel}</b></div>')

    initialize_board()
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
        css_style=CSS
    )
    def main():
        put_splash()
        games_to_remove = []
        for game_id, (time_created, game) in public_games.items():
            if time.time() - time_created > 5 * 60:
                games_to_remove.append(game_id)
        for game_id in games_to_remove:
            public_games.pop(game_id)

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

        form_result = input_group("Nueva partida", [
            radio("Modo", MODES, name="mode", value=MODES[0]),
            select("Nivel del bot (solo para jugar contra el bot)", NIVELES, name="nivel", value="600",
                   help_text="Elo aproximado. \"Guerrero\" es el nivel máximo."),
            radio("Juegas con", ["Blancas", "Negras"], name="color", value="Blancas", inline=True),
            actions("Partidas abiertas", [
                {"label": "Unirse a partida abierta", "value": game_id}
                for game_id, (_, public_game) in public_games.items()
            ], name="public_games"),
            actions("-", [
                {"label": "Crear partida", "value": "create"},
            ], name="action"),
        ])

        if form_result["public_games"] is not None:
            public_games.pop(form_result["public_games"])
            join_game(form_result["public_games"])
            return

        new_game(game_factory, [], form_result["mode"], piece_urls,
                 nivel=form_result["nivel"], color=form_result["color"])

    start_server(main, port=port, remote_access=remote_access, debug=debug, cdn=False)


if __name__ == "__main__":
    start_pywebio_chess_server(create_game, piece_urls=PIECE_URLS, port=int(os.environ.get("PORT", "8000")))
