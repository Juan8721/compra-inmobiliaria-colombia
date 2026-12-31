"""Regresiones detectadas en la versión 1.1.0 y controles de integración.

Ejecutar desde la raíz del repositorio con Python 3.10 o posterior
    python3 -B -m unittest discover -s tests -v

Solo se usan ejemplos del repositorio, datos ficticios y directorios temporales.
Los casos R01 a R16 expresan el comportamiento deseado y fallan en v1.1.0.
Los controles C01 a C04 conservan comportamientos útiles de esa versión.
"""

from __future__ import annotations

import csv
import json
import sys
import tempfile
import unittest
from decimal import Decimal, InvalidOperation
from pathlib import Path


def localizar_repo() -> Path:
    for raiz in (Path(__file__).resolve().parents[1], Path.cwd()):
        if (raiz / "scripts" / "calcular_exposicion.py").is_file() and (
            raiz / "assets" / "ejemplos-anonimizados" / "folio_ctl_anon.txt"
        ).is_file():
            return raiz
    raise RuntimeError("Ejecuta la prueba desde la raíz de compra-inmobiliaria-colombia.")


RAIZ = localizar_repo()
EJEMPLOS = RAIZ / "assets" / "ejemplos-anonimizados"
PERFIL = RAIZ / "assets" / "plantillas" / "perfil-comprador.ejemplo.json"
sys.path.insert(0, str(RAIZ / "scripts"))

from calcular_desembolsos import planificar_finanzas
from calcular_exposicion import a_decimal, evaluar_exposicion
from comparar_versiones import auditar_y_comparar_contratos, segmentar_contrato
from generar_inventario import iniciar_expediente_propiedad
from validar_consistencia import (
    auditar_certificados_leasing,
    parsear_ctl_snr,
    validar_consistencia_documental,
    validar_privacidad_mensaje,
)


def leer_json(ruta: Path) -> dict:
    return json.loads(ruta.read_text(encoding="utf-8"))


def carta(texto: str) -> dict:
    return auditar_certificados_leasing({
        "modalidad": "leasing",
        "numero_compradores": 2,
        "certificados": [{"nombre": "Carta simulada", "texto": texto}],
    })


def pago_final(monto: int, registrado: bool = True) -> dict:
    return {
        "monto_cop": monto,
        "entrega_material": True,
        "firma_escritura": True,
        "registro_dominio": registrado,
        "garantia_independiente_devolucion": False,
    }


def operacion(pagos: list[dict], juridico: str = "🟢 Bajo") -> dict:
    # Se declaran los otros ejes para aislar el riesgo evaluado en cada prueba.
    return {
        "modalidad": "ordinaria",
        "precio_inmueble_cop": 500_000_000,
        "desembolsos": pagos,
        "semaforo_juridico_externo": juridico,
        "semaforo_documental_externo": "🟢 Bajo",
        "semaforo_tecnico_externo": "🟢 Bajo",
        "semaforo_comercial_externo": "🟢 Bajo",
    }


PROMESA = (
    "PRIMERA: Inmueble rural.\n"
    "SEGUNDA: El precio total es de $500.000.000.\n"
    "QUINTA: Las arras son del 10 %."
)


