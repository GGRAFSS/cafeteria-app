"""
Presentación PowerPoint del Reporte de Seminario I (12 diapositivas, 16:9).

Genera un deck institucional con diseño LIGHT moderno (fondo crema, azul
institucional y acentos dorados en líneas) que resume las secciones 1-11 del
Reporte de Seminario I: título, objetivos, justificación, metas, introducción,
metodología, esquema general, resultados, análisis, conclusiones y referencias.

El módulo es autocontenido: todas las diapositivas se construyen con
``python-pptx`` y los únicos assets externos son las imágenes de ``assets/``
(fondo de portada y logos). Si falta el fondo, la portada degrada a un fondo
crema sólido.

Uso desde ``app.py`` (no modificar aquí, sólo documentar)::

    from mod_presentacion_seminario import generar_presentacion_seminario
    pptx_bytes = generar_presentacion_seminario(df)

    st.download_button(
        "⬇️ Descargar presentación Seminario I",
        data=pptx_bytes,
        file_name="Presentacion_Seminario_I.pptx",
        mime=("application/vnd.openxmlformats-officedocument"
              ".presentationml.presentation"),
    )

Regla de color: el dorado se usa SÓLO en líneas, bordes, aros y separadores.
Los títulos y nombres van en azul, los kickers/captions/emails en gris y el
blanco sólo se usa para texto sobre fondo azul.
"""

import io
import math
import os
from datetime import datetime

import pandas as pd
from PIL import Image, ImageChops
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.util import Inches, Pt

try:  # pragma: no cover - depende del entorno (fpdf/supabase instalados)
    from mod_reporte_seminario import (
        AUTOR,
        EMAIL,
        INSTITUCION,
        METAS,
        METODOLOGIA_FASES,
        OBJETIVO_GENERAL,
        OBJETIVOS_ESPECIFICOS,
        PROFESOR,
        PROGRAMA,
        TITULO_TEMA,
        TRABAJO_FUTURO,
    )
except Exception:  # ImportError o fallo de dependencias del reporte PDF
    TITULO_TEMA = (
        "Modelado Estocástico y Análisis Exploratorio para la "
        "Optimización de Filas en una Cafetería Universitaria"
    )
    AUTOR = "Lic. Rodríguez Avilez Selene"
    EMAIL = "lm262062@tectijuana.edu.mx"
    PROFESOR = "Dra. Patricia Melin"
    INSTITUCION = "TecNM — Instituto Tecnológico de Tijuana"
    PROGRAMA = "Maestría en Inteligencia Artificial"
    OBJETIVO_GENERAL = (
        "Diseñar e implementar un sistema computacional fundamentado en "
        "modelos estadísticos y probabilísticos para el análisis integral "
        "del flujo de clientes y la optimización operativa de una "
        "cafetería universitaria."
    )
    OBJETIVOS_ESPECIFICOS = []
    METAS = []
    METODOLOGIA_FASES = []
    TRABAJO_FUTURO = []


# ============================================================
# PALETA (light moderno)
# ============================================================
AZUL = RGBColor(0x0B, 0x2C, 0x5D)        # (11, 44, 93)
AZUL_CLARO = RGBColor(0x1E, 0x50, 0x8C)  # (30, 80, 140) acentos
DORADO = RGBColor(0xB5, 0x94, 0x5B)      # (181, 148, 91) SÓLO líneas/bordes
GRIS = RGBColor(0x55, 0x55, 0x55)        # (85, 85, 85)
BLANCO = RGBColor(0xFF, 0xFF, 0xFF)
CREAM = RGBColor(0xFA, 0xF7, 0xF2)       # fondo claro base
CREAM_DEEP = RGBColor(0xF0, 0xE8, 0xDD)  # tarjetas sutiles

# Variante sólo para líneas sobre fondo azul (separadores en tarjetas oscuras)
AZUL_LINEA = RGBColor(0x2F, 0x5B, 0x94)

# ============================================================
# PÁGINA Y ASSETS
# ============================================================
SLIDE_W = 12192000                       # EMU = 13.333 in (16:9 estándar)
SLIDE_H = 6858000                        # EMU = 7.5 in
TOTAL_SLIDES = 12

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
FONDO_PRESENTACION = os.path.join(ASSETS_DIR, "Fondo_Presentacion.jpg")
LOGO_TECNM = os.path.join(ASSETS_DIR, "logo_tecnm_virtual.png")
LOGO_MAESTRIA = os.path.join(ASSETS_DIR, "logo_maestria_ia.png")

# ============================================================
# LAYOUT Y TIPOGRAFÍA
# ============================================================
FUENTE = "Segoe UI"
MARGEN = Inches(0.75)
ANCHO_CONTENIDO = SLIDE_W - 2 * MARGEN   # 11.833 in


# ============================================================
# HELPERS DE BAJO NIVEL (formas, colores y texto)
# ============================================================
def _hex(color) -> str:
    """Devuelve el hexadecimal de 6 dígitos de un ``RGBColor``."""
    return str(color)


def _rect(slide, left, top, width, height, color, *, border=None,
          line_width=1.0, shape=MSO_SHAPE.RECTANGLE):
    """Rectángulo sólido sin sombra (usado para líneas y separadores)."""
    forma = slide.shapes.add_shape(shape, int(left), int(top),
                                   int(width), int(height))
    if color is None:
        forma.fill.background()
    else:
        forma.fill.solid()
        forma.fill.fore_color.rgb = color
    if border is None:
        forma.line.fill.background()
    else:
        forma.line.color.rgb = border
        forma.line.width = Pt(line_width)
    forma.shadow.inherit = False
    return forma


def _hairline(slide, x, y, width, *, color=DORADO, thickness=0.03):
    """Separador horizontal delgado (dorado por omisión)."""
    return _rect(slide, x, y, width, Inches(thickness), color)


def _set_bg(slide, color):
    """Fondo sólido de la diapositiva."""
    relleno = slide.background.fill
    relleno.solid()
    relleno.fore_color.rgb = color


