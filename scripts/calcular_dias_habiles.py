#!/usr/bin/env python3
"""
Cálculo verificable de días hábiles y festivos nacionales en Colombia (Ley 51 de 1983 / Ley Emiliani).
Incluye detector de contradicciones entre plazos en días hábiles y fechas calendario en contratos.
Sin dependencias externas (Python 3.10+ estándar).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
from typing import Dict, Iterable, List, Optional, Set, Tuple


def pascua_gregoriana(anio: int) -> dt.date:
    """Calcula el Domingo de Pascua mediante el algoritmo gregoriano anónimo (Meeus/Jones/Butcher)."""
    a = anio % 19
    b = anio // 100
    c = anio % 100
    d = b // 4
    e = b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i = c // 4
    k = c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    mes = (h + l - 7 * m + 114) // 31
    dia = ((h + l - 7 * m + 114) % 31) + 1
    return dt.date(anio, mes, dia)


def trasladar_lunes_emiliani(fecha: dt.date) -> dt.date:
    """Si la fecha no cae en lunes (weekday 0), la traslada al lunes inmediatamente siguiente (Ley 51 de 1983)."""
    if fecha.weekday() == 0:
        return fecha
    dias_hasta_lunes = 7 - fecha.weekday()
    return fecha + dt.timedelta(days=dias_hasta_lunes)


def festivos_colombia(anio: int) -> Dict[dt.date, str]:
    """Retorna todos los festivos nacionales oficiales de Colombia para el año indicado."""
    festivos: Dict[dt.date, str] = {}

    # 1. Festivos de fecha fija inamovible
    fijos = [
        ((1, 1), "Año Nuevo"),
        ((5, 1), "Día del Trabajo"),
        ((7, 20), "Día de la Independencia"),
        ((8, 7), "Batalla de Boyacá"),
        ((12, 8), "Inmaculada Concepción"),
        ((12, 25), "Navidad"),
    ]
    for (mes, dia), nombre in fijos:
        festivos[dt.date(anio, mes, dia)] = nombre

    # 2. Festivos trasladables al lunes siguiente (Ley 51 de 1983 - Ley Emiliani)
    emiliani_fijos = [
        ((1, 6), "Día de los Reyes Magos (Ley Emiliani)"),
        ((3, 19), "Día de San José (Ley Emiliani)"),
        ((6, 29), "San Pedro y San Pablo (Ley Emiliani)"),
        ((8, 15), "Asunción de la Virgen (Ley Emiliani)"),
        ((10, 12), "Día de la Raza (Ley Emiliani)"),
        ((11, 1), "Todos los Santos (Ley Emiliani)"),
        ((11, 11), "Independencia de Cartagena (Ley Emiliani)"),
    ]
    for (mes, dia), nombre in emiliani_fijos:
        fecha_trasladada = trasladar_lunes_emiliani(dt.date(anio, mes, dia))
        festivos[fecha_trasladada] = nombre

    # 3. Festivos móviles respecto al Domingo de Pascua
    pascua = pascua_gregoriana(anio)
    festivos[pascua - dt.timedelta(days=3)] = "Jueves Santo"
    festivos[pascua - dt.timedelta(days=2)] = "Viernes Santo"
    festivos[trasladar_lunes_emiliani(pascua + dt.timedelta(days=39))] = "Ascensión del Señor (Ley Emiliani)"
    festivos[trasladar_lunes_emiliani(pascua + dt.timedelta(days=60))] = "Corpus Christi (Ley Emiliani)"
    festivos[trasladar_lunes_emiliani(pascua + dt.timedelta(days=68))] = "Sagrado Corazón de Jesús (Ley Emiliani)"

    return dict(sorted(festivos.items(), key=lambda x: x[0]))


def es_dia_habil(
    fecha: dt.date,
    incluir_sabados: bool = False,
    cierres_adicionales: Optional[Set[dt.date]] = None,
    cache_festivos: Optional[Dict[int, Dict[dt.date, str]]] = None,
) -> Tuple[bool, Optional[str]]:
    """Determina si una fecha es día hábil en Colombia e informa el motivo si no lo es."""
    if cache_festivos is None:
        cache_festivos = {}
    if fecha.year not in cache_festivos:
        cache_festivos[fecha.year] = festivos_colombia(fecha.year)

    if fecha.weekday() == 6:
        return False, "Domingo"
    if fecha.weekday() == 5 and not incluir_sabados:
        return False, "Sábado"
    if fecha in cache_festivos[fecha.year]:
        return False, f"Festivo nacional: {cache_festivos[fecha.year][fecha]}"
    if cierres_adicionales and fecha in cierres_adicionales:
        return False, "Cierre bancario/notarial adicional configurado"
    return True, None


def sumar_dias_habiles(
    fecha_base: dt.date,
    dias_habiles: int,
    incluir_fecha_inicial: bool = False,
    incluir_sabados: bool = False,
    cierres_adicionales: Optional[Iterable[dt.date]] = None,
) -> Dict[str, object]:
    """
    Suma N días hábiles en Colombia a partir de fecha_base.
    Por defecto cuenta desde el día hábil siguiente a fecha_base (incluir_fecha_inicial=False)
    y excluye sábados, domingos y festivos nacionales (incluir_sabados=False).
    """
    if dias_habiles < 0:
        raise ValueError("dias_habiles debe ser un entero mayor o igual a 0")

    cierres_set = set(cierres_adicionales or [])
    cache_festivos: Dict[int, Dict[dt.date, str]] = {}
    festivos_excluidos: List[Dict[str, str]] = []
    fines_semana_excluidos = 0
    cierres_excluidos: List[str] = []

    cursor = fecha_base if incluir_fecha_inicial else (fecha_base + dt.timedelta(days=1))
    contados = 0
    primer_dia_habil_computado: Optional[dt.date] = None

    if dias_habiles == 0:
        return {
            "fecha_base": fecha_base.isoformat(),
            "dias_habiles_solicitados": 0,
            "incluir_fecha_inicial": incluir_fecha_inicial,
            "incluir_sabados": incluir_sabados,
            "primer_dia_habil_computado": fecha_base.isoformat(),
            "fecha_vencimiento": fecha_base.isoformat(),
            "dias_calendario_transcurridos": 0,
            "fines_semana_excluidos": 0,
            "festivos_excluidos": [],
            "cierres_adicionales_excluidos": [],
        }

    while True:
        habil, motivo = es_dia_habil(cursor, incluir_sabados, cierres_set, cache_festivos)
        if habil:
            contados += 1
            if primer_dia_habil_computado is None:
                primer_dia_habil_computado = cursor
            if contados == dias_habiles:
                break
        else:
            if motivo in ("Sábado", "Domingo"):
                fines_semana_excluidos += 1
            elif motivo and motivo.startswith("Festivo nacional: "):
                festivos_excluidos.append(
                    {"fecha": cursor.isoformat(), "nombre": motivo.replace("Festivo nacional: ", "")}
                )
            else:
                cierres_excluidos.append(cursor.isoformat())
        cursor += dt.timedelta(days=1)

    return {
        "fecha_base": fecha_base.isoformat(),
        "dias_habiles_solicitados": dias_habiles,
        "incluir_fecha_inicial": incluir_fecha_inicial,
        "incluir_sabados": incluir_sabados,
        "primer_dia_habil_computado": primer_dia_habil_computado.isoformat() if primer_dia_habil_computado else None,
        "fecha_vencimiento": cursor.isoformat(),
        "dias_calendario_transcurridos": (cursor - fecha_base).days,
        "fines_semana_excluidos": fines_semana_excluidos,
        "festivos_excluidos": festivos_excluidos,
        "cierres_adicionales_excluidos": cierres_excluidos,
    }


def contar_dias_habiles_entre(
    fecha_inicio: dt.date,
    fecha_fin: dt.date,
    incluir_fecha_inicial: bool = False,
    incluir_sabados: bool = False,
    cierres_adicionales: Optional[Iterable[dt.date]] = None,
) -> int:
    """Cuenta cuántos días hábiles hay entre fecha_inicio y fecha_fin (inclusive al final)."""
    if fecha_fin < fecha_inicio:
        return -contar_dias_habiles_entre(
            fecha_fin, fecha_inicio, incluir_fecha_inicial, incluir_sabados, cierres_adicionales
        )
    cierres_set = set(cierres_adicionales or [])
    cache_festivos: Dict[int, Dict[dt.date, str]] = {}
    cursor = fecha_inicio if incluir_fecha_inicial else (fecha_inicio + dt.timedelta(days=1))
    total = 0
    while cursor <= fecha_fin:
        habil, _ = es_dia_habil(cursor, incluir_sabados, cierres_set, cache_festivos)
        if habil:
            total += 1
        cursor += dt.timedelta(days=1)
    return total


def auditar_plazo_contrato(
    fecha_base: dt.date,
    dias_habiles_pactados: int,
    fecha_calendario_escrita: dt.date,
    incluir_fecha_inicial: bool = False,
    incluir_sabados: bool = False,
    cierres_adicionales: Optional[Iterable[dt.date]] = None,
) -> Dict[str, object]:
    """Verifica si una fecha calendario escrita en un contrato coincide con el plazo en días hábiles pactado."""
    calculo = sumar_dias_habiles(
        fecha_base=fecha_base,
        dias_habiles=dias_habiles_pactados,
        incluir_fecha_inicial=incluir_fecha_inicial,
        incluir_sabados=incluir_sabados,
        cierres_adicionales=cierres_adicionales,
    )
    vencimiento_real = dt.date.fromisoformat(str(calculo["fecha_vencimiento"]))
    habil_escrita, motivo_no_habil = es_dia_habil(
        fecha_calendario_escrita,
        incluir_sabados=incluir_sabados,
        cierres_adicionales=set(cierres_adicionales or []),
    )
    diferencia_calendario = (fecha_calendario_escrita - vencimiento_real).days
    dias_habiles_reales_hasta_escrita = contar_dias_habiles_entre(
        fecha_base,
        fecha_calendario_escrita,
        incluir_fecha_inicial=incluir_fecha_inicial,
        incluir_sabados=incluir_sabados,
        cierres_adicionales=cierres_adicionales,
    )
    coincide = (vencimiento_real == fecha_calendario_escrita) and habil_escrita

    alertas: List[str] = []
    riesgo = "🟢 Bajo"
    if not habil_escrita:
        riesgo = "🔴 Alto"
        alertas.append(
            f"La fecha escrita en el contrato ({fecha_calendario_escrita.isoformat()}) NO es día hábil ({motivo_no_habil})."
        )
    if vencimiento_real != fecha_calendario_escrita:
        riesgo = "🟠 Medio-alto" if riesgo != "🔴 Alto" else riesgo
        alertas.append(
            f"Contradicción de plazos: {dias_habiles_pactados} días hábiles vencen el {vencimiento_real.isoformat()}, "
            f"pero el texto fija el {fecha_calendario_escrita.isoformat()} "
            f"({dias_habiles_reales_hasta_escrita} días hábiles reales; diferencia de {diferencia_calendario} días calendario)."
        )

    return {
        **calculo,
        "fecha_calendario_escrita": fecha_calendario_escrita.isoformat(),
        "fecha_escrita_es_habil": habil_escrita,
        "motivo_no_habil_fecha_escrita": motivo_no_habil,
        "coincide_plazo_y_fecha": coincide,
        "diferencia_dias_calendario": diferencia_calendario,
        "dias_habiles_reales_hasta_fecha_escrita": dias_habiles_reales_hasta_escrita,
        "semaforo_riesgo": riesgo,
        "alertas": alertas,
    }


def _parse_date(valor: str) -> dt.date:
    return dt.date.fromisoformat(valor.strip())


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
        description="Calcula días hábiles en Colombia (Ley 51 de 1983) y detecta contradicciones contractuales."
    )
    parser.add_argument("--fecha-base", help="Fecha inicial en formato YYYY-MM-DD.")
    parser.add_argument("--dias", type=int, help="Cantidad de días hábiles a sumar.")
    parser.add_argument(
        "--verificar-fecha",
        help="Fecha calendario escrita en el contrato (YYYY-MM-DD) para auditar contradicciones.",
    )
    parser.add_argument(
        "--listar-festivos",
        type=int,
        help="Lista todos los festivos nacionales de Colombia para el año indicado.",
    )
    parser.add_argument(
        "--incluir-inicio",
        action="store_true",
        help="Incluye la fecha base en el cómputo (por defecto se cuenta desde el día hábil siguiente).",
    )
    parser.add_argument(
        "--incluir-sabados",
        action="store_true",
        help="Cuenta los sábados como hábiles (por defecto se excluyen sábados, domingos y festivos).",
    )
    parser.add_argument(
        "--cierres-adicionales",
        default="",
        help="Fechas adicionales no hábiles separadas por coma (YYYY-MM-DD,YYYY-MM-DD).",
    )
    parser.add_argument("--json", action="store_true", help="Imprime el resultado en formato JSON.")
    args = parser.parse_args()

    if args.listar_festivos:
        fest = {k.isoformat(): v for k, v in festivos_colombia(args.listar_festivos).items()}
        if args.json:
            print(json.dumps({"anio": args.listar_festivos, "festivos": fest}, ensure_ascii=False, indent=2))
        else:
            print(f"Festivos nacionales de Colombia ({args.listar_festivos}) — Ley 51 de 1983:")
            for fecha_iso, nombre in fest.items():
                print(f"  - {fecha_iso}: {nombre}")
        return 0

    if not args.fecha_base or args.dias is None:
        parser.error("Debe indicar --fecha-base YYYY-MM-DD y --dias N (o usar --listar-festivos ANIO).")

    fecha_base = _parse_date(args.fecha_base)
    cierres = [_parse_date(x) for x in args.cierres_adicionales.split(",") if x.strip()]

    if args.verificar_fecha:
        resultado = auditar_plazo_contrato(
            fecha_base=fecha_base,
            dias_habiles_pactados=args.dias,
            fecha_calendario_escrita=_parse_date(args.verificar_fecha),
            incluir_fecha_inicial=args.incluir_inicio,
            incluir_sabados=args.incluir_sabados,
            cierres_adicionales=cierres,
        )
    else:
        resultado = sumar_dias_habiles(
            fecha_base=fecha_base,
            dias_habiles=args.dias,
            incluir_fecha_inicial=args.incluir_inicio,
            incluir_sabados=args.incluir_sabados,
            cierres_adicionales=cierres,
        )

    if args.json:
        print(json.dumps(resultado, ensure_ascii=False, indent=2))
    else:
        print(f"Fecha base:                   {resultado['fecha_base']}")
        print(f"Días hábiles computados:      {resultado['dias_habiles_solicitados']}")
        print(f"Primer día hábil del conteo:  {resultado['primer_dia_habil_computado']}")
        print(f"Fecha exacta de vencimiento:  {resultado['fecha_vencimiento']}")
        print(f"Días calendario totales:      {resultado['dias_calendario_transcurridos']}")
        print(f"Fines de semana excluidos:    {resultado['fines_semana_excluidos']}")
        fest_exc = resultado["festivos_excluidos"]
        print(f"Festivos excluidos ({len(fest_exc)}):      " + (
            ", ".join(f"{f['fecha']} ({f['nombre']})" for f in fest_exc) if fest_exc else "Ninguno"
        ))
        if "coincide_plazo_y_fecha" in resultado:
            print(f"Coincide con fecha contrato:  {'SÍ' if resultado['coincide_plazo_y_fecha'] else 'NO'}")
            print(f"Semáforo de riesgo plazo:     {resultado['semaforo_riesgo']}")
            for alerta in resultado.get("alertas", []):
                print(f"  [ALERTA] {alerta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
