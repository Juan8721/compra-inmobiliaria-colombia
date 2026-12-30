#!/usr/bin/env python3
"""
Planeación financiera, estructuración y recálculo de desembolsos, validación de fuentes
(FPV/AFC/Cesantías vs. mobiliario autónomo), costo de oportunidad y escenarios (Módulo 6).
Sin dependencias externas (Python 3.10+ estándar).
"""

from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List, Optional

from calcular_exposicion import (
    a_decimal, calcular_porcentaje, evaluar_exposicion, formatear_cop, formatear_pct, normalizar_perfil,
)


def reestructurar_desembolsos(
    precio_inmueble: Any,
    precio_muebles: Any,
    pagos: List[Dict[str, Any]],
    eliminar_ids: Optional[List[Any]] = None,
    id_pago_destino_saldo: Optional[Any] = None,
) -> Dict[str, Any]:
    """
    Recalcula un cronograma de pagos manteniendo constante el precio total (inmueble + muebles).
    Si se elimina uno o más pagos intermedios (ej. trasladar $80.000.000 al pago de escritura),
    suma automáticamente ese valor al pago destino (por defecto el pago de firma de escritura o el último pago).
    """
    p_inm = a_decimal(precio_inmueble)
    p_mue = a_decimal(precio_muebles)
    total = p_inm + p_mue

    eliminar_set = {str(x) for x in (eliminar_ids or [])}
    pagos_activos: List[Dict[str, Any]] = []
    monto_trasladado = Decimal("0")

    for idx, p in enumerate(pagos, start=1):
        pid = str(p.get("id", idx))
        copia = dict(p)
        copia["id"] = p.get("id", idx)
        copia["monto_cop"] = a_decimal(p.get("monto_cop", 0))
        if pid in eliminar_set:
            monto_trasladado += copia["monto_cop"]
        else:
            pagos_activos.append(copia)

    if not pagos_activos:
        raise ValueError("No pueden eliminarse todos los desembolsos del cronograma.")

    # Determinar el pago que absorbe el saldo trasladado o el ajuste frente al total
    idx_destino: Optional[int] = None
    if id_pago_destino_saldo is not None:
        for i, p in enumerate(pagos_activos):
            if str(p["id"]) == str(id_pago_destino_saldo):
                idx_destino = i
                break
    if idx_destino is None:
        for i, p in enumerate(pagos_activos):
            if p.get("es_saldo_ajustable") or p.get("firma_escritura"):
                idx_destino = i
                break
    if idx_destino is None:
        idx_destino = len(pagos_activos) - 1

    monto_anterior_destino = pagos_activos[idx_destino]["monto_cop"]
    suma_otros = sum((p["monto_cop"] for i, p in enumerate(pagos_activos) if i != idx_destino), Decimal("0"))
    nuevo_saldo_destino = total - suma_otros
    if nuevo_saldo_destino < Decimal("0"):
        raise ValueError("Los pagos previos superan el precio total del negocio.")

    pagos_activos[idx_destino]["monto_anterior_cop"] = float(monto_anterior_destino)
    pagos_activos[idx_destino]["monto_cop"] = nuevo_saldo_destino

    salida_pagos: List[Dict[str, Any]] = []
    acum = Decimal("0")
    for p in pagos_activos:
        m = p["monto_cop"]
        acum += m
        item = dict(p)
        item["monto_cop"] = float(m)
        item["monto_fmt"] = formatear_cop(m)
        item["porcentaje_del_total"] = float(calcular_porcentaje(m, total))
        item["porcentaje_del_total_fmt"] = formatear_pct(calcular_porcentaje(m, total))
        item["acumulado_cop"] = float(acum)
        item["acumulado_fmt"] = formatear_cop(acum)
        salida_pagos.append(item)

    return {
        "precio_inmueble_cop": float(p_inm),
        "precio_inmueble_fmt": formatear_cop(p_inm),
        "precio_muebles_cop": float(p_mue),
        "precio_muebles_fmt": formatear_cop(p_mue),
        "precio_total_cop": float(total),
        "precio_total_fmt": formatear_cop(total),
        "pagos_eliminados_ids": list(eliminar_set),
        "monto_trasladado_cop": float(monto_trasladado),
        "monto_trasladado_fmt": formatear_cop(monto_trasladado),
        "id_pago_ajustado": pagos_activos[idx_destino]["id"],
        "saldo_anterior_pago_ajustado_cop": float(monto_anterior_destino),
        "saldo_anterior_pago_ajustado_fmt": formatear_cop(monto_anterior_destino),
        "nuevo_saldo_pago_ajustado_cop": float(nuevo_saldo_destino),
        "nuevo_saldo_pago_ajustado_fmt": formatear_cop(nuevo_saldo_destino),
        "desembolsos": salida_pagos,
    }


