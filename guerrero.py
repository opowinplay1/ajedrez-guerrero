"""
Ajedrez Guerrero - reglas del juego sobre ChessMaker.

Reglamento: David Fano Ramos.
Ajedrez normal + 2 Guerreros por bando (b2/g2 y b7/g7) que se mueven como peones
y pueden empujar o arrastrar lateralmente a un peon propio.
"""
from contextlib import contextmanager
from itertools import cycle

from chessmaker.chess.base.board import Board
from chessmaker.chess.base.game import Game
from chessmaker.chess.base.move_option import MoveOption
from chessmaker.chess.base.piece import BeforeMoveEvent, AfterMoveEvent
from chessmaker.chess.base.player import Player
from chessmaker.chess.base.position import Position
from chessmaker.chess.base.square import Square
from chessmaker.chess.piece_utils import is_in_board
from chessmaker.chess.pieces import Bishop, King, Knight, Pawn, Queen, Rook
from chessmaker.chess.results import stalemate, checkmate, no_kings

# ---------------------------------------------------------------------------
# Mientras se calcula si un rey esta atacado no hace falta generar las maniobras
# laterales (nunca capturan). Ademas evita recursion infinita con la condicion 7.
_ATTACK_SCAN_DEPTH = 0


@contextmanager
def _attack_scan():
    global _ATTACK_SCAN_DEPTH
    _ATTACK_SCAN_DEPTH += 1
    try:
        yield
    finally:
        _ATTACK_SCAN_DEPTH -= 1


