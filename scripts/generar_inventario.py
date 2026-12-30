#!/usr/bin/env python3
"""
Gestión documental del expediente por propiedad (13 carpetas estándar),
instanciación de la Lista de Chequeo de 48 verificaciones (CSV, Markdown y XLSX nativo sin dependencias),
auditoría de inventario con huellas SHA-256 y detección de duplicados,
y generación de Expediente de Cierre y Retrospectiva (con compra o desistimiento) (Módulos 1, 11 y 12).
Sin dependencias externas (Python 3.10+ estándar).
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import shutil
import sys
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional
from xml.sax.saxutils import escape as xml_escape

from calcular_exposicion import a_decimal, formatear_cop

CARPETAS_ESTANDAR_13 = [
    "00. Resumen ejecutivo",
    "01. Publicación y evaluación comercial",
    "02. Documentos del inmueble",
    "03. Propiedad horizontal",
    "04. Banco, leasing e hipoteca",
    "05. Estudio jurídico",
    "06. Promesas y contratos",
    "07. Identificaciones privadas",
    "08. Comunicaciones",
    "09. Planeación financiera privada",
    "10. Pagos y comprobantes",
    "11. Escrituras y registro",
    "12. Entrega e inventarios",
    "13. Retrospectiva",
]


def _ruta_plantillas() -> Path:
    return Path(__file__).resolve().parent.parent / "assets" / "plantillas"


def _escribir_xlsx_minimo(filas: List[List[str]], destino_xlsx: Path) -> None:
    """Genera un archivo .xlsx OpenXML válido usando únicamente la librería estándar (zipfile)."""
    content_types = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>
</Types>"""
    rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""
    wb = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/spreadsheetml" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  <sheets><sheet name="Lista de chequeo" sheetId="1" r:id="rId1"/></sheets>