def calcular_costo_oportunidad(capital_adelantado: Any, tasa_ea_pct: Any, dias_espera: int) -> Decimal:
    """Rendimiento dejado de percibir por adelantar capital antes de recibir el inmueble."""
    cap = a_decimal(capital_adelantado)
    tasa = float(a_decimal(tasa_ea_pct, moneda=False)) / 100.0
    if cap <= 0 or tasa <= 0 or dias_espera <= 0:
        return Decimal("0")
    factor = ((1.0 + tasa) ** (dias_espera / 365.0)) - 1.0
    return (cap * Decimal(str(factor))).quantize(Decimal("1"), rounding=ROUND_HALF_UP)


def planificar_finanzas(datos: Dict[str, Any]) -> Dict[str, Any]:
    """
    Ejecuta la planeación financiera completa del comprador:
    - Liquidez neta disponible vs. patrimonio bruto.
    - Validación de mobiliario frente a recursos de libre destinación.
    - Costos de adquisición, costo total del negocio y reserva restante.
    - Escenarios Favorable, Base y Conservador (con retrasos y fricciones).
    """
    datos = normalizar_perfil(datos)
    precio_muebles = a_decimal(datos.get("precio_muebles_cop", 0))
    precio_inmueble = (a_decimal(datos["precio_inmueble_cop"]) if "precio_inmueble_cop" in datos
                       else a_decimal(datos.get("precio_total_cop", 0)) - precio_muebles)
    precio_total = precio_inmueble + precio_muebles
    if min(precio_inmueble, precio_muebles) < 0 or a_decimal(datos.get("precio_total_cop", precio_total)) != precio_total:
        raise ValueError("Los precios del inmueble y los muebles deben conciliar con el precio total.")

    # 1. Fuentes de recursos
    fuentes = datos.get("fuentes_recursos", [])
    bruto_total = Decimal("0")
    neto_base_total = Decimal("0")
    neto_estres_total = Decimal("0")
    neto_libre_destinacion = Decimal("0")
    alertas_financieras: List[str] = []
    max_dias_disponibilidad = 0
    requiere_promesa_para_algun_fondo = False

    detalle_fuentes: List[Dict[str, Any]] = []
    for f in fuentes:
        bruto = a_decimal(f.get("monto_bruto_cop", 0))
        ret_base = a_decimal(f.get("retencion_estimada_pct", 0), moneda=False) / Decimal("100")
        ret_estres = a_decimal(
            f.get("retencion_contingente_estres_pct", f.get("retencion_estimada_pct", 0)), moneda=False
        ) / Decimal("100")
        gmf = Decimal("0.004") if f.get("gmf_4x1000_aplicable", False) else Decimal("0")

        neto_base = (bruto * (Decimal("1") - ret_base - gmf)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)
        neto_estres = (bruto * (Decimal("1") - ret_estres - gmf)).quantize(Decimal("1"), rounding=ROUND_HALF_UP)

        libre = bool(f.get("aplica_para_muebles", f.get("libre_destinacion", True)))
        if libre:
            neto_libre_destinacion += neto_base

        dias_disp = int(f.get("dias_habiles_disponibilidad", 0))
        max_dias_disponibilidad = max(max_dias_disponibilidad, dias_disp)
        if f.get("requiere_promesa_firmada", False):
            requiere_promesa_para_algun_fondo = True

        bruto_total += bruto
        neto_base_total += neto_base
        neto_estres_total += neto_estres

        detalle_fuentes.append(
            {
                "id": f.get("id", "fuente"),
                "titular": f.get("titular", "compradores"),
                "tipo": f.get("tipo", "ahorros"),
                "monto_bruto_fmt": formatear_cop(bruto),
                "monto_neto_base_cop": float(neto_base),
                "monto_neto_base_fmt": formatear_cop(neto_base),
                "monto_neto_conservador_cop": float(neto_estres),
                "monto_neto_conservador_fmt": formatear_cop(neto_estres),
                "aplica_para_muebles": libre,
                "dias_habiles_disponibilidad": dias_disp,
            }
        )

    if precio_muebles > Decimal("0") and fuentes and neto_libre_destinacion < precio_muebles:
        alertas_financieras.append(
            f"🔴 Riesgo tributario/operativo: el mobiliario ({formatear_cop(precio_muebles)}) supera los recursos "
            f"de libre destinación ({formatear_cop(neto_libre_destinacion)}). No pueden usarse cesantías ni AFC/FPV "
            "con beneficio de vivienda para pagar muebles."
        )

    if requiere_promesa_para_algun_fondo and datos.get("primer_pago_mismo_dia_promesa", False):
        alertas_financieras.append(
            f"🟠 Riesgo de mora operativa: al menos un fondo exige promesa firmada para radicar retiro "
            f"(hasta {max_dias_disponibilidad} días hábiles), pero se proyecta pagar el mismo día de la firma."
        )

    # 2. Costos de adquisición (editables; nunca inventados silenciosamente)
    costos_in = datos.get("costos_adquisicion", {})
    notaria = a_decimal(costos_in.get("notariales_comprador_cop", 0))
    rentas = a_decimal(costos_in.get("rentas_departamentales_comprador_cop", 0))
    registro = a_decimal(costos_in.get("derechos_registro_orip_cop", 0))
    honorarios = a_decimal(costos_in.get("honorarios_juridicos_cop", 0))
    avaluo_inspeccion = a_decimal(costos_in.get("avaluo_e_inspeccion_cop", 0))
    bancarios_otros = a_decimal(costos_in.get("comisiones_cheques_otros_cop", 0))
    remodelaciones = a_decimal(costos_in.get("remodelaciones_iniciales_cop", 0))

    costos_cierre_base = notaria + rentas + registro + honorarios + avaluo_inspeccion + bancarios_otros
    costo_total_negocio_base = precio_total + costos_cierre_base + remodelaciones

    # 3. Recálculo opcional de cronograma y exposición
    eliminar_ids = datos.get("eliminar_pagos_ids", [])
    pagos_base = datos.get("desembolsos", [])
    cronograma = None
    exposicion = None
    if pagos_base:
        exposicion = evaluar_exposicion(datos)
        if not exposicion["conciliacion_exacta_precio"]:
            alertas_financieras.append(
                "🔴 El cronograma original no coincide con el precio. Corrija la diferencia antes de redistribuir pagos."
            )
    if exposicion and exposicion["conciliacion_exacta_precio"]:
        cronograma = reestructurar_desembolsos(
            precio_inmueble=precio_inmueble,
            precio_muebles=precio_muebles,
            pagos=pagos_base,
            eliminar_ids=eliminar_ids,
            id_pago_destino_saldo=datos.get("id_pago_destino_saldo"),
        )
        exposicion = evaluar_exposicion(
            {
                **datos,
                "precio_inmueble_cop": precio_inmueble,
                "precio_muebles_cop": precio_muebles,
                "precio_total_cop": precio_total,
                "desembolsos": cronograma["desembolsos"],
            }
        )

    cap_adelantado = (
        a_decimal(exposicion["capital_expuesto_antes_entrega_cop"])
        if exposicion
        else a_decimal(datos.get("capital_adelantado_sin_entrega_cop", 0))
    )
    tasa_op = a_decimal(datos.get("tasa_costo_oportunidad_ea_pct", "9.5"), moneda=False)
    dias_espera_base = int(datos.get("dias_espera_entrega_base", 65))

    costo_op_favorable = calcular_costo_oportunidad(cap_adelantado, tasa_op, max(0, dias_espera_base - 20))
    costo_op_base = calcular_costo_oportunidad(cap_adelantado, tasa_op, dias_espera_base)
    costo_op_conservador = calcular_costo_oportunidad(cap_adelantado, tasa_op, dias_espera_base + 45)

    sobrecosto_conservador = a_decimal(datos.get("imprevistos_escenario_conservador_cop", costos_cierre_base * Decimal("0.20")))
    ahorro_favorable = a_decimal(datos.get("ahorro_escenario_favorable_cop", costos_cierre_base * Decimal("0.05")))

    reserva_minima = a_decimal(datos.get("reserva_minima_post_cierre_cop", 0))

    def _armar_escenario(nombre: str, liquidez_neta: Decimal, costo_total: Decimal, costo_op: Decimal, dias_esp: int) -> Dict[str, Any]:
        liquidez_restante = (liquidez_neta - costo_total) if fuentes else Decimal("0")
        cumple_reserva = (liquidez_restante >= reserva_minima) if fuentes else None
        return {
            "escenario": nombre,
            "dias_espera_entrega": dias_esp,
            "capital_disponible_neto_cop": float(liquidez_neta),
            "capital_disponible_neto_fmt": formatear_cop(liquidez_neta),
            "costo_total_negocio_cop": float(costo_total),
            "costo_total_negocio_fmt": formatear_cop(costo_total),
            "liquidez_restante_post_cierre_cop": float(liquidez_restante),
            "liquidez_restante_post_cierre_fmt": formatear_cop(liquidez_restante),
            "cumple_reserva_minima": cumple_reserva,
            "costo_oportunidad_capital_adelantado_cop": float(costo_op),
            "costo_oportunidad_capital_adelantado_fmt": formatear_cop(costo_op),
        }

    escenarios = {
        "favorable": _armar_escenario(
            "Favorable",
            neto_base_total,
            max(precio_total, costo_total_negocio_base - ahorro_favorable),
            costo_op_favorable,
            max(0, dias_espera_base - 20),
        ),
        "base": _armar_escenario(
            "Base",
            neto_base_total,
            costo_total_negocio_base,
            costo_op_base,
            dias_espera_base,
        ),
        "conservador": _armar_escenario(
            "Conservador (estrés con retraso y fricciones)",
            neto_estres_total,
            costo_total_negocio_base + sobrecosto_conservador,
            costo_op_conservador,
            dias_espera_base + 45,
        ),
    }

    if fuentes and escenarios["conservador"]["cumple_reserva_minima"] is False:
        alertas_financieras.append(
            f"🟠 Alerta de liquidez en escenario conservador: la liquidez restante "
            f"({escenarios['conservador']['liquidez_restante_post_cierre_fmt']}) queda por debajo de la reserva mínima "
            f"configurada ({formatear_cop(reserva_minima)})."
        )

    return {
        "precio_inmueble_fmt": formatear_cop(precio_inmueble),
        "precio_muebles_fmt": formatear_cop(precio_muebles),
        "precio_total_cop": float(precio_total),
        "precio_total_fmt": formatear_cop(precio_total),
        "costos_adquisicion_base_cop": float(costos_cierre_base),
        "costos_adquisicion_base_fmt": formatear_cop(costos_cierre_base),
        "remodelaciones_iniciales_fmt": formatear_cop(remodelaciones),
        "costo_total_negocio_base_cop": float(costo_total_negocio_base),
        "costo_total_negocio_base_fmt": formatear_cop(costo_total_negocio_base),
        "patrimonio_bruto_fuentes_fmt": formatear_cop(bruto_total),
        "capital_disponible_neto_base_cop": float(neto_base_total),
        "capital_disponible_neto_base_fmt": formatear_cop(neto_base_total),
        "detalle_fuentes": detalle_fuentes,
        "cronograma_recalculado": cronograma,
        "analisis_exposicion": exposicion,
        "escenarios": escenarios,
        "alertas_financieras": alertas_financieras,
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
        description="Estructura y recalcula desembolsos, valida fuentes de fondos y proyecta escenarios financieros."
    )
    parser.add_argument("--entrada", help="Archivo JSON con plan financiero y desembolsos (o '-' para stdin).")
    parser.add_argument(
        "--eliminar-pago",
        action="append",
        default=[],
        help="ID del pago intermedio a eliminar para trasladar su monto al saldo de cierre (repetible).",
    )
    parser.add_argument("--json", action="store_true", help="Imprime salida completa en JSON.")
    args = parser.parse_args()

    if not args.entrada:
        parser.error("Debe indicar --entrada <archivo.json> (o '-' para stdin).")

    contenido = sys.stdin.read() if args.entrada == "-" else Path(args.entrada).read_text(encoding="utf-8")
    datos = json.loads(contenido)
    if args.eliminar_pago:
        datos["eliminar_pagos_ids"] = list(datos.get("eliminar_pagos_ids", [])) + list(args.eliminar_pago)

    res = planificar_finanzas(datos)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Precio inmueble:              {res['precio_inmueble_fmt']}")
        print(f"Precio muebles autónomos:     {res['precio_muebles_fmt']}")
        print(f"Precio total negociación:     {res['precio_total_fmt']}")
        print(f"Costos de adquisición (base): {res['costos_adquisicion_base_fmt']}")
        print(f"Costo total negocio (base):   {res['costo_total_negocio_base_fmt']}")
        if res["cronograma_recalculado"]:
            cr = res["cronograma_recalculado"]
            if cr["pagos_eliminados_ids"]:
                print(
                    f"Recálculo por traslado:       Pago #{cr['id_pago_ajustado']} pasa de "
                    f"{cr['saldo_anterior_pago_ajustado_fmt']} a {cr['nuevo_saldo_pago_ajustado_fmt']} "
                    f"(+{cr['monto_trasladado_fmt']})"
                )
            print("\nCronograma de desembolsos:")
            for d in cr["desembolsos"]:
                print(f"  - [{d['id']}] {d.get('nombre', 'Pago')}: {d['monto_fmt']} ({d['porcentaje_del_total_fmt']}) | Acum: {d['acumulado_fmt']}")
        for alerta in res["alertas_financieras"]:
            print(f"  {alerta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
