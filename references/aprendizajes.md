# Aprendizajes Estructurales y Mejora Continua del Skill (Sección 4 y Módulo 12)

Repositorio vivo de lecciones aprendidas destiladas de negociaciones reales en el mercado inmobiliario colombiano (100 % libre de datos personales identificables).

---

## 1. Aprendizajes Fundamentales para Futuras Negociaciones

### Aprendizaje 1: Alinear por escrito qué significa "pago de contado" antes de negociar detalles
- **Patrón observado:** El vendedor ofrece un descuento "por pago de contado" asumiendo que recibirá casi todo el dinero al firmar la promesa o radicar papeles, mientras el comprador entiende "contado" como no requerir crédito hipotecario nuevo pero pagando por hitos seguros de transferencia.
- **Control permanente:** En la Etapa `02 Negociación`, antes de encargar la promesa a la abogada, acordar una **Hoja de Términos Comerciales** escrita de una página donde ambas partes confirmen monto, destinatario, fecha tentativa y documento exacto que activa cada giro.

### Aprendizaje 2: Vincular indisolublemente abonos intermedios, entrega material y corte de gastos
- **Patrón observado:** En negociaciones por llamadas sucesivas se acuerda primero un abono intermedio (al salir un paz y salvo bancario) bajo la premisa de recibir la casa en ese momento, y días después el vendedor pide mover la entrega hasta la escritura manteniendo el abono intermedio y trasladando parte de la administración al comprador.
- **Control permanente:** Regla automática de reapertura: **si la entrega material se mueve a la escritura, los abonos intermedios al vendedor y la asunción de gastos (administración, predial, servicios) se mueven también a la escritura**. Nunca pagar administración ni predial de un período en que el vendedor conserva la tenencia y disfrute del inmueble.

### Aprendizaje 3: En leasing habitacional, separar las 11 etapas y no adelantar capital masivo sin aval bancario ni garantía líquida
- **Patrón observado:** Confusión frecuente entre *solicitar*, *radicar*, *estar al día en cuotas*, *obtener aceptación para iniciar trámite*, *formalizar la cesión*, *obtener paz y salvo* y *escriturar*. Adelantar >65 %–80 % del negocio cuando la transferencia aún depende de la aprobación discrecional de un banco tercero expone el patrimonio a quedar atrapado sin título ni garantía real de devolución.
- **Control permanente:**
  1. Exigir el contrato de leasing **diligenciado y firmado** (no un formato en blanco) desde el día 1.
  2. Radicar solicitud clara de **cesión de opción de adquisición + liquidación de ejercicio anticipado + confirmación de escrituración directa a favor de todos los compradores (50/50)** antes de comprometer pagos.
  3. No confundir certificado de *"al día"* o *"saldo al corte"* con liquidación definitiva ni con aceptación bancaria.
  4. Evaluar con la abogada qué respaldo real y líquido (no solo una promesa personal de devolver en 5 días hábiles) protege el dinero pagado al banco si la transferencia falla.

### Aprendizaje 4: Conciliar áreas, códigos catastrales, piscina y parqueaderos antes de aceptar "cuerpo cierto"
- **Patrón observado:** Divergencias simultáneas entre área publicada en portal, área construida en escritura/RPH y suma de pisos en el folio de matrícula; códigos catastrales distintos entre CTL y recibos prediales (aún a nombre de dueños anteriores); piscinas privadas en condominios cuyo reglamento matriz restringe excavaciones; y parqueaderos sin matrícula independiente verificada.
- **Control permanente:** Ejecutar `scripts/validar_consistencia.py` sobre todos los documentos base antes de cerrar precio, calcular `$/m²` en todas las áreas circulantes y exigir tanto el reglamento matriz del PH como sus adiciones.

### Aprendizaje 5: Separar la fecha de firma de la promesa de la fecha del primer desembolso
- **Patrón observado:** Fondos de pensiones voluntarias/AFC y cesantías suelen exigir la **promesa de compraventa ya firmada** como soporte para radicar el retiro, cuyo giro tarda varios días hábiles (más aún en cierres de año o puentes festivos). Pactar el primer pago el mismo día de firma de la promesa crea riesgo inmediato de mora técnica.
- **Control permanente:** Dejar siempre una ventana operativa verificada (p. ej., 3 a 7 días hábiles) entre la firma de la promesa (o el cumplimiento de la condición bancaria) y la fecha máxima de aplicación efectiva del giro, y validar todas las fechas con `scripts/calcular_dias_habiles.py` para evitar contradicciones entre días hábiles y fechas calendario.

### Aprendizaje 6: Auditoría línea por línea de borradores y paridad de co-compradores
- **Patrón observado:** Incluso en borradores jurídicos bien estructurados aparecen errores materiales o formales: omisión de uno de los cónyuges en la conclusión de un estudio, errores en apellidos (`Z/S`, letras adicionales), estado civil desactualizado, espacios en blanco de notaría/cuenta, o atribución inexacta del origen de los recursos y de la porción de mobiliario autónomo.
- **Control permanente:** Pasar cada versión de la promesa por `scripts/comparar_versiones.py --modo contrato` y la lista de 29 puntos de [references/promesa-compraventa.md](promesa-compraventa.md) antes de enviarla a la contraparte o firmarla.

### Aprendizaje 7: La capacidad de retirarse a tiempo protege el patrimonio y la tranquilidad familiar
- **Patrón observado:** Retirarse cordialmente cuando las condiciones exigen asumir riesgos desproporcionados cuesta una fracción mínima (ej. honorarios de estudio jurídico) frente a comprometer cientos de millones sin garantías. Separar la opinión técnica de la abogada de la decisión soberana de la pareja comprador permite cerrar o desistir con elegancia y sin desgaste.

---

## 2. Protocolo Gobernado para Incorporar Nuevos Aprendizajes

Al finalizar cualquier negociación futura (con compra o con desistimiento):

1. Registra en `13. Retrospectiva/` del expediente privado tanto los **hechos particulares de ese inmueble** como los **patrones generales reutilizables**.
2. Clasifica cada hallazgo nuevo:
   - *¿Es particular de ese vendedor/inmueble?* → Queda solo en el expediente privado del inmueble.
   - *¿Es un patrón repetible del mercado colombiano?* → Candidato a nuevo control en `assets/plantillas/lista-chequeo-48-verificaciones.csv` o nueva sección en `references/`.
3. **Regla de no auto-modificación silenciosa:** Presenta al usuario la propuesta exacta de actualización (anonimizada, sin nombres, cédulas ni cifras privadas) y actualiza los archivos permanentes del skill **únicamente después de su confirmación expresa**, registrando el cambio en `CHANGELOG.md`.
