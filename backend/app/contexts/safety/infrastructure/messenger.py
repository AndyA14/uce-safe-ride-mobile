"""Envío de mensajes a los contactos de confianza.

Es un proyecto académico: no se contrata un proveedor de SMS o WhatsApp. El mensaje queda
en el log del servidor. Para producción basta con otra clase con el mismo método ``send``
(por ejemplo, con la API de un proveedor de SMS).
"""

import logging

logger = logging.getLogger(__name__)


def mask_phone(phone: str) -> str:
    """Oculta el celular en el log salvo los 3 últimos dígitos (+593******567)."""
    return phone[:4] + "*" * max(len(phone) - 7, 0) + phone[-3:]


class LogContactMessenger:
    """Escribe el mensaje en el log en vez de enviarlo."""

    def __init__(self, show_text: bool) -> None:
        # En desarrollo se muestra el texto completo (con el enlace) para probar el flujo.
        self._show_text = show_text

    def send(self, phone: str, text: str) -> None:
        if self._show_text:
            logger.info("Mensaje para el contacto %s: %s", mask_phone(phone), text)
        else:
            logger.info("Mensaje para el contacto %s (texto oculto fuera de desarrollo)", mask_phone(phone))
