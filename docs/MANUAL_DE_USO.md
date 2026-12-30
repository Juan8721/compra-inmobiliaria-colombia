# Manual de Uso y Guía Rápida — `compra-inmobiliaria-colombia`

Este manual explica cómo utilizar el skill `compra-inmobiliaria-colombia` en **Claude** (Claude Code, Claude Desktop/Web), **Gemini** (Gemini CLI, Google Antigravity) u **OpenAI Codex** para evaluar, negociar, auditar y cerrar (o descartar a tiempo) compras de propiedades inmobiliarias en Colombia.

---

## Actualización a 1.2.0

- **Expedientes existentes.** Retoma el caso con `python3 scripts/generar_inventario.py --modo auditar --destino "<ruta>"`. El avance se lee de `00. Resumen ejecutivo/lista-chequeo.csv`. La versión inicial de Excel y la de Markdown son copias independientes. Si ya existe alguno de los cinco archivos iniciales, `iniciar` se detiene antes de sobrescribirlo.
- **Perfil privado.** Copia la [plantilla](../assets/plantillas/perfil-comprador.ejemplo.json) fuera del repositorio. Sustituye los datos ficticios. Añade `nombre` y `porcentaje` a cada comprador para cotejar una carta de leasing. Al combinar oportunidad y perfil, comprueba que la lista de compradores conserve los nombres y sus participaciones.
- **Compatibilidad.** Se admiten `fuentes_recursos_ejemplo`, `porcentaje_participacion` y `criterios_riesgo_configurables` de la versión 1.1. Tienen prioridad `fuentes_recursos`, `porcentaje`, `umbrales`, `reserva_minima_post_cierre_cop` y `tasa_costo_oportunidad_ea_pct`. Usa números sin separadores en JSON o cadenas como `"$500.000.000"`. En cadenas monetarias, los grupos de tres cifras se interpretan como miles.
- **Exposición.** Cada pago debe incluir `monto_cop` y usar valores booleanos JSON para entrega, firma, registro y garantías. La simulación rápida y los pagos que no suman el precio generan alertas. Una diferencia en el cronograma original deja `cronograma_recalculado` en `null`. Los ejes jurídico, técnico, documental y comercial se consideran pendientes hasta recibir sus semáforos externos. El cálculo agregado de fuentes requiere contrastar la disponibilidad por fecha con cada entidad.
- **Lectura de documentos.** Si `lectura_completa` es falso en el CTL, los resúmenes de propietarios y gravámenes devuelven `null`. Coteja el folio original. En leasing, revisa `estado_cesion`, `estado_cancelacion` y las citas de cada carta. En promesas usa `--json` para consultar `diferencias_textuales`, incluidas las supresiones y las diferencias sin clasificar. El análisis automático puede omitir información en escaneos o redacciones inusuales.
- **Privacidad.** Para cotejar cifras específicas, usa `--modo privacidad --entrada <archivo_privado.json> --json` con los campos `mensaje` y `datos_reservados` (lista de textos). El modo `--archivo` solo aplica patrones generales. Revisa el borrador y solicita autorización antes del envío.

## 1. Guía Rápida (5 Pasos para Cada Nueva Propiedad)

1. **Abrir expediente aislado (antes de visitar o negociar):**
   Pide a tu agente (Claude, Gemini, Antigravity o Codex):
   > *"Usa `compra-inmobiliaria-colombia` para abrir el expediente de la propiedad [Nombre] en [Ruta local], modalidad [ordinaria / leasing / hipoteca], registrar esta publicación y prepararme las preguntas para la visita."*
2. **Conciliar áreas y documentos antes de hablar de precio final ("Regla Cero"):**
   Guarda el Certificado de Tradición y Libertad (CTL), escritura, reglamento PH y predial en `02. Documentos del inmueble/` y `03. Propiedad horizontal/`, y pide:
   > *"Analiza los documentos de la carpeta de esta propiedad, concilia áreas y códigos catastrales, y dime el precio real por m² en cada área reportada."*
3. **Cerrar una Hoja de Términos Comerciales antes de encargar la promesa:**
   Pide:
   > *"Prepara la Hoja de Términos Comerciales definiendo qué significa pago de contado, qué recibimos en cada giro, cuándo se entrega la casa y desde qué día corren administración y predial."*
4. **Auditar cada borrador contractual y cada contraoferta:**
   Antes de enviar comentarios al vendedor o firmar:
   > *"Compara la versión 1 y la versión 2 de la promesa, verifica los días hábiles frente a las fechas calendario, calcula nuestra exposición antes de entrega y registro, y prepara las preguntas para la abogada."*
5. **Cerrar siempre con retrospectiva (se compre o se desista):**
   > *"Genera el expediente de cierre con inventario SHA-256 y la retrospectiva de esta negociación."*

---

## 2. Ejemplos de Instrucciones por Etapa

### Evaluación inicial y comparativo comercial (Módulos 1 y 2)
- *"Quiero evaluar esta propiedad: piden $620.000.000 amoblada ($580.000.000 sin muebles), anuncian 145 m² construidos, administración de $600.000/mes y predial de $1.200.000/año. Crea la ficha y dime qué falta verificar."*
- *"Compara estas tres propiedades en Santa Fe de Antioquia normalizando el precio sin muebles, el costo anual de tenencia, si tienen piscina licenciada y si están en leasing o libres."*

