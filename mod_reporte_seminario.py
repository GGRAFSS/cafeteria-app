"""
Fase 1: secciones 1-5 del Reporte de Seminario I.

Genera el PDF del anteproyecto (Título, Objetivos, Justificación, Metas e
Introducción) reutilizando la infraestructura de ``ReporteCafeteriaEst``
(portada, fuentes Unicode, índices, encabezado/pie y helpers de párrafo y
tabla). Las secciones 6-11 quedan como marcadores de posición para las fases
posteriores.
"""
import io
from datetime import datetime

import pandas as pd
from fpdf import FPDF

try:
    from mod_reporte_est import (
        ReporteCafeteriaEst, _contexto, _get_asset_path,
        _fmt, _pct, _fig_a_png,
    )
except ImportError as exc:  # pragma: no cover - sólo si falta la base
    print(
        "[mod_reporte_seminario] ERROR: no se pudo importar "
        f"mod_reporte_est ({exc}). El Reporte de Seminario no funcionará."
    )

    class ReporteCafeteriaEst(FPDF):  # type: ignore[no-redef]
        """Stub de emergencia: la infraestructura real vive en mod_reporte_est."""

        def __init__(self):
            raise NotImplementedError(
                "mod_reporte_est no está disponible: no se puede generar "
                "el Reporte de Seminario."
            )

    def _contexto(df=None, *args, **kwargs):  # type: ignore[misc]
        raise NotImplementedError("mod_reporte_est._contexto no disponible")

    def _get_asset_path(nombre, *args, **kwargs):  # type: ignore[misc]
        raise NotImplementedError("mod_reporte_est._get_asset_path no disponible")

    def _fmt(valor, decimales=3, sufijo="", *args, **kwargs):  # type: ignore[misc]
        raise NotImplementedError("mod_reporte_est._fmt no disponible")

    def _pct(valor, decimales=1, *args, **kwargs):  # type: ignore[misc]
        raise NotImplementedError("mod_reporte_est._pct no disponible")

    def _fig_a_png(fig, dpi=110, *args, **kwargs):  # type: ignore[misc]
        raise NotImplementedError("mod_reporte_est._fig_a_png no disponible")


# ============================================================
# CONSTANTES DEL DOCUMENTO
# ============================================================
TITULO_TEMA = (
    "Modelado Estocástico y Análisis Exploratorio para la "
    "Optimización de Filas en una Cafetería Universitaria"
)
AUTOR = "Lic. Rodríguez Avilez Selene"
EMAIL = "lm262062@tectijuana.edu.mx"
MATERIA = "Seminario I"
PROFESOR = "Dra. Patricia Melin"
INSTITUCION = "TecNM — Instituto Tecnológico de Tijuana"
PROGRAMA = "Maestría en Inteligencia Artificial"

OBJETIVO_GENERAL = (
    "Diseñar e implementar un sistema computacional fundamentado en "
    "modelos estadísticos y probabilísticos (descriptivos, inferenciales "
    "y bayesianos) para el análisis integral del flujo de clientes, con "
    "el fin de optimizar la gestión operativa, predecir la ocupación y "
    "mejorar la toma de decisiones en una cafetería universitaria."
)

