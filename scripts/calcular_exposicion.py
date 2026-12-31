#!/usr/bin/env python3
"""
Cálculo de exposición financiera, capital expuesto antes de entrega y antes de dominio,
y matriz de riesgo por ejes sin compensación engañosa (Módulos 6 y 7).
Sin dependencias externas (Python 3.10+ estándar).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List, Optional

UMBRALES_POR_DEFECTO = {
    "exposicion_sin_entrega_alerta_amarilla_pct": Decimal("15.00"),
    "exposicion_sin_entrega_alerta_naranja_pct": Decimal("35.00"),
    "exposicion_sin_entrega_alerta_roja_pct": Decimal("50.00"),
    "exposicion_sin_dominio_alerta_naranja_pct": Decimal("50.00"),
    "exposicion_sin_dominio_alerta_roja_pct": Decimal("75.00"),
}

ORDEN_SEMAFORO = {
    "🟢 Bajo": 1,
    "🟡 Medio": 2,
    "⚪ Información insuficiente": 3,
    "🟠 Medio-alto": 4,
    "🔴 Alto": 5,
}


INSUFICIENTE = "⚪ Información insuficiente"


def a_decimal(valor: Any, *, moneda: bool = True) -> Decimal:
    """Para importes en texto, los grupos de tres cifras son miles. Las tasas no se agrupan."""
    if isinstance(valor, (int, float, Decimal)) and not isinstance(valor, bool):
        numero = Decimal(str(valor))
    else:
        texto = str(valor).strip()
        if moneda:
            texto = re.sub(r"(?i)^([+-]?)\s*(?:COP\s*)?\$?\s*|\s*COP$", r"\1", texto)
            # Admitir apóstrofe de millones habitual en minutas colombianas ($600'000.000 o $600’000.000)
            if re.fullmatch(r"[+-]?[1-9]\d{0,2}(?:['’]\d{3})+(?:\.\d{3})*(?:,\d{1,2})?", texto):
                texto = re.sub(r"['’.]", "", texto)
            elif re.fullmatch(r"[+-]?[1-9]\d{0,2}(?:\.\d{3})+(?:,\d{1,2})?", texto):
                texto = texto.replace(".", "")
            elif re.fullmatch(r"[+-]?[1-9]\d{0,2}(?:,\d{3})+(?:\.\d{1,2})?", texto):
                texto = texto.replace(",", "")
            elif re.fullmatch(r"[+-]?[1-9]\d{0,2}(?:\s\d{3})+(?:[.,]\d{1,2})?", texto):
                texto = re.sub(r"\s", "", texto)
        if not re.fullmatch(r"[+-]?\d+(?:[.,]\d+)?", texto):
            raise ValueError("Valor numérico inválido. Use un número o un importe como $500.000.000,50.")
        numero = Decimal(texto.replace(",", "."))
    if not numero.is_finite():
        raise ValueError("Se requiere un número finito.")
    return numero


def normalizar_perfil(datos: Dict[str, Any]) -> Dict[str, Any]:
    """Admite perfiles 1.1 sin mutarlos. Los campos actuales explícitos tienen prioridad."""
    perfil = dict(datos)
    criterios = perfil.get("criterios_riesgo_configurables", {})
    if "fuentes_recursos_ejemplo" in perfil:
        perfil.setdefault("fuentes_recursos", perfil["fuentes_recursos_ejemplo"])
    for campo in ("reserva_minima_post_cierre_cop", "tasa_costo_oportunidad_ea_pct"):
        if campo in criterios:
            perfil.setdefault(campo, criterios[campo])
    perfil["umbrales"] = {
        **{k: criterios[k] for k in UMBRALES_POR_DEFECTO if k in criterios},
        **perfil.get("umbrales", {}),
    }
    if "compradores" in perfil:
        perfil["compradores"] = [
            {**c, "porcentaje": c.get("porcentaje", c.get("porcentaje_participacion", 0))}
            for c in perfil["compradores"]
        ]
    return perfil


def _peor(*niveles: str) -> str:
    return max(niveles, key=ORDEN_SEMAFORO.__getitem__)


def _eje_externo(datos: Dict[str, Any], nombre: str) -> str:
    valor = datos.get(f"semaforo_{nombre}_externo")
    return valor if valor in ORDEN_SEMAFORO else INSUFICIENTE


def formatear_cop(valor: Any, decimales: int = 0) -> str:
    d = a_decimal(valor)
    cuantizador = Decimal("1") if decimales == 0 else Decimal("1." + ("0" * decimales))
    redondeado = d.quantize(cuantizador, rounding=ROUND_HALF_UP)
    negativo = redondeado < 0
    abs_val = abs(redondeado)
    if decimales == 0:
        entero = int(abs_val)
        cuerpo = f"{entero:,}".replace(",", ".")
        return f"-${cuerpo}" if negativo else f"${cuerpo}"
    texto = f"{abs_val:.{decimales}f}"
    parte_entera, parte_dec = texto.split(".")
    entero_fmt = f"{int(parte_entera):,}".replace(",", ".")
    return f"-${entero_fmt},{parte_dec}" if negativo else f"${entero_fmt},{parte_dec}"


def formatear_pct(valor: Any, decimales: int = 2) -> str:
    d = a_decimal(valor, moneda=False)
    cuantizador = Decimal("1." + ("0" * decimales))
    redondeado = d.quantize(cuantizador, rounding=ROUND_HALF_UP)
    return f"{redondeado:.{decimales}f}".replace(".", ",") + " %"


def calcular_porcentaje(monto_expuesto: Any, precio_total: Any) -> Decimal:
    total = a_decimal(precio_total)
    if total <= 0:
        raise ValueError("El precio_total debe ser mayor que cero")
    return ((a_decimal(monto_expuesto) * Decimal("100")) / total).quantize(
        Decimal("0.01"), rounding=ROUND_HALF_UP
    )


def evaluar_exposicion(datos: Dict[str, Any]) -> Dict[str, Any]:
    """
    Evalúa la exposición financiera por etapas y genera alertas por ejes separados
    respetando la regla de no compensación (un buen puntaje comercial nunca oculta un riesgo jurídico/exposición 🔴).
    """
    datos = normalizar_perfil(datos)
    precio_muebles = a_decimal(datos.get("precio_muebles_cop", 0))
    precio_inmueble = (a_decimal(datos["precio_inmueble_cop"]) if "precio_inmueble_cop" in datos
                       else a_decimal(datos.get("precio_total_cop", 0)) - precio_muebles)
    precio_total = a_decimal(datos.get("precio_total_cop", precio_inmueble + precio_muebles))
    if precio_total <= 0 or min(precio_inmueble, precio_muebles) < 0 or precio_inmueble + precio_muebles != precio_total:
        raise ValueError("Revise los precios. El inmueble y los muebles deben sumar el precio total positivo.")
    modalidad = str(datos.get("modalidad", "ordinaria")).lower().strip()
    if modalidad not in {"ordinaria", "leasing", "hipoteca"}:
        raise ValueError("Modalidad desconocida. Indique ordinaria, leasing o hipoteca.")
    leasing_aplicable = modalidad == "leasing"

    umbrales_cfg = datos.get("umbrales", {})
    umbrales = {
        k: a_decimal(umbrales_cfg.get(k, v), moneda=False)
        for k, v in UMBRALES_POR_DEFECTO.items()
    }
    for hito, colores in (("entrega", ("amarilla", "naranja", "roja")), ("dominio", ("naranja", "roja"))):
        limites = [umbrales[f"exposicion_sin_{hito}_alerta_{color}_pct"] for color in colores]
        if sorted(limites) != limites or min(limites) < 0 or max(limites) > 100:
            raise ValueError(f"Los umbrales de {hito} deben estar ordenados entre 0 y 100.")

    desembolsos_in = datos.get("desembolsos", [])
    simulacion = not desembolsos_in and "monto_expuesto_cop" in datos
    if simulacion:
        # Modo directo de cálculo rápido de un monto expuesto frente al total
        exp_directa = a_decimal(datos["monto_expuesto_cop"])
        desembolsos_in = [
            {
                "id": 1,
                "nombre": "Desembolso previo a entrega y escritura",
                "monto_cop": exp_directa,
                "entrega_material": datos.get("entrega_material", False),
                "firma_escritura": datos.get("firma_escritura", False),
                "registro_dominio": datos.get("registro_dominio", False),
                "autorizacion_bancaria_acreditada": datos.get("autorizacion_bancaria_acreditada", False),
                "garantia_independiente_devolucion": datos.get("garantia_independiente_devolucion", False),
            },
            {
                "id": 2,
                "nombre": "Saldo al cierre",
                "monto_cop": max(Decimal("0"), precio_total - exp_directa),
                "entrega_material": True,
                "firma_escritura": True,
                "registro_dominio": True,
            },
        ]

    acumulado = Decimal("0")
    entrega_ocurrio = False
    escritura_ocurrio = False
    dominio_registrado = False

    expuesto_antes_entrega = Decimal("0")
    expuesto_antes_escritura = Decimal("0")
    expuesto_antes_dominio = Decimal("0")

    sin_aval_bancario_en_giro = False
    sin_garantia_independiente_en_giro = False
    sin_garantia_antes_dominio = Decimal("0")
    gastos_antes_de_entrega = bool(datos.get("comprador_asume_gastos_antes_entrega", False))

    etapas_resultado: List[Dict[str, Any]] = []
    for idx, pago in enumerate(desembolsos_in, start=1):
        for campo in ("entrega_material", "firma_escritura", "registro_dominio",
                      "garantia_independiente_devolucion", "autorizacion_bancaria_acreditada"):
            if campo in pago and not isinstance(pago[campo], bool):
                raise ValueError(f"Pago {idx}. El campo {campo} requiere true o false.")
        if "monto_cop" not in pago:
            raise ValueError(f"Pago {idx}. Falta el monto.")
        monto = a_decimal(pago["monto_cop"])
        if monto < 0:
            raise ValueError(f"Pago {idx}. El monto no puede ser negativo.")
        if pago.get("entrega_material", False):
            entrega_ocurrio = True
        if pago.get("firma_escritura", False):
            escritura_ocurrio = True
        if pago.get("registro_dominio", False):
            dominio_registrado = True

        acumulado += monto
        saldo_pendiente = precio_total - acumulado
        pct_acum = calcular_porcentaje(acumulado, precio_total)

        if not entrega_ocurrio:
            expuesto_antes_entrega = acumulado
            if not pago.get("garantia_independiente_devolucion", False) and monto > 0:
                sin_garantia_independiente_en_giro = True
            if leasing_aplicable and not pago.get("autorizacion_bancaria_acreditada", False) and monto > 0:
                sin_aval_bancario_en_giro = True
            if pago.get("asume_gastos_antes_entrega", False):
                gastos_antes_de_entrega = True

        if not escritura_ocurrio:
            expuesto_antes_escritura = acumulado
        if not dominio_registrado:
            expuesto_antes_dominio = acumulado
            if not pago.get("garantia_independiente_devolucion", False):
                sin_garantia_antes_dominio += monto
            if leasing_aplicable and not pago.get("autorizacion_bancaria_acreditada", False) and monto > 0:
                sin_aval_bancario_en_giro = True

        etapas_resultado.append(
            {
                "orden": pago.get("id", idx),
                "nombre": pago.get("nombre", f"Pago {idx}"),
                "destinatario": pago.get("destinatario", "Por definir"),
                "monto_cop": float(monto),
                "monto_fmt": formatear_cop(monto),
                "desembolso_acumulado_cop": float(acumulado),
                "desembolso_acumulado_fmt": formatear_cop(acumulado),
                "saldo_pendiente_cop": float(saldo_pendiente),
                "saldo_pendiente_fmt": formatear_cop(saldo_pendiente),
                "porcentaje_acumulado": float(pct_acum),
                "porcentaje_acumulado_fmt": formatear_pct(pct_acum),
                "tiene_entrega_material": entrega_ocurrio,
                "tiene_escritura_firmada": escritura_ocurrio,
                "tiene_dominio_registrado": dominio_registrado,
            }
        )

    pct_antes_entrega = calcular_porcentaje(expuesto_antes_entrega, precio_total)
    pct_antes_escritura = calcular_porcentaje(expuesto_antes_escritura, precio_total)
    pct_antes_dominio = calcular_porcentaje(expuesto_antes_dominio, precio_total)

    # Evaluación por ejes separados (sin compensación)
    alertas: List[Dict[str, str]] = []

    # Eje Financiero / Exposición
    if pct_antes_entrega > umbrales["exposicion_sin_entrega_alerta_roja_pct"]:
        sem_exposicion = "🔴 Alto"
    elif pct_antes_entrega > umbrales["exposicion_sin_entrega_alerta_naranja_pct"]:
        sem_exposicion = "🟠 Medio-alto"
    elif pct_antes_entrega > umbrales["exposicion_sin_entrega_alerta_amarilla_pct"]:
        sem_exposicion = "🟡 Medio"
    else:
        sem_exposicion = "🟢 Bajo"

    sem_entrega = sem_exposicion
    sem_dominio = "🟢 Bajo"
    if sin_garantia_antes_dominio > 0:
        for color, nivel in (("roja", "🔴 Alto"), ("naranja", "🟠 Medio-alto")):
            limite = umbrales[f"exposicion_sin_dominio_alerta_{color}_pct"]
            if pct_antes_dominio > limite:
                sem_dominio = nivel
                alertas.append({
                    "eje": "Financiero / Registro",
                    "semaforo": nivel,
                    "hallazgo": (
                        f"Antes del registro se paga el {formatear_pct(pct_antes_dominio)} "
                        f"(umbral {formatear_pct(limite)}). Hay {formatear_cop(sin_garantia_antes_dominio)} "
                        "sin garantía independiente acreditada."
                    ),
                    "mitigacion": "Revisar una retención hasta el registro o garantías de restitución verificables.",
                })
                break
    sem_exposicion = _peor(sem_entrega, sem_dominio)
    diferencia_suma = acumulado - precio_total
    if not desembolsos_in or diferencia_suma or simulacion:
        sem_exposicion = _peor(sem_exposicion, INSUFICIENTE)
        if not desembolsos_in:
            sem_entrega = sem_dominio = INSUFICIENTE
            mensaje = "Falta el cronograma. La exposición real es desconocida."
        elif diferencia_suma:
            mensaje = f"Los pagos difieren del precio en {formatear_cop(diferencia_suma)} (pagos menos precio)."
        else:
            mensaje = "Cálculo rápido con saldo simulado. Faltan las condiciones reales del cierre."
        alertas.append({"eje": "Conciliación", "semaforo": INSUFICIENTE, "hallazgo": mensaje,
                        "mitigacion": "Aportar un cronograma completo y conciliarlo con el precio."})

    if pct_antes_entrega > umbrales["exposicion_sin_entrega_alerta_roja_pct"]:
        factores = ["sin entrega material del inmueble"]
        if leasing_aplicable and sin_aval_bancario_en_giro:
            factores.append("sin autorización/aceptación bancaria acreditada para todos los compradores")
        if sin_garantia_independiente_en_giro:
            factores.append("sin garantía independiente y líquida de devolución")
        if gastos_antes_de_entrega:
            factores.append("asumiendo gastos/administración antes de recibir la tenencia")
        alertas.append(
            {
                "eje": "Financiero y Jurídico",
                "semaforo": "🔴 Alto",
                "hallazgo": (
                    f"Exposición previa a la entrega de {formatear_cop(expuesto_antes_entrega)} "
                    f"({formatear_pct(pct_antes_entrega)} sobre {formatear_cop(precio_total)}), "
                    + ", ".join(factores)
                    + "."
                ),
                "mitigacion": (
                    ("Confirmar la aceptación bancaria de todos los compradores. " if leasing_aplicable else "")
                    + "Trasladar los abonos intermedios al otorgamiento de la escritura con entrega simultánea "
                    "y mantener el 100 % de gastos en cabeza del vendedor hasta la entrega material."
                ),
            }
        )
    elif gastos_antes_de_entrega:
        alertas.append(
            {
                "eje": "Comercial / Contractual",
                "semaforo": "🟠 Medio-alto",
                "hallazgo": "Se pretende trasladar administración, predial o gastos al comprador antes de la entrega material.",
                "mitigacion": "Atar todo gasto periódico exclusivamente a la fecha real de entrega material con acta.",
            }
        )

    # Eje Jurídico / Bancario
    sem_juridico = _eje_externo(datos, "juridico")
    if leasing_aplicable and sin_aval_bancario_en_giro:
        sem_juridico = "🔴 Alto"
        alertas.append(
            {
                "eje": "Bancario / Leasing",
                "semaforo": "🔴 Alto",
                "hallazgo": (
                    "Se proyectan desembolsos en operación con leasing habitacional sin contar previamente con "
                    "aceptación escrita de la entidad financiera propietaria a favor de todos los compradores."
                ),
                "mitigacion": (
                    "No girar recursos al banco ni al locatario sin respuesta oficial escrita del banco que acepte la cesión "
                    "de la opción de adquisición, confirme liquidación vigente y garantice escrituración directa."
                ),
            }
        )
    elif sin_garantia_independiente_en_giro and pct_antes_entrega > umbrales["exposicion_sin_entrega_alerta_naranja_pct"]:
        sem_juridico = _peor(sem_juridico, "🟠 Medio-alto")

    sem_comercial = _eje_externo(datos, "comercial")
    if gastos_antes_de_entrega:
        sem_exposicion = _peor(sem_exposicion, "🟠 Medio-alto")
    sem_documental = _eje_externo(datos, "documental")
    sem_tecnico = _eje_externo(datos, "tecnico")

    ejes = {
        "juridico": sem_juridico,
        "bancario_leasing": ("No aplica" if not leasing_aplicable else ("🔴 Alto" if sin_aval_bancario_en_giro else "🟡 Medio")),
        "financiero_exposicion": sem_exposicion,
        "documental": sem_documental,
        "tecnico_ph": sem_tecnico,
        "comercial": sem_comercial,
    }

    # Regla de NO compensación: el semáforo global toma el peor riesgo activo (nunca un promedio con comercial)
    activos = [v for v in ejes.values() if v in ORDEN_SEMAFORO]
    semaforo_global = _peor(*activos)

    if semaforo_global == "🔴 Alto":
        recomendacion = "Renegociar"
        condicion_cambio = "Resolver los riesgos altos antes de firmar o girar. Revisar los soportes y las garantías."
    elif semaforo_global == "🟠 Medio-alto":
        recomendacion = "Pausar"
        condicion_cambio = "Aclarar soportes pendientes, acotar exposición previa y alinear gastos con la entrega material."
    elif semaforo_global == "⚪ Información insuficiente":
        recomendacion = "Información insuficiente"
        condicion_cambio = "Aportar los certificados y documentos faltantes antes de comprometer recursos."
    elif semaforo_global == "🟡 Medio":
        recomendacion = "Continuar condicionado"
        condicion_cambio = "Cerrar las verificaciones contractuales y documentales previas a la firma."
    else:
        recomendacion = "Continuar"
        condicion_cambio = "Mantener controles previos al giro (CTL actualizado del día y verificación de cuentas)."

    return {
        "nota_metodologica": (
            "Los porcentajes de alerta son indicadores prudenciales configurables por el comprador, "
            "no límites legales universales. Ninguna ventaja comercial compensa un riesgo jurídico o de exposición en 🔴 Alto."
        ),
        "modalidad": modalidad,
        "leasing_aplicable": leasing_aplicable,
        "precio_inmueble_cop": float(precio_inmueble),
        "precio_inmueble_fmt": formatear_cop(precio_inmueble),
        "precio_muebles_cop": float(precio_muebles),
        "precio_muebles_fmt": formatear_cop(precio_muebles),
        "precio_total_cop": float(precio_total),
        "precio_total_fmt": formatear_cop(precio_total),
        "suma_desembolsos_cop": float(acumulado),
        "suma_desembolsos_fmt": formatear_cop(acumulado),
        "conciliacion_exacta_precio": diferencia_suma == Decimal("0"),
        "es_simulacion": simulacion,
        "cronograma_aportado": bool(desembolsos_in) and not simulacion,
        "semaforo_antes_entrega": sem_entrega,
        "semaforo_antes_dominio": sem_dominio,
        "sin_garantia_antes_dominio_cop": float(sin_garantia_antes_dominio),
        "diferencia_conciliacion_cop": float(diferencia_suma),
        "capital_expuesto_antes_entrega_cop": float(expuesto_antes_entrega),
        "capital_expuesto_antes_entrega_fmt": formatear_cop(expuesto_antes_entrega),
        "porcentaje_expuesto_antes_entrega": float(pct_antes_entrega),
        "porcentaje_expuesto_antes_entrega_fmt": formatear_pct(pct_antes_entrega),
        "capital_expuesto_antes_escritura_cop": float(expuesto_antes_escritura),
        "capital_expuesto_antes_escritura_fmt": formatear_cop(expuesto_antes_escritura),
        "porcentaje_expuesto_antes_escritura": float(pct_antes_escritura),
        "porcentaje_expuesto_antes_escritura_fmt": formatear_pct(pct_antes_escritura),
        "capital_expuesto_antes_dominio_cop": float(expuesto_antes_dominio),
        "capital_expuesto_antes_dominio_fmt": formatear_cop(expuesto_antes_dominio),
        "porcentaje_expuesto_antes_dominio": float(pct_antes_dominio),
        "porcentaje_expuesto_antes_dominio_fmt": formatear_pct(pct_antes_dominio),
        "semaforo_por_eje": ejes,
        "semaforo_global_sin_compensacion": semaforo_global,
        "alertas": alertas,
        "recomendacion_independiente": recomendacion,
        "que_debe_cambiar": condicion_cambio,
        "etapas": etapas_resultado,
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
        description="Calcula exposición financiera en COP y % antes de entrega y registro, y evalúa riesgos sin compensación."
    )
    parser.add_argument("--entrada", help="Ruta a archivo JSON con la estructura de desembolsos (o '-' para stdin).")
    parser.add_argument("--monto-expuesto", help="Cálculo rápido: monto expuesto en COP (ej. 491598590).")
    parser.add_argument("--precio-total", help="Cálculo rápido: precio total del negocio en COP (ej. 612500000).")
    parser.add_argument(
        "--modalidad",
        default="ordinaria",
        choices=["ordinaria", "leasing", "hipoteca"],
        help="Modalidad jurídica de la operación.",
    )
    parser.add_argument("--json", action="store_true", help="Imprime salida completa en JSON.")
    args = parser.parse_args()

    if args.entrada:
        contenido = sys.stdin.read() if args.entrada == "-" else Path(args.entrada).read_text(encoding="utf-8")
        datos = json.loads(contenido)
    elif args.monto_expuesto and args.precio_total:
        datos = {
            "modalidad": args.modalidad,
            "precio_total_cop": args.precio_total,
            "monto_expuesto_cop": args.monto_expuesto,
            "entrega_material": False,
            "firma_escritura": False,
            "registro_dominio": False,
            "autorizacion_bancaria_acreditada": False,
            "garantia_independiente_devolucion": False,
        }
    else:
        parser.error("Indique --entrada <archivo.json> o bien --monto-expuesto y --precio-total.")

    res = evaluar_exposicion(datos)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(f"Modalidad:                             {res['modalidad']} (leasing aplicable: {'Sí' if res['leasing_aplicable'] else 'No'})")
        print(f"Precio total del negocio:              {res['precio_total_fmt']}")
        print(f"Capital expuesto antes de entrega:     {res['capital_expuesto_antes_entrega_fmt']} ({res['porcentaje_expuesto_antes_entrega_fmt']})")
        print(f"Capital expuesto antes de escritura:   {res['capital_expuesto_antes_escritura_fmt']} ({res['porcentaje_expuesto_antes_escritura_fmt']})")
        print(f"Capital expuesto antes de dominio:     {res['capital_expuesto_antes_dominio_fmt']} ({res['porcentaje_expuesto_antes_dominio_fmt']})")
        print(f"Semáforo global (sin compensación):    {res['semaforo_global_sin_compensacion']}")
        print(f"Recomendación independiente:           {res['recomendacion_independiente']}")
        for al in res["alertas"]:
            print(f"  [{al['semaforo']}] ({al['eje']}) {al['hallazgo']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