class Regresiones(unittest.TestCase):
    def test_r01_negativa_bancaria(self):
        r = carta(
            "El banco no acepta la cesión a favor de ambos compradores. "
            "No se expide paz y salvo porque no hay cancelación total."
        )
        self.assertNotIn(True, (r["demuestra_aceptacion_cesion"], r["demuestra_cancelacion_total"]))
        self.assertNotEqual(r["semaforo_riesgo_leasing"], "🟢 Bajo")

    def test_r02_falta_un_comprador(self):
        r = carta(
            "El banco acepta la cesión a favor de una sola compradora. "
            "La obligación se encuentra a paz y salvo por cancelación total."
        )
        self.assertFalse(r["aceptacion_cubre_todos_compradores"])
        self.assertNotEqual(r["semaforo_riesgo_leasing"], "🟢 Bajo")

    def test_r03_solo_precio_sin_soportes(self):
        r = evaluar_exposicion({"precio_inmueble_cop": 500_000_000})
        self.assertEqual(r["recomendacion_independiente"], "Información insuficiente")

    def test_r04_faltan_cien_millones_en_el_plan(self):
        r = evaluar_exposicion(operacion([pago_final(400_000_000)]))
        self.assertFalse(r["conciliacion_exacta_precio"])
        self.assertNotEqual(r["recomendacion_independiente"], "Continuar")

    def test_r05_no_rebajar_el_rojo_juridico(self):
        pagos = [{"monto_cop": 200_000_000}, pago_final(300_000_000)]
        r = evaluar_exposicion(operacion(pagos, juridico="🔴 Alto"))
        self.assertEqual(r["semaforo_por_eje"]["juridico"], "🔴 Alto")
        self.assertEqual(r["semaforo_global_sin_compensacion"], "🔴 Alto")

    def test_r06_todo_pagado_antes_del_registro_sin_garantia(self):
        r = evaluar_exposicion(operacion([pago_final(500_000_000, registrado=False)]))
        self.assertEqual(r["porcentaje_expuesto_antes_entrega"], 0)
        self.assertEqual(r["porcentaje_expuesto_antes_dominio"], 100)
        self.assertNotEqual(r["semaforo_por_eje"]["financiero_exposicion"], "🟢 Bajo")

    def test_r07_precio_en_segunda(self):
        nueva = PROMESA.replace("$500.000.000", "$550.000.000")
        r = auditar_y_comparar_contratos(PROMESA, nueva)
        self.assertGreater(r["total_cambios_materiales"], 0)

    def test_r08_matricula_en_primera(self):
        original = (EJEMPLOS / "promesa_v2_anon.txt").read_text(encoding="utf-8")
        nueva = original.replace("999-10045", "999-10046")
        self.assertNotEqual(original, nueva, "Revisar la matrícula del ejemplo de referencia")
        r = auditar_y_comparar_contratos(original, nueva)
        self.assertGreater(r["total_cambios_materiales"], 0)

    def test_r09_desaparece_clausula_de_arras(self):
        nueva = PROMESA.split("\nQUINTA:")[0]
        r = auditar_y_comparar_contratos(PROMESA, nueva)
        self.assertGreater(r["total_cambios_materiales"], 0)

    def test_r10_anotacion_con_tilde_en_folio(self):
        original = (EJEMPLOS / "folio_ctl_anon.txt").read_text(encoding="utf-8")
        copia = original.replace("ANOTACION:", "ANOTACIÓN:")
        antes, despues = map(parsear_ctl_snr, (original, copia))
        self.assertEqual(antes["total_anotaciones"], 5)
        self.assertEqual(despues["total_anotaciones"], antes["total_anotaciones"])
        self.assertEqual(despues["propietarios_actuales"], antes["propietarios_actuales"])
        self.assertEqual(despues["anotaciones_canceladas_mapa"], antes["anotaciones_canceladas_mapa"])

    def test_r11_ejemplo_prohibido_en_guia_de_privacidad(self):
        r = validar_privacidad_mensaje("Tenemos $620 millones disponibles en la cuenta X.")
        self.assertFalse(r["aprobado_para_enviar_a_contraparte"])

    def test_r12_precio_reservado_con_espacio(self):
        r = validar_privacidad_mensaje(
            "Lo máximo que podemos pagar son $ 750.000.000.", ["$750.000.000"]
        )
        self.assertFalse(r["aprobado_para_enviar_a_contraparte"])

    def test_r13_perfil_de_ejemplo_y_fuentes(self):
        perfil = leer_json(PERFIL)
        caso = leer_json(EJEMPLOS / "caso_anonimizado_leasing.json")
        r = planificar_finanzas({**caso, **perfil})
        # Cuatro fuentes ficticias por 605 millones y cargo configurado de 720.000.
        self.assertEqual(r["capital_disponible_neto_base_cop"], 604_280_000)
        self.assertEqual(r["escenarios"]["base"]["liquidez_restante_post_cierre_cop"], -8_220_000)
        self.assertIs(r["escenarios"]["base"]["cumple_reserva_minima"], False)

    def test_r14_perfil_de_ejemplo_y_porcentajes(self):
        r = validar_consistencia_documental(leer_json(PERFIL))
        falsos = [h for h in r["matriz_consistencia"] if h["dato"] == "Porcentajes de participación compradores"]
        self.assertEqual(falsos, [], "El perfil de ejemplo declara 50 % y 50 %")

    def test_r15_importe_en_pesos_con_separacion_de_miles(self):
        try:
            valor = a_decimal("$500.000.000")
        except (InvalidOperation, ValueError):
            self.fail("El formato de pesos colombianos con puntos no se pudo interpretar")
        self.assertEqual(valor, Decimal("500000000"))

    def test_r16_reiniciar_conserva_el_trabajo_del_comprador(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            destino = Path(tmpdir) / "Propiedad ficticia"
            iniciar_expediente_propiedad(destino, "Caso de prueba")
            lista = destino / "00. Resumen ejecutivo" / "lista-chequeo.csv"
            with lista.open(encoding="utf-8", newline="") as f:
                filas = list(csv.DictReader(f))
            filas[0]["Hecho"] = "TRUE"
            filas[0]["Notas y enlace al soporte"] = "Revisado con el comprador"
            with lista.open("w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(filas[0]))
                writer.writeheader()
                writer.writerows(filas)
            ficha = destino / "01. Publicación y evaluación comercial" / "ficha-oportunidad.md"
            ficha.write_text("Nota de visita conservada", encoding="utf-8")
            try:
                iniciar_expediente_propiedad(destino, "Caso de prueba")
            except FileExistsError:
                pass  # Rechazar una segunda inicialización también es una solución válida.
            with lista.open(encoding="utf-8", newline="") as f:
                self.assertEqual(next(csv.DictReader(f)), filas[0])
            self.assertEqual(ficha.read_text(encoding="utf-8"), "Nota de visita conservada")


class Controles(unittest.TestCase):
    def test_c01_trasladar_un_pago_cambia_solo_una_de_las_exposiciones(self):
        caso = leer_json(EJEMPLOS / "caso_anonimizado_leasing.json")
        inicial = planificar_finanzas(caso)["analisis_exposicion"]
        ajuste = planificar_finanzas({**caso, "eliminar_pagos_ids": [2]})["analisis_exposicion"]
        self.assertEqual(inicial["porcentaje_expuesto_antes_entrega"], 80.26)
        self.assertEqual(ajuste["porcentaje_expuesto_antes_entrega"], 67.20)
        for informe in (inicial, ajuste):
            self.assertEqual(informe["porcentaje_expuesto_antes_dominio"], 100)
            self.assertTrue(informe["conciliacion_exacta_precio"])

    def test_c02_contrato_identico_sin_cambios_materiales(self):
        r = auditar_y_comparar_contratos(PROMESA, PROMESA)
        self.assertEqual(r["total_cambios_materiales"], 0)

    def test_c03_oferta_sin_saldos_privados(self):
        r = validar_privacidad_mensaje("Ofrecemos $500.000.000 contra escritura y entrega.")
        self.assertEqual(r["total_fugas_detectadas"], 0)

    def test_c04_pago_con_registro_y_entrega(self):
        r = evaluar_exposicion(operacion([pago_final(500_000_000)]))
        self.assertEqual(r["porcentaje_expuesto_antes_dominio"], 0)
        self.assertEqual(r["semaforo_por_eje"]["financiero_exposicion"], "🟢 Bajo")


class Integracion(unittest.TestCase):
    def setUp(self):
        self.compradores = [
            {"nombre": "Ana Ejemplo", "porcentaje": 60},
            {"nombre": "Luis Prueba", "porcentaje": 40},
        ]
        self.cesion = "El banco acepta la cesión a Ana Ejemplo (60 %) y Luis Prueba (40 %)."
        self.saldo = "Expedimos paz y salvo por cancelación total."

    def leasing(self, *textos):
        return auditar_certificados_leasing({
            "compradores": self.compradores,
            "certificados": [{"nombre": f"Carta {i}", "texto": t} for i, t in enumerate(textos)],
        })

    def test_aceptacion_con_cobertura_completa(self):
        r = self.leasing(self.cesion, self.saldo)
        self.assertTrue(r["aceptacion_cubre_todos_compradores"])
        self.assertEqual(r["semaforo_riesgo_leasing"], "🟢 Bajo")
        self.assertEqual(r["evaluacion_documentos"][0]["evidencias"][0]["cita"], self.cesion)

    def test_solicitud_y_condiciones_pendientes(self):
        for texto in ("Solicito que se acepte la cesión.", self.cesion[:-1] + " sujeta a estudio.",
                      "La cesión está pendiente de aprobación."):
            with self.subTest(texto=texto):
                r = self.leasing(texto, self.saldo)
                self.assertFalse(r["demuestra_aceptacion_cesion"])
                self.assertEqual(r["estado_cesion"], "pendiente")

    def test_contradicciones_en_ambos_ordenes(self):
        negativa = "Se rechaza la cesión. No hay paz y salvo por cancelación total."
        for textos in [(negativa, self.cesion, self.saldo), (self.cesion, self.saldo, negativa)]:
            r = self.leasing(*textos)
            self.assertEqual(r["estado_cesion"], "contradictorio")
            self.assertEqual(r["estado_cancelacion"], "contradictorio")
            self.assertEqual(r["semaforo_riesgo_leasing"], "🔴 Alto")

    def test_solo_mencionar_ambos_o_porcentajes_distintos_no_basta(self):
        for texto in ("El banco acepta la cesión a ambos compradores.",
                      self.cesion.replace("60 %", "50 %").replace("40 %", "50 %")):
            r = self.leasing(texto, self.saldo)
            self.assertFalse(r["aceptacion_cubre_todos_compradores"])
            self.assertNotEqual(r["semaforo_riesgo_leasing"], "🟢 Bajo")

    def test_folio_incompleto_no_permite_descartar_gravamenes(self):
        folio = (EJEMPLOS / "folio_ctl_anon.txt").read_text(encoding="utf-8")
        for parcial in (folio.replace("*5*", "*6*"), folio.replace("Nro 004", "Nro 002"),
                        folio.split("NRO TOTAL")[0]):
            r = parsear_ctl_snr(parcial)
            self.assertFalse(r["lectura_completa"])
            self.assertTrue(r["alertas"])
            self.assertIsNone(r["hipotecas_vigentes"])
            self.assertIsNone(r["propietarios_actuales"])

    def test_registro_umbrales_configurables_y_garantias(self):
        pagos = [pago_final(300_000_000, False), pago_final(200_000_000)]
        caso = operacion(pagos)
        self.assertEqual(evaluar_exposicion(caso)["semaforo_antes_dominio"], "🟠 Medio-alto")
        caso["umbrales"] = {"exposicion_sin_dominio_alerta_roja_pct": 55}
        self.assertEqual(evaluar_exposicion(caso)["semaforo_antes_dominio"], "🔴 Alto")
        pagos[0]["garantia_independiente_devolucion"] = True
        self.assertEqual(evaluar_exposicion(caso)["semaforo_antes_dominio"], "🟢 Bajo")

    def test_sin_respaldo_juridico_no_hay_verde(self):
        caso = operacion([pago_final(500_000_000)])
        del caso["semaforo_juridico_externo"]
        self.assertEqual(evaluar_exposicion(caso)["recomendacion_independiente"], "Información insuficiente")

    def test_cronograma_original_no_se_corrige_en_silencio(self):
        for importe in (400_000_000, 600_000_000):
            r = planificar_finanzas(operacion([pago_final(importe)]))
            self.assertIsNone(r["cronograma_recalculado"])
            self.assertFalse(r["analisis_exposicion"]["conciliacion_exacta_precio"])
            self.assertTrue(r["alertas_financieras"])

    def test_entradas_invalidas(self):
        for pago in ({"monto_cop": -1}, {"monto_cop": "NaN"}, {"monto_cop": 1, "registro_dominio": "false"}, {}):
            with self.assertRaises(ValueError):
                evaluar_exposicion(operacion([pago]))

    def test_perfil_anterior_y_prioridad_de_valores_actuales(self):
        perfil = {
            "fuentes_recursos_ejemplo": [{"monto_bruto_cop": 510_000_000}],
            "criterios_riesgo_configurables": {"reserva_minima_post_cierre_cop": 20_000_000},
            "compradores": [{"nombre": "Ana Ejemplo", "porcentaje_participacion": 100}],
            "precio_inmueble_cop": 500_000_000,
        }
        anterior = planificar_finanzas(perfil)["escenarios"]["base"]
        self.assertFalse(anterior["cumple_reserva_minima"])
        self.assertEqual(anterior["liquidez_restante_post_cierre_cop"], 10_000_000)
        self.assertEqual(validar_consistencia_documental(perfil)["total_hallazgos"], 0)
        self.assertNotIn("porcentaje", perfil["compradores"][0])
        actual = planificar_finanzas({**perfil, "fuentes_recursos": []})
        self.assertEqual(actual["capital_disponible_neto_base_cop"], 0)

    def test_formatos_de_cop_y_tasas(self):
        for importe in ("COP 411.598.589,73", "$411,598,589.73", "411 598 589,73 COP"):
            self.assertEqual(a_decimal(importe), Decimal("411598589.73"))
        self.assertEqual(a_decimal("500.000"), 500000)
        self.assertEqual(a_decimal("3.125", moneda=False), Decimal("3.125"))

    def test_reserva_normalizada_y_reporte_sin_fragmentos_sensibles(self):
        for importe in ("750 millones", "750000000", "750.000.000 COP", "$ 750 000 000"):
            r = validar_privacidad_mensaje(f"El monto es {importe}.", ["$750.000.000"])
            self.assertFalse(r["aprobado_para_enviar_a_contraparte"])
            self.assertNotIn("750", json.dumps(r))

    def test_adicion_numerada_y_texto_de_ambas_versiones(self):
        anterior = "1. Objeto del contrato\n2. Precio $10.000.000"
        nuevo = anterior.replace("10.000", "11.000") + "\n13. Arras de retractación"
        r = auditar_y_comparar_contratos(anterior, nuevo)
        self.assertEqual(r["total_cambios_materiales"], 2)
        d1, d2 = r["diferencias_textuales"]
        self.assertIn("$10.000.000", d1["texto_anterior"])
        self.assertIn("$11.000.000", d1["texto_actual"])
        self.assertEqual(d2["accion"], "Adición")

    def test_cambio_sin_clasificar_no_se_oculta(self):
        r = auditar_y_comparar_contratos("PRIMERA: Con jardín", "PRIMERA: Sin jardín")
        self.assertEqual(r["total_pendientes_clasificacion"], 1)
        self.assertEqual(r["total_errores_formales_y_blancos"], 0)

    def test_expediente_parcial_respeta_hoja_de_terminos(self):
        with tempfile.TemporaryDirectory() as carpeta:
            raiz = Path(carpeta)
            hoja = raiz / "06. Promesas y contratos" / "00-hoja-terminos-comerciales.md"
            hoja.parent.mkdir()
            hoja.write_text("Nota del comprador", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                iniciar_expediente_propiedad(raiz, "Prueba")
            self.assertEqual(hoja.read_text(encoding="utf-8"), "Nota del comprador")
            self.assertFalse((raiz / "00. Resumen ejecutivo" / "lista-chequeo.csv").exists())

    def test_r17_carta_bancaria_con_si_afirmativo_y_radicado_no_es_pendiente(self):
        r = auditar_certificados_leasing({
            "modalidad": "leasing",
            "compradores": [{"nombre": "Ana Pérez", "porcentaje": 100}],
            "certificados": [
                {
                    "nombre": "Aceptación banco",
                    "texto": (
                        "El banco sí acepta expresamente la cesión de la opción de adquisición "
                        "del contrato radicado bajo el No. 900100200300 a favor de Ana Pérez. "
                        "La presente certificación se expide a solicitud de la interesada."
                    ),
                },
                {
                    "nombre": "Paz y salvo",
                    "texto": (
                        "Se expide paz y salvo por cancelación total del contrato radicado "
                        "bajo el No. 900100200300."
                    ),
                },
            ],
        })
        self.assertEqual(r["estado_cesion"], "aceptado")
        self.assertEqual(r["estado_cancelacion"], "aceptado")
        self.assertEqual(r["semaforo_riesgo_leasing"], "🟢 Bajo")

        r_cond = auditar_certificados_leasing({
            "modalidad": "leasing",
            "compradores": [{"nombre": "Ana Pérez", "porcentaje": 100}],
            "certificados": [
                {
                    "nombre": "Condicional",
                    "texto": "El banco acepta la cesión si se aporta documentación adicional a favor de Ana Pérez.",
                },
            ],
        })
        self.assertEqual(r_cond["estado_cesion"], "pendiente")

    def test_r18_entrega_material_con_administracion_y_servicios(self):
        v1 = (
            "CUARTA: ENTREGA MATERIAL DEL INMUEBLE: Se hará entrega real y material el día de "
            "la firma de la escritura pública, libre de deudas de administración y servicios públicos."
        )
        v2 = (
            "CUARTA: ENTREGA MATERIAL DEL INMUEBLE: Se hará entrega real y material simultáneamente "
            "con el segundo desembolso, previa obtención del paz y salvo, libre de deudas de administración y servicios públicos."
        )
        r = auditar_y_comparar_contratos(v1, v2)
        hallazgo_entrega = [h for h in r["hallazgos"] if h["tipo"] == "Cambio material"][0]
        self.assertIn("Entrega material", hallazgo_entrega["clausula"])
        self.assertIn("contra_firma_de_escritura_publica", hallazgo_entrega["hallazgo"])
        self.assertIn("contra_segundo_desembolso_y_paz_y_salvo", hallazgo_entrega["hallazgo"])

    def test_r19_listas_numeradas_internas_no_parten_clausula_ordinal(self):
        texto = (
            "PRIMERA: OBJETO: Venta de inmueble.\n"
            "TERCERA: PRECIO Y FORMA DE PAGO: Se pagará así:\n"
            "1. Primer pago de $100.000.000.\n"
            "2. Segundo pago de $200.000.000.\n"
            "CUARTA: ENTREGA: Al firmar escritura."
        )
        bloques = segmentar_contrato(texto)
        self.assertEqual(list(bloques.keys()), ["COMPARECENCIA", "PRIMERA", "TERCERA", "CUARTA"])
        self.assertIn("1. Primer pago", bloques["TERCERA"]["texto"])
        self.assertIn("2. Segundo pago", bloques["TERCERA"]["texto"])

    def test_r20_apostrofe_colombiano_de_millones(self):
        self.assertEqual(a_decimal("$600'000.000"), Decimal("600000000"))
        self.assertEqual(a_decimal("$612’500.000,50"), Decimal("612500000.50"))
        self.assertEqual(a_decimal("$12'500.000"), Decimal("12500000"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