OBJETIVOS_ESPECIFICOS = [
    "Construcción y Preparación del Dataset (Unidad 1): Generar un "
    "conjunto de datos sintético de 200 registros que represente el flujo "
    "de clientes y sus características demográficas. Implementar técnicas "
    "de limpieza para el tratamiento de datos faltantes y la detección de "
    "valores atípicos mediante el análisis de rangos intercuartílicos.",
    "Análisis Exploratorio y Visualización (Unidad 1): Calcular medidas "
    "de tendencia central y de dispersión. Generar visualizaciones para "
    "identificar la distribución empírica de los tiempos de espera y el "
    "consumo de los clientes.",
    "Modelado de Distribuciones de Probabilidad (Unidad 2): Ajustar "
    "distribuciones teóricas a los datos empíricos (Exponencial para "
    "tiempos de espera y Poisson para llegadas) y validar su ajuste "
    "mediante pruebas de bondad (Kolmogorov-Smirnov) y gráficos Q-Q.",
    "Inferencia Estadística y Pruebas de Hipótesis (Unidad 3): Aplicar "
    "pruebas paramétricas (t de Student) y no paramétricas (Mann-Whitney U) "
    "para comparar variables de interés, garantizando la validez "
    "estadística de los hallazgos.",
    "Modelado Predictivo Bayesiano (Unidad 4): Implementar un clasificador "
    "Naive Bayes y calcular probabilidades posteriores (Teorema de Bayes) "
    "para predecir la satisfacción del cliente o la probabilidad de acudir "
    "en hora pico, evaluando la calibración con Log-loss y Brier Score.",
    "Desarrollo del Sistema Funcional: Crear una aplicación en Python que "
    "integre captura de datos, cálculos estadísticos automatizados, "
    "generación de reportes visuales y predicciones probabilísticas, "
    "sirviendo como herramienta de soporte para la administración de la "
    "cafetería.",
]

METAS = [
    "M1. Construir y depurar un dataset sintético de al menos 200 registros "
    "con tratamiento documentado de faltantes y outliers.",
    "M2. Producir el análisis exploratorio completo (media, mediana, moda, "
    "varianza, desviación estándar, percentiles) con al menos 5 "
    "visualizaciones por variable clave.",
    "M3. Ajustar y validar dos distribuciones teóricas (Exponencial y "
    "Poisson) con prueba KS a α=0.05 y gráficos Q-Q documentados.",
    "M4. Ejecutar al menos dos pruebas de hipótesis (t de Student y "
    "Mann-Whitney U) con verificación de supuestos y tamaño del efecto.",
    "M5. Entrenar un clasificador Naive Bayes con métricas de calibración "
    "(Log-loss y Brier Score) y una calculadora de Bayes funcional.",
    "M6. Entregar una aplicación Streamlit funcional con captura, análisis, "
    "modelos y generación de reportes PDF descargables.",
]

JUSTIFICACION = (
    "El flujo de clientes en una cafetería universitaria es un fenómeno "
    "inherentemente aleatorio y dinámico. La gestión de filas, la "
    "asignación del personal y la previsión de inventario no pueden "
    "basarse únicamente en la intuición o en observaciones empíricas "
    "aisladas; requieren de un enfoque estadístico y computacional "
    "riguroso que permita cuantificar la incertidumbre.\n\n"
    "Este proyecto se justifica por la necesidad de aplicar los "
    "conocimientos teóricos de la ciencia de datos a un entorno operativo "
    "real. A través de la construcción de un dataset sintético que simula "
    "condiciones del mundo real (incluyendo datos faltantes y valores "
    "atípicos propios de errores humanos o de captura), se sientan las "
    "bases para un análisis profundo.\n\n"
    "La relevancia de esta propuesta radica en su carácter integral. No "
    "se limita a un análisis descriptivo, sino que abarca desde la "
    "limpieza y visualización de datos (Unidad 1), pasando por el ajuste "
    "de variables aleatorias y distribuciones de probabilidad (Unidad 2), "
    "la validación de supuestos mediante pruebas de hipótesis paramétricas "
    "y no paramétricas (Unidad 3), hasta la implementación de modelos "
    "bayesianos para la predicción de comportamientos (Unidad 4). "
    "Finalmente, todo este bagaje estadístico se materializa en el "
    "desarrollo de un sistema funcional que permitirá a los "
    "administradores de la cafetería transformar datos crudos en "
    "decisiones estratégicas."
)

