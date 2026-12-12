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
        if _peon_propio(b, x + d, y, blanca) and _vacia(b, x + 2 * d, y):
            res.append((sq, y * 8 + x + d, "empuje", None))
        # Arrastre: guerrero a x+d; peon de x-d pasa a x
        if _peon_propio(b, x - d, y, blanca) and _vacia(b, x + d, y):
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
# Bonus de peon pasado segun cuanto ha avanzado (0 = casilla inicial)
PASADO = [0, 12, 20, 35, 60, 95, 140, 0]


def evaluar(e):
    """Puntaje desde el punto de vista del bando que mueve.

    Ademas de material y posicion, valora lo que hace especial al Guerrero:
    peones pasados (el Guerrero puede llevar un peon a una columna libre),
    estructura de peones, y Guerreros con maniobras disponibles junto a sus peones."""
    s = 0
    b = e.b
    # columnas con peones (P y G cuentan como peones) y fila mas adelantada/atrasada por columna
    col_w = [0] * 8
    col_b = [0] * 8
    for sq in range(64):
        p = b[sq]
        if p in ("P", "G"):
            col_w[sq % 8] += 1
        elif p in ("p", "g"):
            col_b[sq % 8] += 1
    for sq in range(64):
        p = b[sq]
        if not p:
            continue
        t = p.upper()
        v = VALOR[t]
        x, y = sq % 8, sq // 8
        blanca = p.isupper()
        if t in "PG":
            avance = (6 - y) if blanca else (y - 1)
            v += avance * 6
            if 2 <= x <= 5:
                v += 4
            propias = col_w if blanca else col_b
            rivales = col_b if blanca else col_w
            if propias[x] > 1:
                v -= 12                      # doblado
            if (x == 0 or not propias[x - 1]) and (x == 7 or not propias[x + 1]):
                v -= 10                      # aislado
            # pasado: ningun peon rival delante en su columna ni en las vecinas
            pasado = True
            for cx in (x - 1, x, x + 1):
                if 0 <= cx <= 7 and rivales[cx]:
                    rango = range(y - 1, -1, -1) if blanca else range(y + 1, 8)
                    for cy in rango:
                        q = b[cy * 8 + cx]
                        if q and q.upper() in "PG" and q.isupper() != blanca:
                            pasado = False
                            break
                    if not pasado:
                        break
            if pasado:
                v += PASADO[max(0, min(7, avance))]
            if t == "G":
                # un Guerrero vale mas cuando tiene peones propios al lado para maniobrar
                for dx in (-1, 1):
                    nx = x + dx
                    if 0 <= nx <= 7:
                        q = b[y * 8 + nx]
                        if q and q.upper() == "P" and q.isupper() == blanca:
                            v += 8
                            fx = nx + dx          # hay espacio para empujar
                            if 0 <= fx <= 7 and not b[y * 8 + fx]:
                                v += 6
                            ax = x - dx           # hay espacio para arrastrar
                            if 0 <= ax <= 7 and not b[y * 8 + ax]:
                                v += 4
        elif t in "NB":
            v += CENTRO[sq] * 8
        elif t == "Q":
            v += CENTRO[sq] * 2
        elif t == "K":
            fila_base = 7 if blanca else 0
            v += 15 if y == fila_base else -10
        s += v if blanca else -v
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
    if tipo in ("empuje", "arrastre"):
        puntaje += 60          # probar pronto las maniobras del Guerrero
        b = e.b
        a_peon = d + (1 if d % 8 > a % 8 else -1) if tipo == "empuje" else a - (1 if d % 8 > a % 8 else -1)
        # mejor aun si el peon que se mueve estaba atacado por un peon rival
        y, x = a_peon // 8, a_peon % 8
        dy = -1 if es_blanca(b[a]) else 1
        for dx in (-1, 1):
            nx, ny = x + dx, y + dy
            if 0 <= nx <= 7 and 0 <= ny <= 7:
                q = b[ny * 8 + nx]
                if q and q.upper() in "PG" and es_blanca(q) != es_blanca(b[a]):
                    puntaje += 200
    return -puntaje


class SinTiempo(Exception):
    pass


