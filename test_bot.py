"""Compara el motor del bot con ChessMaker (jugadas legales identicas) y prueba los niveles."""
import random
import time

from bot import desde_chessmaker, jugadas_legales, elegir_jugada, jugar_bot, NIVELES, LETRAS
from guerrero import create_game

INV = {"Queen": "Q", "Rook": "R", "Bishop": "B", "Knight": "N"}


def jugadas_cm(board):
    res = set()
    for p in board.get_player_pieces(board.current_player):
        a = p.position.y * 8 + p.position.x
        for o in p.get_move_options():
            d = o.position.y * 8 + o.position.x
            ex = o.extra
            tipo = "empuje" if "empuje" in ex else "arrastre" if "arrastre" in ex else "ep" if "en_passant" in ex else "castle" if "castle" in ex else ""
            res.add((a, d, tipo, INV.get(ex.get("promote"))))
    return res


random.seed(3)
diferencias = 0
posiciones = 0
laterales = 0
t0 = time.time()
for partida in range(12):
    g = create_game()
    for ply in range(160):
        if g.result:
            break
        b = g.board
        e = desde_chessmaker(b)
        mio = set(jugadas_legales(e))
        cm = jugadas_cm(b)
        posiciones += 1
        if mio != cm:
            diferencias += 1
            if diferencias <= 5:
                print("DIFERENCIA ply", ply, "solo motor:", mio - cm, "solo chessmaker:", cm - mio)
        lat = [j for j in mio if j[2] in ("empuje", "arrastre")]
        laterales += len(lat)
        # jugar al azar con preferencia por laterales y capturas para explorar
        opciones = list(cm)
        if lat and random.random() < 0.5:
            j = random.choice(lat)
        else:
            j = random.choice(opciones)
        from bot import opcion_chessmaker
        pieza, o = opcion_chessmaker(b, j)
        pieza.move(o)
print(f"{posiciones} posiciones comparadas, {diferencias} diferencias, {laterales} maniobras laterales vistas, {time.time()-t0:.0f}s")

# Niveles: cada uno debe devolver jugada legal y medir tiempo
g = create_game()
for nivel in NIVELES:
    e = desde_chessmaker(g.board)
    t = time.time()
    j = elegir_jugada(e, nivel)
    print(f"nivel {nivel:>8}: jugada {j} en {time.time()-t:.2f}s")

# Partida bot vs bot completa (Guerrero vs 600) para estabilidad
g = create_game()
t = time.time()
for ply in range(200):
    if g.result:
        break
    nivel = "Guerrero" if g.board.current_player.name == "white" else "600"
    jugar_bot(g.board, nivel)
print("Guerrero (blancas) vs 600:", g.result, "en", ply, "medias jugadas", f"{time.time()-t:.0f}s")
raise SystemExit(1 if diferencias else 0)
