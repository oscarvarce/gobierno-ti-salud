# Gobierno de TI en salud

Registros de riesgos, controles, respaldos e incidentes de una clínica **ficticia**, y una herramienta que responde una pregunta: **¿qué encontraría un auditor si llegara hoy?**

![Tablero con indicadores y hallazgos](docs/ejemplo/tablero.png)

## El problema

Muchas instituciones tienen sus registros al día, pero incoherentes: controles "implementados" sin evidencia, respaldos que nadie ha probado, riesgos sin dueño. Se descubre en la auditoría. Aquí se descubre antes.

## Cómo usarlo

Requiere Python 3.10 o superior y nada más.

```bash
python -m gobierno_ti              # revisa datos/ y genera tablero.html
python -m gobierno_ti --estricto   # termina con error si hay hallazgos mayores
```

Con los datos de ejemplo encuentra 8 hallazgos mayores y 3 menores, puestos a propósito:

```text
mayor CTL-1  6.3   Figura como implementado, pero no hay evidencia
mayor RES-2  A04   Nunca se ha probado la restauración
mayor RES-3  A02   Tardó 6 h y el objetivo es 4 h
mayor RIE-2  R03   Riesgo residual alto (16) sin fecha de compromiso
```

## Qué contiene

| Ruta | Contenido |
| --- | --- |
| `datos/` | Activos, riesgos, controles, respaldos, incidentes y proyectos |
| `gobierno_ti/reglas.py` | Las reglas, cada una con su pregunta de auditoría |
| `docs/01-politica-seguridad.md` | Política y responsabilidades |
| `docs/02-metodologia-riesgos.md` | Escalas y niveles de riesgo |
| `docs/03-continuidad.md` | Tiempos de recuperación y contingencia asistencial |
| `docs/04-guia-auditoria.md` | Cómo responder, con qué evidencia |
| `docs/adr/` | Decisiones de diseño y sus límites |

## Desarrollo

```bash
pip install -e ".[dev]"
pytest
```

## Alcance

- La institución y todos los datos son inventados.
- Incluye 19 de los 93 controles del Anexo A de ISO/IEC 27001:2022, con resúmenes propios. El texto oficial se consulta en la norma.
- Es una demostración: no certifica el cumplimiento de ninguna norma.
- Desarrollado con apoyo de IA (Claude) y revisado por el autor.

## Autor

Oscar Mauricio Vargas Arce, ingeniero de sistemas. [LinkedIn](https://www.linkedin.com/in/ovarce/) · Licencia MIT