class GuerreroKing(King):
    """Rey con dos correcciones al ajedrez tradicional respecto de ChessMaker:
    - El jaque se detecta aunque lo de una pieza clavada.
    - No se puede enrocar estando en jaque ni atravesando una casilla atacada."""

    def is_attacked(self) -> bool:
        with _attack_scan():
            if self._attackable:
                return super().is_attacked()
            # En el tablero real las jugadas rivales vienen filtradas por la clavada;
            # para ver si hay jaque se usan las jugadas sin filtrar (copia del tablero).
            with self._make_kings_attackable():
                board_clone = self.board.clone()
            return board_clone[self.position].piece.is_attacked()

    def _get_move_options(self):
        move_options = list(super()._get_move_options())
        castles = [o for o in move_options if "castle" in o.extra]
        if not castles or _ATTACK_SCAN_DEPTH > 0:
            return move_options
        if self.is_attacked():
            return [o for o in move_options if "castle" not in o.extra]
        for option in castles:
            middle = Position((self.position.x + option.position.x) // 2, self.position.y)
            if self._is_attacked_after_move(self, MoveOption(middle)):
                move_options.remove(option)
        return move_options

    def clone(self):
        return GuerreroKing(self.player, self._moved, attackable=self._attackable,
                            castling_directions=self._castling_directions)


EMPUJE = "empuje"
ARRASTRE = "arrastre"


class Guerrero(Pawn):
    """Se mueve, captura y corona como un peon. Ademas puede empujar o arrastrar
    lateralmente a un peon propio (reglas 3, 4 y 5 del reglamento)."""

    @classmethod
    @property
    def name(cls):
        return "Guerrero"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._lateral_in_progress = False

    # ---------------------------------------------------------------- movimientos
    def _get_move_options(self):
        move_options = list(super()._get_move_options())
        if _ATTACK_SCAN_DEPTH == 0:
            move_options += self._lateral_move_options()
        return move_options

    def _is_own_pawn(self, position: Position) -> bool:
        if not is_in_board(self.board, position):
            return False
        piece = self.board[position].piece
        # Solo peones propios: nunca otras piezas ni otros Guerreros.
        return isinstance(piece, Pawn) and not isinstance(piece, Guerrero) and piece.player == self.player

    def _is_empty(self, position: Position) -> bool:
        return is_in_board(self.board, position) and self.board[position].piece is None

    def _is_free_or_outside(self, position: Position) -> bool:
        # Condicion 5: no puede haber pieza en la casilla contigua horizontal.
        # Fuera del tablero no hay pieza.
        return not is_in_board(self.board, position) or self.board[position].piece is None

    def _lateral_move_options(self):
        pos = self.position
        candidates = []
        for d in (1, -1):
            # 3.1 Empuje: peon propio al lado (pos+d) pasa a pos+2d, Guerrero ocupa pos+d.
            if (self._is_own_pawn(pos.offset(d, 0))
                    and self._is_empty(pos.offset(2 * d, 0))
                    and self._is_free_or_outside(pos.offset(3 * d, 0))):
                candidates.append(MoveOption(pos.offset(d, 0), extra={EMPUJE: "→" if d == 1 else "←"}))

            # 3.2 Arrastre: Guerrero va a pos+d, peon que estaba en pos-d pasa a pos.
            if (self._is_own_pawn(pos.offset(-d, 0))
                    and self._is_empty(pos.offset(d, 0))
                    and self._is_free_or_outside(pos.offset(2 * d, 0))):
                candidates.append(MoveOption(pos.offset(d, 0), extra={ARRASTRE: "→" if d == 1 else "←"}))

        if not candidates:
            return []

        # Condicion 7: no se puede hacer la maniobra si el propio rey esta en jaque.
        # (La condicion 8, no dejar al rey en jaque, la aplica el rey a todas las jugadas.)
        for piece in self.board.get_player_pieces(self.player):
            if isinstance(piece, King) and piece.is_attacked():
                return []
        return candidates

    # ---------------------------------------------------------------- ejecutar
    def move(self, move_option: MoveOption):
        extra = move_option.extra
        if EMPUJE not in extra and ARRASTRE not in extra:
            return super().move(move_option)

        before = BeforeMoveEvent(self, move_option)
        self._lateral_in_progress = True
        try:
            self.publish(before)
            if before.cancelled:
                return
            move_option = before.move_option

            board = self.board
            origin = self.position
            target = move_option.position
            d = 1 if target.x > origin.x else -1

            if EMPUJE in extra:
                pawn_from = origin.offset(d, 0)
                pawn_to = origin.offset(2 * d, 0)
                pawn = board[pawn_from].piece
                board[pawn_to].piece = pawn
                board[pawn_from].piece = self
                board[origin].piece = None
            else:
                pawn_from = origin.offset(-d, 0)
                pawn = board[pawn_from].piece
                board[target].piece = self
                board[origin].piece = pawn
                board[pawn_from].piece = None

            self.publish(AfterMoveEvent(self, move_option))
        finally:
            self._lateral_in_progress = False

    # La maniobra lateral no cuenta como avance del peon: no le quita el doble paso
    # inicial ni habilita capturas al paso.
    def _on_before_move(self, event):
        if self._lateral_in_progress:
            return
        super()._on_before_move(event)

    def _on_after_move(self, event):
        if self._lateral_in_progress:
            return
        super()._on_after_move(event)

    def clone(self):
        return Guerrero(self.player, self._direction, list(self.promotions.values()),
                        self._moved_turns_ago, self._last_position)


# ---------------------------------------------------------------------------
NOMBRES = {"white": "Blancas", "black": "Negras"}


def _traducir_resultado(texto: str) -> str:
    if texto.startswith("Checkmate"):
        perdedor = texto.split(" - ")[1].split(" ")[0]
        ganador = "Negras" if perdedor == "white" else "Blancas"
        return f"¡Jaque mate! Ganan las {ganador}"
    if texto.startswith("Stalemate"):
        return "Tablas por ahogado"
    if texto.startswith("Repetition"):
        return "Tablas por triple repetición"
    if "move rule" in texto:
        return "Tablas por la regla de los 50 movimientos"
    return texto


def _material_insuficiente(board: Board) -> bool:
    """Tablas si ningun bando puede dar mate: K-K, K+alfil-K, K+caballo-K,
    o solo alfiles del mismo color de casilla."""
    otras = [p for p in board.get_pieces() if not isinstance(p, King)]
    if not otras:
        return True
    if len(otras) == 1 and isinstance(otras[0], (Bishop, Knight)):
        return True
    if all(isinstance(p, Bishop) for p in otras):
        colores = {(p.position.x + p.position.y) % 2 for p in otras}
        return len(colores) == 1
    return False


class ResultadoGuerrero:
    """Fin de partida: mate, ahogado, triple repeticion, 50 movimientos y material insuficiente."""

    def __init__(self):
        self.repeticiones = {}
        self.medias_jugadas_sin_avance = 0
        self.ultima_foto = None

    @staticmethod
    def _clave_posicion(board: Board):
        casillas = []
        for y in range(board.size[1]):
            for x in range(board.size[0]):
                p = board[Position(x, y)].piece
                if p is None:
                    casillas.append(None)
                else:
                    # Los derechos de enroque tambien cuentan para la repeticion.
                    movido = getattr(p, "_moved", None) if isinstance(p, King) else getattr(p, "moved", None)
                    casillas.append((p.name, p.player.name, movido if isinstance(p, (King, Rook)) else None))
        return board.current_player.name, tuple(casillas)

    @staticmethod
    def _foto(board: Board):
        # Cantidad de piezas (capturas) y posicion de cada peon/guerrero (avances).
        piezas = list(board.get_pieces())
        peones = frozenset((id(p), p.position) for p in piezas if isinstance(p, Pawn))
        return len(piezas), peones

    def registrar_inicio(self, board: Board):
        clave = self._clave_posicion(board)
        self.repeticiones[clave] = 1
        self.ultima_foto = self._foto(board)

    def __call__(self, board: Board):
        resultado = no_kings(board)
        if resultado:
            return _traducir_resultado(resultado)
        from bot import legales_de_tablero, en_jaque
        estado, jugadas = legales_de_tablero(board)
        if not jugadas:
            if en_jaque(estado):
                ganador = "Negras" if estado.turno == "w" else "Blancas"
                return f"¡Jaque mate! Ganan las {ganador}"
            return "Tablas por ahogado"

        foto = self._foto(board)
        if self.ultima_foto is not None and foto != self.ultima_foto:
            self.medias_jugadas_sin_avance = 0
            self.repeticiones = {}
        else:
            self.medias_jugadas_sin_avance += 1
        self.ultima_foto = foto

        clave = self._clave_posicion(board)
        self.repeticiones[clave] = self.repeticiones.get(clave, 0) + 1
        if self.repeticiones[clave] >= 3:
            return "Tablas por triple repetición"
        if self.medias_jugadas_sin_avance >= 100:
            return "Tablas por la regla de los 50 movimientos"
        if _material_insuficiente(board):
            return "Tablas por material insuficiente"
        return None


def create_game(**_options) -> Game:
    white = Player("white")
    black = Player("black")

    promociones = [Queen, Rook, Bishop, Knight]

    def peon(player):
        d = Pawn.Direction.UP if player == white else Pawn.Direction.DOWN
        return Pawn(player, d, promotions=promociones)

    def guerrero(player):
        d = Pawn.Direction.UP if player == white else Pawn.Direction.DOWN
        return Guerrero(player, d, promotions=promociones)

    fila_piezas = [Rook, Knight, Bishop, Queen, GuerreroKing, Bishop, Knight, Rook]
    # Guerreros en las columnas b y g (indices 1 y 6).
    fila_peones = [peon, guerrero, peon, peon, peon, peon, guerrero, peon]

    squares = [
        [Square(p(black)) for p in fila_piezas],
        [Square(p(black)) for p in fila_peones],
        *[[Square() for _ in range(8)] for _ in range(4)],
        [Square(p(white)) for p in fila_peones],
        [Square(p(white)) for p in fila_piezas],
    ]

    board = Board(squares=squares, players=[white, black], turn_iterator=cycle([white, black]))
    resultado = ResultadoGuerrero()
    resultado.registrar_inicio(board)
    return Game(board=board, get_result=resultado)
