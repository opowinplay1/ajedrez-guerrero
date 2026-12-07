"""Pruebas de las reglas del Ajedrez Guerrero. Ejecutar: python test_guerrero.py"""
import random
import time
from itertools import cycle

from chessmaker.chess.base.board import Board
from chessmaker.chess.base.game import Game
from chessmaker.chess.base.player import Player
from chessmaker.chess.base.position import Position
from chessmaker.chess.base.square import Square
from chessmaker.chess.pieces import Pawn, Rook, Queen, Knight, Bishop

from guerrero import Guerrero, GuerreroKing, ResultadoGuerrero, create_game, EMPUJE, ARRASTRE

W, B = Player("white"), Player("black")
PROMO = [Queen, Rook, Bishop, Knight]


def sq(name):
    """'e4' -> Position (y=0 es la fila 8)."""
    return Position(ord(name[0]) - 97, 8 - int(name[1]))


def name(pos):
    return f"{chr(pos.x + 97)}{8 - pos.y}"


def build(pieces, to_move=W):
    """pieces: dict casilla -> codigo. Mayuscula = blancas. P peon, G guerrero, K, Q, R, N, B."""
    grid = [[Square() for _ in range(8)] for _ in range(8)]
    for s, code in pieces.items():
        player = W if code.isupper() else B
        d = Pawn.Direction.UP if player == W else Pawn.Direction.DOWN
        c = code.upper()
        piece = {
            "P": lambda: Pawn(player, d, promotions=PROMO),
            "G": lambda: Guerrero(player, d, promotions=PROMO),
            "K": lambda: GuerreroKing(player, moved=True),
            "Q": lambda: Queen(player), "R": lambda: Rook(player, moved=True),
            "N": lambda: Knight(player), "B": lambda: Bishop(player),
        }[c]()
        p = sq(s)
        grid[p.y][p.x] = Square(piece)
    order = [W, B] if to_move == W else [B, W]
    board = Board(grid, [W, B], cycle(order))
    return Game(board, ResultadoGuerrero())


def opts(game, s):
    piece = game.board[sq(s)].piece
    return piece.get_move_options()


def laterals(game, s):
    return sorted((name(o.position), list(o.extra)[0]) for o in opts(game, s)
                  if EMPUJE in o.extra or ARRASTRE in o.extra)


def do(game, s, target, kind=None):
    piece = game.board[sq(s)].piece
    for o in piece.get_move_options():
        if name(o.position) == target and (kind is None or kind in o.extra):
            piece.move(o)
            return
    raise AssertionError(f"Jugada {s}->{target} {kind} no disponible")


def at(game, s):
    p = game.board[sq(s)].piece
    if p is None:
        return "."
    c = {"Pawn": "P", "Guerrero": "G", "King": "K", "Queen": "Q", "Rook": "R", "Knight": "N", "Bishop": "B"}[p.name]
    return c if p.player.name == "white" else c.lower()


KINGS = {"a1": "K", "h8": "k"}
results = []


def check(label, cond):
    results.append((label, bool(cond)))
    print(("OK   " if cond else "FALLA") + "  " + label)


# 1. Posicion inicial
g = create_game()
check("Inicial: guerreros blancos en b2 y g2", at(g, "b2") == "G" and at(g, "g2") == "G")
check("Inicial: guerreros negros en b7 y g7", at(g, "b7") == "g" and at(g, "g7") == "g")
check("Inicial: resto igual al ajedrez", at(g, "a2") == "P" and at(g, "e1") == "K" and at(g, "d8") == "q")
check("Inicial: guerrero b2 avanza como peon (b3, b4) y sin laterales",
      sorted(name(o.position) for o in opts(g, "b2")) == ["b3", "b4"])

# 2. Empuje del ejemplo del reglamento: G d4, P e4 -> G e4, P f4
g = build({**KINGS, "d4": "G", "e4": "P"})
check("Empuje disponible hacia e4", ("e4", EMPUJE) in laterals(g, "d4"))
do(g, "d4", "e4", EMPUJE)
check("Empuje: G en e4, P en f4, d4 vacia", at(g, "e4") == "G" and at(g, "f4") == "P" and at(g, "d4") == ".")
check("Empuje: pasa el turno a negras", g.board.current_player == B)

# 3. Arrastre del ejemplo: G d4, P e4 -> G c4, P d4
g = build({**KINGS, "d4": "G", "e4": "P"})
check("Arrastre disponible hacia c4", ("c4", ARRASTRE) in laterals(g, "d4"))
do(g, "d4", "c4", ARRASTRE)
check("Arrastre: G en c4, P en d4, e4 vacia", at(g, "c4") == "G" and at(g, "d4") == "P" and at(g, "e4") == ".")

