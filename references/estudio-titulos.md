# Estudio Documental y de Títulos — Guía para el Comprador (Módulo 3)

Guía para extraer, cruzar y auditar los documentos jurídicos de un inmueble en Colombia de forma independiente, preparando insumos precisos para la abogada inmobiliaria y detectando riesgos antes de comprometer dinero.

> **Principio rector:** Esta revisión complementa y audita de manera independiente el estudio de títulos elaborado por el abogado o abogada del comprador; no sustituye su concepto profesional firmado.

---

## 1. Anatomía y lectura crítica del Certificado de Tradición y Libertad (SNR)

El Certificado de Tradición y Libertad (CTL) expedido por la Superintendencia de Notariado y Registro (`certificados.supernotariado.gov.co`, Ley 1579 de 2012) refleja la situación jurídica únicamente **hasta la fecha y hora exacta de su impresión**. Exige siempre un ejemplar reciente (< 30 días al iniciar y actualizado el mismo día o víspera de firmar promesa, firmar escritura o girar anticipos).

### Campos obligatorios de cabecera a extraer y verificar
1. **Círculo registral, Municipio y Nro. de Matrícula** (ej. `999-10045`). Confirmar si existen **matrículas independientes** para parqueaderos, cuartos útiles/depósitos o lotes accesorios; si existen, cada matrícula requiere su propio CTL completo.
2. **Estado del folio:** Debe estar **`ACTIVO`**. Si figura `CERRADO`, el inmueble fue englobado, loteado o agotado y no puede transferirse bajo esa matrícula.
3. **Código catastral registral, código catastral anterior y NUPRE:** Contrastar dígito por dígito contra la factura del Impuesto Predial y las escrituras. Revisar al final del folio la sección **`SALVEDADES`** (por ejemplo, actualizaciones masivas `ICARE` o resoluciones catastrales departamentales/municipales que expliquen cambios de ficha catastral).
4. **Descripción: Cabida y Linderos / Área y Coeficiente:**
   - Verificar si el folio transcribe linderos y áreas o si remite a la escritura de constitución/adición de Propiedad Horizontal (art. 8, parágrafo 1, Ley 1579 de 2012).
   - Sumar las áreas construidas por piso reportadas en la descripción y compararlas con el área construida total de la escritura y del reglamento.
   - Registrar el **coeficiente de copropiedad** (`%`) y confirmar que coincida exactamente con la tabla de coeficientes del reglamento PH.
5. **Matrícula(s) matriz (`MATRICULA ABIERTA CON BASE EN`) y `COMPLEMENTACION`:**
   - Revisar que la cadena de tradición cubra al menos **10 años completos** hacia atrás (prescripción extraordinaria adquisitiva / acción de nulidad absoluta, Ley 791 de 2002: 10 años; buena práctica tradicional en estudios rigurosos: revisar complementación hasta 10–20 años).
   - Comprobar que el número de matrícula matriz citado en la última escritura coincida con el del folio (detectar errores de transcripción notarial como omitir un dígito final).

---

## 2. Auditoría de Anotaciones Registrales

Recorre **todas** las anotaciones desde la `Nro 001` hasta `NRO TOTAL DE ANOTACIONES`:

### A. Titularidad actual y tracto sucesivo
- En `PERSONAS QUE INTERVIENEN EN EL ACTO`, la marca **`X`** identifica al titular de derecho real de dominio pleno; la marca **`I`** identifica **dominio incompleto / falsa tradición** (códigos `06xx`: compraventa de derechos y acciones sucesorales, mejoras en suelo ajeno, posesión sin título inscrito).
  - **Alerta `🔴 Alto`:** Si el vendedor tiene marca `I` o código de falsa tradición, **no es dueño del dominio pleno**.
- Verifica el **tracto sucesivo**: en cada transferencia (`0125 COMPRAVENTA`, `0164 TRANSFERENCIA DE DOMINIO A TITULO DE BENEFICIO EN FIDUCIA MERCANTIL`, adjudicación en sucesión o liquidación de sociedad conyugal), quien transfiere (`DE:`) debe ser exactamente quien adquirió (`A:`) en la anotación traslativa vigente anterior, y la suma de porcentajes de copropietarios actuales debe ser `100 %`.
- Si el propietario actual (`X`) es un **Banco o Compañía de Financiamiento** (ej. adquirió por compraventa `0125` para entregar en leasing habitacional), quien vende comercialmente es solo **locatario** y **no puede transferir el dominio por sí mismo** (arts. 756 y 1857 Código Civil).

### B. Gravámenes, medidas cautelares y limitaciones al dominio
Cada inscripción de gravamen o limitación sigue **vigente** mientras no exista una **anotación posterior expresa de cancelación o desafectación** (`08xx CANCELACION...`) que cite exactamente el número de anotación y la escritura que cancela:

