"""Tiempo del canal de texto por oración (segmentación, normalización, adaptador MMS, validación y G2P).

Mide ``Pipeline.process_text`` sobre las oraciones del conjunto dev de AmericasNLP (sin síntesis ni base
de datos) para compararlo con el costo de la síntesis (RTF). Escribe
``eval/results/fase_1_tiempo_texto.json``.

    uv run python -m eval.fase1.tiempo_texto [--repeticiones 3]
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import statistics
import time
from datetime import UTC, datetime
from pathlib import Path

from app.services import Pipeline

ROOT = Path(__file__).resolve().parents[2]
DEV = ROOT / "data" / "corpus" / "americasnlp2021" / "dev.cni"
SALIDA = ROOT / "eval" / "results" / "fase_1_tiempo_texto.json"


def medir(repeticiones: int) -> dict:
    lineas = [x.strip() for x in DEV.read_text(encoding="utf-8").splitlines() if x.strip()]
    pipeline = Pipeline.default()
    for linea in lineas[:50]:  # calentamiento: cachés de expresiones regulares y recursos
        pipeline.process_text(linea)
    ms: list[float] = []
    for _ in range(repeticiones):
        for linea in lineas:
            t0 = time.perf_counter()
            pipeline.process_text(linea)
            ms.append((time.perf_counter() - t0) * 1000)
    ms.sort()
    n = len(ms)
    return {
        "fecha": datetime.now(UTC).isoformat(timespec="seconds"),
        "equipo": {"procesador": platform.processor(), "nucleos_logicos": os.cpu_count()},
        "corpus": "americasnlp2021/dev.cni",
        "oraciones": len(lineas),
        "repeticiones": repeticiones,
        "caracteres_media": round(statistics.mean(len(x) for x in lineas), 1),
        "ms_por_oracion": {
            "media": round(statistics.mean(ms), 3),
            "mediana": round(ms[n // 2], 3),
            "p95": round(ms[int(n * 0.95)], 3),
            "max": round(ms[-1], 3),
        },
    }


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repeticiones", type=int, default=3)
    args = ap.parse_args()
    if not DEV.exists():
        raise SystemExit(f"falta el corpus: {DEV} (./init.sh --with-data)")
    res = medir(args.repeticiones)
    SALIDA.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
