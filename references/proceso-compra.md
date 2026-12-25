# Proceso Integral de Compra, Gestión Documental y Cierre (Módulos 1, 10, 11 y 12)

Guía operativa para estructurar cada oportunidad inmobiliaria en Colombia desde el primer contacto hasta el registro definitivo o el cierre ordenado por desistimiento.

---

## 1. Inicio y evaluación de oportunidades (Módulo 1)

Al evaluar una propiedad nueva (o varias en paralelo):

1. **Crear expediente aislado por propiedad** fuera del directorio del skill (por ejemplo, `<carpeta_inversiones>/<municipio>-<identificador>/`) ejecutando:
   ```bash
   python3 scripts/generar_inventario.py --modo iniciar --destino "<ruta_propiedad>" --nombre "<Nombre Propiedad>" --modalidad <ordinaria|leasing|hipoteca>
   ```
2. **Diligenciar la ficha individual** ([assets/plantillas/ficha-oportunidad.md](../assets/plantillas/ficha-oportunidad.md)):
   - Dirección, municipio, urbanización/etapa, estrato/clasificación (urbano, rural, suburbano).
   - Precio publicado, si incluye o excluye mobiliario, URL de la publicación, código de ficha y **fecha exacta de consulta** (guardar captura o PDF de la publicación, porque los anuncios cambian o desaparecen durante la negociación).
   - Tipo de inmueble y **modalidad jurídica real**: compraventa directa libre de gravámenes, compraventa con hipoteca vigente, cesión de leasing habitacional / cesión de opción de adquisición, derechos fiduciarios o loteo.
   - Mapa de actores: inmobiliaria/corredor, interlocutor comercial, locatario/poseedor y **propietario jurídico inscrito en el folio**. Nunca asumir que quien negocia por WhatsApp es quien tiene facultad legal de transferir el dominio.
   - Objetivos de uso familiar (descanso familiar, vivienda habitual, renta larga, renta corta/turística), presupuesto techo, condiciones indispensables (*must-haves*) y **motivos explícitos de descarte o retiro** (*walk-away triggers*).
3. **Preguntas mínimas para la primera visita:**
   - ¿Quién figura hoy como propietario en el Certificado de Tradición y Libertad? ¿Hay leasing, hipoteca, fiducia, usufructo o sucesión en curso?
   - ¿Cuántas matrículas inmobiliarias integran lo ofrecido (casa/apartamento, parqueaderos, cuarto útil/depósito)?
   - ¿Cuál es el área privada, el área construida en escritura y el área de lote? ¿Hubo ampliaciones, pérgolas, cubiertas, deck o piscina construidos después de la entrega original? ¿Tienen licencia y aprobación de la copropiedad?
   - ¿Cuánto se paga de administración mensual (y si hay cuotas extraordinarias aprobadas o en estudio), impuesto predial anual y servicios públicos promedio?
   - ¿El reglamento de propiedad horizontal permite o prohíbe rentas cortas / plataformas turísticas?
   - ¿Qué bienes muebles o equipos están incluidos en el precio pedido y cuáles se excluyen?
   - ¿Qué plazo de entrega y qué esquema de pago espera el vendedor cuando habla de "contado" o "financiado"?

---

## 2. Puerta de control antes de encargar la promesa

Nunca pases de una conversación telefónica directamente a encargar o firmar una promesa de compraventa sin cumplir estos tres pasos previos:

1. **Verificación preliminar de titularidad y ruta bancaria:** Folio de matrícula reciente (idealmente menor a 30 días, y actualizado nuevamente antes de cualquier giro) + ruta escrita del banco si existe leasing o hipoteca.
2. **Hoja de términos comerciales confirmada por escrito por ambas partes** ([assets/plantillas/hoja-terminos-comerciales.md](../assets/plantillas/hoja-terminos-comerciales.md)): precio inmueble vs. muebles, tabla de pagos con hito verificable que activa cada giro, fecha/condición de entrega material, fecha de corte de gastos (predial, administración, servicios) y fecha máxima de escrituración.
3. **Validación de liquidez neta por fecha:** Confirmar plazos reales y retenciones con fondos (FPV/AFC/Cesantías) y bancos antes de comprometer fechas calendario sujetas a cláusula penal.

