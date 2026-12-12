"""Calculos pesados (bot y revision) en un proceso aparte.

Asi el servidor web nunca se queda sin tiempo para atender las conexiones: antes, mientras el bot
pensaba, el servidor (con muy poca CPU) no alcanzaba a responder y el navegador perdia la conexion."""
import os
import random
import threading
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp

_pool = None
_lock = threading.Lock()


def _iniciar_trabajador():
    try:
        os.nice(10)          # el servidor web tiene prioridad sobre el calculo
    except Exception:
        pass


def _pool_activo():
    global _pool
    with _lock:
        if _pool is None:
            _pool = ProcessPoolExecutor(max_workers=1, mp_context=mp.get_context("spawn"),
                                        initializer=_iniciar_trabajador)
        return _pool


def _reiniciar():
    global _pool
    with _lock:
        try:
            if _pool is not None:
                _pool.shutdown(wait=False, cancel_futures=True)
        except Exception:
            pass
        _pool = None


def _tarea_bot(estado, nivel, limite):
    from bot import elegir_jugada
    return elegir_jugada(estado, nivel, limite)


def _tarea_analisis(estado, jugada, tiempo):
    from revision import analizar_posicion
    return analizar_posicion(estado, jugada, tiempo=tiempo)


def jugada_bot(estado, nivel, limite=None):
    """Jugada del bot calculada fuera del servidor web. Si algo falla, una jugada legal cualquiera."""
    try:
        fut = _pool_activo().submit(_tarea_bot, estado, nivel, limite)
        return fut.result(timeout=30)
    except Exception as error:
        print("Calculo del bot fallo, se reinicia el proceso:", repr(error))
        _reiniciar()
        from bot import jugadas_legales
        jugadas = jugadas_legales(estado)
        return random.choice(jugadas) if jugadas else None


def analizar(estado, jugada, tiempo):
    try:
        return _pool_activo().submit(_tarea_analisis, estado, jugada, tiempo).result(timeout=30)
    except Exception as error:
        print("Analisis fallo:", repr(error))
        _reiniciar()
        return {"clase": "buena", "mejor": None, "perdida": 0.0, "eval": None}


def precalentar():
    """Arranca el proceso de calculo al iniciar el servidor (para que la primera jugada no tarde)."""
    try:
        _pool_activo().submit(int, 0).result(timeout=60)
    except Exception as error:
        print("No se pudo precalentar el calculo:", repr(error))