### Estudio documental, PH, leasing e hipoteca (Módulos 3, 4 y 5)
- *"Analiza este Certificado de Tradición y Libertad y dime quién es el propietario real, si hay hipotecas o servidumbres vigentes y qué debemos preguntarle a la abogada."*
- *"Evalúa los riesgos de comprar esta casa con leasing habitacional: el vendedor nos mandó un certificado de cuotas al día y uno de saldo al corte, y quiere que paguemos el leasing al firmar la promesa."*
- *"Revisa el reglamento de propiedad horizontal y dime qué dice sobre excavaciones/piscinas, parqueaderos y alquiler por días."*

### Planeación financiera, exposición y fechas (Módulos 6, 7 y 10)
- *"Ayúdame a estructurar los desembolsos: el inmueble vale $600 millones y los muebles $12,5 millones; parte sale de ahorros y parte de pensión voluntaria y cesantías. Valida que no haya problemas tributarios ni de plazos."*
- *"Calcula cuánto dinero tendría expuesto antes de recibir la casa y antes del registro con este esquema de pagos."*
- *"Verifica cuándo vencen exactamente 45 días hábiles en Colombia contados desde el día hábil siguiente al 28 de diciembre de 2026 y si coincide con la fecha escrita en la cláusula quinta."*

### Negociación, revisión de promesa y privacidad (Módulos 8 y 9)
- *"Revisa qué cambió en la negociación frente a lo que habíamos acordado ayer y prepara una contrapropuesta equilibrada por WhatsApp, asegurándote de no revelar nuestros saldos privados."*
- *"Revisa esta promesa de compraventa cláusula por cláusula, distingue errores de escritura de riesgos jurídicos y revisa el régimen de arras y cláusula penal."*

### Gestión documental, lista de chequeo y cierre (Módulos 11 y 12)
- *"Inicia la lista de chequeo para una compraventa ordinaria sin leasing, marca lo que no aplica y dime qué documentos nos faltan en la Etapa 03."*
- *"Decidimos retirarnos del negocio sin firmar promesa. Genera el expediente de cierre, consolida los costos de asesoría y prepara la retrospectiva."*

---

## 3. Ejecución Directa de los Scripts desde Terminal (Opcional)

Todos los scripts funcionan con **Python 3.10+ estándar** sin instalar paquetes adicionales (en Windows usa `python` o `py -3` si `python3` no está en `PATH`). Desde la carpeta donde instalaste el skill:

```bash
# 1. Calcular días hábiles y verificar fecha escrita en contrato
python3 scripts/calcular_dias_habiles.py \
  --fecha-base 2026-12-28 --dias 45 --verificar-fecha 2027-03-08

# 2. Calcular exposición financiera y semáforo por ejes
python3 scripts/calcular_exposicion.py \
  --entrada assets/ejemplos-anonimizados/caso_anonimizado_leasing.json

# 3. Reestructurar desembolsos eliminando un pago intermedio
python3 scripts/calcular_desembolsos.py \
  --entrada assets/ejemplos-anonimizados/caso_anonimizado_leasing.json \
  --eliminar-pago 2

# 4. Generar matriz de consistencia documental, parsear un CTL o filtrar privacidad
python3 scripts/validar_consistencia.py \
  --modo documentos --entrada assets/ejemplos-anonimizados/caso_anonimizado_leasing.json
python3 scripts/validar_consistencia.py \
  --modo ctl --archivo assets/ejemplos-anonimizados/folio_ctl_anon.txt
python3 scripts/validar_consistencia.py \
  --modo privacidad --archivo borrador_whatsapp.txt

# 5. Comparar dos versiones de promesa o dos rondas de negociación
python3 scripts/comparar_versiones.py \
  --modo contrato \
  --v1 assets/ejemplos-anonimizados/promesa_v1_anon.txt \
  --v2 assets/ejemplos-anonimizados/promesa_v2_anon.txt
python3 scripts/comparar_versiones.py \
  --modo negociacion \
  --entrada assets/ejemplos-anonimizados/propuestas_negociacion_anon.json

# 6. Crear carpeta de 13 subcarpetas + lista de chequeo (.csv, .md y .xlsx)
python3 scripts/generar_inventario.py \
  --modo iniciar --destino ~/Propiedades/Nueva_Casa --nombre "Casa Ejemplo" --modalidad ordinaria
```

---

## 4. Reglas de Seguridad y Trabajo con la Abogada

1. **Complemento, no reemplazo:** Comparte con la abogada inmobiliaria las tablas de consistencia, el resumen de términos comerciales y las preguntas generadas por el skill para optimizar su tiempo y focalizar el estudio jurídico.
2. **Privacidad familiar:** Guarda siempre las cédulas en `07. Identificaciones privadas/` y tu planeación de saldos/fondos en `09. Planeación financiera privada/`. Nunca envíes esas dos carpetas a vendedores ni corredores.
3. **Autorización previa obligatoria:** El asistente siempre entregará textos de WhatsApp, correos o cartas bancarias como **borradores listos para tu revisión**; jamás los enviará por su cuenta.
