"""
Bot del Ajedrez Guerrero: motor propio (rapido) con todas las reglas, mas niveles de juego.

Tablero: lista de 64 casillas, indice = y*8 + x, con y=0 la fila 8 (igual que ChessMaker).
Mayusculas = blancas, minusculas = negras. P peon, G guerrero, N, B, R, Q, K.
"""
import random
import time

N_OFFS = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
K_OFFS = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]
DIAG = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
ORTH = [(1, 0), (-1, 0), (0, 1), (0, -1)]

VALOR = {"P": 100, "G": 115, "N": 320, "B": 335, "R": 500, "Q": 900, "K": 0}
MATE = 100000

# Centralizacion simple (0..3) para caballos y alfiles
CENTRO = [min(x, 7 - x, y, 7 - y) for y in range(8) for x in range(8)]


def es_blanca(p):
    return p.isupper()


def color_de(p):
    return "w" if p.isupper() else "b"


def dentro(x, y):
    return 0 <= x < 8 and 0 <= y < 8


class Estado:
    __slots__ = ("b", "turno", "enroques", "ep")

    def __init__(self, b, turno, enroques, ep):
        self.b = b              # lista de 64 str ('' vacia)
        self.turno = turno      # 'w' o 'b'
        self.enroques = enroques  # set de {'wK','wQ','bK','bQ'}
        self.ep = ep            # indice de casilla de captura al paso, o None


# ---------------------------------------------------------------- ataques
def atacada(b, sq, por):
    """¿La casilla sq esta atacada por el color 'por'?"""
    x, y = sq % 8, sq // 8
    blanca = por == "w"
    # peones y guerreros (capturan en diagonal hacia adelante)
    dy = 1 if blanca else -1  # el atacante esta una fila "atras" respecto de su avance
    for dx in (-1, 1):
        ax, ay = x + dx, y + dy
        if dentro(ax, ay):
            p = b[ay * 8 + ax]
            if p and es_blanca(p) == blanca and p.upper() in "PG":
                return True
    for dx, dy2 in N_OFFS:
        ax, ay = x + dx, y + dy2
        if dentro(ax, ay):
            p = b[ay * 8 + ax]
            if p and es_blanca(p) == blanca and p.upper() == "N":
                return True
    for dx, dy2 in K_OFFS:
        ax, ay = x + dx, y + dy2
        if dentro(ax, ay):
            p = b[ay * 8 + ax]
            if p and es_blanca(p) == blanca and p.upper() == "K":
                return True
    for dirs, tipos in ((DIAG, "BQ"), (ORTH, "RQ")):
        for dx, dy2 in dirs:
            ax, ay = x + dx, y + dy2
            while dentro(ax, ay):
                p = b[ay * 8 + ax]
                if p:
                    if es_blanca(p) == blanca and p.upper() in tipos:
                        return True
                    break
                ax += dx
                ay += dy2
    return False


def rey(b, color):
    k = "K" if color == "w" else "k"
    try:
        return b.index(k)
    except ValueError:
        return -1


def en_jaque(e, color=None):
    color = color or e.turno
    k = rey(e.b, color)
    return k >= 0 and atacada(e.b, k, "b" if color == "w" else "w")


# ---------------------------------------------------------------- jugadas
# Jugada: (desde, hasta, tipo, corona) tipo: '', 'ep', 'castle', 'empuje', 'arrastre'
def pseudo_jugadas(e):
    b, turno = e.b, e.turno
    blanca = turno == "w"
    jugadas = []
    jaque = None
    for sq in range(64):
        p = b[sq]
        if not p or es_blanca(p) != blanca:
            continue
        t = p.upper()
        x, y = sq % 8, sq // 8
        if t in "PG":
            d = -1 if blanca else 1
            fila_ini = 6 if blanca else 1
            fila_cor = 0 if blanca else 7
            ny = y + d
            if dentro(x, ny) and not b[ny * 8 + x]:
                _agregar_peon(jugadas, sq, ny * 8 + x, ny == fila_cor)
                if y == fila_ini and not b[(y + 2 * d) * 8 + x]:
                    jugadas.append((sq, (y + 2 * d) * 8 + x, "", None))
            for dx in (-1, 1):
                nx = x + dx
                if dentro(nx, ny):
                    dst = ny * 8 + nx
                    q = b[dst]
                    if q and es_blanca(q) != blanca:
                        _agregar_peon(jugadas, sq, dst, ny == fila_cor)
                    elif dst == e.ep:
                        jugadas.append((sq, dst, "ep", None))
            if t == "G":
                if jaque is None:
                    jaque = en_jaque(e)
                if not jaque:
                    jugadas.extend(_laterales(b, sq, blanca))
        elif t == "N":
            for dx, dy in N_OFFS:
                nx, ny = x + dx, y + dy
                if dentro(nx, ny):
                    q = b[ny * 8 + nx]
                    if not q or es_blanca(q) != blanca:
                        jugadas.append((sq, ny * 8 + nx, "", None))
        elif t == "K":
            for dx, dy in K_OFFS:
                nx, ny = x + dx, y + dy
                if dentro(nx, ny):
                    q = b[ny * 8 + nx]
                    if not q or es_blanca(q) != blanca:
                        jugadas.append((sq, ny * 8 + nx, "", None))
            jugadas.extend(_enroques(e, sq, blanca))
        else:
            dirs = DIAG if t == "B" else ORTH if t == "R" else DIAG + ORTH
            for dx, dy in dirs:
                nx, ny = x + dx, y + dy
                while dentro(nx, ny):
                    q = b[ny * 8 + nx]
                    if q:
                        if es_blanca(q) != blanca:
                            jugadas.append((sq, ny * 8 + nx, "", None))
                        break
                    jugadas.append((sq, ny * 8 + nx, "", None))
                    nx += dx
                    ny += dy
    return jugadas


