# Inventario de Dependencias, Integraciones, Referencias y Licencias

Documentación técnica de las dependencias del sistema, capacidades reales de integración verificadas en el entorno macOS del usuario y auditoría legal/técnica de los repositorios públicos consultados durante el diseño.

---

## 1. Inventario de Dependencias del Skill

El núcleo ejecutable de `compra-inmobiliaria-colombia` fue diseñado bajo el principio de **cero dependencias externas obligatorias de `pip`**, garantizando durabilidad, portabilidad y ausencia de vulnerabilidades de cadena de suministro (*supply-chain*):

| Componente | Requisito / Entorno compatible | Rol en el skill | ¿Obligatorio? |
| :--- | :--- | :--- | :---: |
| **Python estándar** | `Python >= 3.10` (`3.10` – `3.14+`) | Ejecución de los 6 scripts (`decimal`, `datetime`, `csv`, `json`, `re`, `difflib`, `hashlib`, `zipfile`, `xml.etree.ElementTree`, `unittest`). | **Sí** |
| **macOS Swift + PDFKit + Vision** *(o `pdftotext` en Linux)* | `/usr/bin/swift` en macOS (o `poppler-utils` en Linux) | Extracción 100 % local y privada de PDFs digitales (`PDFKit` / `pdftotext`) y OCR en español (`VNRecognizeTextRequest` de `Vision` en macOS) sobre escaneos e imágenes sin subir documentos a la nube ni instalar Docker/Tesseract. | Opcional (nativo en macOS) |
| **macOS `textutil`** | `/usr/bin/textutil` (nativo en macOS) | Conversión local de respaldo para formatos `.doc` / `.rtf` heredados. | Opcional |
| **Agente compatible con Agent Skills** | Codex CLI / App, Google Antigravity o Claude Code | Descubrimiento progresivo de `SKILL.md`, lectura de referencias y ejecución guiada de scripts. | Entorno anfitrión |
| **Conectores opcionales** | Google Drive / Docs / Sheets, `markitdown`, Whisper local | Respaldo opcional en la nube y transcripción local de notas de voz exportadas de WhatsApp. | Opcional |

---

## 2. Auditoría de Repositorios Externos y Decisiones de Reutilización

Ningún código externo fue ejecutado sin revisión previa y ningún fragmento con licencia incompatible o errores normativos fue copiado. Todo el código Python y la documentación de este skill fueron escritos de forma original (*clean-room*).

### Repositorio 1: `cadavidalvarado/legal-ai-skills-colombia`
- **URL:** https://github.com/cadavidalvarado/legal-ai-skills-colombia (`analisis-contratos/SKILL.md`)
- **Commit auditado:** `c1d469c500` (última actualización verificada: `2026-06-15`)
- **Licencia:** **MIT License** (permisiva; permite uso y adaptación con atribución).
- **Evaluación técnica y jurídica:** Estructura clara y concisa para revisión contractual colombiana.
- **Qué se aprovechó conceptualmente (con atribución MIT):**
  - Estructura de resumen ejecutivo contractual, análisis cláusula por cláusula citando texto + norma + redacción alternativa, detección de vacíos contractuales, advertencia de confidencialidad de datos personales y recordatorio explícito de no sustituir el criterio del abogado.
  - Se amplió su semáforo de 3 niveles al semáforo de **5 niveles** (`🔴`, `🟠`, `🟡`, `🟢`, `⚪`) con evaluación separada por ejes sin compensación.

### Repositorio 2: `Orwel/legal-skills-colombia-juandatrifuerza`
- **URL:** https://github.com/Orwel/legal-skills-colombia-juandatrifuerza (`promesa-compraventa/SKILL.md` y `analisis-riesgo-contrato/SKILL.md`)
- **Commit auditado:** `852ee6f45e` (última actualización verificada: `2026-06-15`; replicado también en `ThomasMoreAI/legal-skills-open`)
- **Licencia:** **Apache License 2.0** (en archivo `LICENSE` de la raíz; permite adaptación con atribución e indicación de modificaciones).
- **Hallazgos críticos de auditoría jurídica (NO copiados y corregidos de raíz):**
  1. **Error grave en Arras:** El archivo `promesa-compraventa/SKILL.md` de ese repositorio invierte el Código Civil colombiano: afirma erróneamente que las *arras confirmatorias* están en el art. 1859 C.C., que permiten desistir perdiéndolas o devolviéndolas dobladas, y que las *arras de retractación* requieren pacto expreso. **Corrección aplicada en nuestro skill:** Se documentó el texto real de los **artículos 1859, 1860 y 1861 del Código Civil** (art. 1859 = arras de retractación; art. 1860 = caducidad de 2 meses / escritura / entrega; art. 1861 = arras confirmatorias que exigen pacto expreso por escrito como parte del precio o señal de quedar convenidos, presumiéndose *de derecho* de retractación si no consta por escrito), además del art. 866 C.Co. y las arras confirmatorias penales de la jurisprudencia civil.
  2. **Inconsistencia en gastos de escrituración:** Su sección 9 contradecía "beneficencia y registro 50 % cada parte" con "impuesto de registro: el comprador". **Corrección aplicada:** Se documentó la regla supletiva del **artículo 1862 C.C.**, la separación real entre gastos notariales, Impuesto de Registro / Rentas Departamentales (Ley 223 de 1995), Derechos de Registro ORIP y Retención en la Fuente (art. 398 E.T.), y su conciliación con contratos de leasing.
  3. **Imprecisión en prescripción:** Citaba "4 años" para exigir cumplimiento de la promesa (confundiendo nulidad relativa / lesión enorme con prescripción de acciones ejecutiva de 5 años y ordinaria de 10 años del art. 2536 C.C., Ley 791 de 2002).