INTRODUCCION = (
    "El presente proyecto aborda la optimización operativa de una "
    "cafetería universitaria desde una perspectiva integral de la ciencia "
    "de datos. El sistema analiza el flujo de clientes en el horario "
    "matutino (7:00 a 11:00 AM), periodo en el que se concentra la mayor "
    "demanda y se generan las filas más largas.\n\n"
    "El documento se estructura en once secciones alineadas con las cuatro "
    "unidades del temario de Modelos Estadísticos: análisis descriptivo, "
    "distribuciones de probabilidad, inferencia y pruebas de hipótesis, y "
    "modelado bayesiano. Cada unidad se materializa en la aplicación "
    "funcional que acompaña al reporte.\n\n"
    "El alcance del proyecto se limita al horario matutino y al dataset "
    "sintético construido con fines académicos. No se persigue una "
    "predicción perfecta, sino demostrar la aplicabilidad del rigor "
    "estadístico en la toma de decisiones operativas reales."
)


# ============================================================
# PDF DEL REPORTE DE SEMINARIO
# ============================================================
class ReporteSeminario(ReporteCafeteriaEst):
    """Reporte de Seminario I: hereda la infraestructura del reporte
    institucional y añade las 11 secciones del OBJETIVO.txt."""

    def __init__(self):
        super().__init__()
        # La clase base ya llamó a _register_unicode_fonts() e
        # _init_registros(). No dupliques.

    def portada_seminario(self):
        """Sobreescribe portada_institucional para poner los datos
        de Seminario I."""
        self._saltar_header_footer(True)
        self.add_page()

        # Logos (reutiliza _get_asset_path)
        logo_tec = _get_asset_path("logo_tecnm_virtual.png")
        logo_ia = _get_asset_path("logo_maestria_ia.png")
        if logo_tec:
            self.image(logo_tec, x=92, y=18, w=26)
        if logo_ia:
            self.image(logo_ia, x=91, y=240, w=28)

        self.set_y(68)
        self.set_font(self.FONT, "B", 13)
        self.set_text_color(62, 39, 35)
        self.cell(0, 8, "INSTITUTO TECNOLÓGICO DE TIJUANA", 0, 1, "C")
        self.set_font(self.FONT, "", 11)
        self.cell(0, 6, PROGRAMA, 0, 1, "C")
        self.ln(6)

        self.set_draw_color(212, 163, 115)
        self.line(60, self.get_y(), 150, self.get_y())
        self.ln(10)

        self.set_font(self.FONT, "B", 15)
        self.set_text_color(0, 0, 0)
        self.multi_cell(0, 8, "Reporte de Seminario I", 0, "C")
        self.ln(4)
        self.set_font(self.FONT, "I", 11)
        self.multi_cell(0, 6, TITULO_TEMA, 0, "C")
        self.ln(8)

        self.set_draw_color(212, 163, 115)
        self.line(60, self.get_y(), 150, self.get_y())
        self.ln(14)

        self.set_font(self.FONT, "", 11)
        self.set_text_color(0, 0, 0)
        self.cell(0, 6, "Autor:", 0, 1, "C")
        self.set_font(self.FONT, "B", 11)
        self.cell(0, 6, AUTOR, 0, 1, "C")
        self.set_font(self.FONT, "", 10)
        self.cell(0, 5, EMAIL, 0, 1, "C")
        self.ln(8)

        self.set_font(self.FONT, "", 10)
        self.cell(0, 6, f"Docente: {PROFESOR}", 0, 1, "C")
        self.cell(0, 6, f"Materia: {MATERIA}", 0, 1, "C")
        self.cell(0, 6, INSTITUCION, 0, 1, "C")
        self.ln(8)

        self.set_font(self.FONT, "I", 10)
        self.cell(0, 6, "Tijuana, Baja California", 0, 1, "C")
        self.cell(0, 6, f"Noviembre {datetime.now().year}", 0, 1, "C")

        self._saltar_header_footer(False)

    def _seccion_titulo(self, num, texto):
        """Título de sección numerada. NO abre página nueva (el
        llamador decide). Registra en indice_caps."""
        alias = f"{num}. {texto}"
        self.cap_actual = f"Sección {num}: {texto[:40]}"
        self.indice_caps[alias] = self.page_no()
        self.set_font(self.FONT, "B", 13)
        self.set_text_color(62, 39, 35)
        self.set_x(self.l_margin)
        self.cell(0, 9, alias, 0, 1, "L")
        self.set_draw_color(76, 175, 80)
        self.line(self.get_x(), self.get_y(), self.get_x() + 190,
                  self.get_y())
        self.ln(4)

    def _vineta(self, texto):
        """Bullet con color latte."""
        self.set_x(self.l_margin + 2)
        self.set_font(self.FONT, "", 9)
        self.set_text_color(62, 39, 35)
        self.multi_cell(0, 5, f"•  {texto}", 0, "L")
        self.ln(1)

    def _seccion_objetivos(self):
        self.add_page()
        self._seccion_titulo(2, "OBJETIVOS")
        self.subtitulo("Objetivo general")
        self.parrafo(OBJETIVO_GENERAL)
        self.ln(3)
        self.subtitulo("Objetivos específicos")
        for i, obj in enumerate(OBJETIVOS_ESPECIFICOS, 1):
            self._vineta(f"OE{i}. {obj}")
        self.ln(2)

    def _seccion_justificacion(self):
        self.add_page()
        self._seccion_titulo(3, "JUSTIFICACIÓN")
        for parrafo in JUSTIFICACION.split("\n\n"):
            if parrafo.strip():
                self.parrafo(parrafo.strip())

    def _seccion_metas(self):
        self.add_page()
        self._seccion_titulo(4, "METAS")
        self.parrafo(
            "Las metas del proyecto se formulan como resultados "
            "verificables alineados con cada objetivo específico."
        )
        self.ln(2)
        for meta in METAS:
            self._vineta(meta)

    def _seccion_introduccion(self):
        self.add_page()
        self._seccion_titulo(5, "INTRODUCCIÓN")
        for parrafo in INTRODUCCION.split("\n\n"):
            if parrafo.strip():
                self.parrafo(parrafo.strip())