| Categoría en CTL | Qué buscar | Impacto y acción |
| :--- | :--- | :--- |
| **Medidas cautelares (`04xx`)** | Embargos ejecutivos, fiscales, de alimentos, inscripción de demanda, extinción de dominio, prohibición judicial/administrativa. | **`🔴 Alto` bloqueante:** El inmueble está fuera del comercio o sujeto a resultado litigioso (art. 1521 C.C.). No firmar ni girar dinero sin levantamiento inscrito o estructura judicial/jurídica validada. |
| **Hipotecas (`02xx`)** | Hipoteca abierta sin límite de cuantía (`0205`), hipoteca cerrada, hipoteca en mayor extensión del constructor. | Si es hipoteca de mayor extensión, verificar anotación de **desafectación** específica para esta unidad. Si está vigente (`🟠/🔴`), aplicar [references/hipotecas.md](hipotecas.md). |
| **Afectación a vivienda familiar (Ley 258 de 1996)** | Constitución por escritura o ministerio de la ley (`0304`). | Exige firma de ambos cónyuges/compañeros permanentes para levantarla y enajenar (so pena de nulidad). Además, recordar preguntar a los compradores si ya tienen otro inmueble afectado para declararlo ante el Notario. |
| **Patrimonio de familia inembargable (Ley 70/1931, Ley 495/1999, Dec. 2817/2006)** | Constitución voluntaria o legal (frecuente en VIS o subsidios). | **`🔴/🟠`:** Si hay hijos menores de edad beneficiarios, su cancelación exige trámite notarial/judicial con defensor de familia o curador, lo que puede tardar meses. |
| **Usufructo, uso o habitación / Fiducia civil / Condición resolutoria** | Reserva de usufructo vitalicio, condición resolutoria expresa por saldo de precio no pagado en ventas anteriores, pacto de retroventa. | Exige comparecencia del usufructuario o escritura de cancelación de la condición resolutoria. |
| **Servidumbres (`0324`, `0325`, `0339`, `0344`, `0350`...)** | Acueducto, agua, tránsito, energía eléctrica, alcantarillado (**pasivas** = carga que soporta el predio; **activas** = beneficio a favor del predio, arts. 879–880 C.C.). | Muy comunes en condominios campestres provenientes de lotes mayores. No impiden la venta, pero **debe verificarse en planos y títulos constitutivos por dónde pasan físicamente**, pues una servidumbre subterránea o de tránsito en el patio puede impedir construir o legalizar una piscina o ampliación (`🟡/🟠`). |
| **Propiedad Horizontal (`0317`, `0347`)** | Constitución y adiciones/reformas del RPH. | Obliga a revisar **tanto la escritura matriz del reglamento como todas sus escrituras de adición o reforma**. |

---

## 3. Matriz de Consistencia Documental

Usa `scripts/validar_consistencia.py` para cruzar todos los documentos disponibles (CTL, escrituras anteriores, reglamento PH y adiciones, facturas de predial, contrato y certificados de leasing/hipoteca, cédulas, publicación comercial, estudio de títulos y borradores de promesa) y generar siempre esta tabla:

| Dato | Documento A (Fuente y pág.) | Documento B (Fuente y pág.) | Diferencia detectada | Clasificación | Riesgo | Acción recomendada | Responsable | Estado |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |

### Regla de clasificación tripartita (evitar falsas alarmas y falsas seguridades)
Distingue rigurosamente cada hallazgo en una de estas tres categorías:
1. **Discrepancia:** Diferencia objetiva entre dos fuentes que puede deberse a desactualización administrativa, convención de medición o error de digitación (ej. predial aún a nombre del dueño anterior; suma de pisos 110 m² vs. 121 m² con balcón; apellido mal escrito en borrador). *Requiere conciliación o corrección, sin presumir ilegalidad.*
2. **Sospecha / Indicio pendiente de verificación:** Señal que podría implicar una contingencia económica o legal, pero aún carece de prueba concluyente (ej. piscina física en patio donde el RPH restringe excavaciones y no se ha aportado licencia; 30 m² adicionales en anuncio frente a escritura; dos facturas prediales por mitades). *Requiere soporte oficial antes de cerrar precio o girar.*
3. **Problema jurídico confirmado:** Defecto verificado con efecto legal directo (ej. vendedor no es titular del dominio y pretende firmar compraventa directa sin intervención del banco propietario; embargo vigente; promesa sin plazo/condición determinada bajo el art. 89 de la Ley 153 de 1887; imputación de muebles a cesantías/AFC). *Bloquea la firma o exige reestructuración inmediata.*

### Verificación de paridad cuando compran dos o más personas
Comprueba sistemáticamente que **ningún documento omita al co-comprador** (por ejemplo, cuando el encabezado o concepto final de un estudio de títulos o una carta bancaria menciona solo a uno de los cónyuges): toda solicitud al banco, aprobación de cesión, liquidación, promesa, minuta y registro debe nombrar a todos los compradores con nombres, apellidos y cédulas exactos y porcentajes que sumen `100 %`.