def _agregar_peon(jugadas, a, b_, corona):
    if corona:
        for c in "QRBN":
            jugadas.append((a, b_, "", c))
    else:
        jugadas.append((a, b_, "", None))


def _peon_propio(b, x, y, blanca):
    if not dentro(x, y):
        return False
    p = b[y * 8 + x]
    return bool(p) and p.upper() == "P" and es_blanca(p) == blanca


def _vacia(b, x, y):
    return dentro(x, y) and not b[y * 8 + x]


def _libre_o_fuera(b, x, y):
    return not dentro(x, y) or not b[y * 8 + x]


def _laterales(b, sq, blanca):
    x, y = sq % 8, sq // 8
    res = []
    for d in (1, -1):
        # Empuje: peon en x+d pasa a x+2d; guerrero a x+d
        if _peon_propio(b, x + d, y, blanca) and _vacia(b, x + 2 * d, y) and _libre_o_fuera(b, x + 3 * d, y):
            res.append((sq, y * 8 + x + d, "empuje", None))
        # Arrastre: guerrero a x+d; peon de x-d pasa a x
        if _peon_propio(b, x - d, y, blanca) and _vacia(b, x + d, y) and _libre_o_fuera(b, x + 2 * d, y):
            res.append((sq, y * 8 + x + d, "arrastre", None))
    return res


def _enroques(e, sq, blanca):
    b = e.b
    res = []
    fila = 7 if blanca else 0
    if sq != fila * 8 + 4:
        return res
    rival = "b" if blanca else "w"
    c = "w" if blanca else "b"
    if c + "K" in e.enroques and not b[fila * 8 + 5] and not b[fila * 8 + 6]:
        if not atacada(b, sq, rival) and not atacada(b, fila * 8 + 5, rival):
            res.append((sq, fila * 8 + 6, "castle", None))
    if c + "Q" in e.enroques and not b[fila * 8 + 1] and not b[fila * 8 + 2] and not b[fila * 8 + 3]:
        if not atacada(b, sq, rival) and not atacada(b, fila * 8 + 3, rival):
            res.append((sq, fila * 8 + 2, "castle", None))
    return res


