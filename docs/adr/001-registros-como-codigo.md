# ADR 001: registros de gobierno en CSV versionado

**Estado:** aceptada

## Contexto

Los registros de riesgos y controles suelen vivir en hojas de cálculo sueltas. Nadie sabe quién cambió qué, y las inconsistencias aparecen el día de la auditoría.

## Decisión

- Los registros son CSV en Git: se abren en Excel y cada cambio queda con autor y fecha.
- Las reglas de revisión son código con pruebas automáticas.
- Sin dependencias en ejecución: solo la biblioteca estándar de Python.
- La prioridad de un proyecto es `(0,5 × seguridad del paciente + 0,3 × riesgo normativo + 0,2 × valor institucional) / esfuerzo`. Los pesos son una propuesta: los debe fijar el comité directivo.

## Consecuencias

- A favor: trazabilidad, revisión por pares y un tablero que se puede reproducir.
- En contra: no hay permisos por fila ni flujo de aprobación. Con varios equipos editando a la vez convendría una herramienta especializada.
- Los registros reales describen debilidades de seguridad: deben vivir en un repositorio **privado**.
