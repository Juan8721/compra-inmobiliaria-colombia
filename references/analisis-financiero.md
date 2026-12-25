# Planeación Financiera, Costos de Adquisición y Liquidez en Colombia (Módulo 6)

Guía financiera del comprador para estructurar fuentes de recursos, costos transaccionales colombianos, exposición patrimonial, costo de oportunidad y escenarios con precisión reproducible mediante `scripts/calcular_desembolsos.py` y `scripts/calcular_exposicion.py`.

> **Regla estricta:** Nunca inventes tasas de interés, tarifas notariales exactas, retenciones tributarias ni saldos disponibles. Todo parámetro no confirmado por soporte escrito debe etiquetarse como **supuesto editable pendiente de verificar**.

---

## 1. Separación entre Patrimonio Total y Liquidez Neta Desplegable por Fecha

Dos compradores pueden tener suficiente patrimonio para comprar "de contado" y aun así entrar en incumplimiento contractual (con pérdida de arras o cláusula penal del 10 %) por **descalce operativo o retención tributaria**:

| Fuente de recursos | Fricciones operativas y legales en Colombia | Qué confirmar por escrito antes de fijar fechas en promesa |
| :--- | :--- | :--- |
| **Cuentas de ahorro / corrientes** | Límites diarios de transferencia ACH/portal, cobro de **GMF (4×1000)** si la cuenta no es la única exenta o supera topes mensuales (350 UVT), tiempos de emisión y canje de cheques de gerencia (1–3 días hábiles). | Cupo de giro o costo/horario de cheque de gerencia, impacto de 4×1000 y titularidad exacta. |
| **Fondos de Inversión Colectiva (FIC) / CDTs** | Plazos de preaviso o penalización por redención anticipada, retención en la fuente sobre rendimientos financieros, días de liquidación (`T+1` a `T+5` hábiles) y cierres de fin de año/mes. | Valor neto de rescate después de retenciones/comisiones y días hábiles exactos de abono. |
| **Fondos de Pensiones Voluntarias (FPV) y Cuentas AFC** (Art. 126-1 y 126-4 E.T.; Art. 1.2.4.1.33 Decreto 1625 de 2016) | Para conservar el beneficio tributario (evitar la **retención contingente**), el retiro para adquisición de vivienda de contado o amortización exige cumplir estrictamente los requisitos documentales del **artículo 1.2.4.1.33 del Decreto 1625 de 2016** (promesa/escritura según política de la administradora, giro directo al vendedor o entidad financiera titular del leasing/hipoteca). **Atención en leasing ajeno:** cuando el vendedor es locatario y el dueño es un banco, la administradora (ej. Protección, Porvenir, Skandia, Colfondos) debe confirmar por escrito qué soporte exige y a nombre de quién gira sin practicar retención. | 1) Monto **neto** disponible sin retención contingente o con ella.<br>2) Documentos previos exigidos (¿exige promesa ya firmada? Si exige promesa firmada para radicar, **jamás pactes el primer pago el mismo día de la firma de la promesa**; deja 3 a 7 días hábiles).<br>3) Prohibición de usar estos fondos para pagar **muebles y enseres**. |
| **Cesantías** (Art. 256 CST; Decreto 1072 de 2015, arts. 2.2.1.3.1 y ss.) | Requiere carta de autorización/verificación del empleador y validación del fondo sobre destinación exclusiva a vivienda (compra de inmueble o liberación de gravamen). **No puede aplicarse a compra de mobiliario** ni a giros puente no autorizados. | Autorización del empleador, destinatario permitido del giro y tiempo real de desembolso. |
| **Crédito hipotecario / Nuevo leasing del comprador** | Carta de aprobación tiene vigencia limitada (usualmente 90–180 días); el desembolso ocurre **después** del avalúo pericial del banco, estudio de títulos del banco, firma de escritura y **registro efectivo en ORIP**. | Vigencia de carta, tasa efectiva anual (UVR vs. Pesos), seguros obligatorios, costos de avalúo/estudio del banco y plazo total estimado (30–60 días hábiles). |

---

## 2. Regla del Mobiliario Autónomo vs. Recursos con Destinación Vivienda

Cuando la negociación incluya **bienes muebles y enseres autónomos** (ej. `$600.000.000` inmueble + `$12.500.000` muebles = `$612.500.000`):
1. El valor de los muebles debe pagarse **100 % con recursos propios de libre destinación** (ahorros disponibles), nunca con retiros de AFC, FPV con beneficio de vivienda ni cesantías.
2. Conforme al **artículo 90 del Estatuto Tributario**, los muebles separados deben ser reales, autónomos (no inmuebles por adhesión o destinación como cocinas empotradas, puertas o baños) y valorados a precios razonables con inventario firmado; jamás debe usarse esa separación para subvalorar artificialmente el precio escriturado del inmueble.

