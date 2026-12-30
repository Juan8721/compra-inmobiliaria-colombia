# Informe de pruebas

## Versión 1.2.0 · 30 de diciembre de 2026

Se ejecutaron las **50 pruebas** en macOS con Python 3.14.7 sobre ejemplos ficticios y directorios temporales. Pasaron las 15 pruebas originales, las 16 regresiones R01–R16, los 4 controles C01–C04 y 15 casos de integración. En la versión 1.1.0 las 16 regresiones reproducían los fallos.

```bash
python3 -B -m unittest discover -s tests -p "test_*.py" -v
```

| Grupo | Casos comprobados |
|---|---|
| R01–R06 | Negación bancaria, cobertura parcial, ausencia de datos, conciliación, conservación de alertas y pago sin registro |
| R07–R10 | Precio en otra cláusula, cambio de matrícula, eliminación de arras y encabezados acentuados |
| R11–R16 | Saldos y límites privados, lectura de fuentes y participaciones, pesos colombianos y conservación del expediente |
| C01–C04 | Exposición tras renegociar, contrato idéntico, oferta pública sin saldos privados y pago con registro |
| Integración | Cartas válidas y contradictorias, porcentajes, folios truncados, garantías, datos inválidos, formatos monetarios, compatibilidad con 1.1, privacidad, cambios sin clasificar y carpeta parcial |

