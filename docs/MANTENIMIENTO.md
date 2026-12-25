# Guía de Mantenimiento y Evolución Gobernada

Recomendaciones para conservar la precisión jurídica, financiera y operativa de `compra-inmobiliaria-colombia` a lo largo de futuras inversiones inmobiliarias.

---

## 1. Separación Permanente entre el Skill y los Expedientes

- **Código y lógica reutilizable (esta carpeta):**
  - Ubicación principal en Codex: `~/.codex/skills/compra-inmobiliaria-colombia/`
  - Enlaces espejo de descubrimiento local: `~/.agents/skills/compra-inmobiliaria-colombia` y `~/.gemini/config/skills/compra-inmobiliaria-colombia`
  - **Regla:** Jamás guardar aquí documentos reales, cédulas, promesas firmadas, chats ni saldos familiares.
- **Datos de cada propiedad:**
  - Crear siempre una carpeta independiente por inmueble fuera del skill usando:
    ```bash
    python3 ~/.codex/skills/compra-inmobiliaria-colombia/scripts/generar_inventario.py \
      --modo iniciar --destino "<ruta_propiedad>" --nombre "<Nombre>" --modalidad <ordinaria|leasing|hipoteca>
    ```

---

## 2. Cómo Incorporar Aprendizajes de Futuras Negociaciones

1. Al cerrar cada negocio (por compra o por desistimiento), genera la retrospectiva en `13. Retrospectiva/retrospectiva-cierre.md`.
2. Revisa la sección **5.B (Propuestas de mejora para la Lista de Chequeo o el Skill Permanente)**.
3. Cuando decidas aprobar una mejora:
   - Pide a Codex: *"Aplica este aprendizaje aprobado a la plantilla de lista de chequeo y a `references/aprendizajes.md` de `$compra-inmobiliaria-colombia`, anonimizándolo por completo, incrementa la versión en `CHANGELOG.md` y ejecuta la suite de 14 pruebas."*
4. Ejecuta siempre la validación posterior a cualquier cambio:
   ```bash
   python3 ~/.codex/skills/compra-inmobiliaria-colombia/tests/test_aceptacion_14_pruebas.py
   ```

---

## 3. Revisión Anual Recomendada (Enero de Cada Año)

Al iniciar un nuevo año fiscal en Colombia conviene verificar en fuentes oficiales:
1. **Valor de la UVT vigente (DIAN):** impacta topes mensuales de exención del `4×1000` (350 UVT), umbrales de retención y tarifas/topes de vivienda VIS/No VIS.
2. **Resolución anual de tarifas notariales y registrales (SNR):** actualiza tarifas por hoja, actos sin cuantía y escalas de derechos notariales y de registro.
3. **Ordenanzas departamentales de Impuesto de Registro (Rentas Departamentales):** verificar si hubo cambios en tarifas o estampillas del departamento donde se compre (Antioquia, Cundinamarca, Bolívar, Quindío, etc.).
4. **Reformas tributarias o laborales:** revisar vigencia del art. 90, 126-1, 126-4 y 398 del Estatuto Tributario en [SUIN-Juriscol](https://www.suin-juriscol.gov.co/) y [Normograma DIAN](https://normograma.dian.gov.co/dian/).
5. *(Nota sobre festivos):* `scripts/calcular_dias_habiles.py` calcula algorítmicamente Pascua y traslados de la Ley 51 de 1983 para **cualquier año**, por lo que no requiere cargar tablas anuales manuales salvo que el Congreso modifique la Ley 51 de 1983.

---

## 4. Respaldo Versionado en Google Drive

- Cada vez que se publique una nueva versión (`v1.1.0`, `v1.2.0`, etc.) en `CHANGELOG.md`:
  1. Comprueba con `grep` o revisando `git status` que no exista ningún archivo personal dentro de la carpeta del skill.
  2. Empaqueta la versión limpia (`compra-inmobiliaria-colombia-vX.Y.Z.zip`) y súbela a la carpeta privada de respaldos de herramientas/skills en Google Drive (separada de las carpetas de propiedades).
