#!/usr/bin/env python3
"""
Extracción documental 100 % local (TXT/MD/HTML/DOCX/XLSX/PDF/OCR en macOS),
parser limpio de Certificados de Tradición y Libertad (SNR), matriz de consistencia
documental, auditoría probatoria de certificados de leasing y filtro de privacidad
para mensajes externos (Módulos 3, 5, 8 y 11).
Sin dependencias externas de pip (Python 3.10+ estándar + PDFKit/Vision nativo de macOS).
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from calcular_exposicion import a_decimal, formatear_cop, formatear_pct, normalizar_perfil

SWIFT_EXTRACTOR = r"""
import Foundation
import PDFKit
import Vision
import AppKit

let args = CommandLine.arguments
guard args.count >= 2 else { exit(1) }
let path = args[1]
let url = URL(fileURLWithPath: path)
let ext = url.pathExtension.lowercased()

func ocrCGImage(_ cgImage: CGImage) -> String {
    let request = VNRecognizeTextRequest()
    request.recognitionLevel = .accurate
    request.recognitionLanguages = ["es-ES", "en-US"]
    request.usesLanguageCorrection = true
    let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
    do {
        try handler.perform([request])
        guard let obs = request.results else { return "" }
        return obs.compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n")
    } catch {
        return ""
    }
}

