import asyncio
import json
import unittest
from typing import Any
from backend.main import app, avisos

class ASGITestClient:
    def request(
        self,
        method: str,
        path: str,
        *,
        body: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, str], bytes]:
        request_body = json.dumps(body).encode() if body is not None else b""
        request_headers = {
            "host": "testserver",
            **(headers or {}),
        }
        if body is not None:
            request_headers.setdefault("content-type", "application/json")

        scope = {
            "type": "http",
            "asgi": {"version": "3.0", "spec_version": "2.3"},
            "http_version": "1.1",
            "method": method,
            "scheme": "http",
            "path": path,
            "raw_path": path.encode(),
            "query_string": b"",
            "headers": [
                (name.lower().encode(), value.encode())
                for name, value in request_headers.items()
            ],
            "server": ("testserver", 80),
            "client": ("testclient", 12345),
        }
        response_start: dict[str, Any] = {}
        response_body = bytearray()
        body_sent = False

        async def receive() -> dict[str, Any]:
            nonlocal body_sent
            if body_sent:
                return {"type": "http.disconnect"}
            body_sent = True
            return {"type": "http.request", "body": request_body, "more_body": False}

        async def send(message: dict[str, Any]) -> None:
            if message["type"] == "http.response.start":
                response_start.update(message)
            elif message["type"] == "http.response.body":
                response_body.extend(message.get("body", b""))

        asyncio.run(app(scope, receive, send))
        response_headers = {
            name.decode().lower(): value.decode()
            for name, value in response_start.get("headers", [])
        }
        return response_start["status"], response_headers, bytes(response_body)

class AvisosAPITest(unittest.TestCase):
    def setUp(self) -> None:
        avisos.clear()
        self.client = ASGITestClient()

    def test_lista_inicial_vazia_e_publicacao(self) -> None:
        status_code, _, body = self.client.request("GET", "/api/avisos")
        self.assertEqual(status_code, 200)
        self.assertEqual(json.loads(body), [])

        payload = {
            "titulo": "Monitoria de programação",
            "mensagem": "A monitoria ocorrerá no laboratório às 18 horas.",
            "autor": "Coordenação",
            "prioridade": "importante",
        }
        status_code, _, body = self.client.request(
            "POST", "/api/avisos", body=payload
        )
        created = json.loads(body)
        self.assertEqual(status_code, 201)
        self.assertEqual(created["id"], 1)
        self.assertIn("publicado_em", created)

        status_code, _, body = self.client.request("GET", "/api/avisos")
        self.assertEqual(status_code, 200)
        self.assertEqual(json.loads(body), [created])

    def test_rejeita_prioridade_invalida(self) -> None:
        payload = {
            "titulo": "Título válido",
            "mensagem": "Mensagem suficientemente longa",
            "autor": "Autor",
            "prioridade": "urgente",
        }
        status_code, _, _ = self.client.request("POST", "/api/avisos", body=payload)
        self.assertEqual(status_code, 422)

    def test_rejeita_mensagem_curta_ou_ausente(self) -> None:
        payload = {
            "titulo": "Título válido",
            "mensagem": "curta",
            "autor": "Autor",
            "prioridade": "normal",
        }
        status_code, _, _ = self.client.request("POST", "/api/avisos", body=payload)
        self.assertEqual(status_code, 422)

        del payload["mensagem"]
        status_code, _, _ = self.client.request("POST", "/api/avisos", body=payload)
        self.assertEqual(status_code, 422)

    def test_cors_autoriza_origens_da_porta_5500(self) -> None:
        for origin in ("http://127.0.0.1:5500", "http://localhost:5500"):
            with self.subTest(origin=origin):
                status_code, headers, _ = self.client.request(
                    "OPTIONS",
                    "/api/avisos",
                    headers={
                        "origin": origin,
                        "access-control-request-method": "POST",
                        "access-control-request-headers": "content-type",
                    },
                )
                self.assertEqual(status_code, 200)
                self.assertEqual(headers["access-control-allow-origin"], origin)

if __name__ == "__main__":
    unittest.main()