---

## 3. Gestión de fechas y días hábiles en Colombia (Módulo 10)

En contratos inmobiliarios colombianos son frecuentes las contradicciones entre plazos en días hábiles y fechas calendario escritas.

- Usa siempre `scripts/calcular_dias_habiles.py` para:
  - Calcular vencimientos exactos conforme a la **Ley 51 de 1983 (Ley Emiliani)**, incluyendo festivos fijos, festivos trasladados al lunes y festivos móviles de Pascua/Semana Santa.
  - Parametrizar explícitamente:
    - `--incluir-sabados` (por defecto `false`: notarías de turno pueden abrir algunos sábados, pero bancos, fondos, tesorerías municipales y ORIP operan ordinariamente lunes a viernes; pactar siempre en el contrato que sábados, domingos y festivos nacionales se excluyen del cómputo).
    - `--incluir-inicio` (por defecto `false`: los plazos en días suelen contarse desde el **día hábil siguiente** al evento o firma, salvo pacto expreso en contrario; verificar la redacción literal).
    - `--cierres-adicionales` para cierres bancarios de fin de año, vacancia notarial o paros registrales conocidos.
  - Auditar contratos (`--verificar-fecha YYYY-MM-DD`): detecta si una cláusula dice *"45 días hábiles contados desde el día hábil siguiente al 28 de diciembre de 2026, esto es, el 8 de marzo de 2027"* cuando el vencimiento real es el **3 de marzo de 2027**.
- Clasifica cada fecha en el cronograma con su estado exacto:
  - `estimada` (cálculo interno preliminar),
  - `propuesta` (planteada en chat o borrador no firmado),
  - `confirmada` (pactada por escrito o certificada por entidad),
  - `ejecutada` (respaldada con soporte real: acta, radicado o comprobante).

---

## 4. Estructura estándar de 13 carpetas e integraciones (Módulo 11)

Cada propiedad debe organizarse con la siguiente estructura estándar:

```text
<Propiedad>/
├── 00. Resumen ejecutivo/
├── 01. Publicación y evaluación comercial/
├── 02. Documentos del inmueble/
├── 03. Propiedad horizontal/
├── 04. Banco, leasing e hipoteca/
├── 05. Estudio jurídico/
├── 06. Promesas y contratos/
├── 07. Identificaciones privadas/          # ACCESO RESTRINGIDO (cédulas, RUT)
├── 08. Comunicaciones/                     # Exportaciones WhatsApp, correos, notas de llamadas
├── 09. Planeación financiera privada/      # ACCESO RESTRINGIDO (fondos, saldos, techo comprador)
├── 10. Pagos y comprobantes/
├── 11. Escrituras y registro/
├── 12. Entrega e inventarios/
└── 13. Retrospectiva/
```

### Capacidades reales de integración y lectura documental
Verifica siempre qué herramientas están activas en la sesión actual antes de prometer automatización externa:
- **Archivos locales (PDF, DOCX, XLSX, imágenes, HTML, TXT, ZIP):**
  - `scripts/validar_consistencia.py` extrae texto localmente en macOS sin subir archivos a terceros: lee `.docx` y `.xlsx` mediante XML estándar, `.pdf` digitales con **PDFKit** nativo de macOS y escaneos/imágenes (`.pdf` escaneado, `.png`, `.jpg`, `.jpeg`) con **Vision OCR** nativo de macOS en español (`es-ES`/`es-CO`).
  - También puedes apoyarte en los plugins locales de Codex (`pdf`, `documents`, `spreadsheets`) o `markitdown` si están disponibles.
