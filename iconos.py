"""Iconos de linea propios (SVG) para la interfaz del Ajedrez Guerrero."""
from urllib.parse import quote

TRAZOS = {
    "usuarios": '<circle cx="9" cy="8" r="3.2"/><path d="M3 19c0-3.3 2.7-5.5 6-5.5s6 2.2 6 5.5"/>'
                '<circle cx="17" cy="9" r="2.6"/><path d="M15.5 13.7c3 .2 5.5 2.1 5.5 5.3"/>',
    "enlace": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1.2 1.2"/>'
              '<path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1.2-1.2"/>',
    "mundo": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.8 3 2.8 15 0 18M12 3c-2.8 3-2.8 15 0 18"/>',
    "bot": '<rect x="4" y="8" width="16" height="11" rx="3"/><path d="M12 4.5V8"/><circle cx="12" cy="3.5" r="1"/>'
           '<circle cx="9" cy="13.5" r="1.3"/><circle cx="15" cy="13.5" r="1.3"/><path d="M2 12.5v3M22 12.5v3"/>',
    "balanza": '<path d="M12 4v16M7 20h10M5 7h14"/><path d="M5 7l-3 6a3 3 0 0 0 6 0z"/><path d="M19 7l-3 6a3 3 0 0 0 6 0z"/>',
    "bandera": '<path d="M5 21V4"/><path d="M5 4h12l-2.5 4 2.5 4H5"/>',
    "reiniciar": '<path d="M20 12a8 8 0 1 1-2.3-5.7"/><path d="M20 4v5h-5"/>',
    "casa": '<path d="M3 11l9-7 9 7"/><path d="M5 10v10h5v-6h4v6h5V10"/>',
    "trofeo": '<path d="M8 4h8v5a4 4 0 0 1-8 0z"/><path d="M8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4"/>'
              '<path d="M12 13v4M8 20h8M9 17h6"/>',
    "sonido": '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6M18 6.5a7.5 7.5 0 0 1 0 11"/>',
    "silencio": '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M16 9.5l5 5M21 9.5l-5 5"/>',
    "reloj": '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2.5M9.5 2.5h5M12 2.5V5"/>',
    "estrella": '<path d="M12 3.5l2.6 5.3 5.9.9-4.25 4.1 1 5.8L12 16.9l-5.25 2.7 1-5.8L3.5 9.7l5.9-.9z"/>',
    "rayo": '<path d="M13 2.5L5 13.5h6l-1 8 8-11h-6z"/>',
    "bala": '<path d="M4 20l4-4M7.5 13.5l6-6c2-2 5-3 6.5-3 0 1.5-1 4.5-3 6.5l-6 6z"/><path d="M14 7l3 3"/>',
    "corona": '<path d="M4 18h16M5 16l-1.5-9 5 4L12 5l3.5 6 5-4L19 16z"/>',
    "infinito": '<path d="M12 12c-2-2.5-3.5-4-5.5-4a4 4 0 0 0 0 8c2 0 3.5-1.5 5.5-4zm0 0c2 2.5 3.5 4 5.5 4a4 4 0 0 0 0-8c-2 0-3.5 1.5-5.5 4z"/>',
    "espadas": '<path d="M4 4l10 10M4 4h3l9 9M20 4L10 14M20 4h-3l-9 9"/><path d="M12 16l-2 2 2 2M12 16l2 2-2 2"/>',
}


def svg(nombre: str, color: str = "currentColor", ancho: float = 1.8) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" stroke="{color}" '
            f'stroke-width="{ancho}" stroke-linecap="round" stroke-linejoin="round">{TRAZOS[nombre]}</svg>')


def mascara(nombre: str) -> str:
    """URL de datos para usar como mascara CSS (el color lo pone background)."""
    return "url(\"data:image/svg+xml;utf8," + quote(svg(nombre, "black")) + "\")"


def css_icono(selector: str, nombre: str, tam: str = "1.15em") -> str:
    m = mascara(nombre)
    return (f'{selector}{{content:"";display:inline-block;width:{tam};height:{tam};flex:none;'
            f'background:currentColor;-webkit-mask:{m} center/contain no-repeat;mask:{m} center/contain no-repeat;}}')