# 4. Basta con que haya espacio: piezas mas alla no bloquean
g = build({**KINGS, "d4": "G", "e4": "P", "g4": "n"})
check("Empuje permitido aunque haya pieza en g4", ("e4", EMPUJE) in laterals(g, "d4"))
g = build({**KINGS, "d4": "G", "e4": "P", "b4": "N"})
check("Arrastre permitido aunque haya pieza en b4", ("c4", ARRASTRE) in laterals(g, "d4"))
g = build({**KINGS, "d4": "G", "e4": "P", "g5": "n", "g3": "r", "c5": "b"})
check("Piezas en diagonal/vertical no bloquean", ("e4", EMPUJE) in laterals(g, "d4")
      and ("c4", ARRASTRE) in laterals(g, "d4"))

# 5. Casilla de destino ocupada (condicion 4) y sin capturas (condicion 9)
g = build({**KINGS, "d4": "G", "e4": "P", "f4": "p"})
check("Empuje imposible si f4 ocupada (sin capturar)", ("e4", EMPUJE) not in laterals(g, "d4"))
g = build({**KINGS, "d4": "G", "e4": "P", "c4": "p"})
check("Arrastre imposible si c4 ocupada (sin capturar)", ("c4", ARRASTRE) not in laterals(g, "d4"))

# 6. Solo peones propios
g = build({**KINGS, "d4": "G", "e4": "p"})
check("No empuja peones rivales", laterals(g, "d4") == [])
g = build({**KINGS, "d4": "G", "e4": "G"})
check("No empuja otros Guerreros", laterals(g, "d4") == [] and laterals(g, "e4") == [])
g = build({**KINGS, "d4": "G", "e4": "N"})
check("No empuja otras piezas", laterals(g, "d4") == [])
g = build({**KINGS, "d4": "G"})
check("No se mueve lateralmente solo", laterals(g, "d4") == [])

# 7. Limites del tablero (condicion 6)
g = build({**KINGS, "g4": "G", "h4": "P"})
check("Empuje fuera del tablero imposible", ("h4", EMPUJE) not in laterals(g, "g4"))
check("Arrastre hacia f4 si posible junto al borde", ("f4", ARRASTRE) in laterals(g, "g4"))
g = build({**KINGS, "a4": "G", "b4": "P"})
check("Arrastre fuera del tablero imposible (G en a4)", laterals(g, "a4") == [("b4", EMPUJE)])

# 8. Rey en jaque: la maniobra solo vale si tapa el jaque
g = build({"e1": "K", "e8": "r", "h8": "k", "c4": "G", "d4": "P"})
check("En jaque: empuje que tapa en e4 permitido, arrastre que no tapa no",
      ("d4", EMPUJE) in laterals(g, "c4") and ("b4", ARRASTRE) not in laterals(g, "c4"))

# 9. No dejar al rey en jaque (condicion 8): G d4 empuja y abre la columna d
g = build({"d1": "K", "d8": "r", "h8": "k", "d4": "G", "e4": "P"})
check("Empuje que destapa jaque no permitido", ("e4", EMPUJE) not in laterals(g, "d4"))
check("Arrastre que mantiene tapada la columna si permitido", ("c4", ARRASTRE) in laterals(g, "d4"))

# 10. Maniobra a la izquierda
g = build({**KINGS, "e4": "G", "d4": "P"})
do(g, "e4", "d4", EMPUJE)
check("Empuje a la izquierda: G d4, P c4", at(g, "d4") == "G" and at(g, "c4") == "P" and at(g, "e4") == ".")

# 11. Negras tambien pueden
g = build({**KINGS, "d5": "g", "e5": "p"}, to_move=B)
do(g, "d5", "c5", ARRASTRE)
check("Negras arrastran: g c5, p d5", at(g, "c5") == "g" and at(g, "d5") == "p")

# 12. Guerrero corona como peon
g = build({**KINGS, "c7": "G"})
promos = sorted(o.extra.get("promote") for o in opts(g, "c7") if name(o.position) == "c8")
check("Guerrero corona (4 opciones)", promos == ["Bishop", "Knight", "Queen", "Rook"])

# 13. Doble paso del peon empujado en su fila inicial
g = build({**KINGS, "d2": "G", "e2": "P"})
do(g, "d2", "e2", EMPUJE)
do(g, "h8", "g8")
check("Peon empujado conserva doble paso", sorted(name(o.position) for o in opts(g, "f2")) == ["f3", "f4"])
check("Guerrero tras maniobra conserva doble paso", sorted(name(o.position) for o in opts(g, "e2") if not o.extra) == ["e3", "e4"])

# 14. Captura al paso del Guerrero (se comporta como peon)
g = build({**KINGS, "e5": "G", "d7": "p"}, to_move=B)
do(g, "d7", "d5")
check("Guerrero captura al paso", any("en_passant" in o.extra for o in opts(g, "e5")))

