# Ajedrez Guerrero

Versión jugable online del **Ajedrez Guerrero** (reglamento de David Fano Ramos), construida sobre [ChessMaker](https://github.com/WolfDWyc/ChessMaker).

## Qué incluye

- Todas las reglas del ajedrez tradicional: jaque, mate, enroque (sin enrocar en jaque ni atravesando casillas atacadas), captura al paso, coronación, y tablas por ahogado, triple repetición, 50 movimientos y material insuficiente.
- Aviso de "¡Jaque!" en pantalla.
- Dos Guerreros por bando (b2/g2 y b7/g7) que se mueven, capturan y coronan como peones.
- Empuje y arrastre laterales con las 9 condiciones del reglamento.
- Modos: dos jugadores en el mismo dispositivo, invitar a un amigo por enlace, partida abierta, o contra el bot.
- Bot con niveles de 100 a 1200 (Elo aproximado) y nivel máximo "Guerrero" (`bot.py`, validado contra las reglas en `test_bot.py`).
- Pantalla de carga y aviso animado "En espera de oponente".

## Archivos

| Archivo | Qué es |
|---|---|
| `guerrero.py` | Las reglas del Guerrero y la posición inicial |
| `app.py` | La página web, en español |
| `piezas.py` | Imágenes de las piezas (SVG) |
| `test_guerrero.py` | 45 pruebas automáticas de las reglas |
| `render.yaml` | Configuración para publicar en Render |

## Probar en tu computador

Requiere **Python 3.11 o 3.12** (ChessMaker no funciona en 3.13).

```bash
pip install -r requirements.txt
python app.py          # abre http://localhost:8000
python test_guerrero.py
```

## Publicar en Render

1. Sube esta carpeta a un repositorio de GitHub.
2. En render.com: **New → Blueprint** y elige el repositorio (usa `render.yaml`).
3. Opcional: agrega la variable `REPO_URL` con el enlace al repositorio, para que la página muestre el enlace al código fuente.

## Decisiones de interpretación del reglamento

- La maniobra lateral no cuenta como avance: el peón empujado y el Guerrero conservan su doble paso inicial si nunca avanzaron.
- El Guerrero puede capturar al paso y ser capturado al paso, igual que un peón.

## Licencias

- Código: AGPL-3.0 (heredada de ChessMaker). Si se publica como servicio web, el código fuente debe estar disponible para los usuarios.
- Piezas clásicas: Colin M.L. Burnett, CC BY-SA 3.0. Pieza del Guerrero: reloj de arena según la imagen del cliente.
- Reglamento del Ajedrez Guerrero: David Fano Ramos.