</workbook>"""
    wb_rels = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>
</Relationships>"""

    def _col_letra(idx: int) -> str:
        res = ""
        n = idx + 1
        while n > 0:
            n, rem = divmod(n - 1, 26)
            res = chr(65 + rem) + res
        return res

    rows_xml: List[str] = []
    for r_idx, fila in enumerate(filas, start=1):
        celdas_xml: List[str] = []
        for c_idx, val in enumerate(fila):
            ref = f"{_col_letra(c_idx)}{r_idx}"
            celdas_xml.append(
                f'<c r="{ref}" t="inlineStr"><is><t>{xml_escape(str(val))}</t></is></c>'
            )
        rows_xml.append(f'<row r="{r_idx}">{"".join(celdas_xml)}</row>')

    sheet = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<sheetData>{"".join(rows_xml)}</sheetData>'
        "</worksheet>"
    )

    with zipfile.ZipFile(destino_xlsx, "x", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", content_types)
        zf.writestr("_rels/.rels", rels)
        zf.writestr("xl/workbook.xml", wb)
        zf.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        zf.writestr("xl/worksheets/sheet1.xml", sheet)


def iniciar_expediente_propiedad(
    destino: str | Path,
    nombre_propiedad: str,
    modalidad: str = "ordinaria",
    es_propiedad_horizontal: bool = True,
) -> Dict[str, Any]:
    """
    Crea la estructura de una nueva propiedad y una copia independiente
    de la Lista de Chequeo de 48 verificaciones (CSV, MD y XLSX).
    Si modalidad != 'leasing', marca automáticamente los controles de leasing como 'No aplica' (PRUEBA 12).
    """
    raiz = Path(destino).resolve()
    resumen_dir = raiz / "00. Resumen ejecutivo"
    csv_destino = resumen_dir / "lista-chequeo.csv"
    xlsx_destino = resumen_dir / "lista-chequeo.xlsx"
    md_destino = resumen_dir / "lista-chequeo.md"
    copias = {
        "ficha-oportunidad.md": raiz / "01. Publicación y evaluación comercial" / "ficha-oportunidad.md",
        "hoja-terminos-comerciales.md": raiz / "06. Promesas y contratos" / "00-hoja-terminos-comerciales.md",
    }
    # Comprobar el conjunto completo antes de crear archivos en un expediente parcial.
    for ruta in (csv_destino, xlsx_destino, md_destino, *copias.values()):
        if ruta.exists() or ruta.is_symlink():
            raise FileExistsError(f"Ya existe {ruta.name}. Use --modo auditar o elija otra carpeta.")
    raiz.mkdir(parents=True, exist_ok=True)
    for carpeta in CARPETAS_ESTANDAR_13:
        (raiz / carpeta).mkdir(parents=True, exist_ok=True)

    plantillas = _ruta_plantillas()
    csv_base = plantillas / "lista-chequeo-48-verificaciones.csv"
    filas_out: List[Dict[str, str]] = []

    with csv_base.open("r", encoding="utf-8", newline="") as f:
        lector = csv.DictReader(f)
        campos = list(lector.fieldnames or [])
        for fila in lector:
            etapa = fila["Etapa"]
            id_chk = fila["ID"]
            if modalidad.lower() != "leasing" and (etapa == "06 Leasing" or id_chk == "CHK-40"):
                fila["Hecho"] = "FALSE"
                fila["No aplica"] = "TRUE"
                fila["Notas y enlace al soporte"] = (
                    f"No aplica: operación configurada en modalidad '{modalidad}' sin leasing habitacional."
                )
            if not es_propiedad_horizontal and etapa == "05 Copropiedad":
                fila["Hecho"] = "FALSE"
                fila["No aplica"] = "TRUE"
                fila["Notas y enlace al soporte"] = "No aplica: inmueble no sometido a régimen de Propiedad Horizontal."
            filas_out.append(fila)

    with csv_destino.open("x", encoding="utf-8", newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=campos)
        escritor.writeheader()
        escritor.writerows(filas_out)

    matriz_xlsx = [campos] + [[fila[c] for c in campos] for fila in filas_out]
    _escribir_xlsx_minimo(matriz_xlsx, xlsx_destino)

    no_aplica_cnt = sum(1 for r in filas_out if r["No aplica"].upper() == "TRUE")
    pendientes_cnt = sum(
        1 for r in filas_out if r["Hecho"].upper() != "TRUE" and r["No aplica"].upper() != "TRUE"
    )

    lineas_md = [
        f"# Lista de Chequeo — {nombre_propiedad}",
        "",
        f"- **Modalidad:** `{modalidad}` · **Propiedad Horizontal:** `{'Sí' if es_propiedad_horizontal else 'No'}`",
        f"- **Total controles:** `{len(filas_out)}` · **Activos pendientes:** `{pendientes_cnt}` · **Marcados No aplica:** `{no_aplica_cnt}`",
        "",
        "| ID | Hecho | No aplica | Etapa | Qué revisar | Soporte o criterio de cierre | Notas |",
        "| :--- | :---: | :---: | :--- | :--- | :--- | :--- |",
    ]
    for r in filas_out:
        h_box = "[x]" if r["Hecho"].upper() == "TRUE" else "[ ]"
        na_box = "[x]" if r["No aplica"].upper() == "TRUE" else "[ ]"
        lineas_md.append(
            f"| {r['ID']} | {h_box} | {na_box} | {r['Etapa']} | {r['Qué revisar']} | "
            f"{r['Soporte o criterio de cierre']} | {r['Notas y enlace al soporte']} |"
        )
    with md_destino.open("x", encoding="utf-8") as salida:
        salida.write("\n".join(lineas_md) + "\n")
    for plantilla, ruta in copias.items():
        with (plantillas / plantilla).open("rb") as origen, ruta.open("xb") as salida_binaria:
            shutil.copyfileobj(origen, salida_binaria)

    return {
        "propiedad": nombre_propiedad,
        "ruta_expediente": str(raiz),
        "modalidad": modalidad,
        "carpetas_creadas": CARPETAS_ESTANDAR_13,
        "total_verificaciones": len(filas_out),
        "verificaciones_no_aplica": no_aplica_cnt,
        "verificaciones_pendientes_activas": pendientes_cnt,
        "archivos_lista_chequeo": [str(csv_destino), str(xlsx_destino), str(md_destino)],
    }


def auditar_inventario_expediente(destino: str | Path) -> Dict[str, Any]:
    """
    Recorre en modo solo lectura la carpeta de una propiedad, calcula SHA-256 de cada archivo,
    identifica posibles duplicados por contenido y resume el avance de la lista de chequeo.
    """
    raiz = Path(destino).resolve()
    if not raiz.exists():
        raise FileNotFoundError(f"No existe el directorio del expediente: {raiz}")

    archivos_lista: List[Dict[str, Any]] = []
    por_hash: Dict[str, List[str]] = {}

    for p in sorted(raiz.rglob("*")):
        if not p.is_file() or p.name.startswith("."):
            continue
        rel = str(p.relative_to(raiz))
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        stat = p.stat()
        archivos_lista.append(
            {
                "ruta_relativa": rel,
                "tamano_bytes": stat.st_size,
                "modificado_utc": dt.datetime.fromtimestamp(stat.st_mtime, tz=dt.timezone.utc).isoformat(),
                "sha256": h,
            }
        )
        por_hash.setdefault(h, []).append(rel)

    duplicados = [{"sha256": k, "archivos": v} for k, v in por_hash.items() if len(v) > 1]

    resumen_checklist: Optional[Dict[str, int]] = None
    csv_chk = raiz / "00. Resumen ejecutivo" / "lista-chequeo.csv"
    if csv_chk.exists():
        verif = 0
        no_ap = 0
        pend = 0
        doble = 0
        with csv_chk.open("r", encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                h_ok = r.get("Hecho", "").upper() == "TRUE"
                na_ok = r.get("No aplica", "").upper() == "TRUE"
                if h_ok and na_ok:
                    doble += 1
                    pend += 1
                elif h_ok:
                    verif += 1
                elif na_ok:
                    no_ap += 1
                else:
                    pend += 1
        resumen_checklist = {
            "verificados": verif,
            "no_aplica": no_ap,
            "pendientes": pend,
            "doble_marca_invalida": doble,
        }

    return {
        "ruta_expediente": str(raiz),
        "total_archivos": len(archivos_lista),
        "grupos_duplicados_exactos": duplicados,
        "resumen_lista_chequeo": resumen_checklist,
        "archivos": archivos_lista,
    }


def generar_cierre_y_retrospectiva(destino: str | Path, datos_cierre: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consolida el cierre de una negociación (con compra o por desistimiento sin compra — PRUEBA 13),
    genera la retrospectiva en '13. Retrospectiva/retrospectiva-cierre.md', el índice SHA-256 de cierre
    y separa los aprendizajes particulares del caso frente a las mejoras propuestas al skill
    (sin modificar automáticamente las reglas permanentes del skill).
    """
    raiz = Path(destino).resolve()
    if not raiz.exists() or not any(raiz.iterdir()):
        iniciar_expediente_propiedad(
            destino=raiz,
            nombre_propiedad=datos_cierre.get("nombre_propiedad", "Propiedad en evaluación"),
            modalidad=datos_cierre.get("modalidad", "ordinaria"),
            es_propiedad_horizontal=bool(datos_cierre.get("es_propiedad_horizontal", True)),
        )
    else:
        for carpeta in ("13. Retrospectiva", "00. Resumen ejecutivo"):
            (raiz / carpeta).mkdir(exist_ok=True)

    nombre = datos_cierre.get("nombre_propiedad", "Propiedad")
    resultado = datos_cierre.get("resultado", "Desistimiento sin compra")
    se_compro = bool(datos_cierre.get("compra_realizada", False))
    promesa_firmada = bool(datos_cierre.get("promesa_firmada", False))
    desembolsos_compra = a_decimal(datos_cierre.get("desembolsos_precio_realizados_cop", 0))
    precio_total = a_decimal(datos_cierre.get("precio_total_negociado_cop", 0))
    exposicion_evitada = a_decimal(datos_cierre.get("capital_exposicion_evitada_cop", 0))

    pagos_proceso = datos_cierre.get("costos_proceso", [])
    total_costos_proceso = sum((a_decimal(p.get("monto_cop", 0)) for p in pagos_proceso), a_decimal(0))

    cronologia = datos_cierre.get("cronologia", [])
    riesgos_evitados = datos_cierre.get("riesgos_evitados", [])
    fricciones = datos_cierre.get("oportunidades_mejora_proceso", [])
    particularidades = datos_cierre.get("particularidades_propiedad", [])
    propuestas_skill = datos_cierre.get("propuestas_actualizacion_skill", [])

    lineas = [
        f"# Expediente de Cierre y Retrospectiva — {nombre}",
        "",
        f"- **Fecha de generación:** `{dt.date.today().isoformat()}`",
        f"- **Resultado final:** **{resultado}** (`compra_realizada = {'Sí' if se_compro else 'No'}`)",
        f"- **Promesa firmada:** `{'Sí' if promesa_firmada else 'No'}`",
        f"- **Recursos del precio desembolsados:** `{formatear_cop(desembolsos_compra)}` de `{formatear_cop(precio_total)}`",
        f"- **Exposición patrimonial riesgosa evitada:** `{formatear_cop(exposicion_evitada)}`",
        f"- **Costo total real del proceso de evaluación:** `{formatear_cop(total_costos_proceso)}`",
        "",
        "## 1. Pagos y Costos del Proceso Documentados",
        "| Fecha | Concepto | Beneficiario | Valor (COP) | Estado / Soporte |",
        "| :--- | :--- | :--- | ---: | :--- |",
    ]
    if pagos_proceso:
        for p in pagos_proceso:
            lineas.append(
                f"| {p.get('fecha', '-')} | {p.get('concepto', '-')} | {p.get('beneficiario', '-')} | "
                f"{formatear_cop(p.get('monto_cop', 0))} | {p.get('soporte', 'Registrado')} |"
            )
    else:
        lineas.append("| - | Sin pagos registrados | - | $0 | - |")

    lineas.extend(
        [
            "",
            "## 2. Cronología Consolidada y Decisiones",
        ]
    )
    for h in cronologia:
        lineas.append(f"- **{h.get('fecha', '-')}:** {h.get('evento', '')}")

    lineas.extend(["", "## 3. Riesgos Patrimoniales Evitados"])
    for r in riesgos_evitados:
        lineas.append(f"- {r}")

    lineas.extend(["", "## 4. Fricciones Detectadas y Preguntas que Habrían Acortado el Proceso"])
    for fr in fricciones:
        lineas.append(f"- {fr}")

    lineas.extend(
        [
            "",
            "## 5. Separación de Aprendizajes (Gobernanza del Skill)",
            "### A. Particularidades exclusivas de este inmueble (archivo local del caso)",
        ]
    )
    for part in particularidades:
        lineas.append(f"- {part}")

    lineas.extend(
        [
            "",
            "### B. Propuestas de mejora para la Lista de Chequeo o el Skill Permanente",
            "> **Control de gobernanza:** Estas propuestas NO modifican automáticamente las reglas permanentes del skill. Requieren revisión y autorización explícita del usuario.",
        ]
    )
    for prop in propuestas_skill:
        lineas.append(f"- **[Pendiente de aprobación]** {prop}")

    ruta_retro = raiz / "13. Retrospectiva" / "retrospectiva-cierre.md"
    ruta_retro.write_text("\n".join(lineas) + "\n", encoding="utf-8")

    inventario = auditar_inventario_expediente(raiz)
    ruta_inv_json = raiz / "00. Resumen ejecutivo" / "inventario-cierre-sha256.json"
    ruta_inv_json.write_text(json.dumps(inventario, ensure_ascii=False, indent=2), encoding="utf-8")

    return {
        "propiedad": nombre,
        "resultado": resultado,
        "compra_realizada": se_compro,
        "promesa_firmada": promesa_firmada,
        "costo_total_proceso_cop": float(total_costos_proceso),
        "costo_total_proceso_fmt": formatear_cop(total_costos_proceso),
        "capital_exposicion_evitada_fmt": formatear_cop(exposicion_evitada),
        "ruta_retrospectiva": str(ruta_retro),
        "ruta_inventario_sha256": str(ruta_inv_json),
        "total_archivos_respaldados": inventario["total_archivos"],
        "propuestas_skill_pendientes_aprobacion": propuestas_skill,
        "reglas_permanentes_modificadas_automaticamente": False,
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
        description="Inicia expedientes de 13 carpetas, audita inventario SHA-256 y genera cierre y retrospectiva."
    )
    parser.add_argument(
        "--modo",
        required=True,
        choices=["iniciar", "auditar", "cierre"],
        help="Acción a ejecutar sobre el expediente de la propiedad.",
    )
    parser.add_argument("--destino", required=True, help="Carpeta raíz del expediente de la propiedad.")
    parser.add_argument("--nombre", default="Propiedad en evaluación", help="Nombre identificador de la propiedad.")
    parser.add_argument(
        "--modalidad",
        default="ordinaria",
        choices=["ordinaria", "leasing", "hipoteca"],
        help="Modalidad jurídica inicial (en 'ordinaria' o 'hipoteca' marca 06 Leasing como No aplica).",
    )
    parser.add_argument("--sin-ph", action="store_true", help="Indica que el inmueble NO está en Propiedad Horizontal.")
    parser.add_argument("--datos", help="Archivo JSON con los datos de cierre para --modo cierre.")
    parser.add_argument("--json", action="store_true", help="Imprime salida en JSON.")
    args = parser.parse_args()

    if args.modo == "iniciar":
        try:
            res = iniciar_expediente_propiedad(
                destino=args.destino,
                nombre_propiedad=args.nombre,
                modalidad=args.modalidad,
                es_propiedad_horizontal=not args.sin_ph,
            )
        except FileExistsError as exc:
            parser.error(str(exc))
    elif args.modo == "auditar":
        res = auditar_inventario_expediente(args.destino)
    else:
        if not args.datos:
            parser.error("En --modo cierre debe indicar --datos <cierre.json>.")
        datos_c = json.loads(Path(args.datos).read_text(encoding="utf-8"))
        res = generar_cierre_y_retrospectiva(args.destino, datos_c)

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
