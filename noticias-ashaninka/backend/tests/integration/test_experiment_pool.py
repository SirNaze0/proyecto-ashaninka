"""Material del experimento (Fase 5, ``app.experiment.pool``): qué noticias pueden entrar.

Decisión del responsable del proyecto (2026-12-12, alerta A1 de la auditoría): ninguna noticia de
traducción automática sin revisar (TV Perú) ni ninguna procesada con la tabla P2d provisional
(opción B, ``es_to_cni_provisional.yaml``) entra al experimento, **tampoco al piloto**. Antes, el
piloto admitía cualquier noticia con audio y, como la opción B deja sus segmentos sin bloquear, las
de TV Perú se elegían antes que las pseudo-noticias del corpus. Las noticias son de prueba
(``eval.fase5.material``), no textos reales.
"""

import pytest
from app.db.models import ResourceVersion, Segment
from app.experiment import pool
from sqlmodel import Session, select

from eval.fase5.material import crear_noticias

PROVISIONAL = "es_to_cni_provisional"


def _marcar_con_tabla_provisional(engine, news_id: int, bundle: str = "bundle-prov") -> None:
    """Deja la huella que deja ``services.process_news`` con la opción B: el ``resources_hash`` de
    los segmentos apunta a un paquete que incluye la tabla provisional (``ResourceVersion``)."""
    with Session(engine) as s:
        s.add(ResourceVersion(bundle_hash=bundle, resource=PROVISIONAL, sha256="fixture"))
        for seg in s.exec(select(Segment).where(Segment.news_id == news_id)).all():
            seg.resources_hash = bundle
            s.add(seg)
        s.commit()


def test_piloto_excluye_traduccion_automatica_sin_revisar(temp_db):
    # Pseudo-noticias del corpus con un segmento bloqueado (sin P2d) y noticias de TV Perú sin
    # bloquear: por proporción de bloqueados, las automáticas irían primero
    corpus = crear_noticias(
        temp_db, 4, bloqueadas=(0, 1, 2, 3), revisada=False, tipo="corpus_americasnlp"
    )
    crear_noticias(temp_db, 4, revisada=False, tipo="traduccion_automatica")
    with Session(temp_db) as s:
        elegidas = [c.news_id for c in pool.candidatas(s, piloto=True)]
    assert elegidas == corpus


def test_excluye_lo_procesado_con_la_tabla_provisional_en_ambos_modos(temp_db):
    # Revisadas por un hablante (aptas en el modo real), pero una se procesó con la opción B antes
    # de la revisión y conserva esos segmentos
    ids = crear_noticias(temp_db, 5, revisada=True, tipo="traduccion_automatica")
    _marcar_con_tabla_provisional(temp_db, ids[0])
    with Session(temp_db) as s:
        for piloto in (False, True):
            elegidas = [c.news_id for c in pool.candidatas(s, piloto=piloto)]
            assert elegidas == ids[1:], f"piloto={piloto}"


def test_la_exclusion_no_es_silenciosa(temp_db):
    ids = crear_noticias(temp_db, 4, revisada=False, tipo="traduccion_automatica")
    with Session(temp_db) as s:
        assert pool.excluidas(s) == {nid: "traducción automática sin revisar" for nid in ids}
        with pytest.raises(pool.SinNoticiasAptas, match="4 excluidas"):
            pool.material(s, piloto=True)
