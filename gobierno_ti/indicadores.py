"""Indicadores para el comité directivo. Cada uno dice qué cuenta y sobre qué total."""
from __future__ import annotations

from dataclasses import dataclass

from .modelo import Registros


@dataclass(frozen=True)
class Indicador:
    nombre: str
    valor: str
    detalle: str
    cumple: bool


def _pct(parte: float, total: float) -> int:
    return round(100 * parte / total) if total else 0


def calcular(r: Registros) -> list[Indicador]:
    aplicables = [c for c in r.controles if c.aplica]
    con_evidencia = [c for c in aplicables if c.estado == "implementado" and c.evidencia]

    altos = [x for x in r.riesgos if x.nivel == "alto"]

    # Los equipos de red no se restauran desde una copia de datos: quedan fuera del total.
    criticos = {
        a.id for a in r.activos if a.criticidad == "alta" and a.tipo != "infraestructura"
    }
    probados = {
        b.activo
        for b in r.respaldos
        if b.activo in criticos
        and b.ultima_prueba
        and (r.fecha_corte - b.ultima_prueba).days <= r.dias_max_prueba
        and b.rto_medido_h is not None
        and b.rto_medido_h <= b.rto_objetivo_h
    }

    cerrados = [i for i in r.incidentes if i.cierre]
    a_tiempo = [i for i in cerrados if i.horas <= r.horas_objetivo[i.severidad]]

    presupuesto = sum(p.presupuesto for p in r.proyectos)
    ejecutado = sum(p.ejecutado for p in r.proyectos)

    return [
        Indicador(
            "Controles demostrables", f"{_pct(len(con_evidencia), len(aplicables))}%",
            f"{len(con_evidencia)} de {len(aplicables)} implementados y con evidencia",
            _pct(len(con_evidencia), len(aplicables)) >= 80,
        ),
        Indicador(
            "Riesgos residuales altos", str(len(altos)),
            f"de {len(r.riesgos)} riesgos registrados", not altos,
        ),
        Indicador(
            "Sistemas críticos recuperables", f"{_pct(len(probados), len(criticos))}%",
            f"{len(probados)} de {len(criticos)} con prueba vigente y dentro del tiempo objetivo",
            len(probados) == len(criticos),
        ),
        Indicador(
            "Incidentes resueltos a tiempo", f"{_pct(len(a_tiempo), len(cerrados))}%",
            f"{len(a_tiempo)} de {len(cerrados)} cerrados; "
            f"{len(r.incidentes) - len(cerrados)} sin cerrar",
            _pct(len(a_tiempo), len(cerrados)) >= 90,
        ),
        Indicador(
            "Presupuesto ejecutado", f"{_pct(ejecutado, presupuesto)}%",
            f"{ejecutado:g} de {presupuesto:g} millones de pesos", ejecutado <= presupuesto,
        ),
    ]
