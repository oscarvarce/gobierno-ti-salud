"""Reglas de auditoría: cada una responde una pregunta que haría un auditor.

Una regla es una función que recibe los registros y devuelve hallazgos.
Para agregar otra basta con escribirla y decorarla con @regla.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from dataclasses import dataclass

from .modelo import Registros


@dataclass(frozen=True)
class Hallazgo:
    regla: str
    pregunta: str
    gravedad: str  # "mayor" o "menor"
    referencia: str
    detalle: str


_REGLAS: list[Callable[[Registros], list[Hallazgo]]] = []


def regla(codigo: str, pregunta: str, gravedad: str):
    def decorar(f: Callable[[Registros], Iterable[tuple[str, str]]]):
        def ejecutar(r: Registros) -> list[Hallazgo]:
            return [Hallazgo(codigo, pregunta, gravedad, ref, det) for ref, det in f(r)]

        _REGLAS.append(ejecutar)
        return ejecutar

    return decorar


def evaluar(r: Registros) -> list[Hallazgo]:
    hallazgos = [h for f in _REGLAS for h in f(r)]
    return sorted(hallazgos, key=lambda h: (h.gravedad != "mayor", h.regla, h.referencia))


@regla("REF", "¿Los registros son coherentes entre sí?", "mayor")
def referencias(r):
    activos = {a.id for a in r.activos}
    controles = {c.id for c in r.controles}
    for nombre, filas in (("riesgo", r.riesgos), ("incidente", r.incidentes)):
        for x in filas:
            if x.activo not in activos:
                yield x.id, f"El {nombre} apunta al activo {x.activo}, que no está en el inventario"
    for b in r.respaldos:
        if b.activo not in activos:
            yield b.activo, "Hay un respaldo de un activo que no está en el inventario"
    for x in r.riesgos:
        for c in x.controles:
            if c not in controles:
                yield x.id, f"Usa el control {c}, que no está en la declaración de aplicabilidad"


@regla("RIE-1", "¿Quién responde por cada riesgo?", "mayor")
def riesgo_sin_responsable(r):
    for x in r.riesgos:
        if not x.responsable:
            yield x.id, "No tiene responsable asignado"


@regla("RIE-2", "¿Qué se hará con los riesgos altos y cuándo?", "mayor")
def riesgo_alto_sin_fecha(r):
    for x in r.riesgos:
        if x.nivel != "alto":
            continue
        if x.fecha_compromiso is None:
            yield x.id, f"Riesgo residual alto ({x.residual}) sin fecha de compromiso"
        elif x.fecha_compromiso < r.fecha_corte:
            yield x.id, f"Riesgo residual alto ({x.residual}) con compromiso vencido"


@regla("CTL-1", "¿Cómo demuestra que el control funciona?", "mayor")
def control_sin_evidencia(r):
    for c in r.controles:
        if c.aplica and c.estado == "implementado" and not c.evidencia:
            yield c.id, "Figura como implementado, pero no hay evidencia"


@regla("CTL-2", "¿Por qué se excluyó este control?", "mayor")
def exclusion_sin_justificar(r):
    for c in r.controles:
        if not c.aplica and not c.justificacion:
            yield c.id, "Está excluido sin justificación"


@regla("RES-1", "¿Todo sistema crítico tiene respaldo?", "mayor")
def critico_sin_respaldo(r):
    con_copia = {b.activo for b in r.respaldos if b.ultima_copia}
    for a in r.activos:
        if a.criticidad == "alta" and a.tipo != "infraestructura" and a.id not in con_copia:
            yield a.id, f"{a.nombre}: activo crítico sin respaldo registrado"


@regla("RES-2", "¿Cuándo probó por última vez que puede restaurar?", "mayor")
def restauracion_sin_probar(r):
    for b in r.respaldos:
        if b.ultima_prueba is None:
            yield b.activo, "Nunca se ha probado la restauración"
        elif (dias := (r.fecha_corte - b.ultima_prueba).days) > r.dias_max_prueba:
            yield b.activo, f"Última prueba hace {dias} días (máximo {r.dias_max_prueba})"


@regla("RES-3", "¿Recupera el servicio en el tiempo comprometido?", "mayor")
def rto_incumplido(r):
    for b in r.respaldos:
        if b.rto_medido_h is not None and b.rto_medido_h > b.rto_objetivo_h:
            yield b.activo, f"Tardó {b.rto_medido_h:g} h y el objetivo es {b.rto_objetivo_h:g} h"


@regla("INC-1", "¿Qué aprendieron de los incidentes graves?", "menor")
def incidente_sin_leccion(r):
    for i in r.incidentes:
        if i.cierre and i.severidad in {"critica", "alta"} and not i.leccion:
            yield i.id, "Incidente grave cerrado sin lección aprendida"


@regla("ACT-1", "¿Usan sistemas sin soporte del fabricante?", "mayor")
def sin_soporte(r):
    for a in r.activos:
        if a.fin_soporte and a.fin_soporte < r.fecha_corte:
            yield a.id, f"{a.nombre}: sin soporte desde {a.fin_soporte.isoformat()}"


@regla("PRY-1", "¿Los proyectos van según lo planeado?", "menor")
def proyecto_atrasado(r):
    for p in r.proyectos:
        if p.avance_planeado - p.avance_real >= 10:
            yield p.id, f"{p.nombre}: avance {p.avance_real}% frente a {p.avance_planeado}% planeado"