Los resultados de la matriz remota están en [GitHub Actions](https://github.com/Juan8721/compra-inmobiliaria-colombia/actions/workflows/tests.yml). La suite verifica comportamientos concretos de los scripts. No mide la precisión del OCR sobre expedientes reales ni reemplaza el cotejo jurídico y financiero de cada operación.

## Archivo histórico de la versión 1.0.0

Registro verificable de la ejecución de las **14 Pruebas de Aceptación** sobre `compra-inmobiliaria-colombia` (`v1.0.0`) empleando exclusivamente datos sintéticos anonimizados (`assets/ejemplos-anonimizados/`).

- **Comando reproducible:**
  ```bash
  PYTHONDONTWRITEBYTECODE=1 python3 ~/.codex/skills/compra-inmobiliaria-colombia/tests/test_aceptacion_14_pruebas.py
  ```
- **Resultado global:** **`14 / 14 PRUEBAS APROBADAS (OK)`** + `quick_validate.py` (`Skill is valid!`) + Descubrimiento en `codex-cli 0.172.0` + Prueba independiente en conversación nueva + Auditoría anti-PII (`0` coincidencias).

---

## 1. Matriz de Resultados de las 14 Pruebas de Aceptación

| Prueba | Requisito verificado | Script / Componente | Resultado obtenido | Estado |
| :---: | :--- | :--- | :--- | :---: |
| **PRUEBA 1** | Calcular que `$491.598.590` sobre `$612.500.000` representan aprox. el `80,26 %`. | `calcular_exposicion.py` | `Decimal("80.26")` (`"80,26 %"`), conciliando `$600.000.000 + $12.500.000 = $612.500.000`. | **APROBADA** |
| **PRUEBA 2** | Detectar riesgo crítico de desembolsar `80,26 %` sin entrega material, sin aval bancario acreditado y sin garantía independiente de devolución. | `calcular_exposicion.py` | Clasifica exposición y eje bancario en `🔴 Alto`, emite recomendación **`Renegociar`** y aplica la **regla de no compensación** (un `🟢 Bajo` comercial no oculta el `🔴 Alto`). | **APROBADA** |
| **PRUEBA 3** | Detectar que al eliminar un pago intermedio de `$80.000.000`, el saldo de `$120.901.410` pasa a `$200.901.410`. | `calcular_desembolsos.py` | `reestructurar_desembolsos(..., eliminar_ids=[2])` recalcula el saldo de cierre de `$120.901.410` a **`$200.901.410`** manteniendo el total exacto de `$612.500.000`. | **APROBADA** |
| **PRUEBA 4** | Detectar diferencias entre áreas de `151`, `121` y `110 m²`. | `validar_consistencia.py` | Detecta las brechas de `30,0 m²` (`151 vs 121`, *Sospecha*, `🟠`) y `11,0 m²` (`121 vs 110`, *Discrepancia*, `🟡`), y calcula el impacto en `$/m²` (`$3.973.510/m²` → `$4.958.678/m²` → `$5.454.545/m²`). | **APROBADA** |
| **PRUEBA 5** | Detectar códigos catastrales diferentes entre documentos. | `validar_consistencia.py` | Identifica discrepancia dígito a dígito entre código catastral del CTL y factura de Impuesto Predial (`🟠 Medio-alto`), además de titulares anteriores en el recibo predial. | **APROBADA** |
| **PRUEBA 6** | Identificar cambios de entrega material entre dos versiones de una promesa. | `comparar_versiones.py --modo contrato` | Detecta en Cláusula Cuarta el tránsito entre `contra_firma_de_escritura_publica` y `contra_segundo_desembolso_y_paz_y_salvo` y alerta sobre su sincronización con pagos y gastos. | **APROBADA** |
| **PRUEBA 7** | Calcular que `45` días hábiles desde el día hábil siguiente al `28-dic-2026` vencen el **`3 de marzo de 2027`**. | `calcular_dias_habiles.py` | Iniciando el `2026-12-29` y excluyendo sábados, domingos y festivos nacionales (`2027-01-01` Año Nuevo y `2027-01-11` Reyes Magos por Ley 51/1983), retorna **`2027-03-03`** y detecta contradicción contra `2027-03-08` (`48` días hábiles). | **APROBADA** |
| **PRUEBA 8** | Detectar que estar al día en cuotas de un leasing no demuestra su cancelación total ni aceptación de cesión. | `validar_consistencia.py --modo leasing` | Marca `demuestra_obligacion_al_dia = True`, `demuestra_cancelacion_total = False`, `demuestra_aceptacion_cesion = False` y semáforo `🔴 Alto`. | **APROBADA** |
| **PRUEBA 9** | Comparar dos versiones contractuales e identificar cambios materiales y errores de escritura. | `comparar_versiones.py --modo contrato` | Separa cambios materiales (entrega, eliminación de retención ORIP, corte de gastos al 1 de enero, saneamiento registral) de errores de escritura y espacios en blanco (`caada`, `Medellín_`, apellido discrepante en firmas, `____`). | **APROBADA** |
| **PRUEBA 10** | Comprobar que un mensaje preparado para un vendedor no incluya información financiera familiar reservada. | `validar_consistencia.py --modo privacidad` | Bloquea (`BLOQUEADO_POR_PRIVACIDAD`) mensajes que exponen saldos disponibles, reservas familiares o fondos reservados, y aprueba (`APROBADO`) contrapropuestas limpias. | **APROBADA** |
| **PRUEBA 11** | Detectar cuando una contrapropuesta modifica una condición previamente acordada. | `comparar_versiones.py --modo negociacion` | Detecta `modifica_condicion_previamente_acordada = True` sobre entrega material y gastos previos, identifica que beneficia al vendedor y formula la contrapropuesta simétrica (`$200.901.410` en escritura). | **APROBADA** |
| **PRUEBA 12** | Comprobar que las secciones de leasing puedan marcarse como no aplicables en una compraventa ordinaria. | `generar_inventario.py` y `validar_consistencia.py` | En modalidad `ordinaria`, el validador retorna `NO_APLICA` y la lista de chequeo de 48 ítems marca automáticamente los 6 controles de `06 Leasing` + `CHK-40` como `No aplica = TRUE` con nota justificativa (`41` pendientes activos). | **APROBADA** |
| **PRUEBA 13** | Simular una negociación terminada sin compra y generar el expediente de cierre y su retrospectiva. | `generar_inventario.py --modo cierre` | Genera `13. Retrospectiva/retrospectiva-cierre.md` e `inventario-cierre-sha256.json`, consolida costos de asesoría, cuantifica exposición evitada y separa particularidades del inmueble de mejoras propuestas sin auto-modificar `SKILL.md`. | **APROBADA** |
| **PRUEBA 14** | Verificar que el skill funcione desde una conversación nueva, sin depender del historial de esta conversación. | `quick_validate.py` + `codex exec` + Subagente limpio | 1) `quick_validate.py` oficial de Codex: `Skill is valid!`<br>2) `codex-cli 0.172.0` en sesión nueva descubre `$compra-inmobiliaria-colombia` v1.0.0.<br>3) Un agente independiente sin historial cargó `SKILL.md`, ejecutó los scripts sobre el caso sintético y entregó las 10 secciones ejecutivas exactas con veredicto **`Renegociar`**. | **APROBADA** |

