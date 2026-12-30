"""Lectura de los registros de gobierno. Un registro mal escrito falla aquí, con archivo y fila."""
from __future__ import annotations

import csv
import json
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path


class DatoInvalido(ValueError):
    """Un registro no cumple el formato esperado."""


@dataclass(frozen=True)
class Activo:
    id: str
    nombre: str
    tipo: str
    criticidad: str
    responsable: str
    datos_sensibles: bool
    fin_soporte: date | None


@dataclass(frozen=True)
class Riesgo:
    id: str
    activo: str
    descripcion: str
    prob_inherente: int
    impacto_inherente: int
    prob_residual: int
    impacto_residual: int
    controles: tuple[str, ...]
    tratamiento: str
    responsable: str
    fecha_compromiso: date | None

    @property
    def inherente(self) -> int:
        return self.prob_inherente * self.impacto_inherente

    @property
    def residual(self) -> int:
        return self.prob_residual * self.impacto_residual

    @property
    def nivel(self) -> str:
        return nivel_riesgo(self.residual)


@dataclass(frozen=True)
class Control:
    id: str
    tema: str
    resumen: str
    aplica: bool
    estado: str
    justificacion: str
    evidencia: str


@dataclass(frozen=True)
class Respaldo:
    activo: str
    frecuencia: str
    ultima_copia: date | None
    ultima_prueba: date | None
    rto_objetivo_h: float
    rto_medido_h: float | None


@dataclass(frozen=True)
class Incidente:
    id: str
    activo: str
    severidad: str
    apertura: datetime
    cierre: datetime | None
    causa: str
    leccion: str

    @property
    def horas(self) -> float | None:
        if self.cierre is None:
            return None
        return (self.cierre - self.apertura).total_seconds() / 3600


@dataclass(frozen=True)
class Proyecto:
    id: str
    nombre: str
    seguridad_paciente: int
    riesgo_normativo: int
    valor_institucional: int
    esfuerzo: int
    avance_planeado: int
    avance_real: int
    presupuesto: float
    ejecutado: float

    @property
    def prioridad(self) -> float:
        """Beneficio ponderado sobre esfuerzo. Los pesos se explican en docs/adr/001."""
        beneficio = (
            0.5 * self.seguridad_paciente
            + 0.3 * self.riesgo_normativo
            + 0.2 * self.valor_institucional
        )
        return round(beneficio / self.esfuerzo, 2)


@dataclass(frozen=True)
class Registros:
    institucion: str
    fecha_corte: date
    dias_max_prueba: int
    horas_objetivo: dict[str, float]
    activos: list[Activo]
    riesgos: list[Riesgo]
    controles: list[Control]
    respaldos: list[Respaldo]
    incidentes: list[Incidente]
    proyectos: list[Proyecto]


def nivel_riesgo(puntaje: int) -> str:
    if puntaje >= 15:
        return "alto"
    if puntaje >= 8:
        return "medio"
    return "bajo"


def _fecha(v: str) -> date | None:
    return date.fromisoformat(v) if v else None


def _escala(v: str) -> int:
    n = int(v)
    if not 1 <= n <= 5:
        raise ValueError(f"{n} está fuera de la escala 1 a 5")
    return n


def _porcentaje(v: str) -> int:
    n = int(v)
    if not 0 <= n <= 100:
        raise ValueError(f"{n} no es un porcentaje válido")
    return n


def _opcion(v: str, validas: set[str]) -> str:
    if v not in validas:
        raise ValueError(f"'{v}' no es válido; use {', '.join(sorted(validas))}")
    return v


def _si_no(v: str) -> bool:
    return _opcion(v, {"si", "no"}) == "si"


def _leer(ruta: Path, construir) -> list:
    filas = []
    with ruta.open(encoding="utf-8-sig", newline="") as f:
        for n, fila in enumerate(csv.DictReader(f), start=2):
            fila = {k: (v or "").strip() for k, v in fila.items() if k}
            try:
                filas.append(construir(fila))
            except (KeyError, ValueError) as e:
                raise DatoInvalido(f"{ruta.name}, fila {n}: {e}") from e
    return filas


def _activo(f):
    return Activo(
        f["id"], f["nombre"], f["tipo"], _opcion(f["criticidad"], {"alta", "media", "baja"}),
        f["responsable"], _si_no(f["datos_sensibles"]), _fecha(f["fin_soporte"]),
    )


def _riesgo(f):
    r = Riesgo(
        f["id"], f["activo"], f["descripcion"],
        _escala(f["prob_inherente"]), _escala(f["impacto_inherente"]),
        _escala(f["prob_residual"]), _escala(f["impacto_residual"]),
        tuple(c.strip() for c in f["controles"].split("|") if c.strip()),
        _opcion(f["tratamiento"], {"mitigar", "aceptar", "transferir", "evitar"}),
        f["responsable"], _fecha(f["fecha_compromiso"]),
    )
    if r.residual > r.inherente:
        raise ValueError("el riesgo residual no puede superar al inherente")
    return r


def _control(f):
    return Control(
        f["id"], _opcion(f["tema"], {"organizacional", "personas", "fisico", "tecnologico"}),
        f["resumen"], _si_no(f["aplica"]),
        _opcion(f["estado"], {"implementado", "parcial", "planeado", "no_aplica"}),
        f["justificacion"], f["evidencia"],
    )


def _respaldo(f):
    return Respaldo(
        f["activo"], f["frecuencia"], _fecha(f["ultima_copia"]),
        _fecha(f["ultima_prueba_restauracion"]), float(f["rto_objetivo_h"]),
        float(f["rto_medido_h"]) if f["rto_medido_h"] else None,
    )


def _incidente(f):
    i = Incidente(
        f["id"], f["activo"], _opcion(f["severidad"], {"critica", "alta", "media", "baja"}),
        datetime.fromisoformat(f["apertura"]),
        datetime.fromisoformat(f["cierre"]) if f["cierre"] else None,
        f["causa"], f["leccion"],
    )
    if i.cierre and i.cierre < i.apertura:
        raise ValueError("el cierre es anterior a la apertura")
    return i


def _proyecto(f):
    return Proyecto(
        f["id"], f["nombre"], _escala(f["seguridad_paciente"]), _escala(f["riesgo_normativo"]),
        _escala(f["valor_institucional"]), _escala(f["esfuerzo"]),
        _porcentaje(f["avance_planeado"]), _porcentaje(f["avance_real"]),
        float(f["presupuesto_mcop"]), float(f["ejecutado_mcop"]),
    )


def cargar(carpeta: Path) -> Registros:
    ctx = json.loads((carpeta / "contexto.json").read_text(encoding="utf-8"))
    return Registros(
        institucion=ctx["institucion"],
        fecha_corte=date.fromisoformat(ctx["fecha_corte"]),
        dias_max_prueba=int(ctx["dias_max_prueba_restauracion"]),
        horas_objetivo={k: float(v) for k, v in ctx["horas_objetivo_incidente"].items()},
        activos=_leer(carpeta / "activos.csv", _activo),
        riesgos=_leer(carpeta / "riesgos.csv", _riesgo),
        controles=_leer(carpeta / "controles.csv", _control),
        respaldos=_leer(carpeta / "respaldos.csv", _respaldo),
        incidentes=_leer(carpeta / "incidentes.csv", _incidente),
        proyectos=_leer(carpeta / "proyectos.csv", _proyecto),
    )
