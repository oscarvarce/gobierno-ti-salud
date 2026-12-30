"""Uso: python -m gobierno_ti [--datos datos] [--salida tablero.html] [--estricto]"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .indicadores import calcular
from .informe import generar
from .modelo import DatoInvalido, cargar
from .reglas import evaluar


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="gobierno_ti", description="Revisa los registros de gobierno de TI")
    p.add_argument("--datos", type=Path, default=Path("datos"))
    p.add_argument("--salida", type=Path, default=Path("tablero.html"))
    p.add_argument("--estricto", action="store_true", help="termina con error si hay hallazgos mayores")
    args = p.parse_args(argv)

    try:
        registros = cargar(args.datos)
    except (DatoInvalido, FileNotFoundError) as e:
        print(f"No se pudieron leer los registros: {e}", file=sys.stderr)
        return 2

    indicadores = calcular(registros)
    hallazgos = evaluar(registros)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(generar(registros, indicadores, hallazgos), encoding="utf-8")

    print(f"{registros.institucion}, corte {registros.fecha_corte.isoformat()}\n")
    for i in indicadores:
        print(f"  [{'ok' if i.cumple else '! '}] {i.nombre}: {i.valor} ({i.detalle})")
    mayores = sum(h.gravedad == "mayor" for h in hallazgos)
    print(f"\n{mayores} hallazgos mayores y {len(hallazgos) - mayores} menores")
    for h in hallazgos:
        print(f"  {h.gravedad:<5} {h.regla:<6} {h.referencia:<5} {h.detalle}")
    print(f"\nTablero: {args.salida}")
    return 1 if args.estricto and mayores else 0


if __name__ == "__main__":
    raise SystemExit(main())
