# Riesgos, Garantías y Estrategia de Negociación (Módulos 7 y 8)

Marco estructurado para evaluar riesgos sin compensaciones engañosas, comparar contrapropuestas, proteger la posición negociadora del comprador y redactar comunicaciones equilibradas y firmes.

---

## 1. Matriz de Riesgos y Semáforo de 5 Niveles (Módulo 7)

Evalúa por separado seis ejes independientes:
1. **Jurídico y de titularidad** (cadena de tradición, propietario real, gravámenes, validez de la promesa).
2. **Bancario / terceros** (leasing, hipoteca, tiempos de fondos FPV/AFC/Cesantías, notaría, ORIP).
3. **Financiero y de exposición** (`%` y COP girados sin entrega material, sin título registrado y sin garantía líquida de devolución; margen de liquidez).
4. **Documental y catastral** (diferencias de áreas, códigos catastrales, prediales a nombre de terceros, falta de contratos diligenciados).
5. **Técnico, urbanístico y de Propiedad Horizontal** (licencias de piscina/ampliaciones, estructura/humedades, parqueaderos, cuotas extraordinarias, restricciones RPH).
6. **De contraparte y dinámica comercial** (cambios reiterados de condiciones ya conversadas, presión por urgencia artificial, rechazo a documentar por escrito o a permitir asesoría jurídica, solvencia para devolver anticipos).

### Semáforo obligatorio
- `🔴 Alto`: Riesgo patrimonial severo o defecto bloqueante. Impide firmar o girar hasta eliminarlo o cubrirlo con garantía real verificable.
- `🟠 Medio-alto`: Exposición significativa o contingencia probable que exige renegociar secuencia de pagos, plazos o garantías antes de avanzar.
- `🟡 Medio`: Asunto manejable mediante cláusula contractual precisa, verificación previa al cierre o ajuste económico.
- `🟢 Bajo`: Condición verificada con soporte oficial y riesgo residual acotado.
- `⚪ Información insuficiente`: Dato crítico aún sin soporte documental (todo `⚪` genera automáticamente una tarea con responsable y fecha límite; nunca se asume como `🟢`).

### Reglas de oro de decisión
- **Prohibición de compensación entre ejes:** Un inmueble hermoso o con descuento comercial (`🟢 Comercial`) **jamás** convierte un riesgo jurídico o de exposición sin garantías (`🔴 Jurídico / Financiero`) en un riesgo promedio aceptable. El veredicto global queda limitado por el riesgo crítico no mitigado.
- **Umbrales configurables (no límites legales universales):**
  - `scripts/calcular_exposicion.py` permite al comprador configurar sus propios umbrales de tolerancia en JSON.
  - Como referencia prudencial editable por defecto para patrimonio familiar:
    - Antes de la entrega, el indicador pasa a amarillo al superar el 15 %, a naranja al superar el 35 % y a rojo al superar el 50 %.
    - Si hay algún monto sin garantía independiente antes del registro, el total pagado antes del registro activa naranja al superar el 50 % y rojo al superar el 75 %. El informe también muestra cuánto carece de garantía.
    - El eje financiero conserva el peor resultado. La falta de soportes en los demás ejes impide la recomendación incondicional de continuar.

---

## 2. Disciplina de Negociación para el Comprador (Módulo 8)

### A. El malentendido clásico en Colombia: "¿Qué significa pagar de contado?"
- **Para muchos vendedores:** "De contado" significa *"recibir casi todo el dinero ya mismo, en pocos días, al firmar la promesa o radicar una carta"*, porque concedieron un descuento pensando en liquidez inmediata.
- **Para un comprador prudente (y jurídicamente en leasing/hipoteca):** "De contado" significa *"contar con los recursos disponibles sin depender de la aprobación de un nuevo crédito hipotecario a largo plazo, pero desembolsando cada tramo a medida que el banco propietario autoriza la cesión, entrega paz y salvo, otorga escritura y se entrega el inmueble"*.
- **Acción temprana obligatoria:** Aclarar esta definición en la primera conversación de oferta mediante una **Hoja de Términos Comerciales** ([assets/plantillas/hoja-terminos-comerciales.md](../assets/plantillas/hoja-terminos-comerciales.md)) antes de invertir semanas y honorarios redactando borradores de promesa.

### B. Principio de Simetría (Pagos ↔ Entrega ↔ Gastos ↔ Garantías)
Las cuatro piezas del acuerdo son vasos comunicantes:
1. **Si el vendedor retrasa la entrega material hasta la firma de la escritura:** el comprador **debe trasladar los abonos intermedios también a la firma de la escritura** y el vendedor **debe conservar el 100 % de la administración, predial, servicios y riesgos de conservación hasta el día real de la entrega**. Pagar >80 % del precio y asumir administración mientras el vendedor sigue usando y disfrutando la casa durante meses rompe el equilibrio prestacional.
2. **Cada giro exige contraprestación verificable:** Pregunta siempre: *¿Qué documento oficial o derecho real recibimos el día exacto en que sale cada peso, y con qué garantía líquida recuperamos ese dinero en 5 días hábiles si el paso siguiente falla por causa del banco o de un tercero?*

### C. Independencia de criterio y lectura empática de la contraparte
- **No asumas mala fe sin evidencia:** Que un vendedor tema entregar su casa antes de recibir la totalidad del pago es comprensible y legítimo, exactamente igual que es legítimo que el comprador no entregue el 80 %–99 % de su patrimonio sin título ni posesión.
- Reconoce explícitamente la necesidad legítima de la contraparte en los mensajes, pero mantén intactos los límites de seguridad patrimonial.
- **Alerta por desgaste y cambios reiterados ("goteo de condiciones"):** Usa `scripts/comparar_versiones.py --modo negociacion` para registrar cada ronda y detectar automáticamente si la nueva propuesta **modifica una condición que ya había sido aceptada** (por ejemplo, mantener el abono intermedio acordado ayer pero retirar la entrega material que justificaba ese abono). Si tras una ronda escrita clara no hay acuerdo sobre la simetría básica pagos-entrega-garantías, recomienda evaluar en pareja **Pausar** o **Desistir** antes de entrar en otra llamada de desgaste.

---

## 3. Preparación de Comunicaciones (WhatsApp, Correo, Guion de Llamada)

Al redactar mensajes para vendedores, corredores, administración o bancos:
1. Tono cordial, respetuoso, transparente y firme (español colombiano natural; usar *vos/usted/tú* consistente con la relación previa del comprador).
2. Resumir por escrito después de cada llamada **todos** los puntos esenciales en un solo bloque numerado para confirmar que ambas partes entendieron la misma versión.
3. **Control obligatorio de privacidad antes de entregar el borrador al usuario:**
   - Pasar el texto por `scripts/validar_consistencia.py --modo privacidad`.
   - Jamás mencionar saldos totales en cuentas/fondos, patrimonio familiar, margen/colchón restante, número de otros activos ni el precio máximo interno de retiro.
4. **Entregar siempre como borrador para copiar/pegar:** Nunca enviar mensajes ni correos sin autorización explícita del comprador.