- **Google Drive / Docs / Sheets / Gmail:**
  - Si hay conector MCP/plugin o CLI `gdrive` autenticado en el entorno, úsalo en modo **solo lectura** para consultar o descargar soportes y solicita confirmación antes de crear/subir respaldos. Nunca compartas carpetas con terceros automáticamente.
  - Si no hay conector activo en una sesión nueva de Codex, trabaja sobre exportaciones locales (`.xlsx`, `.csv`, `.pdf`, `.txt`, `.eml`) e indica al usuario el paso exacto para exportarlas.
- **WhatsApp y audios:**
  - Procesa chats exportados (`.txt` o `.zip` exportado desde WhatsApp *"Exportar chat"*) para reconstruir la cronología de ofertas, concesiones y cambios de condiciones. Recuerda que una fecha u oferta escrita en chat es evidencia de negociación, **no prueba de ejecución jurídica**.
  - Para notas de voz (`.opus`, `.ogg`, `.m4a`, `.mp3`), usa capacidades nativas de audio/transcripción disponibles en el entorno local si están habilitadas; de lo contrario, registra el archivo en el inventario con marca `pendiente_transcripcion`.

### Reglas de inventario y lista de chequeo
- Ejecuta `scripts/generar_inventario.py --modo auditar --destino "<ruta_propiedad>"` para generar el índice con tamaño, fecha, carpeta, huella **SHA-256** y detección de archivos duplicados (por ejemplo, certificados bancarios descargados con nombres `Certificado (5).pdf` y `Certificado (6).pdf` que tengan igual o distinto hash).
- Cada propiedad lleva su propia copia de la **Lista de chequeo de 48 verificaciones** (`00. Resumen ejecutivo/lista-chequeo.csv` y `.md`).
- Marca únicamente `Hecho` o `No aplica` (nunca ambos; si marcas `No aplica` —por ejemplo, la etapa `06 Leasing` en una compraventa ordinaria sin leasing— deja siempre la justificación en `Notas`).

---

## 5. Cierre y retrospectiva — con compra o por desistimiento (Módulo 12)

Un proceso que termina en **desistimiento informado** cuando las condiciones dejan de proteger el patrimonio familiar **es un éxito del sistema de control, no un fracaso**.

Tanto si se compra como si se desiste:
1. Ejecuta `scripts/generar_inventario.py --modo cierre --destino "<ruta_propiedad>" --datos "<resumen_cierre.json>"` o usa [assets/plantillas/retrospectiva-cierre.md](../assets/plantillas/retrospectiva-cierre.md).
2. Consolida y verifica integridad SHA-256 de todos los documentos intercambiados, versiones numeradas de borradores, exportaciones de WhatsApp, hilos de correo y comprobantes de pagos efectuados (p. ej. honorarios de estudio de títulos, certificados SNR o avalúos, verificando si queda paz y salvo de honorarios).
3. Documenta en la retrospectiva:
   - Cronología fechada de hitos y versiones.
   - Decisiones tomadas y evidencia que las sustentó.
   - **Riesgos patrimoniales evitados** (cuantificados en COP y `%` de exposición) y **oportunidades o fricciones detectadas** (qué pregunta temprana habría ahorrado desgaste).
   - Costo total real del proceso (honorarios, certificados, desplazamientos, tiempo).
4. **Separación de aprendizajes y gobernanza:**
   - Separa explícitamente las **particularidades del inmueble** (que se archivan en `13. Retrospectiva/`) de los **aprendizajes estructurales reutilizables** (candidatos a mejorar la lista de chequeo base o `references/aprendizajes.md`).
   - **Nunca modifiques automáticamente** las plantillas o referencias permanentes del skill: presenta al usuario el bloque exacto de cambio propuesto (*diff* o nuevo ítem de chequeo) y aplícalo únicamente si lo aprueba.
