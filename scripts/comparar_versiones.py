#!/usr/bin/env python3
"""
Comparador de versiones de Promesas de Compraventa (cambios materiales vs. errores de escritura)
y comparador de rondas de negociación / contraofertas (Módulos 8 y 9).
Sin dependencias externas (Python 3.10+ estándar).
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import unicodedata
from decimal import Decimal
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from calcular_exposicion import a_decimal, evaluar_exposicion, formatear_cop, formatear_pct
from validar_consistencia import extraer_texto_local

ERRORES_ORTOGRAFICOS_CONOCIDOS = [
    (r"\bcaada\b", "Error tipográfico en estado civil ('caada').", "Corregir por 'casada' y verificar soporte vigente de estado civil."),
    (r"[A-Za-zÁÉÍÓÚáéíóúñÑ]+_(?=\s|,|\.)", "Guion bajo residual pegado a palabra.", "Eliminar el carácter '_' residual."),
    (r",\s*,", "Doble coma consecutiva (', ,').", "Dejar una sola coma y revisar puntuación."),
    (r"(?:(?<=\by\s)|(?<=,\s)|(?<=\s))\.\s+[0-9]{1,3}\.[0-9]{3}\.[0-9]{3}", "Punto suelto antes de número de documento.", "Eliminar el punto suelto previo al número."),
    (r"_{4,}", "Espacio en blanco sin diligenciar ('____').", "Completar el dato verificado antes de firmar; no dejar espacios en blanco."),
]


def _normalizar_titulo_clausula(titulo: str) -> str:
    t = titulo.upper()
    reemplazos = str.maketrans("ÁÉÍÓÚ", "AEIOU")
    return t.translate(reemplazos).strip()


def segmentar_contrato(texto: str) -> Dict[str, Dict[str, Any]]:
    """Divide una promesa de compraventa en bloques por cláusula conservando el número de página estimado."""
    pagina_actual = 1
    bloques: Dict[str, Dict[str, Any]] = {}
    clausula_actual = "COMPARECENCIA"
    bloques[clausula_actual] = {"pagina": 1, "lineas": []}

    ordinal = r"(?:PRIMERA|SEGUNDA|TERCERA|CUARTA|QUINTA|SEXTA|S[ÉE]PTIMA|OCTAVA|NOVENA)"
    ordinal_completo = rf"(?:{ordinal}|(?:D[ÉE]CIMA|VIG[ÉE]SIMA|TRIG[ÉE]SIMA)(?:\s*{ordinal})?|UND[ÉE]CIMA|DUOD[ÉE]CIMA)"
    usa_ordinales = bool(
        re.search(rf"^\s*[#* ]*(?:CL[ÁA]USULA\s+)?{ordinal_completo}\s*(?:[:.)–—-])", texto, re.I | re.M)
    )
    if usa_ordinales:
        # En contratos con cláusulas ordinales, solo 'CLÁUSULA N' o nuevos ordinales abren cláusula
        # para no partir listas numeradas internas (1., 2., 3.) dentro de una cláusula.
        patron_clausula = re.compile(
            rf"^(?:(?:CL[ÁA]USULA\s+)?({ordinal_completo})|CL[ÁA]USULA\s+(\d{{1,3}}|[IVX]+))\s*(?:[:.)–—-](?!\d))",
            re.I,
        )
    else:
        patron_clausula = re.compile(
            rf"^(?:CL[ÁA]USULA\s+)?({ordinal_completo}|\d{{1,3}}|[IVX]+)\s*(?:[:.)–—-](?!\d))",
            re.I,
        )
    patron_pagina = re.compile(r"^\[PAGINA\s+([0-9]+)\]$|^\s*([0-9]{1,2})\s*$")

    for linea in texto.splitlines():
        ls = linea.strip()
        mp = patron_pagina.match(ls)
        if mp:
            num = mp.group(1) or mp.group(2)
            if num:
                pagina_actual = int(num)
            continue

        if ls.upper().startswith("PROMITENTE VENDEDOR") or ls.upper().startswith("PROMITENTES COMPRADORES"):
            if clausula_actual != "FIRMAS":
                clausula_actual = "FIRMAS"
                bloques.setdefault(clausula_actual, {"pagina": pagina_actual, "lineas": []})

        mc = patron_clausula.match(ls.lstrip("#* "))
        if mc:
            titulo_match = next((g for g in mc.groups() if g), "")
            clausula_actual = _normalizar_titulo_clausula(titulo_match)
            base = clausula_actual
            repeticion = 1
            while clausula_actual in bloques:
                repeticion += 1
                clausula_actual = f"{base} ({repeticion})"
            bloques[clausula_actual] = {"pagina": pagina_actual, "lineas": []}

        bloques[clausula_actual]["lineas"].append((pagina_actual, linea))

    for k, v in bloques.items():
        v["texto"] = "\n".join(l for _, l in v["lineas"]).strip()
    return bloques


def _clasificar_entrega(texto_clausula: str) -> str:
    t = texto_clausula.lower()
    if "simultáneamente con el segundo desembolso" in t or "previa obtención del paz y salvo" in t or "sin que deba esperarse al otorgamiento de la escritura" in t:
        return "contra_segundo_desembolso_y_paz_y_salvo"
    if "suscribirá la escritura pública" in t or "firma de la escritura" in t or "otorgamiento de la escritura" in t:
        return "contra_firma_de_escritura_publica"
    if "firma de la presente promesa" in t or "primer desembolso" in t:
        return "contra_firma_de_promesa_o_primer_pago"
    return "otro_o_no_determinado"


def _sin_tildes(texto: str) -> str:
    return "".join(
        c for c in unicodedata.normalize("NFD", texto) if unicodedata.category(c) != "Mn"
    )


def _extraer_apellidos_firmas_vs_comparecencia(bloques: Dict[str, Dict[str, Any]]) -> List[Tuple[int, str, str]]:
    """Detecta nombres de compradores/vendedores escritos distinto en comparecencia vs. bloque de firmas."""
    comp = bloques.get("COMPARECENCIA", {}).get("texto", "")
    firmas_info = bloques.get("FIRMAS", {})
    firmas = firmas_info.get("texto", "")
    pag_firmas = firmas_info.get("pagina", 1)
    inconsistencias: List[Tuple[int, str, str]] = []
    if not comp or not firmas:
        return inconsistencias

    ignorar = {
        "PROMITENTE", "PROMITENTES", "VENDEDORA", "VENDEDOR", "COMPRADORES", "COMPRADOR",
        "DIRECCION", "CORREO", "MEDELLIN", "ENVIGADO", "ANTIOQUIA", "EDIFICIO", "CARRERA",
        "CALLE", "CONTRATO", "PROMESA", "COMPRAVENTA", "LOCATARIA", "BANCO",
    }
    mapa_comp: Dict[str, str] = {}
    for tok in re.findall(r"\b[A-ZÁÉÍÓÚÑ]{4,}\b", comp):
        norm = _sin_tildes(tok)
        if norm not in ignorar:
            mapa_comp[norm] = tok

    for linea_pag, linea in firmas_info.get("lineas", []):
        palabras = re.findall(r"\b[A-ZÁÉÍÓÚÑ]{4,}\b", linea)
        for pal in palabras:
            pal_norm = _sin_tildes(pal)
            if pal_norm in ignorar:
                continue
            if pal_norm not in mapa_comp:
                similares = difflib.get_close_matches(pal_norm, list(mapa_comp.keys()), n=1, cutoff=0.72)
                if similares:
                    inconsistencias.append((linea_pag or pag_firmas, pal, mapa_comp[similares[0]]))
    return inconsistencias


def auditar_y_comparar_contratos(texto_v1: str, texto_v2: str) -> Dict[str, Any]:
    """
    Compara dos versiones de una promesa de compraventa e identifica:
    1) Cambios materiales (entrega material, pagos, retención de registro, corte de gastos, plazos, saneamiento).
    2) Errores formales/de escritura y espacios en blanco en la versión vigente (v2) y los corregidos desde v1.
    Retorna la tabla exigida: Página | Cláusula | Texto actual | Hallazgo | Tipo | Riesgo | Corrección sugerida | Pregunta para la abogada.
    """
    b1 = segmentar_contrato(texto_v1)
    b2 = segmentar_contrato(texto_v2)

    hallazgos: List[Dict[str, Any]] = []
    cambios_materiales_resumen: List[str] = []

    # Comparar el conjunto completo antes de aplicar las reglas de contenido.
    diferencias = []
    for clave in dict.fromkeys([*b1, *b2]):
        origen, destino = b1.get(clave, {}), b2.get(clave, {})
        anterior, actual = origen.get("texto", ""), destino.get("texto", "")
        if anterior == actual:
            continue
        accion = "Adición" if not anterior else "Supresión" if not actual else "Modificación"
        diferencia = {
            "clausula": clave, "accion": accion,
            "pagina_anterior": origen.get("pagina"), "pagina_actual": destino.get("pagina"),
            "texto_anterior": anterior, "texto_actual": actual,
        }
        diferencias.append(diferencia)
        if " ".join(anterior.split()) == " ".join(actual.split()):
            diferencia["clasificacion"] = "Solo espacios o saltos de línea"
            continue
        antes = _sin_tildes(anterior.casefold())
        despues = _sin_tildes(actual.casefold())
        contexto = antes + "\n" + despues
        tipo = "Cambio material"
        riesgo = "🟠 Medio-alto"
        asunto = "Contenido contractual"
        detalle = "Revisar el texto anterior y el actual junto con sus anexos."
        accion_sugerida = "Cotejar ambas versiones y confirmar el cambio por escrito antes de firmar."
        pregunta = "¿Qué obligaciones incorpora, elimina o modifica esta redacción?"

        encabezado_entrega = bool(
            re.search(r"entrega\s+(?:real\s+y\s+)?material", (antes.splitlines()[0] if antes else "") + "\n" + (despues.splitlines()[0] if despues else ""))
        )
        fase1, fase2 = _clasificar_entrega(anterior), _clasificar_entrega(actual)
        if encabezado_entrega or (
            re.search(r"\bentrega (?:real y )?material\b", contexto)
            and (fase1 != fase2 or not re.search(r"\b(precio|desembolsos|administracion|servicios|gastos)\b", contexto))
        ):
            asunto = "Entrega material"
            detalle = f"Entrega de '{fase1}' (V1) a '{fase2}' (V2)." if fase1 != fase2 else "Cambió la redacción de la entrega."
            accion_sugerida = "Sincronizar abonos, entrega material y gastos. Verificar el acta y las autorizaciones."
            pregunta = "¿Qué garantía cubre los anticipos si la entrega se aplaza?"
        elif re.search(r"\b(precio|pagos?|desembolsos?|saldo|retencion)\b|\$", contexto):
            asunto = "Precio y pagos"
            detalle = "Verificar montos, fechas, destinatarios, condiciones de giro y suma contra el precio."
            retencion = r"(?:reten\w*|saldo|notificado).{0,150}registro"
            if re.search(retencion, antes, re.S) and not re.search(retencion, despues, re.S):
                detalle = "Ya no se identifica la retención o el saldo vinculado al registro en esta cláusula."
            accion_sugerida = "Conciliar los giros y verificar el respaldo del dinero pagado antes del registro."
            pregunta = "¿Cómo se protege lo pagado si se devuelve la escritura sin registrar?"
        elif re.search(r"\b(arras|penal|penalidad|sancion)\b", contexto):
            asunto = "Arras y penalidades"
            detalle = "Revisar importe, causales de incumplimiento y condiciones de devolución."
        elif re.search(r"\b(matricula|linderos|catastro|coeficiente|area|porcentajes?)\b", contexto):
            asunto = "Identificación y participación"
            detalle = "Cotejar las matrículas, áreas y participaciones con los títulos y los acuerdos."
            riesgo = "🔴 Alto"
        elif re.search(r"\b(administracion|predial|gastos|servicios)\b", contexto):
            asunto = "Gastos y servicios"
            detalle = "Revisar la fecha de corte y quién asume los gastos frente a la entrega efectiva."
        elif re.search(r"\b(saneamiento|gravamenes|devolucion|inadmision)\b", contexto):
            asunto = "Saneamiento y gravámenes"
            detalle = "Revisar excepciones, plazos de subsanación y restitución de recursos."
        elif re.search(r"\b(escritura|notaria|plazo|fecha|garantia)\b|\d", contexto):
            asunto = "Datos, plazos o garantías"
            detalle = "Verificar cada cifra, fecha y condición contra los demás soportes."
        elif anterior and actual:
            tipo = "Pendiente de clasificación"
            riesgo = "⚪ Información insuficiente"

        diferencia["clasificacion"] = tipo
        texto_hallazgo = f"{accion} en {clave}. {detalle}"
        if tipo == "Cambio material":
            cambios_materiales_resumen.append(texto_hallazgo)
        hallazgos.append({
            **diferencia,
            "pagina": destino.get("pagina", origen.get("pagina", 1)),
            "clausula": f"{clave} ({asunto})",
            "hallazgo": texto_hallazgo,
            "tipo": tipo,
            "riesgo": riesgo,
            "correccion_sugerida": accion_sugerida,
            "pregunta_abogada": pregunta,
        })

    # Auditoría de errores formales, ortográficos, espacios en blanco e inconsistencias de nombres en AMBAS versiones (PRUEBA 9)
    for etiqueta_ver, bloques_ver in (("V1", b1), ("V2", b2)):
        for cl_key, info in bloques_ver.items():
            for num_pag, linea in info.get("lineas", []):
                for patron, desc_err, corr in ERRORES_ORTOGRAFICOS_CONOCIDOS:
                    for m in re.finditer(patron, linea):
                        # Reportamos todos los de V2 (vigente) y los errores de escritura relevantes detectados en la comparación V1->V2
                        estado_v = (
                            "Presente en versión actual (V2)"
                            if etiqueta_ver == "V2"
                            else "Detectado en V1 (verificar corrección en V2)"
                        )
                        if etiqueta_ver == "V1" and "____" in m.group(0):
                            continue  # Evitar duplicar blancos ya auditados en V2
                        hallazgos.append(
                            {
                                "pagina": num_pag,
                                "clausula": f"{cl_key} [{etiqueta_ver}]",
                                "texto_actual": linea.strip()[:160],
                                "hallazgo": f"{desc_err} ({estado_v}).",
                                "tipo": "Error de escritura / formal",
                                "riesgo": "🔴 Alto" if ("notaría" in linea.lower() and "____" in linea) else "🟡 Medio",
                                "correccion_sugerida": corr,
                                "pregunta_abogada": (
                                    "¿Qué datos faltan y permiten las condiciones pactadas determinar la época de celebración?"
                                    if "____" in m.group(0)
                                    else "Confirmar corrección literal contra cédula de ciudadanía."
                                ),
                            }
                        )

        for pag_inc, apellido_firma, apellido_comp in _extraer_apellidos_firmas_vs_comparecencia(bloques_ver):
            hallazgos.append(
                {
                    "pagina": pag_inc,
                    "clausula": f"FIRMAS vs. COMPARECENCIA [{etiqueta_ver}]",
                    "texto_actual": apellido_firma,
                    "hallazgo": f"Apellido en bloque de firmas ('{apellido_firma}') difiere de comparecencia ('{apellido_comp}') en {etiqueta_ver}.",
                    "tipo": "Error de escritura / formal",
                    "riesgo": "🟡 Medio",
                    "correccion_sugerida": f"Unificar como '{apellido_comp}' verificando letra por letra contra la cédula.",
                    "pregunta_abogada": "Verificar ortografía exacta de nombres y apellidos de todos los firmantes contra sus cédulas.",
                }
            )

    materiales = [h for h in hallazgos if h["tipo"] == "Cambio material"]
    formales = [h for h in hallazgos if h["tipo"] == "Error de escritura / formal"]
    pendientes = [h for h in hallazgos if h["tipo"] == "Pendiente de clasificación"]

    return {
        "total_hallazgos": len(hallazgos),
        "total_cambios_materiales": len(materiales),
        "total_pendientes_clasificacion": len(pendientes),
        "diferencias_textuales": diferencias,
        "total_errores_formales_y_blancos": len(formales),
        "resumen_cambios_materiales": cambios_materiales_resumen,
        "hallazgos": hallazgos,
    }


def comparar_propuestas_negociacion(datos: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compara una nueva propuesta comercial contra la propuesta anterior y contra los acuerdos
    previamente confirmados (PRUEBA 11). Calcula quién se beneficia, riesgo adicional,
    exposición resultante y contrapropuesta equilibrada.
    """
    anterior = datos["propuesta_anterior"]
    nueva = datos["nueva_propuesta"]
    acuerdos_previos = datos.get("acuerdos_confirmados", {})

    campos_clave = [
        ("precio_inmueble_cop", "Precio del inmueble"),
        ("precio_muebles_cop", "Precio de muebles y enseres"),
        ("hito_primer_pago", "Momento/condición del primer pago"),
        ("pago_intermedio_cop", "Monto del pago intermedio"),
        ("hito_pago_intermedio", "Condición del pago intermedio"),
        ("hito_entrega_material", "Momento de entrega material del inmueble"),
        ("quien_asume_gastos_antes_entrega", "Responsable de administración/gastos antes de la entrega"),
        ("inicio_computo_plazo_escritura", "Evento desde el cual corren los días hábiles para escriturar"),
        ("retencion_registro_cop", "Retención de saldo hasta registro en ORIP"),
    ]

    cambios: List[Dict[str, Any]] = []
    acuerdos_vulnerados: List[Dict[str, Any]] = []

    for clave, etiqueta in campos_clave:
        v_ant = anterior.get(clave)
        v_nue = nueva.get(clave)
        if v_ant != v_nue and (v_ant is not None or v_nue is not None):
            beneficia = "Por evaluar"
            riesgo_adicional = "Cambio de término comercial."
            if clave == "hito_entrega_material" and "escritura" in str(v_nue).lower() and "escritura" not in str(v_ant).lower():
                beneficia = "Vendedor"
                riesgo_adicional = "El comprador posterga recibir la tenencia material mientras mantiene recursos adelantados."
            elif clave == "quien_asume_gastos_antes_entrega" and str(v_nue).lower() not in ("vendedor", "100% vendedor"):
                beneficia = "Vendedor"
                riesgo_adicional = "Traslada costos de administración/tenencia al comprador sobre un inmueble que aún usa el vendedor."
            elif clave == "hito_primer_pago" and "firma" in str(v_nue).lower():
                beneficia = "Vendedor"
                riesgo_adicional = "Elimina el margen operativo de retiro de fondos y exige girar antes de acreditar aceptación bancaria."
            elif clave == "pago_intermedio_cop" and a_decimal(v_nue or 0) < a_decimal(v_ant or 0):
                beneficia = "Comprador"
                riesgo_adicional = "Reduce exposición previa a la escritura."

            estaba_acordado = clave in acuerdos_previos and acuerdos_previos[clave] == v_ant
            item = {
                "campo": clave,
                "etiqueta": etiqueta,
                "valor_anterior": v_ant,
                "valor_nuevo": v_nue,
                "modifica_acuerdo_previo_confirmado": estaba_acordado,
                "a_quien_beneficia": beneficia,
                "riesgo_adicional": riesgo_adicional,
            }
            cambios.append(item)
            if estaba_acordado:
                acuerdos_vulnerados.append(item)

    exp_ant = evaluar_exposicion(anterior) if anterior.get("desembolsos") else None
    exp_nue = evaluar_exposicion(nueva) if nueva.get("desembolsos") else None

    pago_intermedio = a_decimal(nueva.get("pago_intermedio_cop", 0))
    saldo_escritura = a_decimal(nueva.get("saldo_escritura_cop", 0))
    entrega_en_escritura = "escritura" in str(nueva.get("hito_entrega_material", "")).lower()

    if entrega_en_escritura and pago_intermedio > Decimal("0"):
        saldo_consolidado = pago_intermedio + saldo_escritura
        contrapropuesta = (
            f"Aceptar que la entrega material ocurra en la firma de la escritura pública (sin urgencia para los compradores), "
            f"pero manteniendo simetría: (1) liquidar el leasing con aval previo escrito del banco, "
            f"(2) trasladar el abono intermedio de {formatear_cop(pago_intermedio)} a la firma de la escritura "
            f"(pagando un único saldo de {formatear_cop(saldo_consolidado)} contra escritura y entrega simultáneas), y "
            f"(3) que el vendedor asuma el 100 % de administración, predial y servicios hasta la entrega real."
        )
        que_negociar = "Flexibilidad total en plazos de entrega y trámite bancario a cambio de no descalzar desembolsos frente a la entrega y gastos."
    else:
        contrapropuesta = "Exigir hoja de términos cerrada donde cada desembolso coincida con un hito jurídico verificable y gastos desde entrega."
        que_negociar = "Confirmación escrita de todos los puntos esenciales antes de redactar nuevo borrador contractual."

    return {
        "total_cambios_detectados": len(cambios),
        "modifica_condicion_previamente_acordada": len(acuerdos_vulnerados) > 0,
        "total_acuerdos_previos_modificados": len(acuerdos_vulnerados),
        "acuerdos_previos_modificados": acuerdos_vulnerados,
        "detalle_cambios": cambios,
        "exposicion_anterior": (
            {
                "antes_entrega_fmt": exp_ant["capital_expuesto_antes_entrega_fmt"],
                "pct_antes_entrega_fmt": exp_ant["porcentaje_expuesto_antes_entrega_fmt"],
                "semaforo": exp_ant["semaforo_global_sin_compensacion"],
            }
            if exp_ant
            else None
        ),
        "exposicion_nueva": (
            {
                "antes_entrega_fmt": exp_nue["capital_expuesto_antes_entrega_fmt"],
                "pct_antes_entrega_fmt": exp_nue["porcentaje_expuesto_antes_entrega_fmt"],
                "semaforo": exp_nue["semaforo_global_sin_compensacion"],
            }
            if exp_nue
            else None
        ),
        "que_podria_negociarse_a_cambio": que_negociar,
        "contrapropuesta_equilibrada": contrapropuesta,
    }