---

## 3. Costos de Adquisición y Reserva Intocable del Comprador

El presupuesto máximo de compra **nunca** es igual a la suma total en cuentas. Primero se separa una **reserva intocable de cierre y contingencia** que no puede tocarse para pagar el precio:

1. **Gastos Notariales** (tarifas reguladas anualmente por resolución de la Superintendencia de Notariado y Registro + IVA + copias/autenticaciones/biometría):
   - Regla legal supletiva (art. 1862 C.C.) y costumbre habitual: **50 % comprador / 50 % vendedor** sobre la transferencia de dominio (aprox. `0,3 %–0,55 %` total del acto, es decir ~`0,18 %–0,30 %` por parte, **cotizar siempre por escrito en la Notaría**).
   - *Cuidado en leasing:* Muchos contratos de leasing estipulan frente al banco que el 100 % de los gastos de ejercicio de la opción corren por cuenta del locatario/cesionario; en la promesa debe pactarse expresamente cómo se reparten o reembolsan entre locatario vendedor y comprador para no pagar la mitad del vendedor por accidente.
2. **Impuesto de Registro / Rentas Departamentales ("Beneficencia")** (Ley 223 de 1995, arts. 226–236, tarifas fijadas por Ordenanza Departamental, usualmente entre `0,5 %` y `1,0 %` + estampillas departamentales según departamento):
   - Su reparto es negociable (art. 1862 C.C.): en Antioquia es frecuente pactar **50 % vendedor / 50 % comprador** en Rentas Departamentales; en Bogotá/Cundinamarca suele estilarse **100 % comprador** o 50/50 según negociación. Verifica siempre la cláusula de gastos sin duplicar conceptos.
3. **Derechos de Registro ante la ORIP** (tarifa SNR según cuantía del acto, usualmente entre `0,5 %` y `0,7 %` aprox.):
   - Usualmente asumidos **100 % por el comprador** respecto de la transferencia a su favor (y 100 % por el vendedor respecto de cancelaciones de gravámenes o actos de saneamiento previos a su cargo).
4. **Retención en la fuente por enajenación de activo fijo** (art. 398 Estatuto Tributario: **1 %** sobre el valor de venta cuando el enajenante es persona natural):
   - A cargo **100 % del vendedor** (verificar tratamiento cuando quien otorga la escritura es un banco en ejercicio de opción de leasing).
5. **Otros costos del comprador:**
   - Honorarios de abogada inmobiliaria (estudio de títulos + promesa + acompañamiento).
   - Avalúo comercial independiente e inspección técnica (arquitecto/ingeniero).
   - GMF (`4×1000`), comisiones de cheques de gerencia y retenciones por retiro de inversiones.
   - Adecuaciones iniciales, mudanza, póliza de seguro hogar y colchón mínimo de liquidez familiar post-compra.

---

## 4. Métricas Reproducibles y Escenarios (`scripts/calcular_desembolsos.py` y `scripts/calcular_exposicion.py`)

Para toda estructura de negocio calcula mediante los scripts:

1. **Capital disponible neto** vs. **Costo total del negocio** (`Precio inmueble + Mobiliario + Costos de adquisición + CAPEX inmediato`) → **Liquidez restante post-cierre** y validación contra la **reserva mínima familiar**.
2. **Curva de desembolsos acumulados por hito:**
   - Monto de cada giro, saldo pendiente, `%` anticipado acumulado.
   - **Capital expuesto antes de la entrega material** (en COP y `%` del negocio).
   - **Capital expuesto antes de obtener el dominio registrado en ORIP** (en COP y `%` del negocio).
3. **Costo de oportunidad del capital adelantado:**
   - Cuando el vendedor pide adelantar grandes sumas meses antes de entregar el inmueble y transferir el dominio, calcula el rendimiento financiero que ese capital deja de percibir durante los días/meses de espera (`Capital adelantado × ((1 + tasa_EA)^(días/365) - 1)`), además de los gastos (administración/predial) que se pretendan trasladar antes de la entrega.
4. **Tres escenarios con supuestos explícitos y editables:**
   - **Escenario Favorable:** Trámite bancario/registral ágil, costos de cierre en banda baja, retiros de fondos sin retención, cero reparaciones imprevistas.
   - **Escenario Base:** Plazos operativos normales, liquidación bancaria al corte proyectado, costos notariales/registro estándar cotizados, mantenimiento inicial previsto.
   - **Escenario Conservador (Estrés):** Retraso de 30–60 días en banco/registro, variación al alza del saldo diario del leasing o retención contingente en un fondo, reparaciones técnicas emergentes y cobro completo de comisiones/4×1000. Si en el escenario conservador la liquidez neta cae por debajo de `$0` o rompe la reserva de seguridad, **alerta antes de firmar**.