def _nueva_diapositiva(prs):
    """Diapositiva en blanco (layout 6) con fondo crema."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    _set_bg(slide, CREAM)
    return slide


def _espaciado_letras(run, puntos):
    """Aplica interletraje (``a:rPr/@spc``, en centésimas de punto)."""
    if not puntos:
        return
    try:
        rPr = run._r.get_or_add_rPr()
        rPr.set("spc", str(int(round(float(puntos) * 100))))
    except Exception:  # pragma: no cover - nunca debe romper el deck
        pass


def _add_text(slide, text, left, top, width, height, *, size=12, color=GRIS,
              bold=False, italic=False, font=None, align=PP_ALIGN.LEFT,
              anchor=MSO_ANCHOR.TOP, line_spacing=None, char_spacing=0.0):
    """Caja de texto con formato uniforme. Admite ``\\n`` para varias líneas."""
    caja = slide.shapes.add_textbox(int(left), int(top), int(width),
                                    int(height))
    tf = caja.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor

    fuente = font or FUENTE
    for i, linea in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        if line_spacing:
            p.line_spacing = line_spacing
        run = p.add_run()
        run.text = linea
        f = run.font
        f.size = Pt(size)
        f.bold = bold
        f.italic = italic
        f.name = fuente
        if color is not None:
            f.color.rgb = color
        _espaciado_letras(run, char_spacing)
    return caja


def _aplicar_vineta(parrafo, color, sangria=Inches(0.26)):
    """Convierte un párrafo en viñeta real (con sangría francesa)."""
    pPr = parrafo._p.get_or_add_pPr()
    pPr.set("marL", str(int(sangria)))
    pPr.set("indent", str(-int(sangria)))
    pPr.append(parse_xml(
        f'<a:buClr {nsdecls("a")}><a:srgbClr val="{_hex(color)}"/></a:buClr>'
    ))
    pPr.append(parse_xml(f'<a:buFont {nsdecls("a")} typeface="Arial"/>'))
    pPr.append(parse_xml(f'<a:buChar {nsdecls("a")} char="•"/>'))


def _add_bullets(slide, items, left, top, width, height, *, size=12,
                 color=GRIS, bullet_color=None, spacing=6, line_spacing=1.12,
                 bold=False):
    """Lista de viñetas en una caja de texto."""
    caja = slide.shapes.add_textbox(int(left), int(top), int(width),
                                    int(height))
    tf = caja.text_frame
    tf.word_wrap = True
    tf.auto_size = MSO_AUTO_SIZE.NONE
    tf.margin_left = tf.margin_right = 0
    tf.margin_top = tf.margin_bottom = 0

    vineta = bullet_color or AZUL_CLARO
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(0)
        p.space_after = Pt(spacing)
        p.line_spacing = line_spacing
        # La viñeta se aplica DESPUÉS de lnSpc/spcAft (orden del esquema OOXML)
        _aplicar_vineta(p, vineta)
        run = p.add_run()
        run.text = str(item)
        f = run.font
        f.size = Pt(size)
        f.bold = bold
        f.name = FUENTE
        f.color.rgb = color
    return caja


def _add_card(slide, left, top, width, height, *, fill=BLANCO, border=None,
              accent=None, radio=0.06, line_width=1.0):
    """Tarjeta redondeada con relleno, borde y barra de acento opcionales."""
    tarjeta = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, int(left), int(top),
        int(width), int(height)
    )
    try:
        tarjeta.adjustments[0] = radio
    except Exception:  # pragma: no cover - ajuste no soportado
        pass
    if fill is None:
        tarjeta.fill.background()
    else:
        tarjeta.fill.solid()
        tarjeta.fill.fore_color.rgb = fill
    if border is None:
        tarjeta.line.fill.background()
    else:
        tarjeta.line.color.rgb = border
        tarjeta.line.width = Pt(line_width)
    tarjeta.shadow.inherit = False
    if accent is not None:
        _rect(slide, int(left) + Inches(0.02), int(top) + Inches(0.22),
              Inches(0.055), int(height) - Inches(0.44), accent)
    return tarjeta


def _num(valor, decimales=2, sufijo=""):
    """Formatea números para las tarjetas KPI (sin notación científica)."""
    if valor is None:
        return "—"
    if isinstance(valor, str):
        return valor
    if isinstance(valor, bool):
        return str(valor)
    try:
        numero = float(valor)
    except (TypeError, ValueError):
        return str(valor)
    if math.isnan(numero) or math.isinf(numero):
        return "—"
    if decimales == 0:
        return f"{int(round(numero)):,}{sufijo}"
    return f"{numero:,.{decimales}f}{sufijo}"


# ============================================================
# COMPONENTES DE ALTO NIVEL (KPI, tabla, títulos, pie, logos)
# ============================================================
def _add_kpi_card(slide, left, top, width, height, *, etiqueta, valor, nota,
                  accent=None, valor_size=26):
    """Tarjeta KPI: etiqueta en gris, valor en azul y nota en gris."""
    acento = accent or AZUL_CLARO
    _add_card(slide, left, top, width, height, fill=BLANCO,
              border=CREAM_DEEP)
    _hairline(slide, int(left) + Inches(0.28), int(top) + Inches(0.18),
              int(width) - Inches(0.56), color=acento, thickness=0.035)
    _add_text(slide, str(etiqueta).upper(), int(left) + Inches(0.28),
              int(top) + Inches(0.30), int(width) - Inches(0.56), Inches(0.28),
              size=9, color=GRIS, bold=True, char_spacing=0.8)
    _add_text(slide, valor, int(left) + Inches(0.26), int(top) + Inches(0.58),
              int(width) - Inches(0.52), Inches(0.62), size=valor_size,
              color=AZUL, bold=True)
    if nota:
        _add_text(slide, nota, int(left) + Inches(0.28),
                  int(top) + Inches(1.22), int(width) - Inches(0.56),
                  int(height) - Inches(1.32), size=9, color=GRIS)


_RELLENOS_TCPR = {
    "{http://schemas.openxmlformats.org/drawingml/2006/main}" + tag
    for tag in ("noFill", "solidFill", "gradFill", "blipFill", "pattFill",
                "grpFill")
}


def _cell_bottom_border(cell, color, width_pt=1.0):
    """Borde inferior de celda (respeta el orden del esquema OOXML)."""
    tcPr = cell._tc.get_or_add_tcPr()
    etiqueta = "{http://schemas.openxmlformats.org/drawingml/2006/main}lnB"
    precedente = tcPr.find(etiqueta)
    if precedente is not None:
        tcPr.remove(precedente)
    ln = parse_xml(
        f'<a:lnB {nsdecls("a")} w="{int(width_pt * 12700)}" cap="flat" '
        f'cmpd="sng" algn="ctr"><a:solidFill><a:srgbClr '
        f'val="{_hex(color)}"/></a:solidFill></a:lnB>'
    )
    indice = len(tcPr)
    for i, hijo in enumerate(tcPr):
        if hijo.tag in _RELLENOS_TCPR:
            indice = i
            break
    tcPr.insert(indice, ln)


def _add_table(slide, columns, rows, left, top, width, height, font_size=10):
    """Tabla clara: encabezado azul, filas alternadas y bordes sutiles."""
    n_filas = len(rows) + 1
    forma = slide.shapes.add_table(n_filas, len(columns), int(left), int(top),
                                   int(width), int(height))
    tabla = forma.table

    # Estilo "No Style, No Grid": los rellenos y bordes los ponemos nosotros.
    try:
        tblPr = tabla._tbl.tblPr
        estilo = parse_xml(
            f'<a:tableStyleId {nsdecls("a")}>'
            "{2D5ABB26-0587-4C30-8999-92F81FD0307C}</a:tableStyleId>"
        )
        for hijo in list(tblPr):
            if hijo.tag.endswith("}tableStyleId"):
                tblPr.remove(hijo)
        tblPr.append(estilo)
        tabla.first_row = False
        tabla.horz_banding = False
    except Exception:  # pragma: no cover - estilo no crítico
        pass

    primera = int(int(width) * 0.30)
    resto = int((int(width) - primera) / max(1, len(columns) - 1))
    tabla.columns[0].width = primera
    for i in range(1, len(columns)):
        tabla.columns[i].width = resto

    alto_fila = int(int(height) / n_filas)
    for fila in tabla.rows:
        fila.height = alto_fila

    for c, titulo in enumerate(columns):
        celda = tabla.cell(0, c)
        celda.fill.solid()
        celda.fill.fore_color.rgb = AZUL
        celda.vertical_anchor = MSO_ANCHOR.MIDDLE
        celda.margin_left = celda.margin_right = Inches(0.14)
        celda.margin_top = celda.margin_bottom = Inches(0.04)
        tf = celda.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        run = p.add_run()
        run.text = str(titulo)
        run.font.size = Pt(font_size)
        run.font.bold = True
        run.font.name = FUENTE
        run.font.color.rgb = BLANCO
        _cell_bottom_border(celda, DORADO, 1.5)

    for f, fila_datos in enumerate(rows, start=1):
        fondo = BLANCO if f % 2 else CREAM
        for c, valor in enumerate(fila_datos):
            celda = tabla.cell(f, c)
            celda.fill.solid()
            celda.fill.fore_color.rgb = fondo
            celda.vertical_anchor = MSO_ANCHOR.MIDDLE
            celda.margin_left = celda.margin_right = Inches(0.14)
            celda.margin_top = celda.margin_bottom = Inches(0.04)
            tf = celda.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            run = p.add_run()
            run.text = str(valor)
            run.font.size = Pt(font_size)
            run.font.bold = c == 0
            run.font.name = FUENTE
            run.font.color.rgb = AZUL if c == 0 else GRIS
            _cell_bottom_border(celda, CREAM_DEEP, 1.0)
    return forma


def _add_slide_title(slide, kicker, title, index, total):
    """Kicker gris + título azul + separador dorado."""
    _add_text(slide, str(kicker).upper(), MARGEN, Inches(0.50),
              ANCHO_CONTENIDO, Inches(0.26), size=10, color=GRIS, bold=True,
              char_spacing=1.2)
    _add_text(slide, title, MARGEN, Inches(0.80), ANCHO_CONTENIDO,
              Inches(0.62), size=27, color=AZUL, bold=True)
    _hairline(slide, int(MARGEN) + Inches(0.02), Inches(1.55),
              Inches(1.15), color=DORADO, thickness=0.035)


def _add_footer(slide, index, total, dark=False):
    """Pie institucional con separador dorado y numeración."""
    separador = AZUL_LINEA if dark else DORADO
    _hairline(slide, MARGEN, Inches(6.98), ANCHO_CONTENIDO,
              color=separador, thickness=0.012)
    color = BLANCO if dark else GRIS
    _add_text(slide, "Reporte de Seminario I · Maestría en Inteligencia "
              "Artificial", MARGEN, Inches(7.10), Inches(9.5), Inches(0.24),
              size=8.5, color=color)
    _add_text(slide, f"{index} / {total}",
              int(MARGEN) + int(ANCHO_CONTENIDO) - int(Inches(1.2)),
              Inches(7.10), Inches(1.2), Inches(0.24), size=8.5, color=color,
              bold=True, align=PP_ALIGN.RIGHT)


def _dimensiones_imagen(origen):
    """(ancho, alto) en píxeles de una imagen en ruta o bytes, o ``None``."""
    if origen is None:
        return None
    if isinstance(origen, (bytes, bytearray)):
        origen = io.BytesIO(origen)
    if isinstance(origen, str) and not os.path.exists(origen):
        return None
    try:
        if hasattr(origen, "seek"):
            origen.seek(0)
        with Image.open(origen) as img:
            tamano = img.size
        if hasattr(origen, "seek"):
            origen.seek(0)
        return tamano
    except Exception:
        return None


def _recortar_margenes(origen, margen_px=16):
    """Recorta el aire sobrante de una figura y unifica su fondo con CREAM."""
    if origen is None:
        return None
    if isinstance(origen, (bytes, bytearray)):
        origen = io.BytesIO(origen)
    if isinstance(origen, str) and not os.path.exists(origen):
        return None
    try:
        if hasattr(origen, "seek"):
            origen.seek(0)
        with Image.open(origen) as img:
            rgb = img.convert("RGB")
            color_fondo = rgb.getpixel((0, 0))
            plano = Image.new("RGB", rgb.size, color_fondo)
            caja = ImageChops.difference(rgb, plano).getbbox()
            if not caja:
                return None
            x0, y0, x1, y1 = caja
            x0 = max(0, x0 - margen_px)
            y0 = max(0, y0 - margen_px)
            x1 = min(rgb.size[0], x1 + margen_px)
            y1 = min(rgb.size[1], y1 + margen_px)
            recorte = rgb.crop((x0, y0, x1, y1))

        # El fondo de la figura no es exactamente CREAM: se iguala al de la
        # diapositiva para que no se vea el rectángulo de la imagen.
        objetivo = (0xFA, 0xF7, 0xF2)
        if color_fondo != objetivo:
            plano = Image.new("RGB", recorte.size, color_fondo)
            diferencia = ImageChops.difference(recorte, plano).convert("L")
            mascara = diferencia.point(lambda v: 255 if v <= 3 else 0)
            recorte.paste(Image.new("RGB", recorte.size, objetivo),
                          mask=mascara)

        flujo = io.BytesIO()
        recorte.save(flujo, format="PNG")
        flujo.seek(0)
        return flujo
    except Exception:
        return None


def _caja_ajustada(origen, left, top, max_w, max_h):
    """Caja ``(x, y, ancho, alto)`` que contiene la imagen sin deformarla."""
    tamano = _dimensiones_imagen(origen)
    if not tamano or not tamano[0] or not tamano[1]:
        return None
    ancho_px, alto_px = tamano
    escala = min(float(max_w) / ancho_px, float(max_h) / alto_px)
    ancho = int(ancho_px * escala)
    alto = int(alto_px * escala)
    x = int(left) + int((int(max_w) - ancho) / 2)
    y = int(top) + int((int(max_h) - alto) / 2)
    return x, y, ancho, alto


def _add_picture_fit(slide, path_or_stream, left, top, max_w, max_h):
    """Inserta una imagen centrada y escalada (sin deformar) en una caja."""
    caja = _caja_ajustada(path_or_stream, left, top, max_w, max_h)
    if caja is None:
        return None
    origen = path_or_stream
    if isinstance(origen, (bytes, bytearray)):
        origen = io.BytesIO(origen)
    x, y, ancho, alto = caja
    try:
        return slide.shapes.add_picture(origen, x, y, width=ancho, height=alto)
    except Exception:
        return None


def _add_logos(slide, left, top, width, height):
    """Tarjeta blanca con los dos logos (TecNM Virtual y Maestría en IA)."""
    _add_card(slide, left, top, width, height, fill=BLANCO,
              border=CREAM_DEEP, radio=0.12)
    pad = Inches(0.10)
    ancho_logo = int((int(width) - 3 * int(pad)) / 2)
    alto_logo = int(int(height) - 2 * int(pad))
    x1 = int(left) + int(pad)
    x2 = int(left) + 2 * int(pad) + ancho_logo
    p1 = _add_picture_fit(slide, LOGO_TECNM, x1, int(top) + int(pad),
                          ancho_logo, alto_logo)
    p2 = _add_picture_fit(slide, LOGO_MAESTRIA, x2, int(top) + int(pad),
                          ancho_logo, alto_logo)
    if p1 is None and p2 is None:
        _add_text(slide, "TecNM · IA", left, top, width, height, size=8,
                  color=AZUL, bold=True, align=PP_ALIGN.CENTER,
                  anchor=MSO_ANCHOR.MIDDLE)


def _add_ring(slide, left, top, size, color, thickness=1.5):
    """Aro decorativo: óvalo sin relleno con borde de color."""
    aro = _rect(slide, left, top, size, size, None, border=color,
                line_width=thickness, shape=MSO_SHAPE.OVAL)
    return aro


def _fig_to_image_stream(fig):
    """Convierte una figura Matplotlib en PNG en memoria.

    Sólo se usa si en el futuro se agregan gráficas nativas al deck; el
    módulo no importa Matplotlib a nivel de módulo.
    """
    if fig is None:
        return None
    try:
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", dpi=200, bbox_inches="tight",
                    facecolor="white")
        buffer.seek(0)
        return buffer.getvalue()
    except Exception:  # pragma: no cover - Matplotlib opcional
        return None


# ============================================================
# CONTENIDO CURADO DE LAS DIAPOSITIVAS
# ============================================================
# Secciones 1-11 del reporte condensadas en seis bloques de agenda.
AGENDA = [
    ("01", "Título y alcance",
     "Del dato operativo a la decisión: qué resuelve el proyecto y con qué "
     "herramientas."),
    ("02", "Objetivos y justificación",
     "Objetivo general, seis objetivos específicos y por qué importa "
     "modelar la fila."),
    ("03", "Metas verificables",
     "Seis resultados medibles con criterio de cierre por unidad del "
     "temario."),
    ("04", "Introducción y metodología",
     "Contexto del horario matutino y las cuatro unidades más el sistema "
     "funcional."),
    ("05", "Esquema y resultados",
     "Arquitectura de seis capas y métricas reales del dataset analizado."),
    ("06", "Análisis y conclusiones",
     "Lectura de hallazgos, limitaciones y trabajo futuro priorizado."),
]

# Objetivos específicos (secciones 2) en formato de tarjeta.
OBJETIVOS_CORTOS = [
    ("OE1", "Dataset y preparación",
     "200 registros sintéticos con limpieza de faltantes y outliers (IQR)."),
    ("OE2", "Análisis exploratorio",
     "Tendencia central, dispersión y visualizaciones por variable clave."),
    ("OE3", "Distribuciones",
     "Ajuste Exponencial y Poisson validado con Kolmogorov-Smirnov y Q-Q."),
    ("OE4", "Inferencia",
     "t de Student y Mann-Whitney U con verificación de supuestos."),
    ("OE5", "Modelado bayesiano",
     "Naive Bayes calibrado (Log-loss, Brier) y calculadora de Bayes."),
    ("OE6", "Sistema funcional",
     "App Streamlit con captura, análisis, modelos y reportes descargables."),
]

# Metas (sección 4) resumidas como tabla de resultados verificables.
METAS_TABLA = [
    ("M1 · Dataset",
     "200 registros depurados con tratamiento documentado de faltantes y "
     "outliers."),
    ("M2 · Descriptiva",
     "Medidas de tendencia y dispersión con 5+ visualizaciones por variable "
     "clave."),
    ("M3 · Distribuciones",
     "Exponencial y Poisson ajustadas y validadas con KS (α = 0.05) y Q-Q."),
    ("M4 · Hipótesis",
     "Dos pruebas (t de Student y Mann-Whitney U) con supuestos y tamaño del "
     "efecto."),
    ("M5 · Bayesiano",
     "Clasificador Naive Bayes con Log-loss y Brier Score, más calculadora "
     "de Bayes."),
    ("M6 · Sistema",
     "Aplicación funcional con captura, análisis, modelos y reportes "
     "descargables."),
]

VARS_RESUMEN = [
    ("Hora_Llegada", "hora de llegada (7:00 – 11:00)"),
    ("Tiempo_Espera_Min", "minutos en la fila"),
    ("Tiempo_Servicio_Min", "minutos de atención en caja"),
    ("Tipo_Cliente", "estudiante, profesor, administrativo"),
    ("Metodo_Pago", "efectivo, tarjeta o transferencia"),
    ("Consumo_Total_MXN", "gasto del cliente en pesos"),
    ("Satisfaccion_1_al_5", "escala Likert de 1 a 5"),
    ("Es_Hora_Pico", "bandera de hora pico"),
    ("ID_Cliente", "identificador único del registro"),
]

# Metodología (sección 6) como pipeline de seis pasos.
PASOS_METODOLOGIA = [
    ("Datos", "Dataset sintético de 200 registros con faltantes y atípicos."),
    ("Preparación", "Limpieza por IQR, tratamiento de nulos y reglas de "
     "captura."),
    ("Descriptiva", "Tendencia central, dispersión y visualizaciones."),
    ("Distribuciones", "Exponencial y Poisson con KS y gráficos Q-Q."),
    ("Inferencia", "t de Student, Mann-Whitney U y ANOVA con supuestos."),
    ("Bayes", "Naive Bayes, Log-loss, Brier Score y teorema de Bayes."),
]

JUSTIFICACION_BULLETS = [
    "La fila es un fenómeno aleatorio: la intuición no cuantifica la "
    "incertidumbre ni el riesgo operativo.",
    "Integra las cuatro unidades del temario en un problema operativo real, "
    "no en un ejercicio aislado.",
    "El dataset sintético reproduce faltantes y valores atípicos típicos de "
    "errores humanos de captura.",
    "El resultado es un tablero de decisiones: personal por hora, inventario "
    "y precios segmentados.",
]

ANALISIS_BULLETS = [
    "La demanda se concentra en la hora pico: el mismo personal atiende más "
    "clientes en menos tiempo.",
    "La espera sigue un patrón exponencial; la cola crece rápido cuando las "
    "llegadas superan la capacidad de servicio.",
    "Las pruebas de hipótesis confirman diferencias de consumo por segmento "
    "(estudiante, profesor, administrativo).",
    "El modelado bayesiano aporta probabilidades calibradas para anticipar "
    "satisfacción y ocupación.",
    "Limitación: datos sintéticos, sin estacionalidad ni eventos especiales; "
    "requiere validación con datos reales.",
]

CONCLUSIONES_BULLETS = [
    "El modelado estocástico convierte una fila en un problema medible y "
    "gobernable.",
    "El sistema integra captura, análisis, modelos y reportes en un solo "
    "flujo verificable.",
    "Las decisiones de personal e inventario pueden basarse en evidencia y "
    "no en intuición.",
    "Siguiente paso: validar con datos operativos reales durante tres meses.",
]

TITULO_PORTADA = (
    "Modelado Estocástico y Análisis Exploratorio\n"
    "para la Optimización de Filas en una\n"
    "Cafetería Universitaria"
)


# ============================================================
# CONTEXTO (datos → KPIs de las diapositivas)
# ============================================================
def _tiene_datos(df) -> bool:
    """True si ``df`` es un DataFrame con al menos una fila."""
    if df is None:
        return False
    try:
        return len(df) > 0
    except TypeError:
        return False


def _hora_pico(df) -> str:
    """Rango horario con mayor afluencia (moda de la hora de llegada)."""
    por_defecto = "08:00 – 09:00"
    if not _tiene_datos(df):
        return por_defecto
    try:
        horas = pd.to_numeric(df["Hora_Llegada"], errors="coerce").dropna()
    except Exception:
        return por_defecto
    if horas.empty:
        return por_defecto
    try:
        cubos = horas.apply(lambda h: int(math.floor(float(h))))
        moda = int(cubos.mode().iloc[0])
    except Exception:
        return por_defecto
    return f"{moda:02d}:00 – {moda + 1:02d}:00"


def _construir_contexto(df=None, contexto=None) -> dict:
    """Normaliza el contexto de la presentación (KPIs + año + hora pico)."""
    ctx = dict(contexto) if isinstance(contexto, dict) else {}
    if df is not None:
        ctx.setdefault("df", df)

    kpis = dict(ctx.get("kpis") or {})
    if not kpis and _tiene_datos(df):
        try:
            import data_manager as dm
            import stats_utils as su
            kpis = dict(su.executive_summary(df, dm.clean_data(df)))
        except Exception:  # datos incompletos: se usan ceros y guiones
            kpis = {}
    for clave in ("n_total", "n_clean", "outliers", "consumo_prom",
                  "espera_prom", "espera_max", "servicio_prom", "pct_pico",
                  "sat_prom"):
        kpis.setdefault(clave, 0)
    ctx["kpis"] = kpis
    ctx["anio"] = ctx.get("anio") or datetime.now().year
    ctx["hora_pico"] = ctx.get("hora_pico") or _hora_pico(ctx.get("df"))
    return ctx


# ============================================================
# SLIDE 1 — PORTADA
# ============================================================
def _slide_portada(prs, ctx):
    """Portada full-bleed con Fondo_Presentacion.jpg (o crema si falta)."""
    slide = _nueva_diapositiva(prs)

    if os.path.exists(FONDO_PRESENTACION):
        try:
            slide.shapes.add_picture(FONDO_PRESENTACION, 0, 0,
                                     width=SLIDE_W, height=SLIDE_H)
        except Exception:  # imagen corrupta: se conserva el fondo crema
            _set_bg(slide, CREAM)
    else:
        _set_bg(slide, CREAM)

    centrado = PP_ALIGN.CENTER

    # Aro dorado decorativo (esquina inferior derecha): centro 12.0", 6.5"
    _add_ring(slide, Inches(11.30), Inches(5.80), Inches(1.40), DORADO,
              thickness=1.25)
    # Línea dorada vertical junto al margen izquierdo
    _rect(slide, Inches(0.45), Inches(1.50), Inches(0.03), Inches(4.50),
          DORADO)

    # Logos institucionales (derecha superior)
    _add_logos(slide, Inches(10.50), Inches(0.35), Inches(2.40),
               Inches(0.90))

    _add_text(slide, "INSTITUTO TECNOLÓGICO DE TIJUANA", 0, Inches(1.50),
              SLIDE_W, Inches(0.28), size=12, color=AZUL, bold=True,
              align=centrado, char_spacing=1.6)
    _add_text(slide, PROGRAMA.upper(), 0, Inches(1.85), SLIDE_W, Inches(0.26),
              size=10, color=AZUL, align=centrado, char_spacing=0.8)
    _hairline(slide, Inches(5.9165), Inches(2.15), Inches(1.5), color=DORADO,
              thickness=0.03)

    _add_text(slide, TITULO_PORTADA, 0, Inches(2.70), SLIDE_W, Inches(1.55),
              size=32, color=AZUL, bold=True, align=centrado,
              line_spacing=1.12)

    _add_text(slide, "REPORTE DE SEMINARIO I", 0, Inches(4.62), SLIDE_W,
              Inches(0.30), size=15, color=AZUL, bold=True, align=centrado,
              char_spacing=2.2)
    _hairline(slide, Inches(5.4165), Inches(4.98), Inches(2.5), color=DORADO,
              thickness=0.035)

    _add_text(slide, "PRESENTA", 0, Inches(5.26), SLIDE_W, Inches(0.22),
              size=9.5, color=GRIS, align=centrado, char_spacing=1.4)
    _add_text(slide, AUTOR, 0, Inches(5.52), SLIDE_W, Inches(0.32), size=17,
              color=AZUL, bold=True, align=centrado)
    _add_text(slide, EMAIL, 0, Inches(5.88), SLIDE_W, Inches(0.24), size=10.5,
              color=GRIS, italic=True, align=centrado)

    _add_text(slide, "DOCENTE", 0, Inches(6.24), SLIDE_W, Inches(0.22),
              size=9.5, color=GRIS, align=centrado, char_spacing=1.4)
    _add_text(slide, PROFESOR, 0, Inches(6.50), SLIDE_W, Inches(0.26), size=14,
              color=AZUL, bold=True, align=centrado)

    # Pie manual de la portada (sin _add_footer)
    _add_text(slide, f"Tijuana, Baja California · Diciembre {ctx['anio']}", 0,
              Inches(6.96), SLIDE_W, Inches(0.22), size=9.5, color=GRIS,
              align=centrado)
    return slide


# ============================================================
# SLIDE 2 — AGENDA
# ============================================================
def _slide_agenda(prs, ctx):
    """Grid de seis tarjetas con los temas de las secciones 1-11."""
    slide = _nueva_diapositiva(prs)
    _add_slide_title(slide, "Recorrido", "Agenda del Seminario I", 2,
                     TOTAL_SLIDES)

    gap = Inches(0.32)
    ancho = int((int(ANCHO_CONTENIDO) - 2 * int(gap)) / 3)
    alto = Inches(1.95)
    filas_top = [Inches(2.02), Inches(4.12)]

    for i, (numero, titulo, descripcion) in enumerate(AGENDA):
        fila, columna = divmod(i, 3)
        left = int(MARGEN) + columna * (ancho + int(gap))
        top = int(filas_top[fila])
        _add_card(slide, left, top, ancho, alto, fill=BLANCO,
                  border=CREAM_DEEP, accent=DORADO)
        _add_text(slide, numero, left + Inches(0.24), top + Inches(0.20),
                  Inches(0.8), Inches(0.26), size=11, color=AZUL_CLARO,
                  bold=True, char_spacing=1.0)
        _add_text(slide, titulo, left + Inches(0.24), top + Inches(0.52),
                  ancho - Inches(0.48), Inches(0.34), size=13, color=AZUL,
                  bold=True)
        _add_text(slide, descripcion, left + Inches(0.24), top + Inches(0.88),
                  ancho - Inches(0.48), Inches(0.92), size=10, color=GRIS,
                  line_spacing=1.12)

    _add_footer(slide, 2, TOTAL_SLIDES)
    return slide


# ============================================================
# SLIDE 3 — TÍTULO DEL PROYECTO
# ============================================================
def _slide_titulo(prs, ctx):
    """Dos columnas: título del proyecto y tarjeta azul con el 'qué'."""
    slide = _nueva_diapositiva(prs)
    _add_slide_title(slide, "1. Título", "Del dato operativo a la decisión",
                     3, TOTAL_SLIDES)

    # ---- Columna izquierda: título del proyecto ----
    _add_text(slide, "TÍTULO DEL PROYECTO", MARGEN, Inches(1.95),
              Inches(6.2), Inches(0.26), size=10, color=GRIS, bold=True,
              char_spacing=1.2)
    _add_text(slide, TITULO_TEMA, MARGEN, Inches(2.28), Inches(6.2),
              Inches(1.95), size=22, color=AZUL, bold=True, line_spacing=1.12)
    _hairline(slide, int(MARGEN) + Inches(0.02), Inches(4.32), Inches(1.6),
              color=DORADO, thickness=0.035)

    _add_text(slide, f"Anteproyecto de Seminario I · {PROGRAMA}", MARGEN,
              Inches(4.55), Inches(6.2), Inches(0.5), size=11, color=GRIS,
              line_spacing=1.15)
    _add_text(slide,
              "Horario analizado: 7:00 – 11:00 AM · 200 registros "
              "sintéticos · 9 variables",
              MARGEN, Inches(5.05), Inches(6.2), Inches(0.6), size=10,
              color=GRIS, italic=True, line_spacing=1.15)

    # ---- Columna derecha: tarjeta azul con el "qué" ----
    izquierda = Inches(7.35)
    ancho = Inches(5.23)
    _add_card(slide, izquierda, Inches(1.95), ancho, Inches(3.60), fill=AZUL)
    _add_text(slide, "EL QUÉ", int(izquierda) + Inches(0.34), Inches(2.22),
              int(ancho) - Inches(0.68), Inches(0.26), size=9, color=BLANCO,
              bold=True, char_spacing=1.4)
    _hairline(slide, int(izquierda) + Inches(0.34), Inches(2.55),
              Inches(0.9), color=DORADO, thickness=0.03)
    _add_text(slide,
              "Un sistema que convierte el registro diario de la cafetería "
              "en análisis estadístico, modelos probabilísticos y reportes "
              "descargables.",
              int(izquierda) + Inches(0.34), Inches(2.78),
              int(ancho) - Inches(0.68), Inches(1.55), size=12.5, color=BLANCO,
              line_spacing=1.15)
    _add_text(slide,
              "Permite decidir cuánto personal y cuánto inventario se "
              "necesita en cada hora de la mañana, con evidencia y no con "
              "intuición.",
              int(izquierda) + Inches(0.34), Inches(3.70),
              int(ancho) - Inches(0.68), Inches(1.00), size=11, color=BLANCO,
              line_spacing=1.15)
    _hairline(slide, int(izquierda) + Inches(0.34), Inches(4.92),
              int(ancho) - Inches(0.68), color=AZUL_LINEA, thickness=0.012)
    _add_text(slide, "Captura → análisis → modelos → reportes",
              int(izquierda) + Inches(0.34), Inches(5.04),
              int(ancho) - Inches(0.68), Inches(0.26), size=9, color=BLANCO,
              italic=True)

    _add_footer(slide, 3, TOTAL_SLIDES)
    return slide


# ============================================================
# SLIDE 4 — OBJETIVOS
# ============================================================
def _slide_objetivos(prs, ctx):
    """Objetivo general en tarjeta azul + seis objetivos específicos."""
    slide = _nueva_diapositiva(prs)
    _add_slide_title(slide, "2. Objetivos", "Objetivo general y específicos",
                     4, TOTAL_SLIDES)

    # ---- Objetivo general (tarjeta azul) ----
    _add_card(slide, MARGEN, Inches(1.95), ANCHO_CONTENIDO, Inches(1.60),
              fill=AZUL)
    _add_text(slide, "OBJETIVO GENERAL", int(MARGEN) + Inches(0.34),
              Inches(2.12), int(ANCHO_CONTENIDO) - Inches(0.68), Inches(0.26),
              size=9, color=BLANCO, bold=True, char_spacing=1.4)
    _add_text(slide, OBJETIVO_GENERAL, int(MARGEN) + Inches(0.34),
              Inches(2.42), int(ANCHO_CONTENIDO) - Inches(0.68), Inches(1.00),
              size=12, color=BLANCO, line_spacing=1.10)

    # ---- Objetivos específicos (tarjetas blancas con borde dorado) ----
    gap = Inches(0.28)
    ancho = int((int(ANCHO_CONTENIDO) - 2 * int(gap)) / 3)
    alto = Inches(1.32)
    filas_top = [Inches(3.75), Inches(5.22)]

    for i, (codigo, titulo, descripcion) in enumerate(OBJETIVOS_CORTOS):
        fila, columna = divmod(i, 3)
        left = int(MARGEN) + columna * (ancho + int(gap))
        top = int(filas_top[fila])
        _add_card(slide, left, top, ancho, alto, fill=BLANCO, border=DORADO,
                  line_width=1.0)
        _add_text(slide, codigo, left + Inches(0.22), top + Inches(0.16),
                  Inches(0.7), Inches(0.22), size=9, color=AZUL_CLARO,
                  bold=True, char_spacing=1.2)
        _add_text(slide, titulo, left + Inches(0.22), top + Inches(0.40),
                  ancho - Inches(0.44), Inches(0.28), size=11, color=AZUL,
                  bold=True)
        _add_text(slide, descripcion, left + Inches(0.22), top + Inches(0.70),
                  ancho - Inches(0.44), Inches(0.56), size=9, color=GRIS,
                  line_spacing=1.10)

    _add_footer(slide, 4, TOTAL_SLIDES)
    return slide


# ============================================================
# SLIDE 5 — JUSTIFICACIÓN
# ============================================================
def _slide_justificacion(prs, ctx):
    """Tarjeta azul con la hora pico + cuatro razones del proyecto."""
    slide = _nueva_diapositiva(prs)
    _add_slide_title(slide, "3. Justificación", "Por qué modelar la fila",
                     5, TOTAL_SLIDES)

    k = ctx.get("kpis", {})
    # ---- Columna izquierda: dato destacado (hora pico) ----
    ancho_izq = Inches(3.90)
    _add_card(slide, MARGEN, Inches(1.95), ancho_izq, Inches(3.55), fill=AZUL)
    _add_text(slide, "HORA DE MAYOR AFLUENCIA", int(MARGEN) + Inches(0.34),
              Inches(2.24), int(ancho_izq) - Inches(0.68), Inches(0.26),
              size=9, color=BLANCO, bold=True, char_spacing=1.2)
    _hairline(slide, int(MARGEN) + Inches(0.34), Inches(2.58),
              int(ancho_izq) - Inches(0.68), color=DORADO, thickness=0.03)
    _add_text(slide, str(ctx.get("hora_pico", "08:00 – 09:00")),
              int(MARGEN) + Inches(0.34), Inches(2.78),
              int(ancho_izq) - Inches(0.68), Inches(0.70), size=25,
              color=BLANCO, bold=True)
    _add_text(slide,
              "Concentra el mayor número de llegadas del horario matutino: "
              "es el momento donde la fila y la espera crecen más rápido.",
              int(MARGEN) + Inches(0.34), Inches(3.58),
              int(ancho_izq) - Inches(0.68), Inches(1.10), size=10,
              color=BLANCO, line_spacing=1.15)
    _hairline(slide, int(MARGEN) + Inches(0.34), Inches(4.55),
              int(ancho_izq) - Inches(0.68), color=AZUL_LINEA,
              thickness=0.012)
    _add_text(slide, f"{_num(k.get('pct_pico'), 1, '%')} de los registros",
              int(MARGEN) + Inches(0.34), Inches(4.68),
              int(ancho_izq) - Inches(0.68), Inches(0.40), size=16,
              color=BLANCO, bold=True)
    _add_text(slide, "ocurren en la hora pico del turno matutino.",
              int(MARGEN) + Inches(0.34), Inches(5.08),
              int(ancho_izq) - Inches(0.68), Inches(0.55), size=9.5,
              color=BLANCO, line_spacing=1.15)

    # ---- Columna derecha: razones ----
    izquierda = int(MARGEN) + int(ancho_izq) + Inches(0.45)
    ancho_der = int(SLIDE_W) - izquierda - int(MARGEN)
    _add_text(slide, "RAZONES", izquierda, Inches(1.95), ancho_der,
              Inches(0.26), size=10, color=GRIS, bold=True, char_spacing=1.2)
    _add_bullets(slide, JUSTIFICACION_BULLETS, izquierda, Inches(2.40),
                 ancho_der, Inches(4.10), size=13, color=GRIS, spacing=18,
                 bullet_color=AZUL_CLARO)

    _add_footer(slide, 5, TOTAL_SLIDES)
    return slide


# ============================================================
# SLIDE 6 — METAS
# ============================================================
def _slide_metas(prs, ctx):
    """Tabla de seis metas verificables con su criterio de cierre."""
    slide = _nueva_diapositiva(prs)
    _add_slide_title(slide, "4. Metas", "Metas verificables del proyecto", 6,
                     TOTAL_SLIDES)

    _add_text(slide, "Una meta por unidad del temario, cada una con un "
              "criterio objetivo de cumplimiento.", MARGEN, Inches(1.90),
              ANCHO_CONTENIDO, Inches(0.28), size=10.5, color=GRIS,
              italic=True)

    _add_table(slide, ["Meta", "Criterio de cumplimiento"], METAS_TABLA,
               MARGEN, Inches(2.32), ANCHO_CONTENIDO, Inches(4.10),
               font_size=10.5)

    _add_footer(slide, 6, TOTAL_SLIDES)
    return slide


# ============================================================
# SLIDE 7 — INTRODUCCIÓN
# ============================================================
def _slide_introduccion(prs, ctx):
    """Contexto del escenario, el problema y las variables registradas."""
    slide = _nueva_diapositiva(prs)
    _add_slide_title(slide, "5. Introducción", "Contexto: la mañana en la "
                     "cafetería", 7, TOTAL_SLIDES)

    bloques = [
        ("EL ESCENARIO",
         "Cafetería del Instituto Tecnológico de Tijuana en el turno "
         "matutino: entre 7:00 y 11:00 AM se concentra la mayor parte de "
         "las llegadas del día."),
        ("EL PROBLEMA",
         "Las llegadas y los tiempos de servicio son aleatorios. Sin "
         "medición, la fila se atiende con intuición y el personal se "
         "asigna sin evidencia."),
        ("EL DATASET",
         "200 registros sintéticos con 9 variables, faltantes y valores "
         "atípicos intencionales para probar la limpieza."),
        ("EL ENFOQUE",
         "El sistema aplica estadística descriptiva, distribuciones, "
         "pruebas de hipótesis y modelos bayesianos sobre esos datos."),
    ]
    for i, (etiqueta, texto) in enumerate(bloques):
        top = Inches(1.95 + i * 1.18)
        _add_text(slide, etiqueta, MARGEN, top, Inches(6.2), Inches(0.24),
                  size=9.5, color=AZUL, bold=True, char_spacing=1.2)
        _add_text(slide, texto, MARGEN, int(top) + Inches(0.28), Inches(6.2),
                  Inches(0.82), size=10.5, color=GRIS, line_spacing=1.16)

    # ---- Tarjeta con las variables registradas ----
    izquierda = Inches(7.35)
    ancho = Inches(5.23)
    _add_card(slide, izquierda, Inches(1.95), ancho, Inches(4.55),
              fill=BLANCO, border=CREAM_DEEP)
    _add_text(slide, "VARIABLES REGISTRADAS", int(izquierda) + Inches(0.30),
              Inches(2.20), int(ancho) - Inches(0.60), Inches(0.24), size=9,
              color=GRIS, bold=True, char_spacing=1.2)
    _hairline(slide, int(izquierda) + Inches(0.30), Inches(2.50),
              int(ancho) - Inches(0.60), color=DORADO, thickness=0.03)

    for i, (nombre, descripcion) in enumerate(VARS_RESUMEN):
        top = Inches(2.66 + i * 0.34)
        _add_text(slide, nombre, int(izquierda) + Inches(0.30), top,
                  int(ancho) - Inches(0.60), Inches(0.22), size=9,
                  color=AZUL, bold=True)
        _add_text(slide, descripcion, int(izquierda) + Inches(0.30),
                  int(top) + Inches(0.18), int(ancho) - Inches(0.60),
                  Inches(0.20), size=8.5, color=GRIS)

    _add_footer(slide, 7, TOTAL_SLIDES)
    return slide


# ============================================================
# SLIDE 8 — METODOLOGÍA
# ============================================================
def _slide_metodologia(prs, ctx):
    """Pipeline de seis etapas en dos columnas de tarjetas numeradas."""
    slide = _nueva_diapositiva(prs)
    _add_slide_title(slide, "6. Metodología", "Metodología: del dato al "
                     "modelo", 8, TOTAL_SLIDES)

    _add_text(slide, "Seis etapas alineadas con las unidades del temario, "
              "cada una con su salida verificable.", MARGEN, Inches(1.88),
              ANCHO_CONTENIDO, Inches(0.26), size=10.5, color=GRIS,
              italic=True)

    gap = Inches(0.30)
    ancho = int((int(ANCHO_CONTENIDO) - int(gap)) / 2)
    alto = Inches(1.28)
    tops = [Inches(2.25), Inches(3.67), Inches(5.09)]

    for i, (titulo, descripcion) in enumerate(PASOS_METODOLOGIA):
        fila, columna = divmod(i, 2)
        left = int(MARGEN) + columna * (ancho + int(gap))
        top = int(tops[fila])
        _add_card(slide, left, top, ancho, alto, fill=BLANCO,
                  border=CREAM_DEEP, accent=DORADO)
        _add_text(slide, f"{i + 1:02d}", left + Inches(0.22),
                  top + Inches(0.28), Inches(0.55), Inches(0.28), size=13,
                  color=AZUL_CLARO, bold=True)
        _add_text(slide, titulo, left + Inches(0.82), top + Inches(0.28),
                  ancho - Inches(1.04), Inches(0.28), size=12, color=AZUL,
                  bold=True)
        _add_text(slide, descripcion, left + Inches(0.82),
                  top + Inches(0.62), ancho - Inches(1.04), Inches(0.54),
                  size=9.5, color=GRIS, line_spacing=1.12)

    _add_footer(slide, 8, TOTAL_SLIDES)
    return slide


# ============================================================
# SLIDE 9 — ESQUEMA GENERAL
# ============================================================
def _slide_esquema(prs, ctx):
    """Diagrama del sistema (esquema_general) ajustado a la caja de contenido."""
    slide = _nueva_diapositiva(prs)
    _add_slide_title(slide, "7. Esquema general", "Arquitectura del sistema",
                     9, TOTAL_SLIDES)

    _add_text(slide, "Seis capas: captura, almacenamiento, estadística, "
              "inferencia, modelos bayesianos y reportes.", MARGEN,
              Inches(1.88), ANCHO_CONTENIDO, Inches(0.26), size=10.5,
              color=GRIS, italic=True)

    imagen = None
    try:
        from esquema_general import generar_esquema_png
        imagen = generar_esquema_png()
    except Exception:  # Matplotlib/Graphviz no disponibles
        imagen = None

    # La figura trae fondo blanco y aire vertical: se recorta al contenido
    recorte = _recortar_margenes(imagen)
    if recorte is not None:
        imagen = recorte

    caja = _caja_ajustada(imagen, MARGEN, Inches(2.30), ANCHO_CONTENIDO,
                          Inches(4.05))
    if caja is not None:
        _add_picture_fit(slide, imagen, MARGEN, Inches(2.30),
                         ANCHO_CONTENIDO, Inches(4.05))
    else:
        _add_card(slide, MARGEN, Inches(2.30), ANCHO_CONTENIDO, Inches(4.05),
                  fill=BLANCO, border=CREAM_DEEP)
        _add_text(slide, "Captura → Almacenamiento → Estadística descriptiva "
                  "→ Inferencia → Modelos bayesianos → Reportes",
                  int(MARGEN) + Inches(0.40), Inches(2.30),
                  int(ANCHO_CONTENIDO) - Inches(0.80), Inches(4.05), size=14,
                  color=AZUL, bold=True, align=PP_ALIGN.CENTER,
                  anchor=MSO_ANCHOR.MIDDLE)

    _add_footer(slide, 9, TOTAL_SLIDES)
    return slide


# ============================================================
# SLIDE 10 — RESULTADOS
# ============================================================
def _slide_resultados(prs, ctx):
    """Seis KPI reales del dataset analizado."""
    slide = _nueva_diapositiva(prs)
    _add_slide_title(slide, "8. Resultados", "Resultados del dataset "
                     "analizado", 10, TOTAL_SLIDES)

    k = ctx.get("kpis", {})
    tarjetas = [
        ("Registros válidos", _num(k.get("n_clean"), 0),
         f"De {_num(k.get('n_total'), 0)} capturados; sin outliers"),
        ("Espera promedio", _num(k.get("espera_prom"), 2, " min"),
         "Tiempo medio en la fila"),
        ("Espera máxima", _num(k.get("espera_max"), 2, " min"),
         "Caso más crítico observado"),
        ("Consumo promedio", f"$ {_num(k.get('consumo_prom'), 2)}",
         "Gasto medio por cliente"),
        ("Servicio promedio", _num(k.get("servicio_prom"), 2, " min"),
         "Atención en caja por cliente"),
        ("Satisfacción media", f"{_num(k.get('sat_prom'), 2)} / 5",
         f"{_num(k.get('pct_pico'), 1, '%')} de registros en hora pico"),
    ]

    gap = Inches(0.30)
    ancho = int((int(ANCHO_CONTENIDO) - 2 * int(gap)) / 3)
    alto = Inches(1.85)
    tops = [Inches(1.95), Inches(3.95)]

    for i, (etiqueta, valor, nota) in enumerate(tarjetas):
        fila, columna = divmod(i, 3)
        left = int(MARGEN) + columna * (ancho + int(gap))
        _add_kpi_card(slide, left, int(tops[fila]), ancho, alto,
                      etiqueta=etiqueta, valor=valor, nota=nota,
                      valor_size=22)

    _add_text(slide, "Cifras calculadas sobre el dataset limpio; los outliers "
              f"detectados por IQR ({_num(k.get('outliers'), 0)}) se excluyen "
              "de los promedios.", MARGEN, Inches(6.05), ANCHO_CONTENIDO,
              Inches(0.50), size=9.5, color=GRIS, italic=True,
              line_spacing=1.15)

    _add_footer(slide, 10, TOTAL_SLIDES)
    return slide


# ============================================================
# SLIDE 11 — ANÁLISIS Y CONCLUSIONES
# ============================================================
def _slide_analisis_conclusiones(prs, ctx):
    """Hallazgos del análisis (izquierda) y conclusiones (tarjeta azul)."""
    slide = _nueva_diapositiva(prs)
    _add_slide_title(slide, "9. Análisis y conclusiones",
                     "Hallazgos y conclusiones", 11, TOTAL_SLIDES)

    _add_text(slide, "HALLAZGOS DEL ANÁLISIS", MARGEN, Inches(1.92),
              Inches(6.2), Inches(0.24), size=10, color=GRIS, bold=True,
              char_spacing=1.2)
    _hairline(slide, int(MARGEN) + Inches(0.02), Inches(2.22), Inches(1.1),
              color=DORADO, thickness=0.03)
    _add_bullets(slide, ANALISIS_BULLETS, MARGEN, Inches(2.40), Inches(6.2),
                 Inches(4.15), size=10.5, color=GRIS, spacing=11,
                 bullet_color=AZUL_CLARO)

    # ---- Tarjeta azul con conclusiones ----
    izquierda = Inches(7.35)
    ancho = Inches(5.23)
    _add_card(slide, izquierda, Inches(1.92), ancho, Inches(4.05), fill=AZUL)
    _add_text(slide, "CONCLUSIONES", int(izquierda) + Inches(0.34),
              Inches(2.18), int(ancho) - Inches(0.68), Inches(0.24), size=9.5,
              color=BLANCO, bold=True, char_spacing=1.2)
    _hairline(slide, int(izquierda) + Inches(0.34), Inches(2.48),
              int(ancho) - Inches(0.68), color=DORADO, thickness=0.03)
    _add_bullets(slide, CONCLUSIONES_BULLETS,
                 int(izquierda) + Inches(0.34), Inches(2.66),
                 int(ancho) - Inches(0.68), Inches(3.15), size=11,
                 color=BLANCO, bullet_color=BLANCO, spacing=13)

    _add_footer(slide, 11, TOTAL_SLIDES)
    return slide


# ============================================================
# SLIDE 12 — CIERRE
# ============================================================
def _slide_cierre(prs, ctx):
    """Cierre con agradecimiento, contacto y logos institucionales."""
    slide = _nueva_diapositiva(prs)
    centrado = PP_ALIGN.CENTER

    _add_card(slide, MARGEN, Inches(1.30), ANCHO_CONTENIDO, Inches(5.00),
              fill=AZUL)
    centro = int(MARGEN) + int(int(ANCHO_CONTENIDO) / 2)

    _add_text(slide, "CIERRE", 0, Inches(1.62), SLIDE_W, Inches(0.24),
              size=10, color=BLANCO, align=centrado, char_spacing=2.0)
    _add_text(slide, "Gracias por su atención", 0, Inches(1.95), SLIDE_W,
              Inches(0.80), size=38, color=BLANCO, bold=True, align=centrado)
    _hairline(slide, int(centro) - Inches(0.90), Inches(2.95),
              Inches(1.80), color=DORADO, thickness=0.035)

    _add_text(slide, AUTOR, 0, Inches(3.20), SLIDE_W, Inches(0.30), size=14,
              color=BLANCO, bold=True, align=centrado)
    _add_text(slide, EMAIL, 0, Inches(3.52), SLIDE_W, Inches(0.26), size=11,
              color=BLANCO, align=centrado)
    _add_text(slide, f"Docente: {PROFESOR}", 0, Inches(3.86), SLIDE_W,
              Inches(0.26), size=11, color=BLANCO, italic=True,
              align=centrado)

    _add_logos(slide, int(centro) - Inches(1.50), Inches(4.45), Inches(3.00),
               Inches(1.00))

    _add_text(slide, f"Seminario I · {PROGRAMA}", 0, Inches(5.70), SLIDE_W,
              Inches(0.26), size=9.5, color=BLANCO, align=centrado)

    _add_footer(slide, 12, TOTAL_SLIDES)
    return slide


# ============================================================
# API PÚBLICA
# ============================================================
#: Constructores en orden de aparición (un slide por elemento).
CONSTRUCTORES = [
    _slide_portada,              # 1
    _slide_agenda,               # 2
    _slide_titulo,               # 3
    _slide_objetivos,            # 4
    _slide_justificacion,        # 5
    _slide_metas,                # 6
    _slide_introduccion,         # 7
    _slide_metodologia,          # 8
    _slide_esquema,              # 9
    _slide_resultados,           # 10
    _slide_analisis_conclusiones,  # 11
    _slide_cierre,               # 12
]


def _nueva_presentacion():
    """Presentación 16:9 vacía con los estilos por omisión de python-pptx."""
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    return prs


def generar_presentacion_seminario(df=None, contexto=None) -> bytes:
    """Genera el deck del Reporte de Seminario I y devuelve sus bytes.

    Args:
        df: DataFrame de la cafetería (columnas de ``data_manager.COLUMNS``).
            Es obligatorio: la presentación reporta KPIs reales del dataset.
        contexto: diccionario opcional para sobreescribir el contexto
            (``kpis``, ``anio``, ``hora_pico``). Útil para pruebas o para
            fijar cifras ya calculadas por ``app.py``.

    Returns:
        Contenido binario del archivo ``.pptx`` listo para
        ``st.download_button``.

    Raises:
        ValueError: si ``df`` es ``None`` o no tiene registros.
    """
    if not _tiene_datos(df):
        raise ValueError(
            "Se requiere un DataFrame con al menos un registro para generar "
            "la presentación del Seminario I."
        )

    ctx = _construir_contexto(df=df, contexto=contexto)
    prs = _nueva_presentacion()
    for constructor in CONSTRUCTORES:
        constructor(prs, ctx)

    if len(prs.slides) != TOTAL_SLIDES:  # salvaguarda de integridad
        raise RuntimeError(
            f"La presentación generó {len(prs.slides)} diapositivas; se "
            f"esperaban {TOTAL_SLIDES}."
        )

    buffer = io.BytesIO()
    prs.save(buffer)
    buffer.seek(0)
    return buffer.getvalue()
