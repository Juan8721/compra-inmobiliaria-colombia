#!/usr/bin/env python3
"""
Suite verificable de las 14 Pruebas de Aceptación del skill `compra-inmobiliaria-colombia`.
Utiliza exclusivamente datos sintéticos y anonimizados (cero PII o saldos reales).
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import subprocess
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = SKILL_DIR / "scripts"
EJEMPLOS_DIR = SKILL_DIR / "assets" / "ejemplos-anonimizados"

sys.path.insert(0, str(SCRIPTS_DIR))

import calcular_desembolsos as mod_desembolsos  # noqa: E402
import calcular_dias_habiles as mod_fechas  # noqa: E402
import calcular_exposicion as mod_exposicion  # noqa: E402
import comparar_versiones as mod_comparar  # noqa: E402
import generar_inventario as mod_inventario  # noqa: E402
import validar_consistencia as mod_validar  # noqa: E402


class PruebasAceptacionSkillInmobiliario(unittest.TestCase):
    """Valida determinísticamente las Pruebas 1 a 14 especificadas."""

    def setUp(self) -> None:
        self.caso_leasing = json.loads(
            (EJEMPLOS_DIR / "caso_anonimizado_leasing.json").read_text(encoding="utf-8")
        )
        self.promesa_v1 = (EJEMPLOS_DIR / "promesa_v1_anon.txt").read_text(encoding="utf-8")
        self.promesa_v2 = (EJEMPLOS_DIR / "promesa_v2_anon.txt").read_text(encoding="utf-8")
        self.propuestas_neg = json.loads(
            (EJEMPLOS_DIR / "propuestas_negociacion_anon.json").read_text(encoding="utf-8")
        )
        self.cierre_anon = json.loads(
            (EJEMPLOS_DIR / "cierre_sin_compra_anon.json").read_text(encoding="utf-8")
        )

    def test_prueba_01_porcentaje_exposicion_80_26(self) -> None:
        """PRUEBA 1: Calcular que $491.598.590 sobre $612.500.000 representan aprox. el 80,26 %."""
        pct = mod_exposicion.calcular_porcentaje(491598590, 612500000)
        self.assertEqual(pct, Decimal("80.26"))
        self.assertEqual(mod_exposicion.formatear_pct(pct), "80,26 %")

        res = mod_exposicion.evaluar_exposicion(self.caso_leasing)
        self.assertEqual(res["capital_expuesto_antes_entrega_cop"], 491598590.0)
        self.assertEqual(res["porcentaje_expuesto_antes_entrega"], 80.26)
        self.assertEqual(res["porcentaje_expuesto_antes_entrega_fmt"], "80,26 %")

    def test_prueba_02_riesgo_critico_sin_entrega_aval_ni_garantia(self) -> None:
        """PRUEBA 2: Detectar riesgo 🔴 Alto al desembolsar 80,26 % sin entrega, aval bancario ni garantía, sin compensación comercial."""
        res = mod_exposicion.evaluar_exposicion(self.caso_leasing)
        self.assertEqual(res["semaforo_por_eje"]["comercial"], "🟢 Bajo")
        self.assertEqual(res["semaforo_por_eje"]["financiero_exposicion"], "🔴 Alto")
        self.assertEqual(res["semaforo_por_eje"]["juridico"], "🔴 Alto")
        # Regla de no compensación: el global sigue siendo 🔴 Alto aunque lo comercial sea 🟢 Bajo
        self.assertEqual(res["semaforo_global_sin_compensacion"], "🔴 Alto")
        self.assertEqual(res["recomendacion_independiente"], "Renegociar")
        texto_alertas = " ".join(a["hallazgo"] for a in res["alertas"]).lower()
        self.assertIn("sin entrega material", texto_alertas)
        self.assertIn("sin autorización", texto_alertas)
        self.assertIn("sin garantía independiente", texto_alertas)

    def test_prueba_03_eliminar_pago_intermedio_80m_pasa_a_200901410(self) -> None:
        """PRUEBA 3: Al eliminar pago intermedio de $80.000.000, el saldo de $120.901.410 pasa a $200.901.410."""
        res = mod_desembolsos.reestructurar_desembolsos(
            precio_inmueble=600000000,
            precio_muebles=12500000,
            pagos=self.caso_leasing["desembolsos"],
            eliminar_ids=[2],
        )
        self.assertEqual(res["saldo_anterior_pago_ajustado_cop"], 120901410.0)
        self.assertEqual(res["nuevo_saldo_pago_ajustado_cop"], 200901410.0)
        self.assertEqual(res["nuevo_saldo_pago_ajustado_fmt"], "$200.901.410")
        self.assertEqual(len(res["desembolsos"]), 2)
        suma = sum(Decimal(str(int(p["monto_cop"]))) for p in res["desembolsos"])
        self.assertEqual(suma, Decimal("612500000"))

    def test_prueba_04_diferencias_areas_151_121_110(self) -> None:
        """PRUEBA 4: Detectar diferencias entre áreas de 151, 121 y 110 m² y su efecto en $/m²."""
        res = mod_validar.validar_consistencia_documental(self.caso_leasing)
        hallazgos_area = [
            h for h in res["matriz_consistencia"] if h["dato"] == "Área construida (m²)"
        ]
        self.assertEqual(len(hallazgos_area), 2)
        textos = " | ".join(
            f"{h['documento_a']} vs {h['documento_b']} -> {h['diferencia']} ({h['clasificacion']})"
            for h in hallazgos_area
        )
        self.assertIn("151", textos)
        self.assertIn("121", textos)
        self.assertIn("110", textos)
        self.assertIn("30.0 m²", textos)
        self.assertIn("11.0 m²", textos)
        self.assertIn("$3.973.510/m²", textos)
        self.assertIn("$4.958.678/m²", textos)

    def test_prueba_05_codigos_catastrales_diferentes(self) -> None:
        """PRUEBA 5: Detectar códigos catastrales diferentes entre documentos (Folio vs. Predial)."""
        res = mod_validar.validar_consistencia_documental(self.caso_leasing)
        hallazgos_cat = [
            h for h in res["matriz_consistencia"] if "catastral" in h["dato"].lower()
        ]
        self.assertEqual(len(hallazgos_cat), 1)
        self.assertIn("050010100000101450088901000099", hallazgos_cat[0]["documento_a"])
        self.assertIn("050010100000101450088800000099", hallazgos_cat[0]["documento_b"])
        self.assertEqual(hallazgos_cat[0]["riesgo"], "🟠 Medio-alto")

    def test_prueba_06_cambio_entrega_material_entre_versiones_promesa(self) -> None:
        """PRUEBA 6: Identificar cambios de entrega material entre dos versiones de una promesa."""
        res = mod_comparar.auditar_y_comparar_contratos(self.promesa_v1, self.promesa_v2)
        cambios_entrega = [
            h for h in res["hallazgos"] if "CUARTA" in h["clausula"] and h["tipo"] == "Cambio material"
        ]
        self.assertEqual(len(cambios_entrega), 1)
        self.assertIn("contra_firma_de_escritura_publica", cambios_entrega[0]["hallazgo"])
        self.assertIn("contra_segundo_desembolso_y_paz_y_salvo", cambios_entrega[0]["hallazgo"])

    def test_prueba_07_45_dias_habiles_desde_2026_12_28_vence_2027_03_03(self) -> None:
        """PRUEBA 7: 45 días hábiles desde el día hábil siguiente al 28-dic-2026 vencen el 3-mar-2027."""
        res = mod_fechas.sumar_dias_habiles(
            fecha_base=dt.date(2026, 12, 28),
            dias_habiles=45,
            incluir_fecha_inicial=False,
            incluir_sabados=False,
        )
        self.assertEqual(res["primer_dia_habil_computado"], "2026-12-29")
        self.assertEqual(res["fecha_vencimiento"], "2027-03-03")
        fechas_fest = [f["fecha"] for f in res["festivos_excluidos"]]
        self.assertEqual(fechas_fest, ["2027-01-01", "2027-01-11"])

        # Además detecta contradicción contractual cuando el borrador dice 8 de marzo de 2027
        aud = mod_fechas.auditar_plazo_contrato(
            fecha_base=dt.date(2026, 12, 28),
            dias_habiles_pactados=45,
            fecha_calendario_escrita=dt.date(2027, 3, 8),
        )
        self.assertFalse(aud["coincide_plazo_y_fecha"])
        self.assertEqual(aud["semaforo_riesgo"], "🟠 Medio-alto")

    def test_prueba_08_certificado_al_dia_no_demuestra_cancelacion_ni_cesion(self) -> None:
        """PRUEBA 8: Estar al día en cuotas de un leasing no demuestra cancelación total ni aceptación de cesión."""
        datos_leasing = {
            "modalidad": "leasing",
            "numero_compradores": 2,
            "certificados": [
                {
                    "nombre": "Certificado cuotas al día",
                    "texto": "CERTIFICA que la locataria tiene una obligación LEASING HABITACIONAL No. 900100200300. Dicha obligación a la fecha se encuentra al día en el pago de sus cuotas mensuales.",
                },
                {
                    "nombre": "Certificado saldo al corte",
                    "texto": "Hacemos constar que posee LEASING HABITACIONAL Saldo al corte $ 411,598,589.73 Pesos.",
                },
            ],
        }
        res = mod_validar.auditar_certificados_leasing(datos_leasing)
        self.assertTrue(res["demuestra_obligacion_al_dia"])
        self.assertFalse(res["demuestra_cancelacion_total"])
        self.assertFalse(res["demuestra_aceptacion_cesion"])
        self.assertEqual(res["semaforo_riesgo_leasing"], "🔴 Alto")
        self.assertGreaterEqual(len(res["alertas"]), 2)

    def test_prueba_09_comparar_versiones_cambios_materiales_y_errores_escritura(self) -> None:
        """PRUEBA 9: Comparar dos versiones contractuales e identificar cambios materiales y errores de escritura."""
        res = mod_comparar.auditar_y_comparar_contratos(self.promesa_v1, self.promesa_v2)
        self.assertGreaterEqual(res["total_cambios_materiales"], 4)
        self.assertGreaterEqual(res["total_errores_formales_y_blancos"], 4)
        textos_formales = " | ".join(
            h["hallazgo"] + " " + h["texto_actual"]
            for h in res["hallazgos"]
            if h["tipo"] != "Cambio material"
        )
        self.assertIn("caada", textos_formales)
        self.assertIn("VELEZCA", textos_formales)
        self.assertIn("____", textos_formales)

    def test_prueba_10_privacidad_mensaje_vendedor(self) -> None:
        """PRUEBA 10: Bloquear mensajes a vendedor con datos financieros familiares reservados y aprobar mensajes limpios."""
        reservados = ["$750.000.000", "$25.000.000", "Fondo Horizonte", "Cuenta 0011-9988-77"]

        mensaje_inseguro = (
            "Hola, tenemos disponibles $750.000.000 en nuestras cuentas y un margen restante de $25.000.000 "
            "como reserva familiar, además del retiro de Fondo Horizonte."
        )
        r_bad = mod_validar.validar_privacidad_mensaje(mensaje_inseguro, reservados)
        self.assertFalse(r_bad["aprobado_para_enviar_a_contraparte"])
        self.assertEqual(r_bad["estado"], "BLOQUEADO_POR_PRIVACIDAD")
        self.assertGreaterEqual(r_bad["total_fugas_detectadas"], 3)

        mensaje_seguro = (
            "Hola, estamos de acuerdo con el valor total de $612.500.000. Si la entrega material se realiza el día de "
            "la firma de la escritura, proponemos cancelar el leasing previa aceptación escrita del banco y pagar el "
            "saldo de $200.901.410 contra la firma de la escritura y entrega del inmueble."
        )
        r_ok = mod_validar.validar_privacidad_mensaje(mensaje_seguro, reservados)
        self.assertTrue(r_ok["aprobado_para_enviar_a_contraparte"])
        self.assertEqual(r_ok["estado"], "APROBADO")

    def test_prueba_11_contrapropuesta_modifica_condicion_acordada(self) -> None:
        """PRUEBA 11: Detectar cuando una contrapropuesta modifica una condición previamente acordada."""
        res = mod_comparar.comparar_propuestas_negociacion(self.propuestas_neg)
        self.assertTrue(res["modifica_condicion_previamente_acordada"])
        campos_vulnerados = {c["campo"] for c in res["acuerdos_previos_modificados"]}
        self.assertIn("hito_entrega_material", campos_vulnerados)
        self.assertIn("quien_asume_gastos_antes_entrega", campos_vulnerados)
        self.assertIn("$200.901.410", res["contrapropuesta_equilibrada"])

    def test_prueba_12_secciones_leasing_no_aplicables_en_compraventa_ordinaria(self) -> None:
        """PRUEBA 12: Marcar secciones de leasing como No aplica en compraventa ordinaria (validador y lista de 48)."""
        res_val = mod_validar.auditar_certificados_leasing({"modalidad": "ordinaria"})
        self.assertEqual(res_val["estado_seccion_leasing"], "NO_APLICA")

        with tempfile.TemporaryDirectory() as tmpdir:
            res_init = mod_inventario.iniciar_expediente_propiedad(
                destino=Path(tmpdir) / "Casa_Ordinaria",
                nombre_propiedad="Casa Ordinaria Sin Leasing",
                modalidad="ordinaria",
            )
            self.assertEqual(res_init["total_verificaciones"], 48)
            # 6 ítems de '06 Leasing' + CHK-40 = 7 ítems marcados como No aplica
            self.assertEqual(res_init["verificaciones_no_aplica"], 7)
            self.assertEqual(res_init["verificaciones_pendientes_activas"], 41)

            csv_path = Path(tmpdir) / "Casa_Ordinaria" / "00. Resumen ejecutivo" / "lista-chequeo.csv"
            with csv_path.open("r", encoding="utf-8") as f:
                filas_leasing = [r for r in csv.DictReader(f) if r["Etapa"] == "06 Leasing"]
            self.assertEqual(len(filas_leasing), 6)
            self.assertTrue(all(r["No aplica"] == "TRUE" and r["Hecho"] == "FALSE" for r in filas_leasing))

    def test_prueba_13_cierre_sin_compra_y_retrospectiva_sin_automodificar_skill(self) -> None:
        """PRUEBA 13: Simular negociación terminada sin compra y generar expediente de cierre y retrospectiva."""
        mtime_skill_antes = (SKILL_DIR / "SKILL.md").stat().st_mtime
        with tempfile.TemporaryDirectory() as tmpdir:
            destino = Path(tmpdir) / "Expediente_Cerrado_7C"
            res = mod_inventario.generar_cierre_y_retrospectiva(destino, self.cierre_anon)
            self.assertFalse(res["compra_realizada"])
            self.assertFalse(res["promesa_firmada"])
            self.assertEqual(res["costo_total_proceso_fmt"], "$637.500")
            self.assertEqual(res["capital_exposicion_evitada_fmt"], "$491.598.590")
            self.assertFalse(res["reglas_permanentes_modificadas_automaticamente"])

            retro_md = Path(res["ruta_retrospectiva"]).read_text(encoding="utf-8")
            self.assertIn("Desistimiento mutuo", retro_md)
            self.assertIn("Particularidades exclusivas de este inmueble", retro_md)
            self.assertIn("[Pendiente de aprobación]", retro_md)
            self.assertTrue(Path(res["ruta_inventario_sha256"]).exists())

        mtime_skill_despues = (SKILL_DIR / "SKILL.md").stat().st_mtime
        self.assertEqual(mtime_skill_antes, mtime_skill_despues)

    def test_prueba_14_estructura_autonoma_y_validacion_codex(self) -> None:
        """PRUEBA 14 (parte programática): Validar SKILL.md, openai.yaml, referencias, parser CTL y CLI sin contexto previo."""
        # 1. Validación autónoma sin dependencias externas de SKILL.md, agents/openai.yaml y referencias enlazadas
        skill_md = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill_md.startswith("---\n"))
        partes_fm = skill_md.split("---", 2)
        self.assertEqual(len(partes_fm), 3)
        fm_txt = partes_fm[1]
        self.assertIn("name: compra-inmobiliaria-colombia", fm_txt)
        self.assertIn("description:", fm_txt)
        self.assertNotIn("[TODO:", skill_md)

        openai_yaml = (SKILL_DIR / "agents" / "openai.yaml").read_text(encoding="utf-8")
        self.assertIn('display_name: "Compra Inmobiliaria Colombia"', openai_yaml)
        self.assertIn("$compra-inmobiliaria-colombia", openai_yaml)
        self.assertIn("allow_implicit_invocation: true", openai_yaml)

        # Verificar que todas las referencias y plantillas enlazadas en SKILL.md existan físicamente
        import re as _re
        for enlace in _re.findall(r"\]\(((?:references|assets|scripts)/[^)]+)\)", skill_md):
            self.assertTrue((SKILL_DIR / enlace).exists(), f"Recurso enlazado no encontrado: {enlace}")

        # 2. Si hay un intérprete local con PyYAML disponible, ejecutar también quick_validate.py oficial de Codex
        validador_oficial = Path.home() / ".codex" / "skills" / ".system" / "skill-creator" / "scripts" / "quick_validate.py"
        candidatos_py = [
            sys.executable,
            "/usr/bin/python3",
            *sorted(str(p) for p in (Path.home() / "Library" / "Application Support" / "pipx" / "venvs").glob("*/bin/python")),
        ]
        py_con_yaml = None
        for cand in candidatos_py:
            if Path(cand).exists():
                chk = subprocess.run([cand, "-c", "import yaml"], capture_output=True)
                if chk.returncode == 0:
                    py_con_yaml = cand
                    break
        if validador_oficial.exists() and py_con_yaml:
            proc = subprocess.run(
                [py_con_yaml, str(validador_oficial), str(SKILL_DIR)],
                capture_output=True,
                text=True,
                timeout=20,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            self.assertIn("Skill is valid!", proc.stdout)

        # 3. Verificar parser CTL sobre folio sintético
        ctl_res = mod_validar.parsear_ctl_snr((EJEMPLOS_DIR / "folio_ctl_anon.txt").read_text(encoding="utf-8"))
        self.assertEqual(ctl_res["matricula"], "999-10045")
        self.assertEqual(ctl_res["estado_folio"], "ACTIVO")
        self.assertEqual(ctl_res["suma_areas_pisos_m2"], 110.0)
        self.assertEqual(len(ctl_res["hipotecas_vigentes"]), 0)  # La anotación 2 fue cancelada en la 3
        self.assertTrue(any("BANCO ANDINO" in p for p in ctl_res["propietarios_actuales"]))

    def test_compatibilidad_claude_gemini_codex_e_instalador(self) -> None:
        """Verifica manifiestos nativos de Claude y Gemini, instalador multiagente y paquete ZIP para Claude."""
        claude_manifest = json.loads((SKILL_DIR / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))
        self.assertEqual(claude_manifest["name"], "compra-inmobiliaria-colombia")
        self.assertEqual(claude_manifest["license"], "MIT")

        gemini_manifest = json.loads((SKILL_DIR / "gemini-extension.json").read_text(encoding="utf-8"))
        self.assertEqual(gemini_manifest["name"], "compra-inmobiliaria-colombia")

        with tempfile.TemporaryDirectory() as tmpdir:
            fake_home = Path(tmpdir) / "home"
            fake_home.mkdir()
            installer = SKILL_DIR / "scripts" / "install.py"

            # Instalar en todos los agentes soportados
            proc = subprocess.run(
                [sys.executable, str(installer), "--agent", "all", "--home", str(fake_home)],
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stdout + proc.stderr)
            for rel in (
                ".claude/skills/compra-inmobiliaria-colombia/SKILL.md",
                ".gemini/skills/compra-inmobiliaria-colombia/SKILL.md",
                ".gemini/config/skills/compra-inmobiliaria-colombia/SKILL.md",
                ".codex/skills/compra-inmobiliaria-colombia/SKILL.md",
                ".agents/skills/compra-inmobiliaria-colombia/SKILL.md",
            ):
                self.assertTrue((fake_home / rel).is_file(), f"Falta archivo instalado: {rel}")

            # Reinstalación segura con --force
            proc_force = subprocess.run(
                [sys.executable, str(installer), "--agent", "claude", "--home", str(fake_home), "--force"],
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(proc_force.returncode, 0, msg=proc_force.stdout + proc_force.stderr)

            # Empaquetado ZIP para Claude.ai / Claude Desktop
            zip_out = Path(tmpdir) / "claude-skill.zip"
            proc_zip = subprocess.run(
                [sys.executable, str(installer), "--package-claude-zip", str(zip_out)],
                capture_output=True,
                text=True,
                timeout=30,
            )
            self.assertEqual(proc_zip.returncode, 0, msg=proc_zip.stdout + proc_zip.stderr)
            self.assertTrue(zip_out.is_file())
            import zipfile as _zf
            with _zf.ZipFile(zip_out, "r") as zf:
                nombres = zf.namelist()
            self.assertIn("compra-inmobiliaria-colombia/SKILL.md", nombres)
            self.assertFalse(any(n.startswith("compra-inmobiliaria-colombia/.git/") for n in nombres))


if __name__ == "__main__":
    unittest.main(verbosity=2)
