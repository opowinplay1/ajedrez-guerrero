"""Revision de la partida al estilo chess.com: notacion de cada jugada, calificacion y precision."""
import math
import time

import bot
from bot import (Buscador, SinTiempo, MATE, VALOR, atacada, en_jaque, es_blanca, jugadas_legales, mover, _orden)

FIGURA = {"K": "R", "Q": "D", "R": "T", "B": "A", "N": "C", "G": "G", "P": ""}   # notacion en espanol

CLASES = {
    # clave: (nombre, simbolo, color)
    "brillante": ("Brillante", "!!", "#1bada6"),
    "genial": ("Genial", "!", "#5c8bb0"),
    "mejor": ("Mejor", "★", "#81b64c"),
    "excelente": ("Excelente", "✓✓", "#96bc4b"),
    "buena": ("Buena", "✓", "#95af8a"),
    "forzada": ("Forzada", "□", "#97a1a6"),
    "imprecision": ("Imprecisión", "?!", "#f7c631"),
    "error": ("Error", "?", "#e58f2a"),
    "grave": ("Error grave", "??", "#ca3431"),
}
ORDEN = ["brillante", "genial", "mejor", "excelente", "buena", "forzada", "imprecision", "error", "grave"]


def casilla(i: int) -> str:
    return "abcdefgh"[i % 8] + str(8 - i // 8)


def notacion(e, j) -> str:
    a, d, tipo, corona = j
    b = e.b
    p = b[a]
    t = p.upper()
    if tipo == "castle":
        s = "O-O" if d % 8 == 6 else "O-O-O"
    elif tipo in ("empuje", "arrastre"):
        s = f"G{casilla(a)}-{casilla(d)} ({'empuje' if tipo == 'empuje' else 'arrastre'})"
    else:
        captura = bool(b[d]) or tipo == "ep"
        if t in "PG":
            s = (FIGURA[t] if t == "G" else "") + (casilla(a)[0] if captura else "") + ("x" if captura else "") + casilla(d)
            if t == "G" and not captura:
                s = "G" + casilla(d)
            if corona:
                s += "=" + FIGURA[corona]
        else:
            otros = [k for k in jugadas_legales(e) if k[1] == d and k[0] != a and b[k[0]] == p and k[2] == ""]
            desamb = ""
            if otros:
                if all(o[0] % 8 != a % 8 for o in otros):
                    desamb = casilla(a)[0]
                elif all(o[0] // 8 != a // 8 for o in otros):
                    desamb = casilla(a)[1]
                else:
                    desamb = casilla(a)
            s = FIGURA[t] + desamb + ("x" if captura else "") + casilla(d)
    n = mover(e, j)
    if en_jaque(n):
        s += "#" if not jugadas_legales(n) else "+"
    return s


def jugada_entre(e, siguiente):
    """La jugada legal que lleva del estado e al estado siguiente."""
    for j in jugadas_legales(e):
        n = mover(e, j)
        if n.b == siguiente.b:
            return j
    return None


def ganar_pct(cp: float) -> float:
    cp = max(-2000, min(2000, cp))
    return 50 + 50 * (2 / (1 + math.exp(-0.00368208 * cp)) - 1)


def precision_jugada(perdida_pct: float) -> float:
    return max(0.0, min(100.0, 103.1668 * math.exp(-0.04354 * max(0.0, perdida_pct)) - 3.1669))


def _cp(v):
    if v >= MATE - 500:
        return 2000
    if v <= -(MATE - 500):
        return -2000
    return v


def _es_sacrificio(e, j, n) -> bool:
    a, d, tipo, _ = j
    if tipo in ("empuje", "arrastre", "castle"):
        return False
    p = e.b[a]
    valor = VALOR[p.upper()] if p.upper() != "K" else 0
    if valor < 300:
        return False
    comido = VALOR[e.b[d].upper()] if e.b[d] else 0
    if comido >= valor:
        return False
    rival = "b" if es_blanca(p) else "w"
    yo = "w" if es_blanca(p) else "b"
    if not atacada(n.b, d, rival):
        return False
    # sacrificio: atacada y sin defensa, o atacada por un peon/guerrero (pierde material igual)
    if not atacada(n.b, d, yo):
        return True
    x, y = d % 8, d // 8
    dy = 1 if rival == "w" else -1
    for dx in (-1, 1):
        nx, ny = x + dx, y + dy
        if 0 <= nx <= 7 and 0 <= ny <= 7:
            q = n.b[ny * 8 + nx]
            if q and q.upper() in "PG" and es_blanca(q) == (rival == "w"):
                return True
    return False


def analizar_posicion(e, jugada, tiempo=0.3, prof_max=4):
    jugadas = jugadas_legales(e)
    if len(jugadas) <= 1:
        return {"clase": "forzada", "mejor": None, "perdida": 0.0, "eval": None}
    jugadas.sort(key=lambda j: _orden(e, j))
    busc = Buscador(tiempo)
    res = None
    for prof in range(1, prof_max + 1):
        try:
            puntajes = busc.raiz(e, prof, jugadas)
            mejor_v, mejor_j = puntajes[0]
            if jugada == mejor_j:
                v_jugada = mejor_v
            else:
                n = mover(e, jugada)
                v_jugada = -busc.negamax(n, prof - 1, -(MATE + 1), MATE + 1, 1)
            segunda = None
            if jugada == mejor_j and len(jugadas) > 1:
                resto = [j for _, j in puntajes[1:]]
                segunda = busc.raiz(e, prof, resto)[0][0]
            res = (mejor_v, mejor_j, v_jugada, segunda)
            jugadas = [j for _, j in puntajes]
        except SinTiempo:
            break
    if res is None:
        return {"clase": "buena", "mejor": None, "perdida": 0.0, "eval": None}
    mejor_v, mejor_j, v_jugada, segunda = res
    wb, wj = ganar_pct(_cp(mejor_v)), ganar_pct(_cp(v_jugada))
    perdida = max(0.0, wb - wj)
    n = mover(e, jugada)
    if perdida <= 1.0 or jugada == mejor_j:
        clase = "mejor"
        if _es_sacrificio(e, jugada, n) and wj >= 45 and wb < 97:
            clase = "brillante"
        elif segunda is not None and wb - ganar_pct(_cp(segunda)) >= 18 and 25 <= wb <= 97:
            clase = "genial"
    elif perdida <= 2.5:
        clase = "excelente"
    elif perdida <= 5:
        clase = "buena"
    elif perdida <= 10:
        clase = "imprecision"
    elif perdida <= 20:
        clase = "error"
    else:
        clase = "grave"
    # eval desde el punto de vista de las blancas, tras la jugada
    ev = _cp(v_jugada) if e.turno == "w" else -_cp(v_jugada)
    return {"clase": clase, "mejor": None if jugada == mejor_j else notacion(e, mejor_j), "perdida": perdida, "eval": ev}


def revisar(historia, avance=None, presupuesto=40.0, analizador=None):
    """historia: lista de estados (inicio + uno por jugada). Devuelve dict con jugadas y resumen."""
    n = len(historia) - 1
    t = max(0.08, min(0.4, presupuesto / max(1, n)))
    jugadas = []
    for i in range(n):
        e, sig = historia[i], historia[i + 1]
        j = jugada_entre(e, sig)
        if j is None:
            continue
        info = (analizador or (lambda e_, j_, t_: analizar_posicion(e_, j_, tiempo=t_)))(e, j, t)
        info.update({"san": notacion(e, j), "color": e.turno, "num": i // 2 + 1})
        jugadas.append(info)
        if avance:
            avance(i + 1, n)
    resumen = {}
    for color in ("w", "b"):
        mias = [m for m in jugadas if m["color"] == color]
        conteo = {c: sum(1 for m in mias if m["clase"] == c) for c in ORDEN}
        precisiones = [precision_jugada(m["perdida"]) for m in mias if m["clase"] != "forzada"]
        prec = sum(precisiones) / len(precisiones) if precisiones else 100.0
        resumen[color] = {"conteo": conteo, "precision": round(prec, 1)}
    return {"jugadas": jugadas, "resumen": resumen}
