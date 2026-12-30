"""Tablero HTML en un solo archivo, sin dependencias ni conexión a internet."""
from __future__ import annotations

from html import escape as e

from .indicadores import Indicador
from .modelo import Registros, nivel_riesgo
from .reglas import Hallazgo

_CSS = """
:root{--fondo:#f5f7f7;--panel:#fff;--texto:#16262b;--suave:#54676d;--linea:#d6dfe0;--marca:#0b5c6b;
--alto:#b3372b;--alto-f:#f7dcd8;--medio:#8a5a00;--medio-f:#fbebc8;--bajo:#1d6b45;--bajo-f:#d7eede}
@media(prefers-color-scheme:dark){:root{--fondo:#0f191c;--panel:#17252a;--texto:#e6eeef;--suave:#9db0b5;
--linea:#2b3d43;--marca:#6cc4d3;--alto:#ff9b8e;--alto-f:#4a211d;--medio:#f2c462;--medio-f:#43330f;
--bajo:#86d6a8;--bajo-f:#17392a}}
*{box-sizing:border-box}body{margin:0;background:var(--fondo);color:var(--texto);
font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1080px;margin:0 auto;padding:32px 16px 64px}
h1{font-size:1.75rem;line-height:1.2;margin:0 0 4px}h2{font-size:1.2rem;margin:40px 0 4px}
p{margin:0 0 12px;color:var(--suave);max-width:70ch}
.ind{display:grid;grid-template-columns:repeat(auto-fit,minmax(185px,1fr));gap:12px;margin-top:24px}
.ind div{background:var(--panel);border:1px solid var(--linea);border-radius:8px;padding:14px}
.ind b{display:block;font-size:1.8rem;line-height:1.2;font-variant-numeric:tabular-nums}
.ind span:not(.e){display:block;font-size:.85rem;color:var(--suave)}.ind .n:not(.e){color:var(--texto);font-weight:600}.ind .e{margin-top:8px}
.e{display:inline-block;border-radius:4px;padding:1px 8px;font-size:.8rem;font-weight:600;white-space:nowrap}
.alto{color:var(--alto);background:var(--alto-f)}.medio{color:var(--medio);background:var(--medio-f)}
.bajo{color:var(--bajo);background:var(--bajo-f)}
.t{overflow-x:auto;background:var(--panel);border:1px solid var(--linea);border-radius:8px}
table{border-collapse:collapse;width:100%;font-size:.92rem}
th,td{text-align:left;padding:9px 12px;border-bottom:1px solid var(--linea);vertical-align:top}
tr:last-child td{border-bottom:0}th{color:var(--suave);font-weight:600;white-space:nowrap}
.num{text-align:right;font-variant-numeric:tabular-nums}
.mapa{max-width:620px}.mapa table{table-layout:fixed}
.mapa td,.mapa th{text-align:center;height:46px;vertical-align:middle;border:1px solid var(--linea);padding:4px;white-space:normal}
.mapa th:first-child{width:112px}
footer{margin-top:40px;font-size:.85rem;color:var(--suave)}
"""

_PALABRA = {"implementado": "bajo", "parcial": "medio", "planeado": "alto", "no_aplica": "", "mayor": "alto", "menor": "medio"}


def _etiqueta(texto: str, clase: str) -> str:
    return f'<span class="e {clase}">{e(texto)}</span>'


def _tabla(columnas: list[str], filas: list[list[str]], numericas: frozenset[int] = frozenset()) -> str:
    """Las celdas llegan ya escapadas: quien arma la fila decide qué es HTML."""
    cab = "".join(f'<th{" class=num" if i in numericas else ""}>{e(c)}</th>' for i, c in enumerate(columnas))
    cuerpo = "".join(
        "<tr>" + "".join(f'<td{" class=num" if i in numericas else ""}>{c}</td>' for i, c in enumerate(f)) + "</tr>"
        for f in filas
    )
    return f'<div class="t"><table><thead><tr>{cab}</tr></thead><tbody>{cuerpo}</tbody></table></div>'