class Buscador:
    """Alfa-beta con tabla de transposicion, jugadas asesinas e historial: ve mas hondo en el mismo tiempo."""
    EXACTO, COTA_INF, COTA_SUP = 0, 1, 2

    def __init__(self, limite_s, ruido=0):
        self.fin = time.time() + limite_s
        self.ruido = ruido
        self.nodos = 0
        self.tt = {}
        self.asesinas = {}
        self.historial = {}

    def revisar(self):
        self.nodos += 1
        if self.nodos % 512 == 0 and time.time() > self.fin:
            raise SinTiempo

    @staticmethod
    def _clave(e):
        return ("".join(c or "." for c in e.b), e.turno, "".join(sorted(e.enroques)), e.ep)

    def _ordenar(self, e, jugadas, ply, tt_mejor):
        asesinas = self.asesinas.get(ply, ())
        hist = self.historial

        def puntaje(j):
            if j == tt_mejor:
                return -10 ** 7
            p = _orden(e, j)
            if p == 0 or p > -50:                 # jugada tranquila
                if j in asesinas:
                    p -= 5000
                p -= hist.get((j[0], j[1]), 0)
            return p
        jugadas.sort(key=puntaje)

    def quiescencia(self, e, alfa, beta, prof=0):
        self.revisar()
        quieto = evaluar(e)
        if quieto >= beta:
            return quieto
        alfa = max(alfa, quieto)
        if prof > 5:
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

    def negamax(self, e, prof, alfa, beta, ply, extensiones=0):
        self.revisar()
        jaque = en_jaque(e)
        if jaque and extensiones < 3:            # en jaque se mira una jugada mas
            prof += 1
            extensiones += 1
        if prof <= 0:
            return self.quiescencia(e, alfa, beta)
        alfa0 = alfa
        clave = self._clave(e)
        entrada = self.tt.get(clave)
        tt_mejor = None
        if entrada is not None:
            p_tt, v_tt, tipo_tt, tt_mejor = entrada
            if p_tt >= prof and abs(v_tt) < MATE - 500:
                if tipo_tt == self.EXACTO:
                    return v_tt
                if tipo_tt == self.COTA_INF and v_tt >= beta:
                    return v_tt
                if tipo_tt == self.COTA_SUP and v_tt <= alfa:
                    return v_tt
        jugadas = pseudo_jugadas(e)
        self._ordenar(e, jugadas, ply, tt_mejor)
        hubo = False
        mejor, mejor_j = -MATE, None
        for j in jugadas:
            n = mover(e, j)
            if en_jaque(n, e.turno):
                continue
            hubo = True
            v = -self.negamax(n, prof - 1, -beta, -alfa, ply + 1, extensiones)
            if v > mejor:
                mejor, mejor_j = v, j
            if v > alfa:
                alfa = v
            if alfa >= beta:
                if not e.b[j[1]] and j[2] not in ("ep",):
                    lista = self.asesinas.setdefault(ply, [])
                    if j not in lista:
                        lista.insert(0, j)
                        del lista[2:]
                    self.historial[(j[0], j[1])] = self.historial.get((j[0], j[1]), 0) + prof * prof
                break
        if not hubo:
            return -(MATE - ply) if jaque else 0
        tipo = self.EXACTO if alfa0 < mejor < beta else (self.COTA_INF if mejor >= beta else self.COTA_SUP)
        if len(self.tt) < 400000:
            self.tt[clave] = (prof, mejor, tipo, mejor_j)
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
NIVELES = [str(n) for n in range(100, 2100, 100)] + ["Guerrero"]


def _config(nivel):
    n = 2000 if nivel == "Guerrero" else int(nivel)   # Guerrero = la maxima fuerza, igual que 2000
    if n >= 2000:
        # 2000: sin azar ni despistes, busca lo mas hondo posible -> siempre su mejor jugada
        return dict(azar=0.0, prof_max=8, tiempo=2.2, ruido=0)
    if n > 1200:
        # 1300..1900: cada nivel busca mas hondo, piensa mas y se despista menos
        prof = 3 + (n - 1200) // 200                  # 1300 -> 3, 1400 -> 4, 1600 -> 5, 1800 -> 7
        ruido = (2000 - n) // 40                      # 1300 -> 17, 1900 -> 2 centipeones
        tiempo = 1.5 + (n - 1200) / 1000              # 1300 -> 1.6 s, 1900 -> 2.2 s
        return dict(azar=0.0, prof_max=prof, tiempo=tiempo, ruido=ruido)
    azar = max(0.0, 0.72 - n / 1300)          # 100 -> 0.64, 600 -> 0.26, 1000+ -> 0.0
    prof = 1 if n <= 300 else 2 if n <= 700 else 3
    ruido = max(0, (1300 - n) // 6)           # centipeones de "despiste"
    return dict(azar=azar, prof_max=prof, tiempo=1.2, ruido=ruido)


def elegir_jugada(e, nivel, limite=None):
    jugadas = jugadas_legales(e)
    if not jugadas:
        return None
    cfg = _config(nivel)
    if random.random() < cfg["azar"]:
        laterales = [j for j in jugadas if j[2] in ("empuje", "arrastre")]
        if laterales and random.random() < 0.35:
            return random.choice(laterales)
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
