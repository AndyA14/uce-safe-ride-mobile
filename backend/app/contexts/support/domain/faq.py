"""Preguntas frecuentes de la pantalla *Ayuda y soporte*.

Respuestas cortas a lo que más se pregunta; si no alcanza, el estudiante escribe a la central.
Se mantienen en el código porque describen reglas de la app (reservas, abordaje, suspensiones).
"""

import unicodedata
from dataclasses import dataclass


@dataclass(frozen=True)
class FaqEntry:
    # Sección de la pantalla: "Reservas", "Abordaje"...
    section: str
    question: str
    answer: str


FAQ: tuple[FaqEntry, ...] = (
    FaqEntry(
        "Reservas",
        "¿Cómo reservo un asiento?",
        "En Inicio elige el viaje de tu ruta y toca Reservar. Recibes un boleto con tu asiento, un QR y un "
        "código de 6 dígitos.",
    ),
    FaqEntry(
        "Reservas",
        "¿Puedo cancelar mi reserva?",
        "Sí, desde Mis viajes mientras no hayas subido al bus. Así el asiento queda libre para otra persona.",
    ),
    FaqEntry(
        "Reservas",
        "¿Qué pasa si reservo y no me presento?",
        "El viaje queda como no presentado en tu historial. Si se repite, la central puede revisarlo.",
    ),
    FaqEntry(
        "Abordaje",
        "¿Cómo subo al bus?",
        "Muestra el QR de tu boleto al conductor. Si no se puede escanear, dile tu código de 6 dígitos.",
    ),
    FaqEntry(
        "Abordaje",
        "¿Cómo sé dónde está el bus?",
        "Abre el viaje y toca Seguir en el mapa. También te avisamos cuando tu bus está a pocos minutos de tu parada.",
    ),
    FaqEntry(
        "Avisos",
        "No me llegan las notificaciones",
        "Revisa que la app tenga permiso de notificaciones en tu teléfono y vuelve a iniciar sesión. Los "
        "avisos también quedan en tu bandeja.",
    ),
    FaqEntry(
        "Avisos",
        "¿Cómo programo un recordatorio?",
        "En tu perfil, Recordatorios: elige la ruta, tu parada, los días y con cuántos minutos de "
        "anticipación quieres el aviso.",
    ),
    FaqEntry(
        "Seguridad",
        "¿Qué hago en una emergencia?",
        "Toca el botón SOS: la central recibe tu ubicación al instante. Si hay riesgo para tu vida, llama "
        "también al 911.",
    ),
    FaqEntry(
        "Seguridad",
        "¿Cómo comparto mi viaje?",
        "En el Centro de seguridad agrega tus contactos de confianza y activa Compartir viaje: reciben un "
        "enlace para seguir el bus.",
    ),
    FaqEntry(
        "Cuenta",
        "Olvidé mi contraseña",
        "En la pantalla de inicio toca ¿Olvidaste tu contraseña? y sigue el enlace que llega a tu correo "
        "institucional.",
    ),
    FaqEntry(
        "Cuenta",
        "Mi cuenta está bloqueada",
        "Tras 5 contraseñas incorrectas la cuenta se bloquea 15 minutos. Espera y vuelve a intentarlo, o "
        "recupera tu contraseña.",
    ),
    FaqEntry(
        "Cuenta",
        "Me suspendieron, ¿qué hago?",
        "En tu perfil verás el motivo y hasta cuándo dura. Puedes apelar una vez explicando tu caso; la "
        "central responde en 48 horas.",
    ),
    FaqEntry(
        "Objetos perdidos",
        "Olvidé algo en el bus",
        "Escribe a la central con el tema Objetos perdidos, la ruta, la hora y qué olvidaste. Te avisamos si aparece.",
    ),
)


def _plain(text: str) -> str:
    """Minúsculas y sin tildes, para buscar "contrasena" y encontrar "contraseña"."""
    return "".join(c for c in unicodedata.normalize("NFD", text.lower()) if unicodedata.category(c) != "Mn")


def search_faq(query: str | None) -> list[FaqEntry]:
    """Preguntas que contienen todas las palabras buscadas (todas si no se busca nada)."""
    words = _plain(query or "").split()
    return [e for e in FAQ if all(w in _plain(f"{e.section} {e.question} {e.answer}") for w in words)]
