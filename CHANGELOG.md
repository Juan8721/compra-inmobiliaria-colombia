# Registro de Versiones (`CHANGELOG.md`)

Todos los cambios relevantes del skill `compra-inmobiliaria-colombia` se documentan en este archivo siguiendo [Semantic Versioning](https://semver.org/lang/es/).

## [1.2.1] — 2026-12-30

### Correcciones
- **Leasing (R17):** El detector de condiciones pendientes ahora distingue el `sí` afirmativo (con tilde) del `si` condicional y evita falsos negativos con fórmulas bancarias estándar como `"radicado bajo el No."` o `"se expide a solicitud de"`.
- **Contratos — Entrega material (R18):** Las cláusulas encabezadas como `ENTREGA MATERIAL` que mencionan deudas de administración, servicios o desembolsos ya no se reclasifican como `Precio y pagos` y conservan la detección de cambio de fase de entrega.
- **Contratos — Listas numeradas internas (R19):** En contratos que usan cláusulas ordinales (`PRIMERA`, `SEGUNDA`, `TERCERA`...), las listas numeradas internas (`1.`, `2.`) permanecen dentro de su cláusula en lugar de crear bloques sueltos.
- **Importes notariales colombianos (R20):** `a_decimal` ahora reconoce el separador de millones con apóstrofe (`$600'000.000`, `$612’500.000,50`).

## [1.2.0] — 2026-12-30

### Correcciones

- **Leasing (R01–R02).** La auditoría distingue negaciones, solicitudes, condiciones y evidencia contradictoria. Verifica nombres y participaciones cuando se aporta el perfil. Las cartas sin cobertura suficiente generan alertas.
- **Exposición (R03–R06).** Los ejes sin evidencia quedan pendientes. Un cronograma incompleto o descuadrado impide recomendar continuar. Se conserva el riesgo jurídico más alto y se evalúan por separado entrega y registro.
- **Contratos (R07–R09).** Se comparan las cláusulas de ambas versiones por su contenido, con altas, bajas, textos anterior y actual y cambios pendientes de clasificación.
- **Tradición (R10).** Se reconocen encabezados con y sin tilde y se cotejan secuencia y total de anotaciones. Una lectura incompleta suspende las conclusiones agregadas de titularidad y gravámenes.
- **Privacidad (R11–R12).** Se detectan nuevas expresiones de saldos y topes, se normalizan importes reservados y se ocultan los fragmentos sensibles del informe.
- **Perfiles y pesos (R13–R15).** La plantilla usa los nombres de campos actuales. Se admiten perfiles 1.1 y montos en formato colombiano.
- **Expedientes (R16).** El inicio comprueba los archivos de trabajo existentes antes de escribir. El cierre de una carpeta parcial conserva los archivos presentes.

### Pruebas y documentación

- Se agregaron 16 regresiones, 4 controles y 15 pruebas de integración a las 15 originales. GitHub Actions descubre la suite completa en Ubuntu, macOS y Windows con Python 3.10 y 3.12.
- Se actualizaron las guías sobre la hora de escrituración y las referencias para retiros de FPV y cuentas AFC. El manual explica la compatibilidad de entradas y el significado de los nuevos campos de salida.

## [1.1.0] — 2026-12-29

### Añadido
- **Compatibilidad universal con Claude, Gemini, Google Antigravity y OpenAI Codex:**
  - Manifiesto nativo de Claude Code (`.claude-plugin/plugin.json`).
  - Manifiesto nativo de Gemini CLI (`gemini-extension.json`).
  - Instalador multiagente y multiplataforma `scripts/install.py` (`--agent all|claude|gemini|antigravity|codex|agents`) con instalación atómica segura y opción `--package-claude-zip` para generar un `.zip` listo para subir a Claude.ai / Claude Desktop.
- **Soporte completo en Windows, Linux y macOS:**
  - Reconfiguración automática `UTF-8` de salida estándar en todos los scripts para evitar errores `cp1252` con tildes y semáforos emoji en consolas Windows.
  - Cadena de extracción local multiplataforma en `scripts/validar_consistencia.py` (`pypdf` / `PyMuPDF` opcionales → `PDFKit` + `Vision OCR` en macOS → `pdftotext` / `tesseract` → respaldo multimodal nativo del agente).
  - Matriz de CI en GitHub Actions ampliada a `ubuntu-latest`, `macos-latest` y `windows-latest`, incluyendo pruebas del instalador multiagente y del empaquetador ZIP.

### Cambiado
- `SKILL.md` y `README.md` adaptados para cualquier comprador en Colombia (persona individual, pareja, familia o inversionistas) y cualquier plataforma compatible con Agent Skills.

## [1.0.0] — 2026-12-25

### Añadido
- **Punto de entrada y metadatos (`SKILL.md` y `agents/openai.yaml`):**
  - Enrutamiento modular con divulgación progresiva hacia 12 módulos funcionales, formato ejecutivo obligatorio de 10 secciones, 6 veredictos fundamentados y reglas estrictas de privacidad, rigor jurídico colombiano y anti-inyección de instrucciones.
- **13 referencias especializadas (`references/`):**
  - `proceso-compra.md`, `evaluacion-comercial.md`, `estudio-titulos.md`, `catastro-y-areas.md`, `propiedad-horizontal.md`, `leasing-habitacional.md`, `hipotecas.md`, `analisis-financiero.md`, `negociacion.md`, `promesa-compraventa.md`, `normativa-colombiana.md`, `privacidad.md` y `aprendizajes.md`.
  - Contraste jurídico verificado de los artículos 1859, 1860, 1861 y 1862 del Código Civil, artículo 89 de la Ley 153 de 1887, Ley 675 de 2001, Ley 1579 de 2012, Ley 258 de 1996, Ley 51 de 1983, Decreto 2555 de 2010 (Libro 28), Estatuto Tributario (arts. 90, 126-1, 126-4, 398), Decreto 1625 de 2016 y Decreto 1072 de 2015.
- **6 scripts deterministas sin dependencias externas de `pip` (`scripts/`):**
  - `calcular_dias_habiles.py`: motor completo de festivos colombianos (Ley Emiliani + Pascua) y detector de contradicciones contractuales.
  - `calcular_exposicion.py`: cálculo exacto (`Decimal`) de exposición antes de entrega y antes de dominio + semáforo de 5 niveles sin compensación entre ejes.
  - `calcular_desembolsos.py`: recálculo de tramos (traslado/eliminación de abonos intermedios), validación de FPV/AFC/Cesantías frente a mobiliario, costo de oportunidad y escenarios *Favorable*, *Base* y *Conservador*.
  - `validar_consistencia.py`: extractor local en macOS (`TXT`, `HTML`, `DOCX`, `XLSX`, `PDFKit` y `Vision OCR` en español), parser limpio de Certificados de Tradición y Libertad (SNR), matriz de consistencia documental, auditor de certificados de leasing y filtro de privacidad para borradores externos.
  - `comparar_versiones.py`: comparador cláusula por cláusula de promesas de compraventa (separando cambios materiales de errores de escritura y espacios en blanco) y detector de modificaciones sobre condiciones previamente acordadas en rondas de negociación.
  - `generar_inventario.py`: creador de la estructura estándar de 13 carpetas por propiedad, lista de chequeo de 48 verificaciones (`.csv`, `.md` y `.xlsx` nativo con soporte `No aplica` para compraventas ordinarias), auditoría SHA-256 con detección de duplicados y generador de expediente de cierre y retrospectiva.
- **10 plantillas operativas (`assets/plantillas/`) y lote de ejemplos sintéticos anonimizados (`assets/ejemplos-anonimizados/`).**
- **Suite automatizada de 14 pruebas de aceptación (`tests/test_aceptacion_14_pruebas.py`) y documentación integral (`docs/`).**
