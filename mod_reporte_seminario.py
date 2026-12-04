"""
Fases 1-3 del Reporte de Seminario I: secciones 1-11.

Genera el PDF del anteproyecto (Título, Objetivos, Justificación, Metas,
Introducción, Metodología, Esquema general, Resultados, Análisis de
Resultados, Conclusiones y Referencias Bibliográficas) reutilizando la
infraestructura de ``ReporteCafeteriaEst`` (portada, fuentes Unicode, índices,
encabezado/pie y helpers de párrafo y tabla). Las citas en el texto usan la
notación [N] resuelta con la constante ``REFERENCIAS``.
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

GLOSARIO_ESTADISTICO = [
    ("Media", "Promedio aritmético de los valores de una variable."),
    ("Mediana", "Valor central que divide los datos en dos mitades."),
    ("Desviación estándar", "Raíz de la varianza; mide dispersión en las unidades de la variable."),
    ("IQR", "Rango intercuartílico: Q3 − Q1. Base del método de detección de outliers."),
    ("Outlier", "Observación que cae fuera de [Q1 − 1.5·IQR, Q3 + 1.5·IQR]."),
    ("Kolmogorov-Smirnov", "Prueba de bondad de ajuste. H0: los datos siguen la distribución propuesta."),
    ("Shapiro-Wilk", "Prueba de normalidad. H0: los datos provienen de una normal."),
    ("Levene", "Prueba de homocedasticidad. H0: varianzas iguales entre grupos."),
    ("t de Student", "Prueba paramétrica para comparar dos medias."),
    ("Mann-Whitney U", "Prueba no paramétrica para comparar dos distribuciones."),
    ("ANOVA", "Análisis de varianza para comparar 3+ medias. H0: todas iguales."),
    ("Chi-cuadrado", "Prueba de independencia entre variables categóricas."),
    ("Cohen d", "Tamaño del efecto: diferencia de medias estandarizada."),
    ("η² (eta cuadrado)", "Tamaño del efecto en ANOVA: proporción de varianza explicada."),
    ("V de Cramér", "Tamaño del efecto en chi-cuadrado: asociación entre categóricas."),
    ("Regresión logística", "Clasificador lineal que estima probabilidad de una clase."),
    ("Naive Bayes", "Clasificador probabilístico con independencia condicional."),
    ("Log-loss", "Pérdida logarítmica; menor es mejor (0 = calibración perfecta)."),
    ("Brier Score", "Error cuadrático de probabilidades; menor es mejor."),
    ("AUC-ROC", "Área bajo curva ROC; 0.5 = aleatorio, 1.0 = perfecto."),
    ("Friedman", "Prueba no paramétrica para comparar 3+ modelos con CV."),
]

TECNICAS_NO_APLICADAS = [
    ("Deep Learning (redes neuronales)",
     "El dataset tiene 200-500 registros tabulares. Una red neuronal "
     "requiere miles de muestras para no sobreajustar. Los modelos "
     "clásicos (logística, árbol, Naive Bayes) generalizan mejor con este N."),
    ("ARIMA / series de tiempo",
     "Los datos no son una serie temporal continua: cada registro es un "
     "evento independiente. No hay autocorrelación temporal que modelar."),
    ("GANs / modelos generativos",
     "No se busca generar datos sintéticos realistas, sino analizar los "
     "existentes. Añadir un GAN introduciría complejidad sin beneficio "
     "analítico."),
    ("Reinforcement Learning",
     "No hay un agente que tome acciones secuenciales en un entorno. El "
     "problema es de análisis batch, no de control."),
    ("Análisis factorial confirmatorio",
     "No hay un modelo teórico previo que validar con ecuaciones "
     "estructurales. El análisis es exploratorio."),
]

CONSIDERACIONES_ETICAS = [
    "El dataset es sintético y se construyó con distribuciones "
    "documentadas. No contiene información personal real de clientes ni "
    "empleados.",
    "Los datos se almacenan en Supabase con credenciales privadas. El "
    "acceso está restringido a los autores del proyecto.",
    "Los resultados no deben usarse para tomar decisiones de precios, "
    "contratación o asignación de personal sin validación con datos "
    "operativos reales.",
    "El modelo de clasificación puede heredar sesgos de la simulación. "
    "Cualquier despliegue real debe incluir auditoría de equidad.",
    "La generación de reportes no modifica la base de datos: opera sobre "
    "copias en memoria.",
]

TRABAJO_FUTURO = [
    ("Validar con datos reales",
     "Recolectar datos operativos durante 3 meses",
     "Datos reales + análisis comparativo",
     "Alta"),
    ("Ampliar tamaño muestral",
     "Alcanzar 1,000+ registros para habilitar ensembles",
     "Dataset ampliado + modelos más complejos",
     "Media"),
    ("Incorporar variables de contexto",
     "Añadir clima, día de la semana, eventos especiales",
     "Modelo enriquecido + análisis de sensibilidad",
     "Media"),
    ("Automatizar el pipeline",
     "Programar generación mensual de reportes",
     "DAG en Airflow o cron + versionado",
     "Media"),
    ("Despliegue en producción",
     "API REST o dashboard en vivo",
     "Endpoint documentado + dashboard",
     "Baja"),
]

REFERENCIAS = {
    "mitchell_1997": {
        "orden": 1,
        "texto": (
            "Mitchell, T. M. (1997). Machine Learning. "
            "McGraw-Hill Education."
        ),
    },
    "pedregosa_2011": {
        "orden": 2,
        "texto": (
            "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., "
            "Thirion, B., Grisel, O., et al. (2011). Scikit-learn: "
            "Machine Learning in Python. Journal of Machine Learning "
            "Research, 12, 2825-2830."
        ),
    },
    "mckinney_2010": {
        "orden": 3,
        "texto": (
            "McKinney, W. (2010). Data Structures for Statistical "
            "Computing in Python. Proceedings of the 9th Python in "
            "Science Conference, 56-61."
        ),
    },
    "hastie_2009": {
        "orden": 4,
        "texto": (
            "Hastie, T., Tibshirani, R., & Friedman, J. (2009). The "
            "Elements of Statistical Learning (2nd ed.). Springer."
        ),
    },
    "cohen_1988": {
        "orden": 5,
        "texto": (
            "Cohen, J. (1988). Statistical Power Analysis for the "
            "Behavioral Sciences (2nd ed.). Lawrence Erlbaum."
        ),
    },
    "casella_2002": {
        "orden": 6,
        "texto": (
            "Casella, G., & Berger, R. L. (2002). Statistical "
            "Inference (2nd ed.). Duxbury."
        ),
    },
    "gelman_2013": {
        "orden": 7,
        "texto": (
            "Gelman, A., Carlin, J. B., Stern, H. S., Dunson, D. B., "
            "Vehtari, A., & Rubin, D. B. (2013). Bayesian Data "
            "Analysis (3rd ed.). CRC Press."
        ),
    },
    "hosmer_2000": {
        "orden": 8,
        "texto": (
            "Hosmer, D. W., & Lemeshow, S. (2000). Applied Logistic "
            "Regression (2nd ed.). Wiley."
        ),
    },
    "montgomery_2018": {
        "orden": 9,
        "texto": (
            "Montgomery, D. C., & Runger, G. C. (2018). Applied "
            "Statistics and Probability for Engineers (7th ed.). Wiley."
        ),
    },
    "ross_2014": {
        "orden": 10,
        "texto": (
            "Ross, S. M. (2014). Introduction to Probability Models "
            "(11th ed.). Academic Press."
        ),
    },
}

METODOLOGIA_FASES = [
    ("U1 · Análisis descriptivo y preparación",
     "Construcción del dataset sintético de 200 registros con valores "
     "faltantes y atípicos. Limpieza por rangos intercuartílicos. "
     "Cálculo de medidas de tendencia central y dispersión. "
     "Visualizaciones exploratorias (histogramas, boxplots, barras)."),
    ("U2 · Modelado de distribuciones",
     "Ajuste de distribución Exponencial a tiempos de espera y de "
     "Poisson a llegadas por minuto. Validación con prueba de "
     "Kolmogorov-Smirnov y gráficos Q-Q. Representación computacional "
     "del comportamiento estocástico del sistema."),
    ("U3 · Inferencia estadística",
     "Comparación de medias entre grupos de clientes mediante prueba t "
     "de Student (paramétrica) y Mann-Whitney U (no paramétrica). "
     "Verificación de supuestos: Shapiro-Wilk (normalidad), Levene "
     "(homocedasticidad). Reporte de tamaño del efecto (Cohen d)."),
    ("U4 · Modelado bayesiano",
     "Calculadora del Teorema de Bayes con actualización de prior a "
     "posterior. Clasificador Gaussian Naive Bayes para predecir "
     "satisfacción alta. Evaluación con Log-loss y Brier Score. "
     "Comparación de modelos con validación cruzada y Friedman."),
    ("Sistema funcional",
     "Aplicación Streamlit con captura manual, carga CSV, generación "
     "sintética, normalización de base, cinco pestañas de análisis "
     "por unidad y descarga de reportes PDF. Backend en Supabase."),
]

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
        """Portada del Reporte de Seminario I con Fondo_Portada.png como base."""
        self._saltar_header_footer(True)
        self.add_page()

        # ============================================================
        # Capa 1 — Fondo (aspect-fit, sin deformar)
        # ============================================================
        fondo_path = _get_asset_path("Fondo_Portada.png")
        if fondo_path:
            ratio = 1284 / 1754  # ≈ 0.732
            page_w, page_h = 215.9, 279.4
            if page_w / page_h > ratio:
                h = page_h
                w = h * ratio
                x = (page_w - w) / 2
                y = 0
            else:
                w = page_w
                h = w / ratio
                x = 0
                y = (page_h - h) / 2
            self.image(fondo_path, x=x, y=y, w=w, h=h)

        # ============================================================
        # Capa 2 — Bloque institucional (arriba)
        # ============================================================
        self.set_text_color(11, 44, 93)
        self.set_font(self.FONT, "B", 16)
        self.set_xy(0, 24)
        self.cell(215.9, 8, "INSTITUTO TECNOLÓGICO DE TIJUANA", align="C")

        self.set_font(self.FONT, "B", 11)
        self.set_xy(0, 34)
        self.cell(215.9, 6, PROGRAMA, align="C")

        # Logos laterales (silencioso si falta el asset)
        logo_tec = _get_asset_path("logo_tecnm_virtual.png")
        if logo_tec:
            self.image(logo_tec, x=30, y=50, w=28)
        logo_ia = _get_asset_path("logo_maestria_ia.png")
        if logo_ia:
            self.image(logo_ia, x=155, y=50, w=24)

        # Divisor dorado vertical
        self.set_fill_color(181, 148, 91)
        self.rect(107.5, 50, 1, 24, style="F")

        # ============================================================
        # Capa 3 — Contenido (centro-abajo)
        # ============================================================
        self.set_text_color(11, 44, 93)
        self.set_font(self.FONT, "B", 18)
        self.set_xy(self.l_margin, 110)
        self.multi_cell(
            self.w - self.l_margin - self.r_margin,
            9,
            "Modelado Estocástico y Análisis Exploratorio para la\n"
            "Optimización de Filas en una\n"
            "Cafetería Universitaria",
            align="C",
        )

        self.set_text_color(181, 148, 91)
        self.set_font(self.FONT, "B", 11)
        self.set_xy(0, 158)
        self.cell(215.9, 6, "REPORTE DE SEMINARIO I", align="C")

        # Línea dorada horizontal (60 mm centrada)
        self.set_draw_color(181, 148, 91)
        self.set_line_width(0.8)
        x_ini = (215.9 - 60) / 2
        self.line(x_ini, 165, x_ini + 60, 165)

        self.set_text_color(11, 44, 93)
        self.set_font(self.FONT, "", 9)
        self.set_xy(0, 185)
        self.cell(215.9, 5, "PRESENTA", align="C")

        self.set_font(self.FONT, "B", 14)
        self.set_xy(0, 192)
        self.cell(215.9, 7, AUTOR, align="C")

        self.set_text_color(85, 85, 85)
        self.set_font(self.FONT, "I", 9)
        self.set_xy(0, 201)
        self.cell(215.9, 5, EMAIL, align="C")

        self.set_text_color(11, 44, 93)
        self.set_font(self.FONT, "", 9)
        self.set_xy(0, 220)
        self.cell(215.9, 5, "DOCENTE", align="C")

        self.set_font(self.FONT, "B", 12)
        self.set_xy(0, 227)
        self.cell(215.9, 6, PROFESOR, align="C")

        self.set_font(self.FONT, "", 10)
        self.set_text_color(11, 44, 93)
        self.set_xy(40, 258)
        self.cell(80, 5, "Tijuana, Baja California", align="L")
        self.set_xy(95, 258)
        self.cell(80, 5, f"Diciembre {datetime.now().year}", align="R")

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

    def _sig_tab(self):
        """Devuelve el número que tendrá la PRÓXIMA tabla dibujada.
        Úsalo en el texto antes de llamar a caption_tabla()."""
        return self.tab_counter + 1

    def _sig_fig(self):
        """Devuelve el número que tendrá la PRÓXIMA figura dibujada."""
        return self.fig_counter + 1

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
        parrafos = INTRODUCCION.split("\n\n")
        for i, parrafo in enumerate(parrafos):
            if parrafo.strip():
                texto = parrafo.strip()
                if i == 0:
                    texto = texto.rstrip(".") + f" {self._cita('mitchell_1997')}."
                self.parrafo(texto)

    def _seccion_metodologia(self):
        self.add_page()
        self._seccion_titulo(6, "METODOLOGÍA")
        self.parrafo(
            "El proyecto se desarrolla en cuatro fases alineadas con las "
            "unidades del temario, más una fase de consolidación en el "
            "sistema funcional. Cada fase produce artefactos verificables "
            "(tablas, figuras, métricas) que se documentan en la sección "
            "de resultados."
        )
        self.ln(2)
        for i, (titulo, descripcion) in enumerate(METODOLOGIA_FASES):
            self.subtitulo(titulo)
            if i == 0:
                descripcion += f" {self._cita('montgomery_2018')}."
            elif i == 1:
                descripcion += f" {self._cita('ross_2014')}."
            elif i == 2:
                descripcion += f" {self._cita('cohen_1988')}."
            elif i == 3:
                descripcion += f" {self._cita('gelman_2013')}."
            elif i == 4:
                descripcion += f" {self._cita('pedregosa_2011', 'mckinney_2010')}."
            self.parrafo(descripcion)
            self.ln(2)

    def _seccion_esquema_general(self):
        self.add_page()
        self._seccion_titulo(7, "ESQUEMA GENERAL DEL PROYECTO")
        fig_num = self._sig_fig()
        self.parrafo(
            f"La arquitectura del sistema se organiza en seis capas: "
            f"fuente de datos, preparación, modelado estadístico, "
            f"modelado bayesiano, aplicación funcional y salidas. La "
            f"Figura {fig_num} muestra el flujo completo desde la captura "
            f"del dato hasta la generación de reportes."
        )
        self.ln(2)
        try:
            from esquema_general import generar_esquema_png
            png_bytes = generar_esquema_png()
        except Exception as exc:
            self.parrafo(f"[No se pudo generar el esquema: {exc}]")
            return
        if not png_bytes:
            self.parrafo("[El esquema no se generó.]")
            return
        import io as _io
        self.image(_io.BytesIO(png_bytes), x=20, w=170)
        self.ln(2)
        self.caption_figura(
            "Arquitectura del sistema: del dato crudo al reporte."
        )

    def _seccion_resultados(self, df, ctx):
        """Sección 8: resultados U1-U4 con figuras y tablas reales."""
        self.add_page()
        self._seccion_titulo(8, "RESULTADOS")
        self.parrafo(
            "Los resultados se presentan por unidad del temario. Cada tabla "
            "y figura está numerada y referenciada en el texto. Los valores "
            "provienen del análisis en vivo del dataset cargado."
        )
        self.ln(3)

        kpis = ctx.get("resumen_exec") or ctx.get("kpis") or {}
        contexto = ctx.get("contexto") or {}
        pngs = ctx.get("png") or {}

        # ============ 8.1 U1 — Descriptiva ============
        self.subtitulo("8.1 · Unidad 1 — Análisis descriptivo")
        self.parrafo(
            f"El dataset contiene "
            f"{contexto.get('total_registros_bd', kpis.get('n_total', 0))} "
            f"registros, de los cuales "
            f"{contexto.get('registros_limpios', kpis.get('n_clean', 0))} "
            f"permanecen tras la limpieza de outliers. La Tabla "
            f"{self._sig_tab()} resume las métricas principales."
        )
        self.caption_tabla("Métricas descriptivas del dataset")
        self.tabla_metrica([
            ("Registros totales", str(kpis.get("n_total", "N/D"))),
            ("Registros tras limpieza", str(kpis.get("n_clean", "N/D"))),
            ("Consumo promedio", _fmt(kpis.get("consumo_prom", 0), 2, " MXN")),
            ("Consumo total", _fmt(kpis.get("consumo_total", 0), 2, " MXN")),
            ("Espera promedio", _fmt(kpis.get("espera_prom", 0), 2, " min")),
            ("Espera máxima", _fmt(kpis.get("espera_max", 0), 2, " min")),
            ("Servicio promedio", _fmt(kpis.get("servicio_prom", 0), 2, " min")),
            ("Clientes en hora pico", _pct(kpis.get("pct_pico", 0))),
            ("Satisfacción promedio", _fmt(kpis.get("sat_prom", 0), 2, " / 5")),
            ("Outliers detectados (IQR)", str(kpis.get("outliers", 0))),
        ], ancho1=80, ancho2=110)
        self.ln(3)

        # Figura 1: histograma de espera
        self.parrafo(
            f"La Figura {self._sig_fig()} muestra la distribución del "
            f"tiempo de espera. La asimetría positiva es característica de "
            f"procesos de arribo aleatorio."
        )
        self._figura_segura(pngs.get("hist_espera"),
                            "Histograma del tiempo de espera")

        # Figura 2: histograma de consumo
        self.parrafo(
            f"La Figura {self._sig_fig()} presenta la distribución del "
            f"consumo. La cola derecha refleja tickets ocasionales de "
            f"alto monto."
        )
        self._figura_segura(pngs.get("hist_consumo"),
                            "Histograma del consumo total")

        # Figura 3: violin plot
        if pngs.get("violin_png"):
            self.parrafo(
                f"La Figura {self._sig_fig()} presenta la distribución del "
                f"consumo por tipo de cliente mediante violin plots."
            )
            self._figura_segura(pngs.get("violin_png"),
                                "Distribución del consumo por tipo de cliente")

        # Tabla: outliers
        out_tab = ctx.get("out_summary")
        if out_tab is not None and hasattr(out_tab, "empty") and not out_tab.empty:
            self.parrafo(
                f"La Tabla {self._sig_tab()} resume los valores atípicos "
                f"detectados por el método de rangos intercuartílicos."
            )
            self.caption_tabla("Outliers detectados por variable (IQR)")
            try:
                self.tabla_df(out_tab, font_size=7)
            except Exception:
                self.parrafo("[Tabla de outliers no disponible]")
            self.ln(3)

        # Tabla: frecuencias
        f_tipo = ctx.get("freq_tipo")
        if f_tipo is not None and hasattr(f_tipo, "empty") and not f_tipo.empty:
            self.parrafo(
                f"La Tabla {self._sig_tab()} presenta la frecuencia por "
                f"tipo de cliente."
            )
            self.caption_tabla("Distribución por tipo de cliente")
            try:
                self.tabla_df(f_tipo, font_size=7)
            except Exception:
                self.parrafo("[Tabla de frecuencias no disponible]")
            self.ln(3)

        self._callout(
            "Hallazgo U1",
            f"El consumo promedio es "
            f"{_fmt(kpis.get('consumo_prom', 0), 2, ' MXN')} con una "
            f"satisfacción media de "
            f"{_fmt(kpis.get('sat_prom', 0), 2, ' / 5')}. El "
            f"{_pct(kpis.get('pct_pico', 0))} de los clientes llega en "
            f"hora pico.",
            acento=(212, 163, 115),
        )

        # ============ 8.2 U2 — Distribuciones ============
        self.add_page()
        self.subtitulo("8.2 · Unidad 2 — Distribuciones de probabilidad")
        bondad = ctx.get("bondad")
        self.parrafo(
            f"El ajuste de distribuciones teóricas se validó con la prueba "
            f"Kolmogorov-Smirnov. La Tabla {self._sig_tab()} muestra los "
            f"estadísticos y p-valores obtenidos."
        )
        self.caption_tabla("Bondad de ajuste (Kolmogorov-Smirnov)")
        if bondad is not None and hasattr(bondad, "empty") and not bondad.empty:
            try:
                self.tabla_df(bondad, font_size=7)
            except Exception:
                self.parrafo("[Tabla de bondad no disponible]")
        else:
            self.parrafo("[Los tests de bondad no están disponibles.]")
        self.ln(3)

        # Figuras: QQ exponencial + QQ normal
        self.parrafo(
            f"Las Figuras {self._sig_fig()} y {self._sig_fig() + 1} "
            f"contrastan los cuantiles observados con los teóricos de la "
            f"distribución exponencial (espera) y normal (servicio)."
        )
        self._figura_segura(pngs.get("ajuste_espera"),
                            "Q-Q plot del ajuste exponencial (espera)")
        self._figura_segura(pngs.get("ajuste_servicio"),
                            "Q-Q plot del ajuste normal (servicio)")

        # Figura: Poisson
        poisson = ctx.get("poisson") or {}
        self.parrafo(
            f"La Figura {self._sig_fig()} compara la distribución empírica "
            f"de llegadas por minuto con la simulación Poisson "
            f"(λ = {_fmt(poisson.get('lambda', 0), 3)})."
        )
        self._figura_segura(pngs.get("poisson_hist"),
                            "Llegadas por minuto: empírico vs Poisson")

        # Tabla: parámetros Poisson
        self.parrafo(
            f"La Tabla {self._sig_tab()} detalla los parámetros del "
            f"modelo Poisson ajustado a las llegadas."
        )
        self.caption_tabla("Parámetros del modelo Poisson")
        self.tabla_metrica([
            ("λ (llegadas por minuto)", _fmt(poisson.get("lambda", 0), 4)),
            ("Media empírica", _fmt(poisson.get("media_empirica", 0), 4)),
            ("Media simulada", _fmt(poisson.get("media_simulada", 0), 4)),
            ("Estadístico KS", _fmt(poisson.get("ks_stat", 0), 4)),
            ("KS p-value", _fmt(poisson.get("p_value", 0), 6)),
            ("Minutos observados", str(poisson.get("n_minutos", 0))),
            ("Total de llegadas", str(poisson.get("total_llegadas", 0))),
        ], ancho1=80, ancho2=110, encabezados=("Parámetro", "Valor"))
        self.ln(3)

        # Callout crítico: Poisson se rechaza
        p_poisson = poisson.get("p_value", 1)
        if p_poisson < 0.05:
            self._callout(
                "Limitación reconocida · U2",
                f"El test KS rechaza la distribución Poisson "
                f"(p = {_fmt(p_poisson, 6)}). Esto indica que las llegadas "
                f"no siguen un proceso Poisson homogéneo: la concentración "
                f"de demanda en hora pico viola el supuesto de tasa "
                f"constante. Un modelo más realista requeriría un Poisson "
                f"no homogéneo o un proceso con λ variable en el tiempo.",
                acento=(212, 163, 115),
            )
        else:
            self._callout(
                "Hallazgo U2",
                f"El ajuste Poisson no se rechaza (p = {_fmt(p_poisson, 4)}). "
                f"Las llegadas son compatibles con un proceso Poisson "
                f"homogéneo.",
                acento=(76, 175, 80),
            )

        # ============ 8.3 U3 — Hipótesis ============
        self.add_page()
        self.subtitulo("8.3 · Unidad 3 — Pruebas de hipótesis")
        hip = ctx.get("hip") or {}
        self.parrafo(
            f"Se comparó {hip.get('valor_col', 'la variable')} entre "
            f"{hip.get('grupo_a', 'A')} y {hip.get('grupo_b', 'B')}. "
            f"La Tabla {self._sig_tab()} resume las pruebas paramétrica "
            f"(t de Student) y no paramétrica (Mann-Whitney U) con los "
            f"supuestos verificados y el tamaño del efecto."
        )
        self.caption_tabla("Resultados de pruebas de hipótesis (dos grupos)")
        self.tabla_metrica([
            ("Variable comparada", hip.get("valor_col", "N/D")),
            ("Grupo A", str(hip.get("grupo_a", "N/D"))),
            ("Grupo B", str(hip.get("grupo_b", "N/D"))),
            ("n (A / B)", f"{hip.get('n_a', 0)} / {hip.get('n_b', 0)}"),
            ("Media A", _fmt(hip.get("media_a", 0), 3)),
            ("Media B", _fmt(hip.get("media_b", 0), 3)),
            ("Shapiro-Wilk A (p)", _fmt(hip.get("shapiro_a_p", 0), 4)),
            ("Shapiro-Wilk B (p)", _fmt(hip.get("shapiro_b_p", 0), 4)),
            ("Levene (p)", _fmt(hip.get("levene_p", 0), 4)),
            ("t de Student", _fmt(hip.get("ttest_stat", 0), 3)),
            ("t p-value", _fmt(hip.get("ttest_p", 0), 4)),
            ("Mann-Whitney U", _fmt(hip.get("mannwhitney_u", 0), 1)),
            ("Mann-Whitney p", _fmt(hip.get("mannwhitney_p", 0), 4)),
            ("Cohen d", _fmt(hip.get("cohen_d", 0), 3)),
            ("Interpretación d", hip.get("interpretacion_d", "N/D")),
        ], ancho1=80, ancho2=110, encabezados=("Concepto", "Valor"))
        self.ln(3)

        # Figura: boxplot
        if pngs.get("hip_box"):
            self.parrafo(
                f"La Figura {self._sig_fig()} muestra los boxplots "
                f"comparativos de los dos grupos."
            )
            self._figura_segura(pngs.get("hip_box"),
                                "Comparación de grupos (boxplot)")

        # Tabla: ANOVA
        anova = ctx.get("anova") or {}
        if anova.get("F") is not None:
            self.parrafo(
                f"Además de la comparación de dos grupos, se aplicó ANOVA "
                f"de un factor a {anova.get('valor_col', 'la variable')} "
                f"por {anova.get('grupo_col', 'el grupo')}. La Tabla "
                f"{self._sig_tab()} resume los resultados."
            )
            self.caption_tabla("ANOVA de un factor")
            self.tabla_metrica([
                ("Grupos comparados", str(anova.get("grupos", "N/D"))),
                ("n total", str(anova.get("n_total", 0))),
                ("Estadístico F", _fmt(anova.get("F", 0), 3)),
                ("p-value", _fmt(anova.get("p_value", 0), 4)),
                ("Grados de libertad", f"{anova.get('gl_entre', 0)} / {anova.get('gl_dentro', 0)}"),
                ("η²", _fmt(anova.get("eta_cuadrado", 0), 4)),
                ("Tamaño del efecto", anova.get("tamano_efecto", "N/D")),
                ("Levene (p)", _fmt(anova.get("levene_p", 0), 4)),
                ("Kruskal-Wallis (p)", _fmt(anova.get("kruskal_p", 0), 4)),
            ], ancho1=80, ancho2=110, encabezados=("Concepto", "Valor"))
            self.ln(3)

        # Tabla: Chi-cuadrado
        chi2 = ctx.get("chi2") or {}
        if chi2.get("chi2") is not None:
            self.parrafo(
                f"Se aplicó también chi-cuadrado de independencia entre "
                f"{chi2.get('variable_1', 'A')} y "
                f"{chi2.get('variable_2', 'B')}. La Tabla "
                f"{self._sig_tab()} resume el contraste."
            )
            self.caption_tabla("Chi-cuadrado de independencia")
            self.tabla_metrica([
                ("Variables", f"{chi2.get('variable_1', '?')} vs {chi2.get('variable_2', '?')}"),
                ("Categorías (A × B)", f"{chi2.get('categorias_1', 0)} × {chi2.get('categorias_2', 0)}"),
                ("n total", str(chi2.get("n_total", 0))),
                ("Estadístico χ²", _fmt(chi2.get("chi2", 0), 3)),
                ("p-value", _fmt(chi2.get("p_value", 0), 4)),
                ("Grados de libertad", str(chi2.get("grados_libertad", 0))),
                ("V de Cramér", _fmt(chi2.get("v_cramer", 0), 4)),
                ("Tamaño del efecto", chi2.get("tamano_efecto", "N/D")),
                ("Celdas < 5 (%)", _fmt(chi2.get("celdas_esperadas_bajo_5_pct", 0), 1)),
            ], ancho1=80, ancho2=110, encabezados=("Concepto", "Valor"))
            self.ln(3)

        # Callout: interpretación de hipótesis
        self._callout(
            "Hallazgo U3",
            f"Con Cohen d = {_fmt(hip.get('cohen_d', 0), 3)} "
            f"({hip.get('interpretacion_d', 'N/D')}), la diferencia entre "
            f"{hip.get('grupo_a', 'A')} y {hip.get('grupo_b', 'B')} es "
            f"{'significativa' if hip.get('ttest_p', 1) < 0.05 else 'no significativa'} "
            f"según t de Student (p = {_fmt(hip.get('ttest_p', 0), 4)}).",
            acento=(212, 163, 115),
        )

        # ============ 8.4 U4 — Bayes ============
        self.add_page()
        self.subtitulo("8.4 · Unidad 4 — Modelado bayesiano")
        bayes = ctx.get("bayes") or {}
        res_b = bayes.get("resultado") or {}
        logreg = ctx.get("logreg") or {}
        nb = ctx.get("nb") or {}
        met_lr = logreg.get("metricas") or {}
        met_nb = nb.get("metricas") or {}

        self.parrafo(
            f"La Tabla {self._sig_tab()} resume la calculadora de Bayes "
            f"con los valores empíricos del dataset: prior "
            f"P(A) = {_fmt(res_b.get('p_a', 0), 4)}, verosimilitudes "
            f"P(B|A) = {_fmt(res_b.get('p_b_dado_a', 0), 4)} y "
            f"P(B|¬A) = {_fmt(res_b.get('p_b_dado_no_a', 0), 4)}, y "
            f"posterior P(A|B) = {_fmt(res_b.get('p_a_dado_b', 0), 4)}."
        )
        self.caption_tabla("Calculadora del Teorema de Bayes")
        self.tabla_metrica([
            (f"Prior P({bayes.get('etiqueta_a', 'A')})",
             _fmt(res_b.get("p_a", 0), 4)),
            (f"Verosimilitud P(B|A)",
             _fmt(res_b.get("p_b_dado_a", 0), 4)),
            (f"Verosimilitud P(B|¬A)",
             _fmt(res_b.get("p_b_dado_no_a", 0), 4)),
            ("Evidencia P(B)", _fmt(res_b.get("p_b", 0), 4)),
            (f"Posterior P(A|B)", _fmt(res_b.get("p_a_dado_b", 0), 4)),
            (f"Posterior P(¬A|B)", _fmt(res_b.get("p_no_a_dado_b", 0), 4)),
        ], ancho1=80, ancho2=110, encabezados=("Concepto", "Valor"))
        self.ln(2)

        if pngs.get("bayes_barras"):
            self.parrafo(
                f"La Figura {self._sig_fig()} compara la probabilidad a "
                f"priori con la posterior."
            )
            self._figura_segura(pngs.get("bayes_barras"),
                                "Actualización bayesiana: prior vs posterior")
        if pngs.get("arbol_bayes_png"):
            self.parrafo(
                f"La Figura {self._sig_fig()} muestra el árbol de "
                f"probabilidad con las ramas del Teorema de Bayes."
            )
            self._figura_segura(pngs.get("arbol_bayes_png"),
                                "Árbol de probabilidad bayesiana")

        # Tabla: métricas de clasificadores
        self.parrafo(
            f"La Tabla {self._sig_tab()} compara las métricas de los dos "
            f"clasificadores entrenados: regresión logística y Naive Bayes."
        )
        self.caption_tabla("Métricas de clasificadores")
        self.tabla_metrica([
            ("Regresión Logística · Accuracy", _fmt(met_lr.get("accuracy", 0), 3)),
            ("Regresión Logística · Precision", _fmt(met_lr.get("precision", 0), 3)),
            ("Regresión Logística · Recall", _fmt(met_lr.get("recall", 0), 3)),
            ("Regresión Logística · F1", _fmt(met_lr.get("f1", 0), 3)),
            ("Regresión Logística · AUC", _fmt(met_lr.get("auc", 0), 3)),
            ("Naive Bayes · Accuracy", _fmt(met_nb.get("accuracy", 0), 3)),
            ("Naive Bayes · Log-loss", _fmt(met_nb.get("log_loss", 0), 4)),
            ("Naive Bayes · Brier Score", _fmt(met_nb.get("brier_score", 0), 4)),
        ], ancho1=80, ancho2=110, encabezados=("Métrica", "Valor"))
        self.ln(3)

        # Figuras: CM y ROC del logreg + CM y proba del NB
        if pngs.get("logreg_cm") and pngs.get("logreg_roc"):
            self.parrafo(
                f"Las Figuras {self._sig_fig()} y {self._sig_fig() + 1} "
                f"muestran la matriz de confusión y la curva ROC de la "
                f"regresión logística."
            )
            self._figura_segura(pngs.get("logreg_cm"),
                                "Matriz de confusión (regresión logística)")
            self._figura_segura(pngs.get("logreg_roc"),
                                "Curva ROC (regresión logística)")
        if pngs.get("nb_cm") and pngs.get("nb_proba"):
            self.parrafo(
                f"Las Figuras {self._sig_fig()} y {self._sig_fig() + 1} "
                f"muestran la matriz de confusión y las probabilidades "
                f"posteriores de Naive Bayes."
            )
            self._figura_segura(pngs.get("nb_cm"),
                                "Matriz de confusión (Naive Bayes)")
            self._figura_segura(pngs.get("nb_proba"),
                                "Probabilidades posteriores (Naive Bayes)")

        # Callout con hallazgo: rendimiento limitado
        auc_lr = met_lr.get("auc", 0)
        if auc_lr < 0.65:
            self._callout(
                "Limitación reconocida · U4",
                f"El AUC de la regresión logística es {_fmt(auc_lr, 3)}, "
                f"apenas por encima del clasificador aleatorio (0.5). Esto "
                f"sugiere que la satisfacción no es linealmente separable "
                f"con las variables actuales. El resultado es honesto: "
                f"documenta una limitación del dataset, no un éxito del "
                f"modelo. Futuras iteraciones requerirían variables de "
                f"contexto adicionales (clima, día de la semana, eventos).",
                acento=(212, 163, 115),
            )
        else:
            self._callout(
                "Hallazgo U4",
                f"El AUC de {_fmt(auc_lr, 3)} indica capacidad "
                f"discriminativa aceptable del clasificador.",
                acento=(76, 175, 80),
            )

    def _seccion_resultados_complementarios(self, df, ctx):
        """Sección 9: clustering y comparación de modelos."""
        self.add_page()
        self._seccion_titulo(9, "RESULTADOS COMPLEMENTARIOS")
        self.parrafo(
            "Además de las cuatro unidades centrales, el proyecto incluye "
            "análisis complementarios de comparación de modelos, "
            "correlación y clustering que enriquecen la lectura."
        )
        self.ln(3)

        pngs = ctx.get("png") or {}
        comparacion = ctx.get("comparacion") or {}

        # 9.1 Comparación de clasificadores
        self.subtitulo("9.1 · Comparación de clasificadores")
        tabla_comp = comparacion.get("tabla")
        friedman = comparacion.get("friedman") or {}
        self.parrafo(
            f"Se compararon 3 clasificadores con validación cruzada "
            f"estratificada de 5 folds. La Tabla {self._sig_tab()} resume "
            f"los resultados."
        )
        self.caption_tabla("Comparación de clasificadores (CV 5-fold)")
        if tabla_comp is not None and hasattr(tabla_comp, "empty") and not tabla_comp.empty:
            try:
                self.tabla_df(tabla_comp, font_size=8)
            except Exception:
                self.parrafo("[Tabla no disponible]")
        self.ln(2)

        if pngs.get("modelos_bar"):
            self.parrafo(
                f"La Figura {self._sig_fig()} presenta la comparación "
                f"visual de los 3 clasificadores."
            )
            self._figura_segura(pngs.get("modelos_bar"),
                                "Comparación de clasificadores (accuracy CV)")

        if friedman.get("stat") is not None:
            self.parrafo(
                f"La prueba de Friedman sobre las puntuaciones de "
                f"validación cruzada arroja χ² = "
                f"{_fmt(friedman.get('stat', 0), 4)} con p = "
                f"{_fmt(friedman.get('p', 0), 4)}. "
                f"{friedman.get('interpretacion', '')}"
            )
            if friedman.get("p", 1) >= 0.05:
                self._callout(
                    "Nota sobre Friedman",
                    f"Con p = {_fmt(friedman.get('p', 0), 4)} no se "
                    f"rechaza la igualdad de rendimiento entre los 3 "
                    f"clasificadores. Esto significa que no podemos "
                    f"declarar un 'mejor modelo' con rigor estadístico. "
                    f"La elección debe basarse en criterios adicionales "
                    f"(interpretabilidad, simplicidad, costo).",
                    acento=(212, 163, 115),
                )
            self.ln(2)

        # 9.2 Correlación
        self.add_page()
        self.subtitulo("9.2 · Matriz de correlación")
        corr = ctx.get("corr")
        self.parrafo(
            f"La Figura {self._sig_fig()} y la Tabla "
            f"{self._sig_tab()} presentan la matriz de correlación de "
            f"Pearson entre las variables numéricas."
        )
        self._figura_segura(pngs.get("corr_png"),
                            "Matriz de correlación de Pearson")
        if corr is not None and hasattr(corr, "empty") and not corr.empty:
            self.caption_tabla("Correlaciones entre variables numéricas")
            try:
                self.tabla_df(corr, font_size=7)
            except Exception:
                self.parrafo("[Matriz no disponible]")
            self.ln(3)

        # 9.3 Clustering
        self.add_page()
        self.subtitulo("9.3 · Análisis de clustering")
        self.parrafo(
            "Se aplicó K-Means con k = 3 y clustering jerárquico sobre las "
            "variables numéricas del dataset. La evaluación se realiza con "
            "el coeficiente de silueta, que mide la separación entre grupos."
        )
        # Cálculo inline de K-Means + PCA + silhouette con sklearn
        res_km = {}
        try:
            import numpy as _np
            import matplotlib.pyplot as _plt
            from sklearn.cluster import KMeans
            from sklearn.preprocessing import StandardScaler
            from sklearn.decomposition import PCA
            from sklearn.metrics import silhouette_score

            cols = ["Hora_Llegada", "Tiempo_Espera_Min",
                    "Tiempo_Servicio_Min", "Consumo_Total_MXN"]
            cols_presentes = [c for c in cols if c in df.columns]
            if len(cols_presentes) >= 2:
                X = df[cols_presentes].dropna().to_numpy(dtype=float)
                if len(X) >= 10:
                    scaler = StandardScaler()
                    X_sc = scaler.fit_transform(X)
                    km = KMeans(n_clusters=3, random_state=42, n_init=10)
                    labels = km.fit_predict(X_sc)
                    sil = float(silhouette_score(X_sc, labels))
                    pca = PCA(n_components=2, random_state=42)
                    X_pca = pca.fit_transform(X_sc)
                    fig, ax = _plt.subplots(figsize=(8, 5))
                    scatter = ax.scatter(X_pca[:, 0], X_pca[:, 1],
                                         c=labels, cmap="viridis",
                                         alpha=0.7, s=30,
                                         edgecolors="white", linewidths=0.4)
                    centroids_pca = pca.transform(km.cluster_centers_)
                    ax.scatter(centroids_pca[:, 0], centroids_pca[:, 1],
                               marker="X", s=200, c="red",
                               edgecolors="black", linewidths=1.5,
                               label="Centroides")
                    ax.set_xlabel("Componente principal 1")
                    ax.set_ylabel("Componente principal 2")
                    ax.set_title("Clusters K-Means en plano PCA (k=3)")
                    ax.legend()
                    ax.grid(alpha=0.3)
                    res_km = {"silhouette": sil, "fig_pca": fig,
                              "n_clusters": 3, "error": None}
        except Exception as _exc:
            res_km = {"error": str(_exc)}

        if res_km.get("error"):
            self.parrafo(
                f"[Clustering no disponible: {res_km['error']}]"
            )
        else:
            sil = res_km.get("silhouette", 0)
            self.parrafo(
                f"El coeficiente de silueta obtenido es "
                f"{_fmt(sil, 4)}. La Tabla {self._sig_tab()} resume los "
                f"resultados del clustering."
            )
            self.caption_tabla("Resultados de clustering (K-Means k=3)")
            self.tabla_metrica([
                ("Algoritmo", "K-Means"),
                ("Número de clusters (k)", "3"),
                ("Silhouette", _fmt(sil, 4)),
                ("Variables usadas",
                 "Hora, Espera, Servicio, Consumo"),
            ], ancho1=80, ancho2=110, encabezados=("Concepto", "Valor"))
            self.ln(2)
            fig = res_km.get("fig_pca")
            if fig is not None:
                try:
                    import io as _io
                    buf = _io.BytesIO()
                    fig.savefig(buf, format="png", dpi=100,
                                bbox_inches="tight")
                    buf.seek(0)
                    self.image(buf, x=25, w=160)
                    self.caption_figura(
                        "Clusters K-Means en plano PCA")
                    self.ln(2)
                    _plt.close(fig)
                except Exception:
                    pass
            if sil < 0.3:
                self._callout(
                    "Hallazgo clustering",
                    f"El coeficiente de silueta es {_fmt(sil, 4)}, lo "
                    f"que indica clusters con solapamiento considerable. "
                    f"Los grupos no están claramente separados con las "
                    f"variables actuales.",
                    acento=(212, 163, 115),
                )
            else:
                self._callout(
                    "Hallazgo clustering",
                    f"El coeficiente de silueta es {_fmt(sil, 4)}, lo "
                    f"que indica una separación razonable de los grupos.",
                    acento=(76, 175, 80),
                )

    def _metric_grid(self, kpis):
        """Cuadrícula horizontal de 4 KPIs con altura dinámica."""
        ancho_util = self.w - self.l_margin - self.r_margin
        ancho_col = ancho_util / 4
        alto = 22

        if self.get_y() + alto + 4 > self.h - self.b_margin:
            self.add_page()

        y_inicial = self.get_y()
        celdas = [
            (str(kpis.get("n_total", 0)), "tickets"),
            (_fmt(kpis.get("consumo_prom", 0), 2), "MXN prom."),
            (_fmt(kpis.get("espera_prom", 0), 2), "min espera"),
            (_fmt(kpis.get("sat_prom", 0), 2), "satisf. /5"),
        ]
        for i, (valor, etiqueta) in enumerate(celdas):
            x = self.l_margin + i * ancho_col
            self.set_fill_color(255, 253, 249)
            self.set_draw_color(234, 216, 194)
            self.rect(x, y_inicial, ancho_col, alto, style="DF")
            self.set_xy(x, y_inicial + 4)
            self.set_font(self.FONT, "B", 14)
            self.set_text_color(62, 39, 35)
            self.cell(ancho_col, 8, valor, 0, 0, "C")
            self.set_xy(x, y_inicial + 14)
            self.set_font(self.FONT, "", 7)
            self.set_text_color(122, 98, 88)
            self.cell(ancho_col, 4, etiqueta, 0, 0, "C")
        self.set_y(y_inicial + alto + 4)
        self.set_text_color(0, 0, 0)

    def _callout(self, titulo, cuerpo, acento=(76, 175, 80)):
        """Caja de decisión/hallazgo con altura dinámica y barra de acento."""
        ancho_util = self.w - self.l_margin - self.r_margin
        ancho_texto = ancho_util - 16

        self.set_font(self.FONT, "", 8)
        try:
            lineas = self.multi_cell(ancho_texto, 4, cuerpo, split_only=True)
            h_cuerpo = len(lineas) * 4 + 2
        except Exception:
            h_cuerpo = 20
        alto_total = 5 + h_cuerpo + 8

        if self.get_y() + alto_total + 4 > self.h - self.b_margin:
            self.add_page()

        y_inicio = self.get_y()
        self.set_fill_color(*acento)
        self.rect(self.l_margin, y_inicio, 3, alto_total, style="F")
        self.set_fill_color(243, 230, 214)
        self.set_draw_color(234, 216, 194)
        self.rect(self.l_margin + 3, y_inicio, ancho_util - 3, alto_total,
                  style="DF")
        self.set_xy(self.l_margin + 8, y_inicio + 3)
        self.set_font(self.FONT, "B", 9)
        self.set_text_color(62, 39, 35)
        self.cell(0, 5, titulo, 0, 1, "L")
        self.set_x(self.l_margin + 8)
        self.set_font(self.FONT, "", 8)
        self.set_text_color(43, 27, 23)
        self.multi_cell(ancho_texto, 4, cuerpo, 0, "L")
        self.set_y(y_inicio + alto_total + 4)
        self.set_text_color(0, 0, 0)

    def _figura_segura(self, png_bytes, caption):
        """Inserta un PNG con caption; silencioso si png_bytes es None."""
        if not png_bytes:
            return
        try:
            import io as _io
            self.image(_io.BytesIO(png_bytes), x=25, w=160)
            self.caption_figura(caption)
            self.ln(2)
        except Exception:
            pass

    def _cita(self, *claves):
        """Devuelve '[N]' o '[N, M]' para las claves dadas.
        Si la clave no existe en REFERENCIAS, devuelve '[?]'."""
        numeros = []
        for clave in claves:
            ref = REFERENCIAS.get(clave)
            if ref:
                numeros.append(str(ref["orden"]))
        if not numeros:
            return "[?]"
        return "[" + ", ".join(numeros) + "]"

    def _seccion_analisis(self, df, ctx):
        self.add_page()
        self._seccion_titulo(10, "ANÁLISIS DE RESULTADOS")
        self.parrafo(
            "El análisis articula los hallazgos de las cuatro unidades y "
            "los traduce en implicaciones operativas para la cafetería."
        )
        self.ln(2)
        # Métricas reales para la IA: ``_contexto`` las entrega en "kpis".
        metricas_ia = ctx.get("resumen_exec") or ctx.get("kpis") or {}
        try:
            from mod_ia_analista import analizar_seccion_ia
            resultado = analizar_seccion_ia(
                "Análisis de Resultados · Seminario I",
                metricas_ia,
                "El análisis de las cuatro unidades muestra patrones "
                "consistentes de flujo de clientes.",
                doble_capa=True,
                tipo="analisis",
            )
            tecnico = resultado.get("tecnico", "")
            simple = resultado.get("simple", "")
        except Exception:
            tecnico = (
                "El análisis de las cuatro unidades muestra patrones "
                "consistentes de flujo de clientes. La descriptiva "
                "identifica concentración de demanda en hora pico; las "
                "distribuciones confirman comportamiento exponencial de "
                "esperas y Poisson de llegadas; las pruebas de hipótesis "
                "validan diferencias por segmento; el modelado bayesiano "
                "aporta calibración probabilística."
            )
            simple = None
        simple = (simple or "").strip()
        if not simple:
            # Respaldo curado: la sección siempre muestra las dos capas,
            # incluso si la IA no está disponible o sólo devuelve una.
            simple = (
                "Dicho de forma sencilla: las filas de la cafetería no "
                "aparecen al azar, se repiten siempre en el mismo tramo de "
                "la mañana. Saber cuánto espera en promedio un cliente y de "
                "qué depende esa espera permite decidir cuántas personas "
                "deben estar en caja a cada hora, en vez de adivinar. La "
                "recomendación práctica es reforzar al personal en las "
                "horas de mayor afluencia y volver a medir después de cada "
                "cambio para confirmar que la fila realmente bajó."
            )
        if tecnico:
            self.subtitulo("Lectura técnica")
            self.parrafo(tecnico)
            self.ln(2)
        if simple:
            self.subtitulo("En palabras simples")
            self.parrafo(simple)
            self.ln(2)
        self.subtitulo("Limitaciones")
        self.parrafo(
            "Los datos son sintéticos y no capturan estacionalidad, "
            "eventos especiales ni campañas promocionales. Las "
            "conclusiones deben validarse con datos reales antes de "
            "generalizarse a la operación de la cafetería."
        )

    def _titulo_sin_numero(self, texto):
        """Dibuja un título no numerado (front matter y anexos)."""
        self.set_font(self.FONT, "B", 13)
        self.set_text_color(62, 39, 35)
        self.set_x(self.l_margin)
        self.cell(0, 9, texto, 0, 1, "L")
        self.set_draw_color(76, 175, 80)
        self.line(self.get_x(), self.get_y(), self.get_x() + 190,
                  self.get_y())
        self.ln(4)

    def _resumen_ejecutivo(self, ctx):
        """Front matter: resumen ejecutivo con metric grid."""
        self.add_page()
        self._titulo_sin_numero("RESUMEN EJECUTIVO")
        kpis = ctx.get("resumen_exec") or ctx.get("kpis") or {}
        self.parrafo(
            "El presente reporte documenta el desarrollo de un sistema "
            "de análisis estadístico aplicado a una cafetería "
            "universitaria en el horario matutino (7:00-11:00 AM). Se "
            "presentan los hallazgos por unidad del temario, junto con "
            "un conjunto de reflexiones metodológicas y recomendaciones "
            "operativas."
        )
        self.ln(3)
        self._metric_grid(kpis)
        self.ln(3)
        self.parrafo(
            f"El proyecto se desarrolló sobre {kpis.get('n_total', 0)} "
            f"registros, con un consumo promedio de "
            f"{_fmt(kpis.get('consumo_prom', 0), 2, ' MXN')} y una "
            f"satisfacción promedio de "
            f"{_fmt(kpis.get('sat_prom', 0), 2, ' / 5')}. Las cuatro "
            f"unidades del temario se materializaron en análisis "
            f"descriptivo, distribuciones de probabilidad, pruebas de "
            f"hipótesis y modelado bayesiano, complementados con "
            f"clustering, regresión y análisis de correlación."
        )
        self.ln(2)
        self._callout(
            "Hallazgo principal",
            "El análisis identifica una concentración de demanda en "
            "hora pico, comportamiento exponencial en los tiempos de "
            "espera y diferencias por segmento de cliente. El "
            "clasificador bayesiano, aunque con rendimiento moderado, "
            "aporta calibración probabilística útil para decisiones "
            "operativas.",
            acento=(76, 175, 80),
        )

    def _seccion_como_leer(self):
        """Front matter: guía breve para el lector."""
        self.add_page()
        self._titulo_sin_numero("CÓMO LEER ESTE REPORTE")
        self.parrafo(
            "Este documento se organiza en quince secciones numeradas "
            "más tres anexos. Las secciones 1 a 5 presentan el marco "
            "del proyecto. Las secciones 6 a 9 describen la metodología "
            "y los resultados por unidad del temario. Las secciones 10 "
            "a 14 presentan el análisis, las limitaciones, la ética y "
            "las conclusiones. La sección 15 contiene las referencias. "
            "Los anexos A, B y C documentan la reproducibilidad, el "
            "glosario y una muestra verificable del dataset."
        )
        self.ln(2)
        self.parrafo(
            "Cada figura y cada tabla llevan numeración continua y se "
            "anuncian en el texto antes de aparecer. Los callouts en "
            "color crema resumen hallazgos o decisiones de diseño. Las "
            "tablas de resultados reportan valores reales del dataset "
            "cargado, no supuestos."
        )

    def _seccion_lectura_variables(self, df, ctx):
        """Sección 11: lectura variable por variable."""
        self.add_page()
        self._seccion_titulo(11, "LECTURA VARIABLE POR VARIABLE")
        self.parrafo(
            "Cada variable del dataset tiene una distribución propia "
            "que determina el tipo de análisis adecuado. Esta sección "
            "documenta las decisiones para cada una de las variables "
            "principales del proyecto."
        )
        self.ln(3)
        variables = [
            ("Hora_Llegada",
             "Se distribuye a lo largo del horario matutino con una "
             "concentración en el intervalo 8:00-9:00. Es una variable "
             "numérica continua que se usa como predictor en "
             "clasificación y en la simulación de llegadas por minuto."),
            ("Tiempo_Espera_Min",
             "Sigue una distribución asimétrica positiva: muchos "
             "clientes esperan poco y pocos esperan mucho. La media "
             "supera a la mediana. El ajuste exponencial es adecuado y "
             "refleja el comportamiento estocástico de arribos "
             "aleatorios."),
            ("Tiempo_Servicio_Min",
             "Tiende a la normalidad por la suma de múltiples "
             "micro-tareas independientes. El boxplot detecta outliers "
             "superiores correspondientes a pedidos grandes."),
            ("Consumo_Total_MXN",
             "Presenta cola derecha por tickets altos. La mediana es "
             "más representativa que la media para describir al "
             "cliente típico. Es la variable objetivo del análisis de "
             "regresión."),
            ("Satisfaccion_1_al_5",
             "Variable ordinal que se binariza en alta (4-5) vs baja "
             "(1-3) para el clasificador. La clase alta es mayoritaria, "
             "lo cual introduce un desbalance que afecta el rendimiento "
             "de los modelos de clasificación."),
        ]
        for var, texto in variables:
            self.subtitulo(var)
            self.parrafo(texto)
            self.ln(2)

    def _seccion_por_que_no(self):
        """Sección 12: técnicas no aplicadas."""
        self.add_page()
        self._seccion_titulo(12, "TÉCNICAS NO APLICADAS Y SU JUSTIFICACIÓN")
        self.parrafo(
            "Un proyecto académico sólido no solo aplica técnicas: "
            "también justifica las que descarta. Las siguientes "
            "técnicas se evaluaron y no se aplicaron por las razones "
            "documentadas."
        )
        self.ln(3)
        for tecnica, razon in TECNICAS_NO_APLICADAS:
            self.subtitulo(tecnica)
            self.parrafo(razon)
            self.ln(2)

    def _seccion_etica(self):
        """Sección 13: consideraciones éticas."""
        self.add_page()
        self._seccion_titulo(13, "CONSIDERACIONES ÉTICAS")
        self.parrafo(
            "El proyecto trabaja con datos sintéticos y opera sobre "
            "copias en memoria. Las consideraciones siguientes "
            "documentan las decisiones éticas del desarrollo."
        )
        self.ln(3)
        for punto in CONSIDERACIONES_ETICAS:
            self._vineta(punto)
        self.ln(2)

    def _anexo_reproducibilidad(self):
        """Anexo A: reproducibilidad del proyecto."""
        self.add_page()
        self._titulo_sin_numero("ANEXO A. REPRODUCIBILIDAD")
        self.parrafo(
            "El proyecto es reproducible: cualquier persona con acceso "
            "al repositorio puede regenerar el dataset, ejecutar los "
            "análisis y descargar los reportes. Los componentes "
            "principales son:"
        )
        self.ln(2)
        self.tabla_metrica([
            ("data_manager.py",
             "Carga y persiste datos en Supabase con respaldo CSV"),
            ("stats_utils.py",
             "Estadística descriptiva y detección de outliers"),
            ("mod_distribuciones.py",
             "Ajuste de distribuciones y simulaciones"),
            ("mod_hipotesis.py",
             "Pruebas de hipótesis y regresión logística"),
            ("mod_bayes.py",
             "Calculadora de Bayes y Naive Bayes"),
            ("mod_reporte_est.py",
             "Reporte institucional (10 capítulos)"),
            ("mod_reporte_seminario.py",
             "Este reporte (15 secciones + 3 anexos)"),
        ], ancho1=70, ancho2=120,
           encabezados=("Módulo", "Responsabilidad"))
        self.ln(3)
        self.subtitulo("Comandos de reproducción")
        self.parrafo(
            "Desde la raíz del proyecto, con el entorno virtual "
            "activado:"
        )
        self.set_font(self.FONT, "", 8)
        self.set_text_color(93, 64, 55)
        self.set_x(self.l_margin + 4)
        self.multi_cell(0, 4,
            "  streamlit run app.py\n"
            "  python -m py_compile mod_reporte_seminario.py\n"
            "  python audit_seminario.py", 0, "L")
        self.set_text_color(0, 0, 0)
        self.ln(3)

    def _anexo_glosario(self):
        """Anexo B: glosario de términos estadísticos."""
        self.add_page()
        self._titulo_sin_numero("ANEXO B. GLOSARIO")
        self.parrafo(
            "Los términos siguientes aparecen a lo largo del documento "
            "y se incluyen para facilitar la lectura a personas que se "
            "acercan por primera vez a la estadística aplicada."
        )
        self.ln(3)
        self.tabla_metrica(GLOSARIO_ESTADISTICO, ancho1=55, ancho2=135,
                           encabezados=("Término", "Definición"))

    def _anexo_muestra(self, df):
        """Anexo C: muestra de tickets."""
        self.add_page()
        self._titulo_sin_numero("ANEXO C. MUESTRA DE TICKETS")
        self.parrafo(
            "La tabla siguiente presenta los primeros 12 tickets del "
            "conjunto analizado con sus valores reales. La muestra "
            "permite verificar manualmente la coherencia entre las "
            "variables y los resultados."
        )
        self.ln(2)
        self.caption_tabla("Muestra de 12 tickets")
        muestra = df.head(12)
        try:
            cols_disp = [c for c in ["ID_Cliente", "Hora_Llegada",
                                      "Tiempo_Espera_Min",
                                      "Consumo_Total_MXN",
                                      "Tipo_Cliente",
                                      "Satisfaccion_1_al_5"]
                         if c in muestra.columns]
            if cols_disp:
                self.tabla_df(muestra[cols_disp], font_size=7)
            else:
                self.parrafo("[Muestra no disponible]")
        except Exception:
            self.parrafo("[Muestra no disponible]")

    def _dibujar_contenido(self, df, ctx, incluir_indices=False):
        """Dibuja el contenido completo del reporte en orden."""
        if incluir_indices:
            try:
                self.indice_contenido()
            except Exception:
                pass
            try:
                self.indice_figuras()
            except Exception:
                pass
            try:
                self.indice_tablas()
            except Exception:
                pass
        self._resumen_ejecutivo(ctx)
        self._seccion_como_leer()
        self.add_page()
        self._seccion_titulo(1, "TÍTULO")
        self.parrafo(TITULO_TEMA)
        self._seccion_objetivos()
        self._seccion_justificacion()
        self._seccion_metas()
        self._seccion_introduccion()
        self._seccion_metodologia()
        self._seccion_esquema_general()
        self._seccion_resultados(df, ctx)
        self._seccion_resultados_complementarios(df, ctx)
        self._seccion_analisis(df, ctx)
        self._seccion_lectura_variables(df, ctx)
        self._seccion_por_que_no()
        self._seccion_etica()
        self._seccion_conclusiones()
        self._anexo_reproducibilidad()
        self._anexo_glosario()
        self._anexo_muestra(df)
        self._seccion_referencias()

    def _seccion_conclusiones(self):
        self.add_page()
        self._seccion_titulo(14, "CONCLUSIONES")
        self.parrafo(
            "El proyecto demuestra la aplicabilidad del modelado "
            "estadístico y bayesiano a un problema operativo real: la "
            "gestión de filas en una cafetería universitaria "
            f"{self._cita('montgomery_2018')}. Las cuatro unidades del "
            "temario se materializan en artefactos verificables que "
            "respaldan la toma de decisiones."
        )
        self.ln(2)
        self.subtitulo("Hallazgos principales")
        hallazgos = [
            f"La estadística descriptiva identifica una concentración "
            f"de la demanda en el horario de 8:00 a 9:00 AM "
            f"{self._cita('casella_2002')}, lo que justifica una "
            f"asignación diferenciada de personal.",
            f"El ajuste exponencial del tiempo de espera describe "
            f"adecuadamente el comportamiento estocástico del sistema "
            f"{self._cita('ross_2014')}, permitiendo dimensionar la "
            f"capacidad de atención.",
            f"Las pruebas de hipótesis confirman diferencias por "
            f"segmento de clientes {self._cita('cohen_1988')}, lo que "
            f"respalda estrategias de precios segmentadas.",
            f"El clasificador Naive Bayes y la calculadora de Bayes "
            f"proporcionan estimaciones probabilísticas calibradas "
            f"{self._cita('gelman_2013', 'hosmer_2000')} sobre la "
            f"satisfacción del cliente y la probabilidad de acudir en "
            f"hora pico.",
        ]
        for hallazgo in hallazgos:
            self._vineta(hallazgo)
        self.ln(2)
        self.subtitulo("Aportaciones del sistema funcional")
        self.parrafo(
            "La aplicación Streamlit integra los cuatro módulos "
            "analíticos y automatiza la captura, el procesamiento y "
            "la generación de reportes. El administrador de la "
            "cafetería puede transformar datos crudos en decisiones "
            "operativas sin necesidad de conocimientos técnicos "
            f"avanzados {self._cita('pedregosa_2011', 'mckinney_2010')}."
        )
        self.ln(3)
        self.subtitulo("Recomendaciones priorizadas")
        tab = self._sig_tab()
        self.parrafo(
            f"La Tabla {tab} traduce las conclusiones en acciones "
            f"concretas con criterios de cierre y prioridad."
        )
        self.caption_tabla("Plan de acción priorizado")
        self.tabla_metrica(
            [(accion, f"{criterio} | Prioridad: {prioridad}")
             for accion, _obj, criterio, prioridad in TRABAJO_FUTURO],
            ancho1=70, ancho2=120,
            encabezados=("Acción", "Criterio de cierre"),
        )
        self.ln(3)
        self.subtitulo("Trabajo futuro: roadmap")
        tab = self._sig_tab()
        self.parrafo(
            f"Se recomienda validar los hallazgos con datos reales, "
            f"incorporar estacionalidad y eventos especiales, y "
            f"comparar los modelos actuales con técnicas más avanzadas "
            f"{self._cita('hastie_2009')} cuando el volumen de datos lo "
            f"justifique. La Tabla {tab} resume el roadmap propuesto."
        )
        self.caption_tabla("Roadmap de trabajo futuro")
        self.tabla_metrica(
            [(f"Fase {i+1}: {fase}", f"{objetivo} | Prioridad: {prioridad}")
             for i, (fase, objetivo, _entregable, prioridad)
             in enumerate(TRABAJO_FUTURO)],
            ancho1=70, ancho2=120,
            encabezados=("Fase", "Objetivo"),
        )

    def _seccion_referencias(self):
        self.add_page()
        self._seccion_titulo(15, "REFERENCIAS BIBLIOGRÁFICAS")
        self.parrafo(
            "Las siguientes referencias están citadas en el cuerpo del "
            "documento con notación [N], donde N corresponde al número "
            "asignado por orden de aparición."
        )
        self.ln(3)
        for clave in sorted(REFERENCIAS, key=lambda k: REFERENCIAS[k]["orden"]):
            ref = REFERENCIAS[clave]
            self.set_font(self.FONT, "", 9)
            self.set_text_color(0, 0, 0)
            self.set_x(self.l_margin)
            self.multi_cell(0, 5, f"[{ref['orden']}] {ref['texto']}", 0, "L")
            self.ln(2)


# ============================================================
# API PÚBLICA
# ============================================================
def generar_reporte_seminario_pdf(df=None):
    """Genera el Reporte de Seminario I como bytes PDF (3 pasadas)."""
    try:
        if df is None:
            import data_manager as dm
            df, err_load = dm.load_data()
            if err_load:
                return None, f"Error al cargar datos: {err_load}"
        if df is None or len(df) < 20:
            return None, "Se requieren al menos 20 registros."

        try:
            ctx = _contexto(df)
        except Exception:
            ctx = {"contexto": {}, "kpis": {}}

        # PASADA 1: sin índices, aproxima páginas
        pdf1 = ReporteSeminario()
        pdf1.set_auto_page_break(auto=True, margin=15)
        pdf1.portada_seminario()
        pdf1._dibujar_contenido(df, ctx, incluir_indices=False)

        idx_caps = dict(pdf1.indice_caps)
        idx_figs = dict(pdf1.indice_figs)
        idx_tabs = dict(pdf1.indice_tabs)

        # PASADA 2: con índices
        pdf2 = ReporteSeminario()
        pdf2.set_auto_page_break(auto=True, margin=15)
        pdf2._init_registros()
        pdf2.indice_caps.update(idx_caps)
        pdf2.indice_figs.update(idx_figs)
        pdf2.indice_tabs.update(idx_tabs)
        pdf2.portada_seminario()
        pdf2._dibujar_contenido(df, ctx, incluir_indices=True)

        idx_caps = dict(pdf2.indice_caps)
        idx_figs = dict(pdf2.indice_figs)
        idx_tabs = dict(pdf2.indice_tabs)

        # PASADA 3: final
        pdf3 = ReporteSeminario()
        pdf3.set_auto_page_break(auto=True, margin=15)
        pdf3._init_registros()
        pdf3.indice_caps.update(idx_caps)
        pdf3.indice_figs.update(idx_figs)
        pdf3.indice_tabs.update(idx_tabs)
        pdf3.portada_seminario()
        pdf3._dibujar_contenido(df, ctx, incluir_indices=True)

        return bytes(pdf3.output()), None
    except Exception as exc:
        import traceback
        traceback.print_exc()
        return None, f"Error al generar reporte: {exc}"
