"""Modo público (NA_MODO_PUBLICO): despliegue en internet de solo lectura con lista de rutas permitidas.

Sin la variable todo sigue igual que en desarrollo (QuitarAdmin: API abierta). Con ella, solo existen
las rutas que usa la PWA; el resto de la API, /docs y la exportación responden 404.
"""

import pytest
from app.security import ruta_publica
from fastapi.testclient import TestClient

# Lo que la PWA necesita: nunca 404 por el modo público
ABIERTAS = [
    ("GET", "/api/health"),
    ("GET", "/api/health/ready"),
    ("GET", "/api/catalog"),
    ("GET", "/api/catalog?orden=recientes"),
    ("GET", "/api/catalog/1"),
    ("GET", "/api/catalog/1/meta"),
    ("GET", "/api/synthesize/1"),
    ("POST", "/api/events"),
    ("GET", "/api/feed/status"),
]
# Escrituras, controles, traducción, exportación y documentación: no existen en modo público
CERRADAS = [
    ("GET", "/api/news"),
    ("GET", "/api/news/1"),
    ("POST", "/api/news"),
    ("POST", "/api/news/import"),
    ("PUT", "/api/news/1"),
    ("DELETE", "/api/news/1"),
    ("POST", "/api/news/1/process"),
    ("POST", "/api/news/1/build"),
    ("GET", "/api/news/1/segments"),
    ("GET", "/api/news/1/editorial-report"),
    ("POST", "/api/news/translate"),
    ("GET", "/api/news/translate/status"),
    ("GET", "/api/events/summary"),
    ("PUT", "/api/feed/config"),
    ("POST", "/api/feed/run"),
    ("GET", "/api/experiment/export"),
    ("DELETE", "/api/catalog/1"),
    ("POST", "/api/catalog"),
    ("GET", "/api/no-existe"),
    ("GET", "/docs"),
    ("GET", "/redoc"),
    ("GET", "/openapi.json"),
]
EXPERIMENTO = [
    ("GET", "/api/experiment/config"),
    ("POST", "/api/experiment/sessions"),
    ("GET", "/api/experiment/sessions/ABC123"),
    ("POST", "/api/experiment/sessions/ABC123/finish"),
    ("POST", "/api/experiment/responses"),
]


@pytest.fixture
def cliente(temp_db, monkeypatch):
    monkeypatch.setenv("NA_TTS_ENGINE", "fake")
    monkeypatch.delenv("NA_ENV", raising=False)
    from app.main import app

    with TestClient(app) as c:
        yield c


# ------------------------------------------------------------------ regla pura
@pytest.mark.parametrize(("metodo", "ruta"), ABIERTAS)
def test_regla_abiertas(metodo, ruta):
    assert ruta_publica(metodo, ruta.split("?")[0])


@pytest.mark.parametrize(("metodo", "ruta"), CERRADAS)
def test_regla_cerradas(metodo, ruta):
    assert not ruta_publica(metodo, ruta)
    assert not ruta_publica(metodo, ruta, experimento=True)


@pytest.mark.parametrize(("metodo", "ruta"), EXPERIMENTO)
def test_regla_experimento_solo_con_su_variable(metodo, ruta):
    assert not ruta_publica(metodo, ruta)
    assert ruta_publica(metodo, ruta, experimento=True)


@pytest.mark.parametrize(
    ("metodo", "ruta"),
    [
        ("GET", "/api/catalogo"),  # un prefijo no cubre rutas «parecidas»
        ("GET", "/api/catalog/"),  # el prefijo solo no basta
        ("POST", "/api/catalog/1"),  # método distinto
        ("POST", "/api/experiment/sessions/ABC/otra"),
        ("POST", "/api/experiment/sessions/ABC/finish/x"),
        ("GET", "/api"),
    ],
)
def test_regla_bordes(metodo, ruta):
    assert not ruta_publica(metodo, ruta, experimento=True)