def _reconfigure_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        reconf = getattr(stream, "reconfigure", None)
        if callable(reconf):
            try:
                reconf(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def main() -> int:
    _reconfigure_stdio()
    parser = argparse.ArgumentParser(
        description="Compara dos versiones de promesa de compraventa o dos propuestas de negociación."
    )
    parser.add_argument(
        "--modo",
        default="contrato",
        choices=["contrato", "negociacion"],
        help="Modo 'contrato' (compara V1 vs V2) o 'negociacion' (compara ofertas en JSON).",
    )
    parser.add_argument("--v1", help="Ruta a la versión 1 del contrato (PDF, DOCX, TXT, MD).")
    parser.add_argument("--v2", help="Ruta a la versión 2 del contrato (PDF, DOCX, TXT, MD).")
    parser.add_argument("--entrada", help="Archivo JSON para --modo negociacion.")
    parser.add_argument("--json", action="store_true", help="Imprime salida completa en JSON.")
    args = parser.parse_args()

    if args.modo == "contrato":
        if not args.v1 or not args.v2:
            parser.error("En --modo contrato debe indicar --v1 <archivo> y --v2 <archivo>.")
        res = auditar_y_comparar_contratos(extraer_texto_local(args.v1), extraer_texto_local(args.v2))
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(
                f"Hallazgos totales: {res['total_hallazgos']} "
                f"(Cambios materiales: {res['total_cambios_materiales']} | "
                f"Errores formales/blancos: {res['total_errores_formales_y_blancos']} | "
                f"Por clasificar: {res['total_pendientes_clasificacion']})\n"
            )
            print("Página | Cláusula | Texto anterior | Texto actual | Hallazgo | Tipo | Riesgo | Corrección sugerida | Pregunta para la abogada")
            print("--- | --- | --- | --- | --- | --- | --- | --- | ---")
            for h in res["hallazgos"]:
                print(
                    f"{h['pagina']} | {h['clausula']} | {h.get('texto_anterior', '')} | {h['texto_actual']} | {h['hallazgo']} | "
                    f"{h['tipo']} | {h['riesgo']} | {h['correccion_sugerida']} | {h['pregunta_abogada']}"
                )
        return 0

    if not args.entrada:
        parser.error("En --modo negociacion debe indicar --entrada <propuestas.json>.")
    datos = json.loads(Path(args.entrada).read_text(encoding="utf-8"))
    res = comparar_propuestas_negociacion(datos)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Cambios detectados: {res['total_cambios_detectados']}")
        print(f"¿Modifica condición previamente acordada?: {'SÍ' if res['modifica_condicion_previamente_acordada'] else 'NO'}")
        for c in res["detalle_cambios"]:
            marca = " [MODIFICA ACUERDO PREVIO]" if c["modifica_acuerdo_previo_confirmado"] else ""
            print(f"  - {c['etiqueta']}: '{c['valor_anterior']}' -> '{c['valor_nuevo']}' (Beneficia: {c['a_quien_beneficia']}){marca}")
        print(f"\nContrapropuesta equilibrada:\n  {res['contrapropuesta_equilibrada']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
