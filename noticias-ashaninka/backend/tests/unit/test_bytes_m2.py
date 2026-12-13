"""M2 (cierre del artefacto v1.0): cálculos deterministas de ``eval/fase6/bytes.py``.

Protocolo en ``docs/metrics.md`` («M2: bytes reales por minuto frente a video», 2026-12-13).
"""

import gzip
import json

import pytest

from eval.fase6 import bytes as m2


def _manifiesto(nid=7):
    return {
        "news_id": nid,
        "total_duration_s": 9.0,
        "segments": [
            {
                "idx": 0,
                "tts_ready": True,
                "audio": {"opus": "/static/audio/aa/a.opus", "mp3": "/static/audio/aa/a.mp3"},
                "duration_s": 6.0,
                "timings": f"/static/news/{nid}/seg_000.json",
            },
            {"idx": 1, "tts_ready": False, "audio": None, "duration_s": None, "timings": None},
            {
                "idx": 2,
                "tts_ready": True,
                "audio": {"opus": "/static/audio/bb/b.opus", "mp3": "/static/audio/bb/b.mp3"},
                "duration_s": 3.0,
                "timings": f"/static/news/{nid}/seg_002.json",
            },
        ],
    }


def test_peticiones_por_condicion_siguen_a_presentation_tsx():
    m = _manifiesto()
    c1 = m2.peticiones(m, "C1")
    assert c1 == {"api": ["/api/catalog/7"], "texto": [], "audio": []}
    c2 = m2.peticiones(m, "C2")
    assert c2["api"] == ["/api/catalog/7/meta"]
    assert c2["texto"] == ["/static/news/7/manifest.json"]
    # el segmento bloqueado no tiene audio ni tiempos: no se pide nada de él
    assert c2["audio"] == ["/static/audio/aa/a.opus", "/static/audio/bb/b.opus"]
    c3 = m2.peticiones(m, "C3")
    assert c3["texto"] == [
        "/static/news/7/manifest.json",
        "/static/news/7/seg_000.json",
        "/static/news/7/seg_002.json",
    ]
    # por noticia, C4 pide lo mismo que C3 (el avatar es un coste único aparte)
    assert m2.peticiones(m, "C4") == c3
    with pytest.raises(ValueError):
        m2.peticiones(m, "C5")


def test_gzip_es_determinista_y_de_nivel_6():
    datos = json.dumps({"k": list(range(500))}).encode()
    assert m2.gz6(datos) == m2.gz6(datos)
    assert m2.gz6(datos) == len(gzip.compress(datos, compresslevel=6, mtime=0))
    assert m2.gz6(datos) < len(datos)


def test_bytes_de_una_noticia_en_las_tres_variantes():
    m = _manifiesto()
    api = {"/api/catalog/7/meta": b"x" * 400}
    estaticos = {
        "/static/news/7/manifest.json": b'{"a": "' + b"m" * 300 + b'"}',
        "/static/audio/aa/a.opus": b"\x01" * 1000,
        "/static/audio/bb/b.opus": b"\x02" * 500,
    }
    b = m2.bytes_noticia(m, "C2", leer_api=api.__getitem__, leer_estatico=estaticos.__getitem__)
    man = estaticos["/static/news/7/manifest.json"]
    assert b["crudo"] == 400 + len(man) + 1500
    assert b["gzip"] == m2.gz6(api["/api/catalog/7/meta"]) + m2.gz6(man) + 1500
    # como sirve la app local: estáticos de texto en gzip, JSON del API sin comprimir
    assert b["local"] == 400 + m2.gz6(man) + 1500
    assert b["audio"] == 1500


def test_kb_por_minuto_y_conversiones():
    assert m2.kb_por_min(193_500, 60) == pytest.approx(193.5)
    assert m2.kb_por_min(96_750, 30) == pytest.approx(193.5)
    assert m2.kbps_a_kb_min(25.8) == pytest.approx(193.5)
    assert m2.kbps_a_kb_min(1000) == pytest.approx(7500)  # los 7,5 MB/min del artículo
    with pytest.raises(ValueError):
        m2.kb_por_min(1, 0)


def test_ahorro_frente_a_una_referencia():
    assert m2.ahorro(225, 7500) == pytest.approx(0.97)
    assert m2.ahorro(100, 100) == pytest.approx(0.0)
    assert m2.ahorro(200, 100) == pytest.approx(-1.0)  # si el PVNA pesa más, el ahorro es negativo


def test_minutos_para_amortizar_el_avatar():
    # 2 760 KB de una vez; el video gasta 1 100 KB/min y C4 200 KB/min -> 2 760 / 900 min
    assert m2.minutos_equilibrio(2_760_000, 200, 1100) == pytest.approx(2760 / 900)
    assert m2.minutos_equilibrio(2_760_000, 200, 200) is None
    assert m2.minutos_equilibrio(2_760_000, 300, 200) is None


def test_tiempo_de_descarga():
    # 1,14 MB a 256 kbps: unos 35,6 s (el ejemplo de la §3.8 del artículo)
    assert m2.t_descarga_s(1_140_000, 256) == pytest.approx(35.625)


def test_referencia_nominal_de_360p_con_los_mismos_bits_por_pixel():
    assert m2.NOMINAL_KBPS["480p"] == 1000
    assert m2.NOMINAL_KBPS["360p"] == round(1000 * 640 * 360 / (854 * 480))


def test_huella_del_material_depende_de_rutas_y_tamanos(tmp_path):
    (tmp_path / "news" / "1").mkdir(parents=True)
    (tmp_path / "news" / "1" / "manifest.json").write_bytes(b"{}")
    (tmp_path / "audio").mkdir()
    (tmp_path / "audio" / "a.opus").write_bytes(b"123")
    h1 = m2.huella_material(tmp_path)
    assert h1 == m2.huella_material(tmp_path)
    (tmp_path / "audio" / "a.opus").write_bytes(b"1234")
    assert m2.huella_material(tmp_path) != h1


def test_clasifica_las_peticiones_de_la_capa_de_red():
    assert m2.categoria("/assets/three.module-C8enonVg.js", 7) == "avatar"
    assert m2.categoria("/assets/viewer-BhSFwk5o.js", 7) == "avatar"
    assert m2.categoria("/assets/three-vrm.module-6fMmVtoZ.js", 7) == "avatar"
    assert m2.categoria("/assets/GLTFLoader-BIuxjdlN.js", 7) == "avatar"
    assert m2.categoria("/assets/AvatarPanel-B5rJDFt3.js", 7) == "avatar"
    assert m2.categoria("/assets/create-avatar-WhogGQWd.js", 7) == "avatar"
    assert m2.categoria("/models/presentadora_provisional.vrm", 7) == "avatar"
    assert m2.categoria("/static/news/7/seg_000.json", 7) == "noticia"
    assert m2.categoria("/static/audio/aa/a.opus", 7) == "noticia"
    assert m2.categoria("/api/catalog/7/meta", 7) == "noticia"
    assert m2.categoria("/api/events", 7) == "eventos"
    assert m2.categoria("/static/news/8/manifest.json", 7) == "otros"
    assert m2.categoria("/assets/index-Cgy6D7fO.js", 7) == "otros"
