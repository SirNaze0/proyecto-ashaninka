"""Opción B (2026-11-15): la voz asháninka lee el castellano de las noticias automáticas.

La aproximación `es_to_cni_provisional.yaml` (SUPUESTO-LING) solo se aplica con NA_P2D_PROVISIONAL=true
y solo a noticias `traduccion_automatica` sin revisar; la tabla P2d oficial sigue vacía y el resto de
noticias (corpus, revisadas, experimento) se procesa igual que antes.
"""

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.smoke

# Un nombre propio y un número en castellano entre palabras asháninka del corpus de prueba
CUERPO = "Okantzi León Lima 16."


def _noticia(tipo: str, revisada: bool = False) -> dict:
    return {
        "titulo_cni": "Kipatsi",
        "cuerpo_cni": CUERPO,
        "variante_dialectal": "desconocida",
        "fecha_publicacion": "2026-11-15",
        "fuente_original": "prueba",
        "procedencia": {
            "tipo": tipo,
            "sistema": "x",
            "version": "1",
            "revisado_por_hablante": revisada,
            **({"revisor_id": "R1"} if revisada else {}),
        },
    }


@pytest.fixture
def client(temp_db, monkeypatch):
    monkeypatch.setenv("NA_TTS_ENGINE", "fake")
    from app.main import app

    return TestClient(app)


def _segmentos(client, payload) -> list[dict]:
    r = client.post("/api/news", json=payload)
    assert r.status_code in (200, 201), r.text
    nid = r.json()["id"]
    assert client.post(f"/api/news/{nid}/process").status_code == 200
    return client.get(f"/api/news/{nid}/segments").json()


def test_normalizador_provisional_solo_deja_letras_canonicas():
    from app.pipeline.normalize.engine import Normalizer

    n = Normalizer.from_files(p2d_provisional=True)
    casos = {
        "León": "reon",
        "Chiclayo": "chikrayo",
        "Callao": "kayao",
        "Hospital": "ospitar",
        "Guillermo": "kiyermo",
        "Fujimori": "pojimori",
        "16": "tiesiseis",
    }
    for es, esperado in casos.items():
        r = n.normalize(es)
        assert r.text_canonical == esperado, es
        assert not n.has_foreign(r.text_canonical)


def test_la_tabla_p2d_oficial_sigue_vacia():
    from app.pipeline.normalize.engine import Normalizer

    oficial = Normalizer.from_files()
    assert not oficial.p2d_active  # nadie la rellenó: sigue esperando a un lingüista
    assert oficial.has_foreign(oficial.normalize("León").text_canonical)
    assert Normalizer.from_files(p2d_provisional=True).p2d_active


def test_activada_solo_la_noticia_automatica_sin_revisar_tiene_voz(client, monkeypatch):
    monkeypatch.setenv("NA_P2D_PROVISIONAL", "true")
    auto = _segmentos(client, _noticia("traduccion_automatica"))
    assert all(s["tts_ready"] for s in auto)
    assert "reon" in auto[0]["text_canonical"]

    # traducción humana y automática revisada: tabla P2d oficial (vacía) -> el castellano bloquea
    for tipo, revisada in (("traduccion_humana", False), ("automatica_revisada", True)):
        segs = _segmentos(client, _noticia(tipo, revisada))
        assert not segs[0]["tts_ready"], tipo


def test_desactivada_por_defecto_nada_cambia(client, monkeypatch):
    monkeypatch.delenv("NA_P2D_PROVISIONAL", raising=False)
    segs = _segmentos(client, _noticia("traduccion_automatica"))
    assert not segs[0]["tts_ready"]
