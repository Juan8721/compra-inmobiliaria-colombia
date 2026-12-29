# Registro de Versiones (`CHANGELOG.md`)

Todos los cambios relevantes del skill `compra-inmobiliaria-colombia` se documentan en este archivo siguiendo [Semantic Versioning](https://semver.org/lang/es/).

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
