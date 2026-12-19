"""Envío del correo para recuperar la contraseña."""

import logging
import smtplib
from email.message import EmailMessage

from app.contexts.identity.application.ports import PasswordResetMail

logger = logging.getLogger(__name__)
# Tiempo máximo de espera al servidor SMTP, para no dejar colgada la tarea de envío.
SMTP_TIMEOUT_SECONDS = 15


def build_message(mail: PasswordResetMail, sender: str) -> EmailMessage:
    """Arma el correo en texto plano (se lee bien en cualquier cliente y no parece spam)."""
    message = EmailMessage()
    message["Subject"] = "Recupera tu acceso a UCE Safe Ride"
    message["From"] = sender
    message["To"] = mail.to
    message.set_content(
        f"Hola {mail.full_name}:\n\n"
        "Recibimos un pedido para cambiar la contraseña de tu cuenta. Abre este enlace desde tu "
        "teléfono para elegir una nueva:\n\n"
        f"{mail.link}\n\n"
        f"El enlace vence en {mail.expires_in_minutes} minutos y sirve una sola vez.\n\n"
        "Si no fuiste tú, ignora este correo: tu contraseña sigue igual.\n\n"
        "UCE Safe Ride"
    )
    return message


class SmtpPasswordResetMailer:
    """Envía el correo por SMTP (por ejemplo, el servidor de correo de la UCE)."""

    def __init__(
        self,
        host: str,
        port: int,
        sender: str,
        username: str | None = None,
        password: str | None = None,
        starttls: bool = True,
    ) -> None:
        self._host = host
        self._port = port
        self._sender = sender
        self._username = username
        self._password = password
        self._starttls = starttls

    def send(self, mail: PasswordResetMail) -> None:
        try:
            with smtplib.SMTP(self._host, self._port, timeout=SMTP_TIMEOUT_SECONDS) as smtp:
                if self._starttls:
                    smtp.starttls()
                if self._username and self._password:
                    smtp.login(self._username, self._password)
                smtp.send_message(build_message(mail, self._sender))
        except (OSError, smtplib.SMTPException):
            # Se envía en segundo plano: un fallo no llega al usuario, queda en el log.
            # No se registra el enlace porque permitiría cambiar la contraseña.
            logger.exception("No se pudo enviar el correo de recuperación a %s", mail.to)


class LogPasswordResetMailer:
    """Se usa cuando no hay SMTP configurado: no envía nada.

    En desarrollo escribe el enlace en el log para poder probar el flujo completo; en otros
    entornos solo avisa, porque el enlace permite cambiar la contraseña.
    """

    def __init__(self, show_link: bool) -> None:
        self._show_link = show_link

    def send(self, mail: PasswordResetMail) -> None:
        if self._show_link:
            logger.warning("SMTP no configurado. Enlace de recuperación para %s: %s", mail.to, mail.link)
        else:
            logger.warning("SMTP no configurado: no se envió el correo de recuperación a %s", mail.to)