if ext == "pdf" {
    guard let doc = PDFDocument(url: url) else {
        fputs("ERROR_PDF\n", stderr)
        exit(2)
    }
    for i in 0..<doc.pageCount {
        guard let page = doc.page(at: i) else { continue }
        var txt = (page.string ?? "").trimmingCharacters(in: .whitespacesAndNewlines)
        if txt.count < 40 {
            let rect = page.bounds(for: .mediaBox)
            let scale: CGFloat = 2.0
            let width = Int(max(1, rect.width * scale))
            let height = Int(max(1, rect.height * scale))
            if let cs = CGColorSpace(name: CGColorSpace.sRGB),
               let ctx = CGContext(data: nil, width: width, height: height, bitsPerComponent: 8, bytesPerRow: 0, space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) {
                ctx.setFillColor(CGColor(red: 1, green: 1, blue: 1, alpha: 1))
                ctx.fill(CGRect(x: 0, y: 0, width: width, height: height))
                ctx.scaleBy(x: scale, y: scale)
                page.draw(with: .mediaBox, to: ctx)
                if let cg = ctx.makeImage() {
                    let ocrTxt = ocrCGImage(cg).trimmingCharacters(in: .whitespacesAndNewlines)
                    if ocrTxt.count > txt.count { txt = ocrTxt }
                }
            }
        }
        print("[PAGINA \(i + 1)]")
        print(txt)
    }
} else {
    guard let img = NSImage(contentsOf: url),
          let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        fputs("ERROR_IMG\n", stderr)
        exit(3)
    }
    print("[PAGINA 1]")
    print(ocrCGImage(cg))
}
"""


def _extraer_docx(ruta: Path) -> str:
    bloques: List[str] = []
    with zipfile.ZipFile(ruta, "r") as zf:
        if "word/document.xml" not in zf.namelist():
            return ""
        raiz = ET.fromstring(zf.read("word/document.xml"))
        ns = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
        for p in raiz.iter(f"{ns}p"):
            textos = [t.text for t in p.iter(f"{ns}t") if t.text]
            if textos:
                bloques.append("".join(textos))
    return "\n".join(bloques)


def _extraer_xlsx(ruta: Path) -> str:
    lineas: List[str] = []
    with zipfile.ZipFile(ruta, "r") as zf:
        shared: List[str] = []
        ns = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
        if "xl/sharedStrings.xml" in zf.namelist():
            s_root = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in s_root.findall(f"{ns}si"):
                shared.append("".join(t.text or "" for t in si.iter(f"{ns}t")))
        hojas = sorted(n for n in zf.namelist() if n.startswith("xl/worksheets/sheet") and n.endswith(".xml"))
        for idx, h in enumerate(hojas, start=1):
            lineas.append(f"[HOJA {idx}]")
            h_root = ET.fromstring(zf.read(h))
            for row in h_root.iter(f"{ns}row"):
                celdas: List[str] = []
                for c in row.findall(f"{ns}c"):
                    tipo = c.attrib.get("t", "")
                    v_el = c.find(f"{ns}v")
                    is_el = c.find(f"{ns}is")
                    if tipo == "s" and v_el is not None and v_el.text is not None:
                        pos = int(v_el.text)
                        celdas.append(shared[pos] if 0 <= pos < len(shared) else "")
                    elif tipo == "inlineStr" and is_el is not None:
                        celdas.append("".join(t.text or "" for t in is_el.iter(f"{ns}t")))
                    elif v_el is not None and v_el.text is not None:
                        celdas.append(v_el.text)
                if any(x.strip() for x in celdas):
                    lineas.append("\t".join(celdas))
    return "\n".join(lineas)


def extraer_texto_local(ruta_archivo: str | Path) -> str:
    """Extrae texto localmente sin subir documentos a servicios externos."""
    ruta = Path(ruta_archivo)
    if not ruta.exists():
        raise FileNotFoundError(f"No existe el archivo: {ruta}")
    ext = ruta.suffix.lower()

    if ext in (".txt", ".md", ".csv", ".tsv", ".json"):
        return ruta.read_text(encoding="utf-8", errors="replace")
    if ext in (".html", ".htm"):
        bruto = ruta.read_text(encoding="utf-8", errors="replace")
        sin_scripts = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", bruto, flags=re.S | re.I)
        texto = re.sub(r"<[^>]+>", " ", sin_scripts)
        return html.unescape(re.sub(r"\s+", " ", texto)).strip()
    if ext == ".docx":
        return _extraer_docx(ruta)
    if ext == ".xlsx":
        return _extraer_xlsx(ruta)
    if ext in (".pdf", ".png", ".jpg", ".jpeg", ".webp", ".heic", ".tif", ".tiff"):
        # 1. En PDF, intentar librerías Python opcionales si están instaladas (multiplataforma)
        if ext == ".pdf":
            try:
                import pypdf  # type: ignore

                lector = pypdf.PdfReader(str(ruta))
                paginas = [
                    f"[PAGINA {i + 1}]\n{(p.extract_text() or '').strip()}"
                    for i, p in enumerate(lector.pages)
                ]
                texto_pypdf = "\n".join(paginas).strip()
                if len(re.sub(r"\[PAGINA \d+\]|\s+", "", texto_pypdf)) >= 40:
                    return texto_pypdf
            except Exception:
                pass
            try:
                import fitz  # type: ignore  # PyMuPDF

                with fitz.open(str(ruta)) as doc:
                    paginas = [f"[PAGINA {i + 1}]\n{page.get_text().strip()}" for i, page in enumerate(doc)]
                texto_fitz = "\n".join(paginas).strip()
                if len(re.sub(r"\[PAGINA \d+\]|\s+", "", texto_fitz)) >= 40:
                    return texto_fitz
            except Exception:
                pass

        # 2. En macOS, usar PDFKit + Vision OCR nativo (sin dependencias externas)
        swift_bin = shutil.which("swift") if sys.platform == "darwin" else None
        if swift_bin:
            proc = subprocess.run(
                [swift_bin, "-e", SWIFT_EXTRACTOR, str(ruta)],
                capture_output=True,
                text=True,
                timeout=120,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                return proc.stdout

        # 3. En Linux/Windows/macOS, usar pdftotext (Poppler) o tesseract si están instalados
        if ext == ".pdf" and shutil.which("pdftotext"):
            proc = subprocess.run(
                ["pdftotext", "-layout", str(ruta), "-"],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                return proc.stdout
        if ext != ".pdf" and shutil.which("tesseract"):
            proc = subprocess.run(
                ["tesseract", str(ruta), "stdout", "-l", "spa"],
                capture_output=True,
                text=True,
                timeout=60,
            )
            if proc.returncode == 0 and proc.stdout.strip():
                return proc.stdout

        raise RuntimeError(
            f"No fue posible extraer texto localmente de '{ruta.name}'. "
            "En Claude, Gemini o Codex puede leer el PDF/imagen directamente con la herramienta multimodal "
            "nativa del agente, o instalar pypdf/poppler (pdftotext) en Linux/Windows."
        )
    if shutil.which("textutil") and ext in (".doc", ".rtf"):
        proc = subprocess.run(
            ["textutil", "-convert", "txt", "-stdout", str(ruta)],
            capture_output=True,
            text=True,
            timeout=30,
        )
        if proc.returncode == 0:
            return proc.stdout
    return ruta.read_text(encoding="utf-8", errors="replace")


def _normalizar_busqueda(texto: str) -> str:
    """Conserva la ñ y no modifica la transcripción que se usa como evidencia."""
    return unicodedata.normalize("NFC", texto).casefold().translate(str.maketrans("áéíóúü", "aeiouu"))


def parsear_ctl_snr(texto: str) -> Dict[str, Any]:
    """
    Parser limpio (clean-room) para Certificados de Tradición y Libertad expedidos por la SNR en Colombia.
    Extrae cabecera, áreas por piso, coeficiente, anotaciones, titulares actuales ('X'),
    falsa tradición ('I'), hipotecas vigentes vs. canceladas, embargos y servidumbres.
    """
    limpio = re.sub(
        r"SUPERINTENDENCIA DE NOTARIADO Y REGISTRO(?: LA GUARDA DE LA FE PUBLICA)?[^\n]*",
        "",
        unicodedata.normalize("NFC", texto),
    )

    def _buscar(patron: str, flags: int = re.I) -> Optional[str]:
        m = re.search(patron, limpio, flags)
        return m.group(1).strip() if m else None

    matricula = _buscar(r"Nro\s*Matr[íi]cula:\s*([0-9A-Za-z-]+)") or _buscar(
        r"Matr[íi]cula\s*Inmobiliaria[:\s]+([0-9]{3}-[0-9]+)"
    )
    estado_folio = _buscar(r"ESTADO\s+DEL\s+FOLIO:\s*([A-ZÁÉÍÓÚ]+)")
    cod_catastral = _buscar(r"C[ÓO]DIGO\s+CATASTRAL:\s*([0-9A-Za-z]+?)(?:C[ÓO]D\s+CATASTRAL|\s|$)")
    nupre = _buscar(r"NUPRE:\s*([0-9A-Za-z]+)")
    circulo = _buscar(r"C[ÍI]RCULO\s+REGISTRAL:\s*([^\n]+?)(?:DEPTO:|\n)")
    matriz = _buscar(r"MATR[ÍI]CULA\s+ABIERTA\s+CON\s+BASE\s+EN[^\n]*\n\s*([0-9]{3}\s*-\s*[0-9]+)")
    if matriz:
        matriz = re.sub(r"\s+", "", matriz)

    # Cabida y áreas en descripción
    cabida_match = re.search(
        r"DESCRIPCI[ÓO]N:\s*CABIDA\s+Y\s+LINDEROS\s*(.*?)(?:[ÁA]REA\s+Y\s+COEFICIENTE|COMPLEMENTACI[ÓO]N:)",
        limpio,
        re.S | re.I,
    )
    cabida_txt = _normalizar_busqueda(cabida_match.group(1)) if cabida_match else ""

    area_lote = None
    m_lote = re.search(r"LOTE[^\n]{0,80}?AREA\s+DE\s+([0-9]+(?:[.,][0-9]+)?)\s*M(?:TS?\.?2|2)", cabida_txt, re.I)
    if m_lote:
        area_lote = float(m_lote.group(1).replace(",", "."))

    areas_pisos: List[float] = []
    for mp in re.finditer(
        r"AREA\s+CONSTR?UIDA\s+EN\s+EL\s+(?:PRIMER|SEGUNDO|TERCER|[0-9]+)\s+PISO\s+DE\s+([0-9]+(?:[.,][0-9]+)?)",
        cabida_txt,
        re.I,
    ):
        areas_pisos.append(float(mp.group(1).replace(",", ".")))
    suma_pisos = round(sum(areas_pisos), 2) if areas_pisos else None

    coef = None
    m_coef = re.search(r"COEFICIENTE(?:\s+DE\s+PROPIEDAD)?\s*[:\s]\s*([0-9]+(?:[.,][0-9]+)?)\s*%", cabida_txt, re.I)
    if m_coef:
        coef = float(m_coef.group(1).replace(",", "."))

    # Anotaciones
    encabezado = r"ANOTACI[ÓO]N\s*:\s*(?:Nro\.?|No\.?|N[°º])\s*"
    total_impreso = _buscar(r"NRO\.?\s+TOTAL\s+DE\s+ANOTACIONES\s*:\s*\**\s*(\d+)")
    declarado = int(total_impreso) if total_impreso is not None else None
    bloques_anot = list(
        re.finditer(
            encabezado + r"(\d+)\s+Fecha:\s*([0-9/-]+)\s+Radicaci[óo]n:\s*([^\n]+)\n"
            r"(.*?)(?=" + encabezado + r"|NRO\.?\s+TOTAL\s+DE\s+ANOTACIONES|SALVEDADES:|FIN\s+DE\s+ESTE\s+DOCUMENTO|$)",
            limpio,
            re.S | re.I,
        )
    )

    anotaciones: List[Dict[str, Any]] = []
    canceladas: Dict[int, int] = {}

    for b in bloques_anot:
        nro = int(b.group(1))
        fecha = b.group(2).strip()
        rad = b.group(3).strip()
        cuerpo = b.group(4)

        doc_m = re.search(r"Doc:\s*(.*?)(?:VALOR\s+ACTO:|\n)", cuerpo, re.I)
        val_m = re.search(r"VALOR\s+ACTO:\s*\$\s*([0-9.,]+)", cuerpo, re.I)
        esp_m = re.search(r"ESPECIFICACI[ÓO]N:\s*(.*?)(?:PERSONAS\s+QUE\s+INTERVIENEN|\n|$)", cuerpo, re.S | re.I)
        especificacion = re.sub(r"\s+", " ", esp_m.group(1)).strip() if esp_m else ""

        titulares_x: List[str] = []
        falsa_tradicion_i: List[str] = []
        for linea in cuerpo.splitlines():
            ls = linea.strip()
            if ls.startswith(("A:", "DE:")):
                if re.search(r"(?:\bX\s*$|NIT#?\s*[0-9]+X\b|CC#?\s*[0-9]+\s*X\b)", ls):
                    if ls.startswith("A:"):
                        titulares_x.append(ls[2:].strip())
                if re.search(r"(?:\bI\s*$|CC#?\s*[0-9]+\s*I\b)", ls):
                    falsa_tradicion_i.append(ls)

        esp_up = _normalizar_busqueda(especificacion).upper()
        es_cancelacion = "CANCELACION" in esp_up or "DESAFECTAC" in esp_up
        cancela_nro = None
        if es_cancelacion:
            mc = re.search(r"ANOTACI[ÓO]N\s*N[°ºo.]*\s*0*([0-9]+)", especificacion, re.I)
            if mc:
                cancela_nro = int(mc.group(1))
                canceladas[cancela_nro] = nro

        anotaciones.append(
            {
                "numero": nro,
                "fecha": fecha,
                "radicacion": rad,
                "documento": doc_m.group(1).strip() if doc_m else "",
                "valor_acto": val_m.group(1).strip() if val_m else "0",
                "especificacion": especificacion,
                "adquirentes_dominio_x": titulares_x,
                "falsa_tradicion_i": falsa_tradicion_i,
                "es_modo_adquisicion": "MODO DE ADQUISICION" in esp_up or "COMPRAVENTA" in esp_up or "TRANSFERENCIA DE DOMINIO" in esp_up,
                "es_hipoteca": "HIPOTECA" in esp_up and not es_cancelacion,
                "es_embargo_o_cautelar": not es_cancelacion and any(k in esp_up for k in ("EMBARGO", "DEMANDA", "CAUTELAR", "PROHIBICION")),
                "es_servidumbre": "SERVIDUMBRE" in esp_up and not es_cancelacion,
                "es_propiedad_horizontal": "PROPIEDAD HORIZONTAL" in esp_up,
                "es_afectacion_o_patrimonio": not es_cancelacion and any(k in esp_up for k in ("VIVIENDA FAMILIAR", "PATRIMONIO DE FAMILIA")),
                "es_cancelacion": es_cancelacion,
                "cancela_anotacion": cancela_nro,
            }
        )

    propietarios_actuales: List[str] = []
    for a in reversed(anotaciones):
        if a["es_modo_adquisicion"] and a["adquirentes_dominio_x"]:
            propietarios_actuales = a["adquirentes_dominio_x"]
            break

    hipotecas_vigentes = [a for a in anotaciones if a["es_hipoteca"] and a["numero"] not in canceladas]
    embargos_vigentes = [a for a in anotaciones if a["es_embargo_o_cautelar"] and a["numero"] not in canceladas]
    servidumbres_vigentes = [a for a in anotaciones if a["es_servidumbre"] and a["numero"] not in canceladas]
    afectaciones_vigentes = [a for a in anotaciones if a["es_afectacion_o_patrimonio"] and a["numero"] not in canceladas]
    hay_falsa_tradicion = any(a["falsa_tradicion_i"] or "falsa tradicion" in _normalizar_busqueda(a["especificacion"]) for a in anotaciones)
    problemas = []
    if declarado is None or declarado != len(anotaciones):
        problemas.append(f"Total impreso {declarado if declarado is not None else 'ilegible'}, leídas {len(anotaciones)}.")
    if any(a["numero"] != pos or not a["especificacion"] for pos, a in enumerate(anotaciones, 1)):
        problemas.append("Secuencia de anotaciones interrumpida o especificación ilegible.")
    if len(re.findall(encabezado, limpio, re.I)) != len(anotaciones):
        problemas.append("Hay encabezados que no se pudieron interpretar.")
    if problemas:
        problemas.append("Lectura incompleta. Revisar el folio original antes de concluir titularidad o gravámenes.")

    return {
        "matricula": matricula,
        "circulo_registral": circulo,
        "estado_folio": estado_folio,
        "codigo_catastral": cod_catastral,
        "nupre": nupre,
        "matricula_matriz": matriz,
        "area_lote_m2": area_lote,
        "areas_pisos_m2": areas_pisos,
        "suma_areas_pisos_m2": suma_pisos,
        "coeficiente_pct": coef,
        "total_anotaciones": len(anotaciones),
        "total_anotaciones_declaradas": declarado,
        "lectura_completa": not problemas,
        "alertas": problemas,
        "propietarios_actuales": propietarios_actuales if not problemas else None,
        "hipotecas_vigentes": hipotecas_vigentes if not problemas else None,
        "embargos_vigentes": embargos_vigentes if not problemas else None,
        "servidumbres_vigentes": servidumbres_vigentes if not problemas else None,
        "afectaciones_vigentes": afectaciones_vigentes if not problemas else None,
        "anotaciones_canceladas_mapa": canceladas,
        "alerta_falsa_tradicion": hay_falsa_tradicion if not problemas or hay_falsa_tradicion else None,
        "anotaciones": anotaciones,
    }


def validar_consistencia_documental(expediente: Dict[str, Any]) -> Dict[str, Any]:
    """
    Cruza datos clave entre documentos del inmueble (publicación comercial, escritura/RPH,
    folio de matrícula, predial, leasing y promesa) y construye la Matriz de Consistencia Documental.
    """
    expediente = normalizar_perfil(expediente)
    matriz: List[Dict[str, Any]] = []
    precio_inmueble = a_decimal(expediente.get("precio_inmueble_cop", 0))

    # 1. Áreas construidas y de lote (PRUEBA 4)
    areas = expediente.get("areas_construidas_m2", [])
    # Formato esperado: [{"fuente": "Publicación comercial (pág. 1)", "area_m2": 151}, ...]
    if len(areas) >= 2:
        ordenadas = sorted(areas, key=lambda x: float(x["area_m2"]), reverse=True)
        for i in range(len(ordenadas) - 1):
            doc_a = ordenadas[i]
            doc_b = ordenadas[i + 1]
            a_val = Decimal(str(doc_a["area_m2"]))
            b_val = Decimal(str(doc_b["area_m2"]))
            if a_val != b_val:
                dif = a_val - b_val
                pct_dif = ((dif / b_val) * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                es_comercial = any(
                    k in doc_a["fuente"].lower() for k in ("comercial", "publicaci", "portal", "ficha", "anuncio")
                )
                impacto_m2 = ""
                if precio_inmueble > 0:
                    pm2_a = precio_inmueble / a_val
                    pm2_b = precio_inmueble / b_val
                    impacto_m2 = (
                        f" El $/m² pasa de {formatear_cop(pm2_a)}/m² a {formatear_cop(pm2_b)}/m²."
                    )
                clasificacion = (
                    "Sospecha (posible inflación comercial o ampliación sin protocolizar)"
                    if es_comercial
                    else "Discrepancia descriptiva (verificar balcón/cuadro de áreas en RPH)"
                )
                riesgo = "🟠 Medio-alto" if es_comercial else "🟡 Medio"
                matriz.append(
                    {
                        "dato": "Área construida (m²)",
                        "documento_a": f"{doc_a['fuente']}: {a_val} m²",
                        "documento_b": f"{doc_b['fuente']}: {b_val} m²",
                        "diferencia": f"{dif} m² ({formatear_pct(pct_dif)}).{impacto_m2}",
                        "clasificacion": clasificacion,
                        "riesgo": riesgo,
                        "accion_recomendada": (
                            "Solicitar planos aprobados, cuadro de áreas del RPH, licencias de reformas y medir en visita "
                            "técnica antes de aceptar compra como cuerpo cierto."
                        ),
                        "responsable": "Compradores / Inspector técnico / Vendedor",
                        "estado": "Pendiente",
                    }
                )

    areas_lote = expediente.get("areas_lote_m2", [])
    if len(areas_lote) >= 2:
        la, lb = areas_lote[0], areas_lote[1]
        va, vb = Decimal(str(la["area_m2"])), Decimal(str(lb["area_m2"]))
        if va != vb:
            matriz.append(
                {
                    "dato": "Área de lote (m²)",
                    "documento_a": f"{la['fuente']}: {va} m²",
                    "documento_b": f"{lb['fuente']}: {vb} m²",
                    "diferencia": f"{abs(va - vb)} m² de diferencia.",
                    "clasificacion": "Discrepancia",
                    "riesgo": "🟡 Medio",
                    "accion_recomendada": "Verificar polígono y linderos en escritura del RPH frente a cerramiento físico.",
                    "responsable": "Abogada / Inspector técnico",
                    "estado": "Pendiente",
                }
            )

    # 2. Códigos catastrales / NUPRE / titulares prediales (PRUEBA 5)
    codigos = expediente.get("codigos_catastrales", [])
    if len(codigos) >= 2:
        base_c = codigos[0]
        for otro_c in codigos[1:]:
            c1 = str(base_c["codigo"]).strip()
            c2 = str(otro_c["codigo"]).strip()
            if c1 != c2:
                matriz.append(
                    {
                        "dato": "Código / Cédula catastral",
                        "documento_a": f"{base_c['fuente']}: {c1}",
                        "documento_b": f"{otro_c['fuente']}: {c2}",
                        "diferencia": "Códigos catastrales no coinciden dígito a dígito.",
                        "clasificacion": "Discrepancia catastral-registral",
                        "riesgo": "🟠 Medio-alto",
                        "accion_recomendada": (
                            "Revisar salvedades ICARE en CTL, solicitar estado de cuenta consolidado en Hacienda Municipal, "
                            "gestionar actualización catastral y exigir paz y salvo predial y de valorización al escriturar."
                        ),
                        "responsable": "Vendedor / Abogada",
                        "estado": "Pendiente",
                    }
                )

    titular_ctl = str(expediente.get("propietario_ctl", "")).strip()
    titulares_predial = expediente.get("titulares_predial", [])
    if titular_ctl and titulares_predial:
        texto_pred = ", ".join(titulares_predial)
        if titular_ctl.lower() not in texto_pred.lower():
            matriz.append(
                {
                    "dato": "Titular en factura de Impuesto Predial",
                    "documento_a": f"Certificado de Tradición (CTL): {titular_ctl}",
                    "documento_b": f"Factura(s) Impuesto Predial: {texto_pred}",
                    "diferencia": "El cobro predial aún figura a nombre de propietarios anteriores.",
                    "clasificacion": "Discrepancia fiscal/administrativa",
                    "riesgo": "🟡 Medio",
                    "accion_recomendada": "Actualizar sujeto pasivo ante Hacienda/Catastro y verificar paz y salvo consolidado.",
                    "responsable": "Vendedor",
                    "estado": "Pendiente",
                }
            )

    # 3. Vendedor comercial vs. Propietario inscrito en CTL
    vendedor_comercial = str(expediente.get("vendedor_comercial", "")).strip()
    modalidad = str(expediente.get("modalidad", "ordinaria")).lower()
    if titular_ctl and vendedor_comercial and titular_ctl.lower() != vendedor_comercial.lower():
        es_leasing = modalidad == "leasing"
        matriz.append(
            {
                "dato": "Titularidad del derecho real de dominio",
                "documento_a": f"CTL vigente: {titular_ctl} (100 % dominio)",
                "documento_b": f"Oferta / Promesa: {vendedor_comercial}",
                "diferencia": (
                    "Quien negocia es locatario, no propietario inscrito; la transferencia exige aceptación y escritura del banco."
                    if es_leasing
                    else "Quien ofrece vender NO figura como propietario inscrito en el folio de matrícula."
                ),
                "clasificacion": (
                    "Condición estructural de leasing (requiere aval bancario)"
                    if es_leasing
                    else "Problema jurídico confirmado"
                ),
                "riesgo": "🟠 Medio-alto" if es_leasing else "🔴 Alto",
                "accion_recomendada": (
                    "Estructurar acuerdo de cesión de opción de adquisición sujeto a aceptación expresa y escrita del banco titular."
                    if es_leasing
                    else "Bloquear cualquier firma o giro hasta acreditar titularidad o poder legítimo del propietario inscrito."
                ),
                "responsable": "Abogada / Entidad financiera",
                "estado": "Abierto",
            }
        )

    # 4. Paridad de co-compradores (50 % / 50 % = 100 %)
    compradores = expediente.get("compradores", [])
    if compradores:
        porcentajes = [a_decimal(c["porcentaje"], moneda=False) for c in compradores]
        suma_pct = sum(porcentajes)
        if suma_pct != Decimal("100") or any(not 0 < p <= 100 for p in porcentajes):
            matriz.append(
                {
                    "dato": "Porcentajes de participación compradores",
                    "documento_a": "Ficha compradores",
                    "documento_b": f"Suma declarada: {suma_pct} %",
                    "diferencia": "Cada participación debe ser positiva y las participaciones deben sumar 100 %.",
                    "clasificacion": "Discrepancia de porcentajes",
                    "riesgo": "🔴 Alto",
                    "accion_recomendada": "Corregir porcentajes exactos de adquisición para que sumen 100 %.",
                    "responsable": "Compradores / Abogada",
                    "estado": "Abierto",
                }
            )
        docs_revision_co = expediente.get("documentos_con_compradores", [])
        nombres_esperados = [str(c["nombre"]) for c in compradores if c.get("nombre")]
        for d in docs_revision_co:
            mencionados = " ".join(d.get("compradores_mencionados", [])).lower()
            faltantes = [n for n in nombres_esperados if n.lower() not in mencionados]
            if faltantes:
                matriz.append(
                    {
                        "dato": "Inclusión de todos los co-compradores",
                        "documento_a": f"Compradores previstos: {', '.join(nombres_esperados)}",
                        "documento_b": f"{d['fuente']}: menciona {', '.join(d.get('compradores_mencionados', []))}",
                        "diferencia": f"Omite a: {', '.join(faltantes)}.",
                        "clasificacion": "Discrepancia material",
                        "riesgo": "🟠 Medio-alto",
                        "accion_recomendada": "Exigir que toda aprobación bancaria, concepto, promesa y escritura incluya a ambos compradores.",
                        "responsable": "Abogada / Banco",
                        "estado": "Abierto",
                    }
                )

    return {
        "total_hallazgos": len(matriz),
        "matriz_consistencia": matriz,
    }


_NEGATIVA = re.compile(
    r"\b(?:no(?!\s*(?:\.|\d))|nunca|niega|deniega|denegad[ao]|negad[ao]|rechaz\w*|"
    r"revoc\w*|improcedente|desfavorable|sin (?:autorizacion|aproba\w+|aceptacion|cancelacion|paz y salvo))\b"
)
_PENDIENTE = re.compile(
    r"\b(?:pendiente|estudio|tramite|borrador|condicion\w*|sujet[oa]s?|"
    r"podr\w+|debera|previa|una vez|cuando|hasta que|en caso de|por confirmar|provisional)\b"
    r"|\b(?:solicit\w*(?!\s+de\b)|radicad[ao](?!\s+bajo\s+(?:el\s+)?no\.?))\b"
)
_SI_CONDICIONAL = re.compile(r"\bsi\b", re.I)
_CESION = re.compile(r"\b(?:cesion|ceder|cesionari[oa]s?)\b")
_ACEPTACION = re.compile(
    r"\b(?:acepta|aceptamos|ha aceptado|aprueba|aprobamos|ha aprobado|autoriza|autorizamos|"
    r"ha autorizado|(?:fue|queda|ha sido|se encuentra|esta) (?:expresamente )?(?:aceptada|aprobada|autorizada))\b"
)
_CANCELACION = re.compile(r"\b(?:paz y salvo|cancelacion total|extinguid[ao]|cancelad[ao])\b")


def _cobertura_compradores(texto: str, compradores: List[Dict[str, Any]], numero: int) -> bool:
    """Compara las participaciones con el texto de la aceptación, no con el de otras cartas."""
    if numero < 1 or (compradores and len(compradores) != numero):
        return False
    if numero > 1 and re.search(r"\b(?:un[ao]? sol[oa]|solo un[ao]?|unic[oa] beneficiari[oa])\b", texto):
        return False
    if not compradores:
        return numero == 1 or (numero == 2 and bool(re.search(r"\b(?:ambos|ambas|los dos|las dos)\b", texto)))

    nombres = [_normalizar_busqueda(c.get("nombre", "")).strip() for c in compradores]
    if not all(nombres) or len(set(nombres)) != numero:
        return False
    participaciones = [a_decimal(c["porcentaje"], moneda=False) for c in compradores]
    if sum(participaciones) != 100 or min(participaciones) <= 0:
        return False
    for nombre, porcentaje in zip(nombres, participaciones):
        m = re.search(r"(?<!\w)" + re.escape(nombre) + r"(?!\w)", texto)
        if not m:
            return False
        if numero > 1:
            # Solo vincular un porcentaje contiguo al nombre que lo precede.
            p = re.match(r"[\s,:(-]*(?:con\s+)?(?:el\s+)?(\d+(?:[.,]\d+)?)\s*%", texto[m.end():])
            if not p or a_decimal(p[1], moneda=False) != porcentaje:
                return False
    return True


def _estado_documental(estados: set[str]) -> str:
    if "aceptado" in estados and len(estados) > 1:
        return "contradictorio"
    if "negado" in estados:
        return "negado"
    return next(iter(estados), "sin_soporte")


def auditar_certificados_leasing(datos: Dict[str, Any]) -> Dict[str, Any]:
    """
    Audita el alcance probatorio real de certificados y cartas de un leasing habitacional
    (o marca NO_APLICA cuando es compraventa ordinaria). Cubre PRUEBA 8 y PRUEBA 12.
    """
    modalidad = str(datos.get("modalidad", "leasing")).lower().strip()
    if modalidad != "leasing" or datos.get("leasing_no_aplica", False):
        return {
            "modalidad": modalidad,
            "estado_seccion_leasing": "NO_APLICA",
            "mensaje": "Compraventa sin leasing habitacional: la sección 06 Leasing se marca como 'No aplica'.",
            "demuestra_cancelacion_total": None,
            "demuestra_aceptacion_cesion": None,
            "alertas": [],
        }

    compradores = normalizar_perfil(datos).get("compradores", [])
    numero = int(datos.get("numero_compradores", len(compradores) or 2))
    estados_cesion: set[str] = set()
    estados_cancelacion: set[str] = set()
    coberturas: List[bool] = []
    evaluacion_individual: List[Dict[str, Any]] = []
    demuestra_al_dia = tiene_saldo_corte = tiene_liquidacion_definitiva_opcion = False
    for cert in datos.get("certificados", []):
        original = str(cert.get("texto", ""))
        solicitud = bool(re.search(
            r"\b(?:solicito|solicitamos|asunto\s*:\s*solicitud|respetuosamente manifiesto)\b",
            _normalizar_busqueda(original),
        ))
        acredita, no_acredita, evidencias = [], [], []
        # Separar frases sin romper decimales ni el "No." de las obligaciones.
        partes = re.split(r"(?<!\b[Nn][Oo]\.)(?<=[.!?;])\s+", original)
        for parte in partes:
            texto = " ".join(_normalizar_busqueda(parte).split())
            if not texto:
                continue
            negado = bool(_NEGATIVA.search(texto))
            # Evaluar 'si' condicional sobre la frase con tildes para no confundirlo con 'sí' afirmativo.
            si_condicional = bool(_SI_CONDICIONAL.search(unicodedata.normalize("NFC", parte)))
            pendiente = solicitud or bool(_PENDIENTE.search(texto)) or si_condicional or "?" in texto
            estado = "negado" if negado else "pendiente" if pendiente else "aceptado"
            if "al dia" in texto and estado == "aceptado":
                demuestra_al_dia = True
                acredita.append("Cuotas al día según la carta.")
                no_acredita.append("Estar al día no acredita cancelación total ni cesión.")
            if "saldo al corte" in texto or ("saldo" in texto and not re.search(r"liquidacion definitiva|paz y salvo", texto)):
                tiene_saldo_corte = True
                acredita.append("Referencia a un saldo al corte.")
                no_acredita.append("Un saldo de referencia no sustituye la liquidación de la opción.")
            if "liquidacion definitiva" in texto and "opcion" in texto and estado == "aceptado":
                tiene_liquidacion_definitiva_opcion = True
                acredita.append("Mención de liquidación definitiva de la opción. Revisar fecha y desglose.")

            if _CANCELACION.search(texto):
                confirma = "paz y salvo" in texto and re.search(r"\b(?:cancelacion total|extinguid[ao]|cancelad[ao])\b", texto)
                resultado = estado if confirma or negado else "pendiente"
                estados_cancelacion.add(resultado)
                evidencias.append({"dato": "cancelacion", "estado": resultado, "cita": parte.strip()})
                if resultado == "aceptado":
                    acredita.append("La carta afirma cancelación total y paz y salvo.")
                else:
                    no_acredita.append("La carta no confirma la cancelación total.")

            if _CESION.search(texto):
                resultado = estado if _ACEPTACION.search(texto) or negado else "pendiente"
                estados_cesion.add(resultado)
                evidencias.append({"dato": "cesion", "estado": resultado, "cita": parte.strip()})
                if resultado == "aceptado":
                    coberturas.append(_cobertura_compradores(texto, compradores, numero))
                    acredita.append("La carta contiene una aceptación de cesión.")
                else:
                    no_acredita.append("La carta no acredita aceptación de la cesión.")

        evaluacion_individual.append({
            "documento": cert.get("nombre", "Documento bancario"),
            "pagina": cert.get("pagina"),
            "fecha": cert.get("fecha"),
            "que_acredita": acredita,
            "que_no_acredita": no_acredita,
            "evidencias": evidencias,
        })

    estado_cesion = _estado_documental(estados_cesion)
    estado_cancelacion = _estado_documental(estados_cancelacion)
    demuestra_cancelacion_total = estado_cancelacion == "aceptado"
    demuestra_aceptacion_cesion = estado_cesion == "aceptado"
    incluye_todos_compradores = demuestra_aceptacion_cesion and bool(coberturas) and all(coberturas)
    alertas = []
    if demuestra_al_dia and not demuestra_cancelacion_total:
        alertas.append("🔴 Las cuotas al día no acreditan la cancelación total del leasing.")
    if not demuestra_cancelacion_total:
        alertas.append(f"🔴 Verificar cancelación total y paz y salvo. Estado documental — {estado_cancelacion}.")
    if not demuestra_aceptacion_cesion:
        alertas.append(f"🔴 Verificar la aceptación de la cesión por el banco. Estado documental — {estado_cesion}.")
    elif not incluye_todos_compradores:
        alertas.append("🔴 Confirmar beneficiarios y porcentajes de todos los compradores con el banco.")
    if tiene_saldo_corte and not tiene_liquidacion_definitiva_opcion:
        alertas.append("🟠 Falta verificar la liquidación definitiva de la opción para la fecha del giro.")

    completo = demuestra_cancelacion_total and incluye_todos_compradores
    if completo and not compradores:
        alertas.append("🟠 Faltan los datos del perfil para cotejar nombres y participaciones.")
    return {
        "modalidad": "leasing",
        "estado_seccion_leasing": "ACTIVA",
        "estado_cesion": estado_cesion,
        "estado_cancelacion": estado_cancelacion,
        "demuestra_obligacion_al_dia": demuestra_al_dia,
        "tiene_saldo_referencial_corte": tiene_saldo_corte,
        "tiene_liquidacion_definitiva_opcion": tiene_liquidacion_definitiva_opcion,
        "demuestra_cancelacion_total": demuestra_cancelacion_total,
        "demuestra_aceptacion_cesion": demuestra_aceptacion_cesion,
        "aceptacion_cubre_todos_compradores": incluye_todos_compradores,
        "semaforo_riesgo_leasing": "🔴 Alto" if not completo else "🟠 Medio-alto" if alertas else "🟢 Bajo",
        "evaluacion_documentos": evaluacion_individual,
        "alertas": alertas,
    }

PATRONES_FUGA_PRIVACIDAD = [
    (
        r"\b(?:tenemos|tengo|contamos\s+con|dispongo\s+de|disponemos\s+de)\s+"
        r"(?:disponibles?\s+)?(?:COP\s*)?\$?\s*\d[\d., \t]{0,32}(?:millones?|mil|pesos|COP)?\s*"
        r"(?:disponibles?|ahorrados?|en\s+(?:la\s+|las\s+|nuestras?\s+|mi\s+)?(?:cuentas?|fondos?|ahorros))\b",
        "Revela fondos o ahorros disponibles del comprador.",
    ),
    (
        r"\b(?:(?:mi|nuestro|el)\s+tope|(?:lo\s+)?m[áa]ximo\s+que\s+(?:podemos|puedo|podr[íi]amos)\s+"
        r"(?:pagar|ofrecer|dar)|(?:podemos|puedo|podr[íi]amos)\s+(?:llegar|estirarnos)\s+(?:a|hasta))\b",
        "Expone el límite privado de la negociación.",
    ),
    (
        r"\b(?:tenemos|contamos\s+con)\s+(?:un\s+total\s+de\s+|disponibles?\s+|en\s+cuentas?\s+)[^.\n]{0,60}\$?\s*[0-9]{2,3}(?:[.,][0-9]{3})+",
        "Revela saldo total o disponibilidad agregada de cuentas familiares.",
    ),
    (
        r"\b(?:patrimonio|liquidez\s+total|ahorros\s+totales|saldo\s+en\s+cuenta|colch[óo]n|reserva\s+(?:familiar|interna|restante)|margen\s+restante)\b",
        "Menciona patrimonio, saldos internos, colchón o reserva privada del comprador.",
    ),
    (
        r"\b(?:precio\s+m[áa]ximo|techo\s+m[áa]ximo|podr[íi]amos\s+subir\s+hasta|nuestro\s+l[íi]mite\s+es)\b",
        "Expone el precio techo o límite máximo de negociación del comprador.",
    ),
    (
        r"\b(?:cuenta\s+(?:de\s+ahorros|corriente)\s*(?:no\.?|n[úu]mero|#)\s*[0-9-]{6,})\b",
        "Incluye número de cuenta bancaria privada innecesario en comunicación comercial.",
    ),
]


_IMPORTE = re.compile(
    r"(?<!\w)(?:(?:cop\s*)?\$\s*|cop\s*)?(\d{1,3}(?:[., \t]\d{3})+(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?)"
    r"(?:\s*(millones|millon|mil))?(?:\s*(?:pesos|cop))?(?!\w)", re.I
)


def _importes_privados(texto: str) -> set[Decimal]:
    importes = set()
    for m in _IMPORTE.finditer(_normalizar_busqueda(texto)):
        unidad = m[2]
        factor = 1000 if unidad == "mil" else 1_000_000 if unidad else 1
        try:
            importes.add(a_decimal(m[1]) * factor)
        except ValueError:
            continue
    return importes


def validar_privacidad_mensaje(
    texto_mensaje: str,
    datos_reservados: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Verifica que un borrador de mensaje para vendedor o intermediario NO filtre
    información financiera familiar reservada, saldos, reservas, cuentas ni techos internos (PRUEBA 10).
    """
    hallazgos: List[Dict[str, str]] = []
    texto_mensaje = unicodedata.normalize("NFC", texto_mensaje)
    importes = _importes_privados(texto_mensaje)

    for patron, motivo in PATRONES_FUGA_PRIVACIDAD:
        for m in re.finditer(patron, texto_mensaje, flags=re.I):
            hallazgos.append(
                {
                    "tipo": "patron_financiero_sensible",
                    "fragmento": "[reservado]",
                    "motivo": motivo,
                }
            )

    for secreto in (datos_reservados or []):
        sec_limpio = _normalizar_busqueda(str(secreto).strip())
        if not sec_limpio:
            continue
        coincide = sec_limpio in _normalizar_busqueda(texto_mensaje)
        if _IMPORTE.fullmatch(sec_limpio):
            coincide = bool(_importes_privados(sec_limpio) & importes) or coincide
        if coincide:
            hallazgos.append(
                {
                    "tipo": "dato_reservado_explicito",
                    "fragmento": "[reservado]",
                    "motivo": "Coincide con un saldo, cuenta o dato marcado como estrictamente confidencial en el perfil.",
                }
            )

    aprobado = len(hallazgos) == 0
    return {
        "aprobado_para_enviar_a_contraparte": aprobado,
        "estado": "APROBADO" if aprobado else "BLOQUEADO_POR_PRIVACIDAD",
        "total_fugas_detectadas": len(hallazgos),
        "fugas_detectadas": hallazgos,
        "recomendacion": (
            "El filtro no detectó datos reservados. Revisar el texto y solicitar confirmación antes de enviarlo."
            if aprobado
            else "NO enviar este mensaje. Elimine toda referencia a saldos disponibles, reservas, números de cuenta, "
            "desglose interno de fondos o techos máximos y limite el texto a los montos/plazos de la oferta."
        ),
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
        description="Valida consistencia documental, parsea CTL, audita certificados de leasing y filtra privacidad."
    )
    parser.add_argument(
        "--modo",
        default="documentos",
        choices=["documentos", "ctl", "extraer", "leasing", "privacidad"],
        help="Modo de operación del validador.",
    )
    parser.add_argument("--entrada", help="Archivo JSON de entrada (para modos documentos, leasing o privacidad).")
    parser.add_argument("--archivo", help="Archivo individual a procesar (CTL PDF/TXT, documento o borrador de mensaje).")
    parser.add_argument("--json", action="store_true", help="Imprime salida en formato JSON.")
    args = parser.parse_args()

    if args.modo == "extraer":
        if not args.archivo:
            parser.error("En --modo extraer debe indicar --archivo <ruta>.")
        print(extraer_texto_local(args.archivo))
        return 0

    if args.modo == "ctl":
        if not args.archivo:
            parser.error("En --modo ctl debe indicar --archivo <folio.pdf|.txt>.")
        res = parsear_ctl_snr(extraer_texto_local(args.archivo))
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    if args.modo == "privacidad":
        datos_res: List[str] = []
        if args.entrada:
            cfg = json.loads(Path(args.entrada).read_text(encoding="utf-8"))
            texto = cfg.get("mensaje", "")
            datos_res = cfg.get("datos_reservados", [])
        elif args.archivo:
            texto = Path(args.archivo).read_text(encoding="utf-8")
        else:
            parser.error("En --modo privacidad indique --archivo <mensaje.txt> o --entrada <config.json>.")
        res = validar_privacidad_mensaje(texto, datos_res)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"Estado privacidad: {res['estado']} (fugas detectadas: {res['total_fugas_detectadas']})")
            for f in res["fugas_detectadas"]:
                print(f"  - [{f['tipo']}] '{f['fragmento']}' -> {f['motivo']}")
        return 0

    if not args.entrada:
        parser.error(f"En --modo {args.modo} debe indicar --entrada <archivo.json>.")
    datos = json.loads(Path(args.entrada).read_text(encoding="utf-8"))

    if args.modo == "leasing":
        res = auditar_certificados_leasing(datos)
        if args.json:
            print(json.dumps(res, ensure_ascii=False, indent=2))
        else:
            print(f"Sección leasing: {res['estado_seccion_leasing']}")
            for al in res.get("alertas", []):
                print(f"  {al}")
        return 0

    res = validar_consistencia_documental(datos)
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        print("Dato | Documento A | Documento B | Diferencia | Clasificación | Riesgo | Acción recomendada")
        print("--- | --- | --- | --- | --- | --- | ---")
        for fila in res["matriz_consistencia"]:
            print(
                f"{fila['dato']} | {fila['documento_a']} | {fila['documento_b']} | "
                f"{fila['diferencia']} | {fila['clasificacion']} | {fila['riesgo']} | {fila['accion_recomendada']}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