def mover(e, j):
    a, d, tipo, corona = j
    b = e.b[:]
    p = b[a]
    blanca = es_blanca(p)
    ep = None
    enroques = set(e.enroques)
    if tipo == "empuje":
        s = 1 if d % 8 > a % 8 else -1
        b[d + s] = b[d]
        b[d] = p
        b[a] = ""
    elif tipo == "arrastre":
        s = 1 if d % 8 > a % 8 else -1
        b[d] = p
        b[a] = b[a - s]
        b[a - s] = ""
    else:
        captura = b[d]
        b[d] = p
        b[a] = ""
        if tipo == "ep":
            b[(a // 8) * 8 + d % 8] = ""
        elif tipo == "castle":
            fila = a // 8
            if d % 8 == 6:
                b[fila * 8 + 5] = b[fila * 8 + 7]
                b[fila * 8 + 7] = ""
            else:
                b[fila * 8 + 3] = b[fila * 8]
                b[fila * 8] = ""
        if corona:
            b[d] = corona if blanca else corona.lower()
        if p.upper() in "PG" and abs(d // 8 - a // 8) == 2:
            ep = (a + d) // 2
        # derechos de enroque
        if p.upper() == "K":
            enroques.discard(("w" if blanca else "b") + "K")
            enroques.discard(("w" if blanca else "b") + "Q")
        for esquina, derecho in ((63, "wK"), (56, "wQ"), (7, "bK"), (0, "bQ")):
            if a == esquina or d == esquina:
                enroques.discard(derecho)
        del captura
    return Estado(b, "b" if e.turno == "w" else "w", enroques, ep)


def jugadas_legales(e):
    res = []
    for j in pseudo_jugadas(e):
        n = mover(e, j)
        if not en_jaque(n, e.turno):
            res.append(j)
    return res


# ---------------------------------------------------------------- evaluacion
def evaluar(e):
    """Puntaje desde el punto de vista del bando que mueve."""
    s = 0
    b = e.b
    for sq in range(64):
        p = b[sq]
        if not p:
            continue
        t = p.upper()
        v = VALOR[t]
        y = sq // 8
        if t in "PG":
            avance = (6 - y) if p.isupper() else (y - 1)
            v += avance * 6
            if 2 <= sq % 8 <= 5:
                v += 4
        elif t in "NB":
            v += CENTRO[sq] * 8
        elif t == "Q":
            v += CENTRO[sq] * 2
        elif t == "K":
            fila_base = 7 if p.isupper() else 0
            v += 15 if y == fila_base else -10
        s += v if p.isupper() else -v
    return s if e.turno == "w" else -s


def _orden(e, j):
    a, d, tipo, corona = j
    q = e.b[d]
    puntaje = 0
    if q:
        puntaje += 10 * VALOR[q.upper()] - VALOR[e.b[a].upper()]
    if corona == "Q":
        puntaje += 9000
    if tipo == "ep":
        puntaje += 900
    return -puntaje


class SinTiempo(Exception):
    pass


class Buscador:
    def __init__(self, limite_s, ruido=0):
        self.fin = time.time() + limite_s
        self.ruido = ruido
        self.nodos = 0

    def revisar(self):
        self.nodos += 1
        if self.nodos % 512 == 0 and time.time() > self.fin:
            raise SinTiempo

    def quiescencia(self, e, alfa, beta, prof=0):
        self.revisar()
        quieto = evaluar(e)
        if quieto >= beta:
            return quieto
        alfa = max(alfa, quieto)
        if prof > 4:
            return quieto
        capturas = [j for j in pseudo_jugadas(e) if e.b[j[1]] or j[2] == "ep" or j[3] == "Q"]
        capturas.sort(key=lambda j: _orden(e, j))
        for j in capturas:
            n = mover(e, j)
            if en_jaque(n, e.turno):
                continue
            v = -self.quiescencia(n, -beta, -alfa, prof + 1)
            if v >= beta:
                return v
            alfa = max(alfa, v)
        return alfa

    def negamax(self, e, prof, alfa, beta, ply):
        self.revisar()
        if prof <= 0:
            return self.quiescencia(e, alfa, beta)
        jugadas = pseudo_jugadas(e)
        jugadas.sort(key=lambda j: _orden(e, j))
        hubo = False
        mejor = -MATE
        for j in jugadas:
            n = mover(e, j)
            if en_jaque(n, e.turno):
                continue
            hubo = True
            v = -self.negamax(n, prof - 1, -beta, -alfa, ply + 1)
            if v > mejor:
                mejor = v
            if v > alfa:
                alfa = v
            if alfa >= beta:
                break
        if not hubo:
            return -(MATE - ply) if en_jaque(e) else 0
        return mejor

    def raiz(self, e, prof, jugadas):
        puntajes = []
        alfa = -MATE - 1
        for j in jugadas:
            n = mover(e, j)
            v = -self.negamax(n, prof - 1, -(MATE + 1), -alfa, 1)
            if self.ruido:
                v += random.gauss(0, self.ruido)
            puntajes.append((v, j))
            if not self.ruido:
                alfa = max(alfa, v)
        puntajes.sort(key=lambda t: -t[0])
        return puntajes


# ---------------------------------------------------------------- niveles
NIVELES = [str(n) for n in range(100, 1300, 100)] + ["Guerrero"]


def _config(nivel):
    if nivel == "Guerrero":
        return dict(azar=0.0, prof_max=6, tiempo=2.5, ruido=0)
    n = int(nivel)
    azar = max(0.0, 0.85 - n / 1300)          # 100 -> 0.77, 600 -> 0.39, 1200 -> 0.0
    prof = 1 if n <= 400 else 2 if n <= 900 else 3
    ruido = max(0, (1300 - n) // 5)           # centipeones de "despiste"
    return dict(azar=azar, prof_max=prof, tiempo=2.0, ruido=ruido)


def elegir_jugada(e, nivel, limite=None):
    jugadas = jugadas_legales(e)
    if not jugadas:
        return None
    cfg = _config(nivel)
    if random.random() < cfg["azar"]:
        return random.choice(jugadas)
    jugadas.sort(key=lambda j: _orden(e, j))
    tiempo = cfg["tiempo"] if limite is None else max(0.05, min(cfg["tiempo"], limite))
    buscador = Buscador(tiempo, cfg["ruido"])
    mejor = jugadas[0]
    for prof in range(1, cfg["prof_max"] + 1):
        try:
            puntajes = buscador.raiz(e, prof, jugadas)
        except SinTiempo:
            break
        mejor = puntajes[0][1]
        # ordenar la siguiente iteracion con los resultados de esta
        jugadas = [j for _, j in puntajes]
    return mejor


# ---------------------------------------------------------------- puente con ChessMaker
LETRAS = {"Pawn": "P", "Guerrero": "G", "Knight": "N", "Bishop": "B", "Rook": "R", "Queen": "Q", "King": "K"}
NOMBRE_CORONA = {"Q": "Queen", "R": "Rook", "B": "Bishop", "N": "Knight"}


def desde_chessmaker(board):
    from chessmaker.chess.base.position import Position
    b = [""] * 64
    piezas = {}
    for y in range(8):
        for x in range(8):
            p = board[Position(x, y)].piece
            if p is None:
                continue
            letra = LETRAS[p.name]
            b[y * 8 + x] = letra if p.player.name == "white" else letra.lower()
            piezas[y * 8 + x] = p
    turno = "w" if board.current_player.name == "white" else "b"
    enroques = set()
    for color, fila in (("w", 7), ("b", 0)):
        k = piezas.get(fila * 8 + 4)
        if k is not None and LETRAS[k.name] == "K" and not k._moved:
            for lado, col in (("K", 7), ("Q", 0)):
                r = piezas.get(fila * 8 + col)
                if r is not None and LETRAS[r.name] == "R" and not r.moved and (color == "w") == (r.player.name == "white"):
                    enroques.add(color + lado)
    ep = None
    for sq, p in piezas.items():
        if LETRAS[p.name] in "PG" and (p.player.name == "white") != (turno == "w"):
            last = getattr(p, "_last_position", None)
            if last is not None and getattr(p, "_moved_turns_ago", -1) == 1:
                if last.x == p.position.x and abs(last.y - p.position.y) == 2:
                    ep = ((last.y + p.position.y) // 2) * 8 + p.position.x
    return Estado(b, turno, enroques, ep)


def _elegir_opcion(opciones, jugada):
    a, d, tipo, corona = jugada
    for o in opciones:
        if o.position.y * 8 + o.position.x != d:
            continue
        extra = o.extra
        if tipo in ("empuje", "arrastre"):
            if tipo in extra:
                return o
            continue
        if "empuje" in extra or "arrastre" in extra:
            continue
        if corona:
            if extra.get("promote") == NOMBRE_CORONA[corona]:
                return o
            continue
        return o
    return None


def opcion_chessmaker(board, jugada):
    """(pieza, MoveOption) de ChessMaker para la jugada del motor (con el filtro de legalidad de ChessMaker)."""
    from chessmaker.chess.base.position import Position
    a = jugada[0]
    pieza = board[Position(a % 8, a // 8)].piece
    return pieza, _elegir_opcion(pieza.get_move_options(), jugada)


def opcion_rapida(board, jugada):
    """Igual que opcion_chessmaker pero sin el filtro lento: la legalidad ya la garantiza el motor."""
    from chessmaker.chess.base.position import Position
    a = jugada[0]
    pieza = board[Position(a % 8, a // 8)].piece
    opcion = _elegir_opcion(pieza._get_move_options(), jugada)
    if opcion is None:  # respaldo
        opcion = _elegir_opcion(pieza.get_move_options(), jugada)
    return pieza, opcion


def clave_estado(e):
    return (tuple(e.b), e.turno, frozenset(e.enroques), e.ep)


def legales_de_tablero(board):
    """(estado, jugadas legales) del tablero de ChessMaker, con cache para no recalcular en el mismo turno."""
    e = desde_chessmaker(board)
    k = clave_estado(e)
    cache = getattr(board, "_ag_cache", None)
    if cache is not None and cache[0] == k:
        return e, cache[1]
    jugadas = jugadas_legales(e)
    board._ag_cache = (k, jugadas)
    return e, jugadas


def jugar_bot(board, nivel):
    """Calcula y ejecuta la jugada del bot sobre el tablero de ChessMaker. Devuelve True si movio."""
    e = desde_chessmaker(board)
    jugada = elegir_jugada(e, nivel)
    if jugada is None:
        return False
    pieza, opcion = opcion_rapida(board, jugada)
    if opcion is None:
        # No deberia pasar; por seguridad, jugar cualquier jugada legal de ChessMaker.
        for p in board.get_player_pieces(board.current_player):
            opciones = p.get_move_options()
            if opciones:
                p.move(opciones[0])
                return True
        return False
    pieza.move(opcion)
    return True
