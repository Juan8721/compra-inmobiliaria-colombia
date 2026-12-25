# `compra-inmobiliaria-colombia` — Agent Skill para Evaluación, Negociación y Compra Inmobiliaria en Colombia

[![Acceptance Tests](https://github.com/Juan8721/compra-inmobiliaria-colombia/actions/workflows/tests.yml/badge.svg)](https://github.com/Juan8721/compra-inmobiliaria-colombia/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Skill modular, auditable y sin dependencias externas obligatorias (**Python 3.10+ estándar**) para **Codex**, **Google Antigravity** y **Claude Code**, diseñado exclusivamente desde la **perspectiva del comprador** en Colombia.

Acompaña todo el ciclo de una compra inmobiliaria (vivienda urbana, casas campestres o de descanso, propiedad horizontal, lotes, compraventa ordinaria, hipoteca vigente o **leasing habitacional**):

1. **Evaluación comercial rigurosa ("Regla Cero" de áreas):** Concilia áreas comerciales, escrituradas/RPH y discriminadas en folio de matrícula antes de valorar `$/m²` o aceptar compra como *cuerpo cierto* (art. 1889 C.C.), separa precios publicados de cierres verificados y calcula el Costo Total de Propiedad (TCO).
2. **Auditoría documental y jurídica colombiana:** Extrae localmente documentos (`PDF`, `DOCX`, `XLSX`, `HTML`, `TXT` y OCR local en macOS con `PDFKit`/`Vision`), parsea Certificados de Tradición y Libertad (SNR), cruza códigos catastrales y prediales, audita las 11 etapas de un leasing habitacional (Decreto 2555 de 2010) y verifica los 29 puntos críticos de la promesa de compraventa (art. 89 Ley 153 de 1887 y arts. 1859–1862 C.C.).
3. **Planeación financiera, control de exposición y negociación disciplinada:** Separa patrimonio bruto de liquidez neta desplegable por fecha (validando reglas tributarias de FPV/AFC Dec. 1625/2016, cesantías Dec. 1072/2015 y mobiliario autónomo), mide capital expuesto antes de entrega y antes de registro con semáforo de 5 niveles **sin compensación de riesgos**, calcula días hábiles colombianos (Ley 51 de 1983 — Ley Emiliani), detecta cambios sobre acuerdos previos y protege la privacidad patrimonial en mensajes a vendedores.

> **Aviso legal:** Esta herramienta es un asistente técnico y analítico del comprador. Complementa —nunca sustituye— el estudio de títulos ni la asesoría profesional de un abogado o abogada inmobiliaria matriculada en Colombia.

---

## Instalación

Requiere únicamente **Python 3.10+** (cero paquetes de `pip`):

### Opción 1: Codex (`~/.codex/skills`)
```bash
git clone https://github.com/Juan8721/compra-inmobiliaria-colombia.git \
  "${CODEX_HOME:-$HOME/.codex}/skills/compra-inmobiliaria-colombia"
```
O mediante el instalador oficial `$skill-installer` de Codex:
```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
  --repo Juan8721/compra-inmobiliaria-colombia --path . --name compra-inmobiliaria-colombia
```

### Opción 2: Estándar Agent Skills / Antigravity / Claude Code
```bash
# Estándar Agent Skills (~/.agents/skills)
git clone https://github.com/Juan8721/compra-inmobiliaria-colombia.git \
  ~/.agents/skills/compra-inmobiliaria-colombia

# Google Antigravity (~/.gemini/config/skills)
git clone https://github.com/Juan8721/compra-inmobiliaria-colombia.git \
  ~/.gemini/config/skills/compra-inmobiliaria-colombia

# Claude Code (~/.claude/skills)
git clone https://github.com/Juan8721/compra-inmobiliaria-colombia.git \
  ~/.claude/skills/compra-inmobiliaria-colombia
```

---

## Arquitectura del Repositorio

```text
compra-inmobiliaria-colombia/
├── SKILL.md                                     # Punto de entrada conciso y enrutador progresivo
├── agents/
│   └── openai.yaml                              # Metadatos de interfaz y descubrimiento en Codex
├── references/                                  # 13 guías especializadas cargadas bajo demanda
│   ├── proceso-compra.md                        # Flujo completo, 13 carpetas estándar y cierre
│   ├── evaluacion-comercial.md                  # Regla Cero de áreas, comparables en Colombia y TCO
│   ├── estudio-titulos.md                       # Lectura crítica de CTL (SNR) y matriz documental
│   ├── catastro-y-areas.md                      # Catastro, predial, ICARE y riesgo de cuerpo cierto
│   ├── propiedad-horizontal.md                  # Ley 675/2001, piscina, parqueaderos e inspección
│   ├── leasing-habitacional.md                  # Dec. 2555/2010, 11 etapas bancarias y garantías
│   ├── hipotecas.md                             # Hipotecas abiertas, mayor extensión y liberación
│   ├── analisis-financiero.md                   # Liquidez neta, FPV/AFC/cesantías, muebles y escenarios
│   ├── negociacion.md                           # Semáforo 5 niveles, simetría pagos-entrega-gastos
│   ├── promesa-compraventa.md                   # Art. 89 Ley 153/1887, arras (1859–1861 C.C.) y 29 puntos
│   ├── normativa-colombiana.md                  # Fuentes oficiales .gov.co y taxonomía de 7 niveles
│   ├── privacidad.md                            # Seguridad patrimonial, control humano y anti-inyección
│   └── aprendizajes.md                          # Lecciones estructurales y protocolo gobernado de mejora
├── scripts/                                     # Motores deterministas (Python 3.10+ estándar)
│   ├── calcular_dias_habiles.py                 # Festivos Colombia (Ley 51/1983) y auditor de plazos
│   ├── calcular_exposicion.py                   # Exposición COP/% antes de entrega y dominio + semáforo
│   ├── calcular_desembolsos.py                  # Recálculo de tramos, validación de fondos y escenarios
│   ├── validar_consistencia.py                  # Extractor local, parser CTL (SNR), matriz y privacidad
│   ├── comparar_versiones.py                    # Diff de promesas (material vs. formal) y contraofertas
│   └── generar_inventario.py                    # 13 carpetas, 48 verificaciones (.csv/.md/.xlsx) y cierre
├── assets/
│   ├── plantillas/                              # 10 plantillas operativas listas para copiar por inmueble
│   └── ejemplos-anonimizados/                   # Casos sintéticos 100 % libres de PII para pruebas
├── tests/
│   └── test_aceptacion_14_pruebas.py            # Suite automatizada de las 14 pruebas de aceptación
├── docs/
│   ├── MANUAL_DE_USO.md                         # Manual completo y guía rápida en español
│   ├── DEPENDENCIAS_Y_LICENCIAS.md              # Inventario técnico, repositorios auditados y licencias
│   ├── INFORME_DE_PRUEBAS.md                    # Resultados verificables y limitaciones conocidas
│   └── MANTENIMIENTO.md                         # Protocolo de actualización normativa anual
├── CHANGELOG.md
└── LICENSE
```

---

## Ejemplos de Uso en tu Agente

- *"Quiero evaluar esta propiedad; crea su expediente de 13 carpetas con la lista de 48 verificaciones y prepárame las preguntas para la visita."*
- *"Analiza este Certificado de Tradición y Libertad, la escritura y el predial, y genera la matriz de consistencia documental."*
- *"Evalúa los riesgos de comprar esta casa con leasing habitacional y calcula cuánto dinero tendría expuesto antes de entrega y antes de registro."*
- *"Compara estas dos versiones de la promesa de compraventa diferenciando cambios materiales de errores de escritura y verifica los días hábiles."*
- *"Revisa qué cambió en la nueva propuesta del vendedor frente a lo acordado y redacta una contrapropuesta cuidando nuestra privacidad financiera."*
- *"Terminamos la negociación sin compra; genera el expediente de cierre con inventario SHA-256 y la retrospectiva."*

---

## Validación y Pruebas

Ejecuta la suite completa de 14 pruebas de aceptación con datos sintéticos:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 tests/test_aceptacion_14_pruebas.py
```

Consulta la documentación detallada en [docs/MANUAL_DE_USO.md](docs/MANUAL_DE_USO.md), [docs/DEPENDENCIAS_Y_LICENCIAS.md](docs/DEPENDENCIAS_Y_LICENCIAS.md) y [docs/INFORME_DE_PRUEBAS.md](docs/INFORME_DE_PRUEBAS.md).

---

## Licencia

Distribuido bajo la licencia [MIT](LICENSE).
