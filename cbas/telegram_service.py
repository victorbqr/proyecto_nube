"""Notificaciones opcionales de auditoria de CBAS mediante Telegram."""

import logging

import requests

from cbas.config import TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID

logger = logging.getLogger(__name__)


def notificar_cambio(datos: dict, resultado: dict) -> bool:
    """Envia a Telegram los metadatos de una version ya registrada."""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return False

    fecha = (
        datos.get("fecha_servidor_dropbox_utc")
        or resultado.get("fecha_registro_utc")
        or "No disponible"
    )
    lineas = [
        "CBAS: cambio de archivo registrado",
        f"Fecha y hora: {fecha}",
        f"Operacion: {datos.get('tipo_operacion', 'No disponible')}",
        f"Archivo: {datos.get('nombre_archivo', 'No disponible')}",
        f"Departamento: {resultado.get('departamento', 'No disponible')}",
        f"Version: v{resultado.get('numero_version', 'No disponible')}",
        f"Usuario: {datos.get('usuario_so', 'No disponible')}",
        f"Equipo: {datos.get('nombre_equipo', 'No disponible')}",
        f"Direccion IP: {datos.get('direccion_ip', 'No disponible')}",
        f"Tamano: {datos.get('tamano_bytes', 'No disponible')} bytes",
        f"Revision Dropbox: {resultado.get('rev_dropbox', 'No disponible')}",
        f"Hash: {datos.get('content_hash', 'No disponible')}",
        f"Resumen: {resultado.get('resumen_cambio', 'No disponible')}",
        f"Riesgo: {resultado.get('nivel_riesgo', 'No disponible')}",
    ]
    alerta = resultado.get("alerta_metadatos")
    if alerta:
        lineas.append(f"Alerta: {alerta}")
    detalle = datos.get("detalle_operacion")
    if detalle:
        lineas.append(f"Detalle: {detalle}")

    mensaje = "\n".join(lineas)[:4000]
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        respuesta = requests.post(
            url,
            json={"chat_id": TELEGRAM_CHAT_ID, "text": mensaje},
            timeout=(3, 5),
        )
        respuesta.raise_for_status()
        cuerpo = respuesta.json()
    except requests.exceptions.RequestException as exc:
        logger.warning("No se pudo enviar la notificacion de Telegram (%s).", type(exc).__name__)
        return False
    except ValueError:
        logger.warning("Telegram devolvio una respuesta JSON no valida.")
        return False

    if not isinstance(cuerpo, dict) or not cuerpo.get("ok"):
        logger.warning("Telegram rechazo la notificacion.")
        return False
    return True