---

## 2. Errores Encontrados Durante el Desarrollo y Correcciones Aplicadas

1. **Comparación difusa de apellidos con y sin tilde entre comparecencia y firmas (`comparar_versiones.py`):**
   - *Hallazgo:* En la primera corrida de `PRUEBA 9`, comparar un apellido con tilde en comparecencia (`VÉLEZ`) contra una variante con error tipográfico sin tilde en firmas (`VELEZCA`) quedaba por debajo del umbral `0.80` de `difflib`.
   - *Corrección:* Se añadió normalización Unicode NFD (`_sin_tildes`) antes del cotejo difuso y se calibró el umbral a `0.72`, capturando con precisión variaciones reales de apellidos (`VELEZCA/VÉLEZ`, letras sobrantes o cambios `S/Z`).
2. **Falso positivo de punto suelto tras abreviaturas `No.` y `Nos.` (`comparar_versiones.py`):**
   - *Hallazgo:* La expresión regular inicial para detectar puntos huérfanos antes de cédulas (`y . 77.333.444`) marcaba también expresiones válidas como `No. 99.000.111`.
   - *Corrección:* Se restringió el patrón con *lookbehind* al contexto real de error (`y .`, `, .` o espacio previo al punto), eliminando el falso positivo.
3. **Independencia de `PyYAML` en Python 3.14 del sistema y limpieza de rutas en `.pyc` (`test_aceptacion_14_pruebas.py` y `.gitignore`):**
   - *Hallazgo:* El intérprete global `Python 3.14.7` de Homebrew no trae `PyYAML` preinstalado (usado por `quick_validate.py` de `skill-creator`), y los archivos `__pycache__/*.pyc` almacenan la ruta local del usuario en metadatos de compilación.
   - *Corrección:* Se añadió validación estructural nativa sin dependencias en `test_prueba_14` + detección automática de entornos locales con `PyYAML` para invocar `quick_validate.py` oficial, y se añadió `.gitignore` + limpieza de `__pycache__` tras la auditoría anti-PII (`0` coincidencias sensibles en todo el paquete).

---

## 3. Limitaciones Conocidas y Controles Operativos

1. **Conectores externos según sesión:** En sesiones de Codex donde no estén activos conectores en vivo de Gmail, WhatsApp o portales municipales/bancarios, el skill opera sobre archivos descargados o exportados localmente (`.pdf`, `.docx`, `.xlsx`, `.txt`, `.zip`, `.html`) e indica qué soporte exportar.
2. **OCR sobre escaneos de muy baja resolución o manuscritos:** El extractor local usa **Vision OCR** nativo de macOS (`accurate`, `es-ES`), que ofrece alta precisión en escrituras y certificados impresos sin subir datos a internet; sin embargo, sellos borrosos, firmas manuscritas o fotocopias ilegibles requieren siempre contraste visual humano y validación de la abogada.
3. **Tarifas municipales, departamentales y bancarias variables:** El skill no inventa tasas, retenciones ni costos notariales cerrados; exige ingresar o cotizar los valores vigentes del municipio/departamento/entidad financiera de cada operación.
