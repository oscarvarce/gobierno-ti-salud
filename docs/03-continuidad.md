# Plan de continuidad de TI

La pregunta que importa no es si hay copias, sino **cuánto tarda en volver el servicio y qué hace la clínica mientras tanto**.

| Sistema | RTO: tiempo máximo sin servicio | RPO: pérdida máxima de datos | Contingencia asistencial |
| --- | --- | --- | --- |
| Historia clínica y su base de datos | 4 h | 4 h | Formatos en papel; transcripción al volver |
| Laboratorio | 8 h | 24 h | Reporte impreso y entrega telefónica de valores críticos |
| Imágenes diagnósticas | 8 h | 24 h | Consulta en la consola del equipo |
| Directorio de usuarios | 2 h | 24 h | Cuentas de emergencia custodiadas |
| ERP | 24 h | 24 h | Registro manual y cargue posterior |

## Al declarar una contingencia

1. El líder de turno evalúa y avisa a la dirección de sistemas.
2. La dirección declara la contingencia y avisa a la dirección médica.
3. Los servicios activan su procedimiento manual.
4. Infraestructura restaura en el orden de la tabla y registra la hora de cada paso.
5. El área usuaria valida antes de reabrir.
6. En cinco días hábiles se documentan causa, lección y ajustes.

## Pruebas

Restauración trimestral de cada sistema crítico, con el tiempo medido en `datos/respaldos.csv`. Un simulacro anual con las áreas asistenciales.