# ============================================================
# API PÚBLICA
# ============================================================
def generar_reporte_seminario_pdf(df=None) -> tuple[bytes | None, str | None]:
    """Genera el PDF de la Fase 1 del Reporte de Seminario I.

    Devuelve ``(bytes_pdf, None)`` si todo va bien o ``(None, mensaje)``
    cuando no hay datos suficientes o falla la construcción del PDF.
    """
    try:
        if df is None:
            import data_manager as dm
            df, err_load = dm.load_data()
            if err_load:
                return None, f"Error al cargar datos: {err_load}"
        if df is None or len(df) < 20:
            return None, "Se requieren al menos 20 registros."

        pdf = ReporteSeminario()
        pdf.set_auto_page_break(auto=True, margin=15)

        # Portada
        pdf.portada_seminario()

        # Sección 1: Título (sin página nueva, es la primera)
        pdf.add_page()
        pdf._seccion_titulo(1, "TÍTULO")
        pdf.parrafo(TITULO_TEMA)

        # Secciones 2-5
        pdf._seccion_objetivos()
        pdf._seccion_justificacion()
        pdf._seccion_metas()
        pdf._seccion_introduccion()

        # Placeholders para Fases 2-3
        for num, nombre in [
            (6, "METODOLOGÍA"),
            (7, "ESQUEMA GENERAL DEL PROYECTO"),
            (8, "RESULTADOS"),
            (9, "ANÁLISIS DE RESULTADOS"),
            (10, "CONCLUSIONES"),
            (11, "REFERENCIAS BIBLIOGRÁFICAS"),
        ]:
            pdf.add_page()
            pdf._seccion_titulo(num, nombre)
            pdf.parrafo(f"[Contenido pendiente de Fase posterior.]")

        return bytes(pdf.output()), None
    except Exception as exc:
        import traceback
        traceback.print_exc()
        return None, f"Error al generar reporte: {exc}"