def _mapa(r: Registros) -> str:
    filas = []
    for prob in range(5, 0, -1):
        celdas = [f"<th>Probab. {prob}</th>"]
        for imp in range(1, 6):
            ids = [x.id for x in r.riesgos if (x.prob_residual, x.impacto_residual) == (prob, imp)]
            celdas.append(f'<td class="{nivel_riesgo(prob * imp)}"><b>{e(" ".join(ids))}</b></td>')
        filas.append("<tr>" + "".join(celdas) + "</tr>")
    pie = "<tr><th></th>" + "".join(f"<th>Impacto {i}</th>" for i in range(1, 6)) + "</tr>"
    return f'<div class="t mapa"><table>{"".join(filas)}{pie}</table></div>'


def generar(r: Registros, indicadores: list[Indicador], hallazgos: list[Hallazgo]) -> str:
    nombres = {a.id: a.nombre for a in r.activos}
    tarjetas = "".join(
        f'<div><span class="n">{e(i.nombre)}</span><b>{e(i.valor)}</b><span>{e(i.detalle)}</span>'
        f'{_etiqueta("Cumple" if i.cumple else "Requiere atención", "bajo" if i.cumple else "alto")}</div>'
        for i in indicadores
    )
    t_hallazgos = _tabla(
        ["Gravedad", "Pregunta del auditor", "Registro", "Qué encontró"],
        [[_etiqueta(h.gravedad.capitalize(), _PALABRA[h.gravedad]), e(h.pregunta), e(h.referencia), e(h.detalle)]
         for h in hallazgos],
    ) if hallazgos else "<p>No hay hallazgos en este corte.</p>"
    t_riesgos = _tabla(
        ["ID", "Riesgo", "Activo", "Inherente", "Residual", "Responsable", "Compromiso"],
        [[e(x.id), e(x.descripcion), e(nombres.get(x.activo, x.activo)), str(x.inherente),
          _etiqueta(f"{x.residual} {x.nivel}", x.nivel), e(x.responsable or "Sin asignar"),
          x.fecha_compromiso.isoformat() if x.fecha_compromiso else "Sin fecha"]
         for x in sorted(r.riesgos, key=lambda x: -x.residual)],
        frozenset({3}),
    )
    t_proyectos = _tabla(
        ["Proyecto", "Prioridad", "Avance real", "Planeado", "Presupuesto (M COP)", "Ejecutado (M COP)"],
        [[e(p.nombre), f"{p.prioridad:.2f}", f"{p.avance_real}%", f"{p.avance_planeado}%", f"{p.presupuesto:g}", f"{p.ejecutado:g}"]
         for p in sorted(r.proyectos, key=lambda p: -p.prioridad)],
        frozenset({1, 2, 3, 4, 5}),
    )
    t_controles = _tabla(
        ["Control", "Qué cubre", "Estado", "Justificación", "Evidencia"],
        [[e(c.id), e(c.resumen), _etiqueta(c.estado.replace("_", " ").capitalize(), _PALABRA[c.estado]),
          e(c.justificacion or "Falta"), e(c.evidencia or "Sin evidencia" if c.aplica else "No requiere")]
         for c in r.controles],
    )
    return f"""<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tablero de gobierno de TI</title><style>{_CSS}</style></head><body><main>
<h1>Tablero de gobierno de TI</h1>
<p>{e(r.institucion)}. Corte: {r.fecha_corte.isoformat()}</p>
<section class="ind">{tarjetas}</section>
<h2>Hallazgos antes de la auditoría</h2><p>Lo que un auditor encontraría hoy, con la pregunta que lo destapa.</p>{t_hallazgos}
<h2>Mapa de riesgo residual</h2><p>Dónde queda cada riesgo después de los controles actuales.</p>{_mapa(r)}
<h2>Registro de riesgos</h2><p>Ordenado por riesgo residual.</p>{t_riesgos}
<h2>Portafolio de proyectos</h2><p>Ordenado por beneficio ponderado sobre esfuerzo.</p>{t_proyectos}
<h2>Declaración de aplicabilidad (extracto)</h2><p>{len(r.controles)} de los 93 controles del Anexo A de ISO/IEC 27001:2022, con resúmenes propios.</p>{t_controles}
<footer>Institución y datos ficticios. Demostración de portafolio; no certifica el cumplimiento de ninguna norma.</footer>
</main></body></html>
"""
