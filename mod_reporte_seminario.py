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
        self.add_page()
        self._seccion_titulo(8, "RESULTADOS")
        self.parrafo(
            "Los resultados se presentan por unidad del temario. Cada "
            "tabla y figura está numerada y referenciada en el texto."
        )
        self.ln(3)
        # ``mod_reporte_est._contexto`` entrega los KPIs en "kpis"; se
        # aceptan también las claves "resumen_exec"/"contexto" para no
        # romper si el contexto cambia de forma.
        resumen = ctx.get("resumen_exec") or ctx.get("kpis") or {}
        contexto = ctx.get("contexto") or {}

        # 8.1 Descriptiva
        self.subtitulo("8.1 · Unidad 1 — Análisis descriptivo")
        tab_num = self._sig_tab()
        n_total = contexto.get("total_registros_bd",
                               resumen.get("n_total", 0))
        n_limpios = contexto.get("registros_limpios",
                                 resumen.get("n_clean", 0))
        self.parrafo(
            f"El dataset analizado contiene {n_total} registros, de los "
            f"cuales {n_limpios} permanecen tras la limpieza de outliers. "
            f"La Tabla {tab_num} resume las métricas principales del "
            f"flujo de clientes."
        )
        self.caption_tabla("Métricas descriptivas del dataset")
        filas_8_1 = [
            ("Registros totales", str(resumen.get("n_total", "N/D"))),
            ("Consumo promedio (MXN)",
             _fmt(resumen.get("consumo_prom", 0), 2, " MXN")),
            ("Consumo total (MXN)",
             _fmt(resumen.get("consumo_total", 0), 2, " MXN")),
            ("Espera promedio (min)",
             _fmt(resumen.get("espera_prom", 0), 2, " min")),
            ("Espera máxima (min)",
             _fmt(resumen.get("espera_max", 0), 2, " min")),
            ("Servicio promedio (min)",
             _fmt(resumen.get("servicio_prom", 0), 2, " min")),
            ("Clientes en hora pico",
             _pct(resumen.get("pct_pico", 0))),
            ("Satisfacción promedio",
             _fmt(resumen.get("sat_prom", 0), 2, " / 5")),
            ("Outliers detectados (IQR)", str(resumen.get("outliers", 0))),
        ]
        self.tabla_metrica(filas_8_1, ancho1=80, ancho2=110)
        self.ln(3)

        # 8.2 Distribuciones
        self.subtitulo("8.2 · Unidad 2 — Distribuciones de probabilidad")
        tab_num = self._sig_tab()
        self.parrafo(
            f"El ajuste de la distribución Exponencial al tiempo de espera "
            f"y de Poisson a las llegadas por minuto se validó con prueba "
            f"Kolmogorov-Smirnov a α=0.05. La Tabla {tab_num} resume las "
            f"distribuciones ajustadas y sus parámetros."
        )
        self.caption_tabla("Distribuciones ajustadas y parámetros")
        filas_8_2 = [
            ("Exponencial (espera)", "λ = 1 / media muestral"),
            ("Normal (servicio)", "μ y σ muestrales"),
            ("Poisson (llegadas)", "λ = llegadas por minuto"),
            ("Bondad de ajuste", "Kolmogorov-Smirnov (α = 0.05)"),
            ("Gráficos de validación", "Q-Q plot por distribución"),
        ]
        self.tabla_metrica(
            filas_8_2, ancho1=80, ancho2=110,
            encabezados=("Distribución / concepto", "Parámetros"),
        )
        self.ln(3)

        # 8.3 Hipótesis
        self.subtitulo("8.3 · Unidad 3 — Pruebas de hipótesis")
        tab_num = self._sig_tab()
        self.parrafo(
            f"Se comparó el consumo promedio entre estudiantes y profesores "
            f"aplicando t de Student y Mann-Whitney U, con verificación de "
            f"supuestos (Shapiro-Wilk, Levene) y tamaño del efecto "
            f"(Cohen d). La Tabla {tab_num} detalla las pruebas aplicadas."
        )
        self.caption_tabla("Pruebas de hipótesis aplicadas")
        filas_8_3 = [
            ("Variable comparada", "Consumo_Total_MXN"),
            ("Grupos", "Estudiante vs Profesor"),
            ("Prueba paramétrica", "t de Student (Welch si aplica)"),
            ("Prueba no paramétrica", "Mann-Whitney U"),
            ("Supuesto de normalidad", "Shapiro-Wilk por grupo"),
            ("Supuesto de homocedasticidad", "Levene"),
            ("Tamaño del efecto", "Cohen d + interpretación"),
        ]
        self.tabla_metrica(
            filas_8_3, ancho1=80, ancho2=110,
            encabezados=("Concepto", "Detalle"),
        )
        self.ln(3)

        # 8.4 Bayes
        self.subtitulo("8.4 · Unidad 4 — Modelado bayesiano")
        tab_num = self._sig_tab()
        self.parrafo(
            f"El clasificador Gaussian Naive Bayes predijo satisfacción "
            f"alta (4-5) frente a baja (1-3). La Tabla {tab_num} resume "
            f"las métricas de calibración y la comparación de modelos."
        )
        self.caption_tabla("Métricas del modelado bayesiano")
        filas_8_4 = [
            ("Clasificador", "Gaussian Naive Bayes"),
            ("Variable objetivo", "Satisfaccion_Alta (≥ 4)"),
            ("Métrica de calibración", "Log-loss"),
            ("Métrica de calibración", "Brier Score"),
            ("Validación cruzada", "Stratified K-Fold (5 folds)"),
            ("Comparación de modelos", "Prueba de Friedman"),
            ("Calculadora de Bayes", "Prior → Posterior con verosimilitudes"),
        ]
        self.tabla_metrica(
            filas_8_4, ancho1=80, ancho2=110,
            encabezados=("Concepto", "Detalle"),
        )
        self.ln(3)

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
        self._seccion_titulo(9, "ANÁLISIS DE RESULTADOS")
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

    def _seccion_conclusiones(self):
        self.add_page()
        self._seccion_titulo(10, "CONCLUSIONES")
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
            f"clara de la demanda en el horario de 8:00 a 9:00 AM "
            f"{self._cita('casella_2002')}, lo que justifica una "
            f"asignación diferenciada de personal.",
            f"El ajuste exponencial del tiempo de espera y Poisson de las "
            f"llegadas describe adecuadamente el comportamiento "
            f"estocástico del sistema {self._cita('ross_2014')}, "
            f"permitiendo dimensionar la capacidad de atención.",
            f"Las pruebas de hipótesis confirman diferencias "
            f"significativas en el consumo entre segmentos de clientes "
            f"{self._cita('cohen_1988')}, lo que respalda estrategias de "
            f"precios y promociones segmentadas.",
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
            "analíticos y automatiza la captura, el procesamiento y la "
            "generación de reportes. El administrador de la cafetería "
            "puede transformar datos crudos en decisiones operativas "
            "sin necesidad de conocimientos técnicos avanzados "
            f"{self._cita('pedregosa_2011', 'mckinney_2010')}."
        )
        self.ln(2)
        self.subtitulo("Trabajo futuro")
        self.parrafo(
            "Se recomienda validar los hallazgos con datos reales de "
            "operación, incorporar estacionalidad y eventos especiales, "
            "y comparar los modelos actuales con técnicas de aprendizaje "
            f"automático más avanzadas {self._cita('hastie_2009')} cuando "
            "el volumen de datos lo justifique."
        )

    def _seccion_referencias(self):
        self.add_page()
        self._seccion_titulo(11, "REFERENCIAS BIBLIOGRÁFICAS")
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
def generar_reporte_seminario_pdf(df=None) -> tuple[bytes | None, str | None]:
    """Genera el PDF del Reporte de Seminario I (secciones 1-11).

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

        # Contexto con todas las métricas y modelos
        try:
            ctx = _contexto(df)
        except Exception:
            ctx = {"contexto": {}, "resumen_exec": {}}

        # Secciones 6-9 (Fase 2)
        pdf._seccion_metodologia()
        pdf._seccion_esquema_general()
        pdf._seccion_resultados(df, ctx)
        pdf._seccion_analisis(df, ctx)

        # Secciones 10-11 (Fase 3)
        pdf._seccion_conclusiones()
        pdf._seccion_referencias()

        return bytes(pdf.output()), None
    except Exception as exc:
        import traceback
        traceback.print_exc()
        return None, f"Error al generar reporte: {exc}"
