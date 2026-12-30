# Guía para atender una auditoría

Cada respuesta sigue el mismo orden: **política → responsable → evidencia → medición → mejora.**

| Pregunta | Dónde está la respuesta | Regla que la revisa |
| --- | --- | --- |
| ¿Quién responde por cada riesgo? | `riesgos.csv`, columna responsable | RIE-1 |
| ¿Qué harán con los riesgos altos y cuándo? | `riesgos.csv`, fecha de compromiso | RIE-2 |
| ¿Cómo demuestra que el control funciona? | `controles.csv`, evidencia | CTL-1 |
| ¿Por qué se excluyó este control? | `controles.csv`, justificación | CTL-2 |
| ¿Todo sistema crítico tiene respaldo? | `respaldos.csv` frente a `activos.csv` | RES-1 |
| ¿Cuándo probó la restauración? | `respaldos.csv`, última prueba | RES-2 |
| ¿Recupera en el tiempo comprometido? | `respaldos.csv`, RTO medido y objetivo | RES-3 |
| ¿Qué aprendieron de los incidentes graves? | `incidentes.csv`, lección | INC-1 |
| ¿Usan sistemas sin soporte? | `activos.csv`, fin de soporte | ACT-1 |

**Si falta un dato:** "No lo tengo a la mano; lo verifico y se lo entrego con la evidencia". Un hallazgo reconocido con plan y fecha pesa menos que una respuesta improvisada.
