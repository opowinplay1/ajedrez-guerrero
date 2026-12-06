"""Reloj de ajedrez por partida (base + incremento), como en chess.com."""
import threading
import time

# (valor, etiqueta). El valor es "minutos+incremento"; "0" = sin limite.
TIEMPOS = [
    ("1+0", "Bala · 1 min"),
    ("2+1", "Bala · 2 | 1"),
    ("3+0", "Blitz · 3 min"),
    ("3+2", "Blitz · 3 | 2"),
    ("5+0", "Blitz · 5 min"),
    ("10+0", "Rápida · 10 min"),
    ("15+10", "Rápida · 15 | 10"),
    ("30+0", "Clásica · 30 min"),
    ("0", "Sin límite de tiempo"),
]
VALORES = [v for v, _ in TIEMPOS]
ETIQUETAS = dict(TIEMPOS)


def texto_corto(valor: str) -> str:
    if valor == "0":
        return "sin tiempo"
    m, i = valor.split("+")
    return f"{m} min" if i == "0" else f"{m} | {i}"


class Reloj:
    def __init__(self, valor: str):
        m, i = valor.split("+")
        self.valor = valor
        self.inc = float(i)
        self.t = {"white": float(m) * 60, "black": float(m) * 60}
        self.turno = "white"
        self.desde = None      # el reloj empieza a correr tras la primera jugada de las blancas
        self.parado = False
        self.lock = threading.Lock()

    def restante(self, lado: str) -> float:
        with self.lock:
            return self._restante(lado)

    def _restante(self, lado):
        r = self.t[lado]
        if lado == self.turno and self.desde is not None and not self.parado:
            r -= time.time() - self.desde
        return max(0.0, r)

    def cambio_turno(self, nuevo: str):
        with self.lock:
            if self.parado or nuevo == self.turno:
                return
            anterior = self.turno
            ahora = time.time()
            if self.desde is not None:
                self.t[anterior] = max(0.0, self.t[anterior] - (ahora - self.desde)) + self.inc
            self.turno = nuevo
            self.desde = ahora

    def detener(self):
        with self.lock:
            if not self.parado and self.desde is not None:
                self.t[self.turno] = self._restante(self.turno)
            self.parado = True

    def estado(self) -> dict:
        with self.lock:
            return {"w": round(self._restante("white") * 1000), "b": round(self._restante("black") * 1000),
                    "turno": "w" if self.turno == "white" else "b",
                    "corre": self.desde is not None and not self.parado}