- **Qué se aprovechó conceptualmente (con atribución Apache 2.0):**
  - Verificación sistemática de los 4 requisitos esenciales del **artículo 89 de la Ley 153 de 1887** y lista de cláusulas nulas de pleno derecho (como condonación del dolo futuro, art. 1522 C.C.).

### Repositorio 3: `InnisSalazar/Extraccion-Automatizada-Informacion-CTyL-PLN`
- **URL:** https://github.com/InnisSalazar/Extraccion-Automatizada-Informacion-CTyL-PLN
- **Commit auditado:** `7d5f10bab1` (última actualización: `2025-02-05`)
- **Licencia:** **Sin licencia declarada (`None` — todos los derechos reservados por defecto).**
- **Evaluación técnica, legal y de seguridad:**
  - Al carecer de licencia abierta, **no debe reutilizarse su código ni su modelo entrenado**.
  - Técnicamente depende de un stack pesado (`Docker`, `Flask`, `PyTorch`, `Transformers/BERT` y `Tesseract OCR`) y su script `extract.py` solo busca delimitadores rígidos de impresiones web VUR (distintos al formato oficial de PDF con PIN de `certificados.supernotariado.gov.co`).
- **Decisión de arquitectura:** **Descartado por completo.** En su lugar se construyó desde cero (`clean-room`) en `scripts/validar_consistencia.py` un extractor local con **PDFKit + Vision OCR nativo de macOS** y un parser determinista propio para el formato oficial SNR de Certificados de Tradición y Libertad, sin instalar dependencias pesadas.

### Repositorio 4: `hsueing3/home-offer-analyst`
- **URL:** https://github.com/hsueing3/home-offer-analyst
- **Commit auditado:** `06c697a6bd` (última actualización verificada: `2026-07-30`)
- **Licencia:** **MIT License**.
- **Qué se aprovechó y adaptó al mercado colombiano (con atribución MIT):**
  - **Regla Cero de áreas antes de valorar** (adaptada a brechas colombianas entre anuncio, escritura/RPH, folio por pisos y catastro, frente al riesgo de *cuerpo cierto* del art. 1889 C.C.).
  - **Separación estricta entre patrimonio neto y liquidez desplegable** (adaptada a FPV/AFC Dec. 1625/2016, cesantías Dec. 1072/2015, GMF 4×1000 y prohibición de pagar muebles con fondos de vivienda).
  - **Disciplina de techo confidencial del comprador, co-compradores como co-analistas, cálculos deterministas en scripts y post-mortem obligatorio** en toda negociación cerrada o descartada.
  - Se descartaron supuestos exclusivos de EE. UU. (MLS único, *escrow* estándar, *admitted insurance carriers*).

### Catálogo Oficial de Skills de OpenAI (`openai/skills`)
- **Fuente auditada:** `https://github.com/openai/skills/tree/main/skills/.curated` y skills `.system` locales (`skill-creator`, `skill-installer`).
- **Licencia:** Apache 2.0.
- **Uso:** Se siguieron estrictamente las directrices de `skill-creator` para divulgación progresiva en 3 niveles, configuración de `agents/openai.yaml`, validación con `quick_validate.py` y prueba independiente en conversación nueva (*Independent Forward-Testing*).

---

## 3. Atribuciones de Licencia

- Conceptos adaptados de `cadavidalvarado/legal-ai-skills-colombia` © sus autores, bajo licencia **MIT**.
- Conceptos estructurales adaptados (con correcciones normativas sustanciales documentadas arriba) de `Orwel/legal-skills-colombia-juandatrifuerza` © 2025 legal-skills-colombia contributors, bajo licencia **Apache 2.0**.
- Metodología conceptual del lado del comprador adaptada al contexto colombiano de `hsueing3/home-offer-analyst` © sus autores, bajo licencia **MIT**.
- Todo el código, plantillas, referencias y pruebas de `compra-inmobiliaria-colombia` son obra original publicada bajo licencia **MIT** (ver archivo [LICENSE](../LICENSE)).