@pytest.mark.parametrize("ruta", ["/", "/index.html", "/assets/app.js", "/static/x/seg_000.opus"])
def test_regla_pwa_y_audio_no_se_tocan(ruta):
    assert ruta_publica("GET", ruta)


def test_una_ruta_nueva_de_la_api_queda_cerrada(cliente):
    """Toda ruta /api registrada está en ABIERTAS, CERRADAS o EXPERIMENTO: si alguien añade una,
    esta prueba obliga a decidir si existe en el modo público (por defecto, no)."""
    conocidas = {
        "/api/health",
        "/api/health/ready",
        "/api/catalog",
        "/api/catalog/{news_id}",
        "/api/catalog/{news_id}/meta",
        "/api/synthesize/{news_id}",
        "/api/events",
        "/api/events/summary",
        "/api/feed/status",
        "/api/feed/config",
        "/api/feed/run",
        "/api/news",
        "/api/news/import",
        "/api/news/translate",
        "/api/news/translate/status",
        "/api/news/{news_id}",
        "/api/news/{news_id}/process",
        "/api/news/{news_id}/build",
        "/api/news/{news_id}/segments",
        "/api/news/{news_id}/editorial-report",
        "/api/experiment/config",
        "/api/experiment/sessions",
        "/api/experiment/sessions/{code}",
        "/api/experiment/sessions/{code}/finish",
        "/api/experiment/responses",
        "/api/experiment/export",
    }
    registradas = {p for p in cliente.app.openapi()["paths"] if p.startswith("/api")}
    assert registradas == conocidas


# ------------------------------------------------------------------ servicio real
def test_sin_la_variable_nada_cambia(cliente):
    assert cliente.get("/api/news").status_code == 200
    assert cliente.get("/api/feed/status").json()["editable"] is True


@pytest.mark.parametrize(("metodo", "ruta"), CERRADAS)
def test_cerradas_responden_404_con_cabeceras(cliente, monkeypatch, metodo, ruta):
    monkeypatch.setenv("NA_MODO_PUBLICO", "true")
    r = cliente.request(metodo, ruta, json={})
    assert r.status_code == 404
    assert r.headers["x-content-type-options"] == "nosniff"  # las cabeceras también llegan al 404


def test_abiertas_responden(cliente, monkeypatch):
    monkeypatch.setenv("NA_MODO_PUBLICO", "true")
    assert cliente.get("/api/health").status_code == 200
    assert cliente.get("/api/catalog").status_code == 200
    assert cliente.get("/api/catalog/999").status_code == 404  # 404 de la app, no del modo
    assert cliente.get("/api/catalog/999").json()["detail"] != "Not Found"
    assert cliente.post("/api/events", json={}).status_code == 422  # llega a la validación


def test_experimento_cerrado_y_luego_abierto(cliente, monkeypatch):
    monkeypatch.setenv("NA_MODO_PUBLICO", "true")
    assert cliente.get("/api/experiment/config").status_code == 404
    monkeypatch.setenv("NA_MODO_PUBLICO_EXPERIMENTO", "true")
    assert cliente.get("/api/experiment/config").status_code == 200
    assert cliente.get("/api/experiment/export").status_code == 404  # nunca la exportación


def test_estado_de_tv_peru_sin_controles_ni_detalles_internos(cliente, monkeypatch):
    from app.feed import servicio

    real = servicio.estado

    def con_fallo():
        est = real()
        est["ultimo_resultado"] = {
            "inicio": "2026-12-13T00:00:00+00:00",
            "nuevas": 1,
            "publicadas": [],
            "errores": 0,
            "pendientes": 1,
            "motivo": "traductor no disponible: <urlopen error 100.64.0.7:8100 refused>",
        }
        return est

    monkeypatch.setattr(servicio, "estado", con_fallo)
    assert "100.64" in cliente.get("/api/feed/status").json()["ultimo_resultado"]["motivo"]
    monkeypatch.setenv("NA_MODO_PUBLICO", "true")
    est = cliente.get("/api/feed/status").json()
    assert est["editable"] is False
    assert est["ultimo_resultado"]["motivo"] == "traductor no disponible"