# 15. Jaque mate detectado
g = build({"h1": "K", "a2": "r", "b8": "r", "a8": "k"}, to_move=B)
do(g, "b8", "b1")
check("Jaque mate detectado y traducido", g.result is not None and "mate" in g.result.lower())


# ---------------------------------------------------------------- reglas tradicionales (regla 6)
from chessmaker.chess.pieces import Rook as _Rook


def build_unmoved(pieces, unmoved, to_move=W):
    g = build(pieces, to_move)
    for s, c in unmoved.items():
        pl = W if c.isupper() else B
        g.board[sq(s)].piece = GuerreroKing(pl) if c.upper() == "K" else _Rook(pl)
    return g


def castles(g, s="e1"):
    return sorted(name(o.position) for o in opts(g, s) if "castle" in o.extra)


check("Enroque corto y largo permitidos", castles(build_unmoved({"a8": "k"}, {"e1": "K", "h1": "R", "a1": "R"})) == ["c1", "g1"])
check("No enrocar estando en jaque", castles(build_unmoved({"a8": "k", "e5": "r"}, {"e1": "K", "h1": "R"})) == [])
check("No enrocar atravesando casilla atacada (f1)", castles(build_unmoved({"a8": "k", "f5": "r"}, {"e1": "K", "h1": "R"})) == [])
check("No enrocar hacia casilla atacada (g1)", castles(build_unmoved({"a8": "k", "g5": "r"}, {"e1": "K", "h1": "R"})) == [])
check("Enroque largo permitido aunque b1 este atacada", castles(build_unmoved({"h8": "k", "b5": "r"}, {"e1": "K", "a1": "R"})) == ["c1"])
check("No enrocar con piezas en medio", castles(build_unmoved({"a8": "k", "f1": "B"}, {"e1": "K", "h1": "R"})) == [])

g = build({"a1": "K", "e1": "R", "h1": "q", "e8": "k"}, to_move=B)
check("Jaque de una pieza clavada se detecta", g.board[sq("e8")].piece.is_attacked())
g = build({"b4": "K", "e1": "R", "e8": "k", "e5": "r"}, to_move=W)
check("Rey no puede ir a casilla atacada por pieza clavada", "b5" not in [name(o.position) for o in opts(g, "b4")])

g = build({"h1": "K", "a8": "k", "g3": "q", "b2": "n"}, to_move=B)
do(g, "b2", "d3")
check("Ahogado = tablas", g.result == "Tablas por ahogado")

g2 = build({"e1": "K", "e8": "k", "d4": "N", "f5": "b"}, to_move=W)
do(g2, "d4", "f5")
check("Material insuficiente (rey y caballo contra rey) = tablas", g2.result == "Tablas por material insuficiente")

g = create_game()
for a, b_ in [("g1", "f3"), ("g8", "f6"), ("f3", "g1"), ("f6", "g8"), ("g1", "f3"), ("g8", "f6"), ("f3", "g1"), ("f6", "g8")]:
    do(g, a, b_)
check("Triple repeticion cuenta la posicion inicial (8 medias jugadas)", g.result == "Tablas por triple repeticion".replace("repeticion", "repetición"))

res = g._get_result.__class__()
res.medias_jugadas_sin_avance = 98
g = build({"a1": "K", "h8": "k", "c3": "R", "f6": "r"})
g._get_result = res
res.ultima_foto = res._foto(g.board)
do(g, "c3", "c4")
check("Regla 50 movimientos: no antes de 100 medias jugadas", g.result is None)
do(g, "f6", "f5")
check("Regla 50 movimientos: tablas a las 100 medias jugadas", g.result == "Tablas por la regla de los 50 movimientos")

# 16. Partidas aleatorias completas (estabilidad y velocidad)
random.seed(7)
laterales_jugadas = 0
inicio = time.time()
for partida in range(3):
    g = create_game()
    for _ in range(120):
        if g.result:
            break
        piezas = list(g.board.get_player_pieces(g.board.current_player))
        jugadas = [(p, o) for p in piezas for o in p.get_move_options()]
        laterales = [(p, o) for p, o in jugadas if EMPUJE in o.extra or ARRASTRE in o.extra]
        p, o = random.choice(laterales) if laterales and random.random() < 0.7 else random.choice(jugadas)
        if o in [x for _, x in laterales]:
            laterales_jugadas += 1
        p.move(o)
duracion = time.time() - inicio
check(f"3 partidas aleatorias sin errores ({laterales_jugadas} maniobras laterales, {duracion:.1f}s)", True)

fallas = [l for l, ok in results if not ok]
print(f"\n{len(results) - len(fallas)}/{len(results)} pruebas OK")
raise SystemExit(1 if fallas else 0)
