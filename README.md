# `compra-inmobiliaria-colombia` — Agent Skill para Evaluación, Negociación y Compra Inmobiliaria en Colombia

[![Acceptance Tests](https://github.com/Juan8721/compra-inmobiliaria-colombia/actions/workflows/tests.yml/badge.svg)](https://github.com/Juan8721/compra-inmobiliaria-colombia/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

Skill portable, modular y sin dependencias externas obligatorias (**Python 3.10+ estándar** en **macOS, Linux y Windows**) compatible con **Claude** (Claude Code, Claude Desktop y Claude.ai), **Gemini** (Gemini CLI y Google Antigravity) y **OpenAI Codex**.

Diseñado para cualquier comprador en Colombia (persona individual, pareja, familia o inversionistas) que quiera evaluar, negociar, auditar documentos y cerrar —o descartar a tiempo— la compra de un inmueble urbano, campestre, en propiedad horizontal, con hipoteca vigente, con **leasing habitacional** o de contado:

1. **Evaluación comercial rigurosa ("Regla Cero" de áreas):** Concilia áreas comerciales, escrituradas/RPH y discriminadas en folio de matrícula antes de valorar `$/m²` o aceptar compra como *cuerpo cierto* (art. 1889 C.C.), separa precios publicados de cierres verificados y calcula el Costo Total de Propiedad (TCO).
2. **Auditoría documental y jurídica colombiana:** Extrae localmente documentos (`PDF`, `DOCX`, `XLSX`, `HTML`, `TXT`), parsea Certificados de Tradición y Libertad (SNR), cruza códigos catastrales y prediales, audita las 11 etapas de un leasing habitacional (Decreto 2555 de 2010) y verifica los 29 puntos críticos de la promesa de compraventa (art. 89 Ley 153 de 1887 y arts. 1859–1862 C.C.).
3. **Planeación financiera, control de exposición y negociación disciplinada:** Separa patrimonio bruto de liquidez neta desplegable por fecha (validando reglas tributarias de FPV/AFC Dec. 1625/2016, cesantías Dec. 1072/2015 y mobiliario autónomo), mide capital expuesto antes de entrega y antes de registro con semáforo de 5 niveles **sin compensación de riesgos**, calcula días hábiles colombianos (Ley 51 de 1983 — Ley Emiliani), detecta cambios sobre acuerdos previos y protege la privacidad patrimonial en mensajes a vendedores.

> **Aviso legal:** Esta herramienta es un asistente técnico y analítico del comprador. Complementa —nunca sustituye— el estudio de títulos ni la asesoría profesional de un abogado o abogada inmobiliaria matriculada en Colombia.

---

## Novedades de la versión 1.2.0

El asistente distingue la falta de evidencia de un riesgo bajo. Si solo se conoce el precio, devuelve **Información insuficiente**. Si los pagos no cuadran, muestra el desfase antes de proponer un ajuste. La revisión de contratos conserva ambas versiones de cada cláusula modificada y la de leasing señala negaciones, condiciones y contradicciones.

**Ejemplo de negociación.** En el [caso ficticio de leasing](assets/ejemplos-anonimizados/caso_anonimizado_leasing.json), trasladar el pago intermedio a la escritura cambia cuánto se adelanta antes de recibir el inmueble. El monto previo al registro permanece igual.

| Propuesta | Antes de la entrega | Antes del registro |
|---|---:|---:|
| Original | $491.598.590 (80,26 %) | $612.500.000 (100 %) |
| Con $80 millones trasladados a la escritura | $411.598.590 (67,20 %) | $612.500.000 (100 %) |

Consulta los [cambios de uso y compatibilidad](docs/MANUAL_DE_USO.md) antes de actualizar un expediente. Los filtros de texto requieren validación humana.

## Instalación en Claude, Gemini, Antigravity y Codex

### Método recomendado (1 comando para todos los agentes — macOS, Linux y Windows)

Requiere únicamente **Python 3.10+** *(en Windows usa `python` o `py -3` si `python3` no está en `PATH`)*:

```bash
git clone https://github.com/Juan8721/compra-inmobiliaria-colombia.git
cd compra-inmobiliaria-colombia
python3 scripts/install.py --agent all --force
```

También puedes instalar solo en el agente que utilices pasando `--agent claude`, `--agent gemini`, `--agent antigravity`, `--agent codex` o `--agent agents`:

| Plataforma / Agente | Ruta instalada por `install.py` | Cómo invocarlo |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude/skills/compra-inmobiliaria-colombia/` | `/compra-inmobiliaria-colombia` o preguntando naturalmente |
| **Gemini CLI** | `~/.gemini/skills/compra-inmobiliaria-colombia/` | Automático o vía `gemini skills` / `gemini extensions` |
| **Google Antigravity** | `~/.gemini/config/skills/compra-inmobiliaria-colombia/` | Automático al pedir evaluar/revisar un inmueble en Colombia |
| **OpenAI Codex** | `~/.codex/skills/compra-inmobiliaria-colombia/` | `$compra-inmobiliaria-colombia` o preguntando naturalmente |
| **Estándar Agent Skills** *(Cursor, Windsurf, etc.)* | `~/.agents/skills/compra-inmobiliaria-colombia/` | Descubrimiento estándar Agent Skills |

### Métodos nativos por plataforma

#### Claude (Claude Code, Claude Desktop y Claude.ai)
- **Claude Code:** ejecuta `python3 scripts/install.py --agent claude --force` (también incluye manifiesto nativo en `.claude-plugin/plugin.json`).
- **Claude.ai / Claude Desktop (sin terminal):** descarga el archivo **`compra-inmobiliaria-colombia-claude-skill.zip`** desde la sección [Releases](https://github.com/Juan8721/compra-inmobiliaria-colombia/releases/latest) (o genéralo tú mismo con `python3 scripts/install.py --package-claude-zip compra-inmobiliaria-colombia-claude-skill.zip`) y súbelo en **Settings → Capabilities → Skills** (o adjunta `SKILL.md` y las guías de `references/` en un *Claude Project*).

#### Gemini (Gemini CLI y Google Antigravity)
- **Gemini CLI (instalación directa desde GitHub):**
  ```bash
  gemini skills install https://github.com/Juan8721/compra-inmobiliaria-colombia
  ```
  También es compatible como extensión nativa (`gemini-extension.json`):
  ```bash
  gemini extensions install https://github.com/Juan8721/compra-inmobiliaria-colombia
  ```
- **Google Antigravity:** ejecuta `python3 scripts/install.py --agent antigravity --force`.
- **Gemini Web (Gems):** crea un *Gem* personalizado pegando el contenido de `SKILL.md` como instrucciones y adjuntando las guías de `references/` que necesites.

#### OpenAI Codex
- Con `$skill-installer`:
  ```bash
  python3 "${CODEX_HOME:-$HOME/.codex}/skills/.system/skill-installer/scripts/install-skill-from-github.py" \
    --repo Juan8721/compra-inmobiliaria-colombia --path . --name compra-inmobiliaria-colombia
  ```
- O con `python3 scripts/install.py --agent codex --force`.

---

## Arquitectura del Repositorio

```text
compra-inmobiliaria-colombia/
├── SKILL.md                                     # Punto de entrada estándar (Claude, Gemini, Antigravity y Codex)
├── .claude-plugin/
│   └── plugin.json                              # Manifiesto nativo para Claude Code
├── gemini-extension.json                        # Manifiesto nativo para Gemini CLI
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
├── scripts/                                     # Motores deterministas (Python 3.10+ estándar, macOS/Linux/Windows)
│   ├── install.py                               # Instalador multiagente y empaquetador ZIP para Claude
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
│   ├── test_aceptacion_14_pruebas.py            # Aceptación e instalador
│   └── test_revision_inmobiliaria.py            # Regresiones, controles e integración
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

La versión 1.2.0 incluye 50 pruebas. Ejecuta la suite completa desde la raíz del repositorio.

```bash
python3 -B -m unittest discover -s tests -p "test_*.py" -v
```

Consulta la documentación detallada en [docs/MANUAL_DE_USO.md](docs/MANUAL_DE_USO.md), [docs/DEPENDENCIAS_Y_LICENCIAS.md](docs/DEPENDENCIAS_Y_LICENCIAS.md) y [docs/INFORME_DE_PRUEBAS.md](docs/INFORME_DE_PRUEBAS.md).

---

## Licencia

Distribuido bajo la licencia [MIT](LICENSE).
