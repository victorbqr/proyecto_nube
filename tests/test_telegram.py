import unittest
from unittest.mock import Mock, patch

from cbas import telegram_service


class TelegramNotificationTests(unittest.TestCase):
    def test_notification_includes_audit_metadata(self):
        response = Mock()
        response.json.return_value = {"ok": True}
        datos = {
            "fecha_servidor_dropbox_utc": "2026-12-04 12:00:00 UTC",
            "tipo_operacion": "MODIFICADO",
            "nombre_archivo": "Legal/contrato.txt",
            "usuario_so": "operador",
            "nombre_equipo": "equipo-pyme",
            "direccion_ip": "192.168.1.10",
            "tamano_bytes": 128,
            "content_hash": "hash-de-prueba",
        }
        resultado = {
            "departamento": "Legal",
            "numero_version": 2,
            "rev_dropbox": "rev-de-prueba",
            "resumen_cambio": "Se actualizo el contrato",
            "nivel_riesgo": "NORMAL",
            "alerta_metadatos": None,
        }
        with patch.object(telegram_service, "TELEGRAM_BOT_TOKEN", "test-token"):
            with patch.object(telegram_service, "TELEGRAM_CHAT_ID", "12345"):
                with patch.object(telegram_service.requests, "post", return_value=response) as post:
                    self.assertTrue(telegram_service.notificar_cambio(datos, resultado))

        payload = post.call_args.kwargs["json"]
        self.assertEqual(payload["chat_id"], "12345")
        for campo in (
            "2026-12-04 12:00:00 UTC",
            "MODIFICADO",
            "Legal/contrato.txt",
            "Version: v2",
            "rev-de-prueba",
            "hash-de-prueba",
        ):
            self.assertIn(campo, payload["text"])
        self.assertEqual(post.call_args.kwargs["timeout"], (3, 5))

    def test_notification_is_disabled_without_credentials(self):
        with patch.object(telegram_service, "TELEGRAM_BOT_TOKEN", ""):
            with patch.object(telegram_service, "TELEGRAM_CHAT_ID", "12345"):
                with patch.object(telegram_service.requests, "post") as post:
                    self.assertFalse(telegram_service.notificar_cambio({}, {}))
        post.assert_not_called()
