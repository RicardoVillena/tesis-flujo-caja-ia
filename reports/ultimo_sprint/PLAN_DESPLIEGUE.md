# Plan de despliegue mínimo (semana 14)

## Alcance

Generar una vez al año el pronóstico del FCL del ejercicio siguiente y entregarlo como una tabla para el accionista o analista. Es un **proceso por lotes**: los estados financieros auditados se publican anualmente y no se requiere un servicio permanente.

El pronóstico apoya la revisión de empresas. No es una recomendación de inversión.

## Estado actual

| Componente | Estado |
|---|---|
| Modelo E1 reproducible, con sus configuraciones | Disponible |
| Pronóstico 2026 de siete emisoras, con fuentes y huellas SHA-256 | Disponible en el [avance 13](../../mejora_dataset/avance_13_pronostico_2026/INFORME_PRONOSTICO.md) |
| Comando que verifica y reproduce el pronóstico | Disponible. Ejecutado el 10 de diciembre de 2026, sin diferencias, en unos 5 segundos |
| Comando que evalúa el pronóstico con resultados reales | Disponible. Espera los estados auditados de 2026 |
| Reporte de lectura sencilla para el usuario | **Pendiente** |
| Prueba en otro equipo | **Pendiente** |

## Flujo

1. **Entrada.** Estados financieros anuales publicados en la SMV y variables macroeconómicas del BCRP.
2. **Validación.** Comprobar moneda, escala, signo del CAPEX y fecha de publicación.
3. **Pronóstico.** Ejecutar E1 y la persistencia como referencia.
4. **Salida.** Tabla con empresa, moneda, FCL del último año, pronóstico y enlace a la fuente.
5. **Evaluación.** Comparar con el FCL real cuando se publique.

## Requisitos

Python 3.12, las dependencias de `requirements-linea-d.txt` y un equipo sin GPU.

```bash
pip install -r requirements-linea-d.txt
python mejora_dataset/avance_13_pronostico_2026/congelar.py --check
```

## Actividades de la semana 14

| Actividad | Criterio de aceptación |
|---|---|
| 1. Instalar en un segundo equipo desde GitHub | El comando `--check` termina sin diferencias |
| 2. Generar el reporte de las siete emisoras | Los valores coinciden con [pronosticos.csv](../../mejora_dataset/avance_13_pronostico_2026/congelado/pronosticos.csv) |
| 3. Probar entradas inválidas (dato faltante, moneda incorrecta, CAPEX positivo) | El proceso se detiene o marca el caso, sin emitir un pronóstico silencioso |
| 4. Hacer una demostración con un usuario | El usuario identifica el pronóstico, la fuente y las limitaciones |

## Seguimiento y reversión

- **Control anual:** RMSE y MAE de E1 frente a la persistencia.
- **Alerta:** si E1 tiene un RMSE mayor que la persistencia en el año evaluado, se revisa antes de usarlo de nuevo.
- **Respaldo:** la persistencia, que no requiere entrenamiento.
- **Versiones:** cada pronóstico conserva su código, sus datos y su huella. Nunca se sobrescribe.

## Riesgos

| Riesgo | Medida |
|---|---|
| El error se concentra en pocas emisoras grandes | Mostrar siempre la referencia de persistencia y advertirlo en el reporte |
| Errores de escala o reexpresiones en la fuente | Validar con el documento oficial antes de pronosticar |
| Cobertura limitada a siete emisoras con evidencia completa | Ampliarla solo con documentos verificados |
| La evaluación 2026 aún no existe | Presentar el pronóstico como pendiente de confirmación |
