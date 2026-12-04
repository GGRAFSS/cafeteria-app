"""Diagrama de flujo del proyecto (Matplotlib)."""

import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch


ESPRESSO = "#3E2723"
CREAM = "#FDFBF7"
LATTE = "#D4A373"
MATCHA = "#4CAF50"


def generar_esquema_png() -> bytes:
    """Genera el diagrama del sistema como PNG en memoria."""
    fig, ax = plt.subplots(figsize=(14, 7))
    ax.set_xlim(0, 14)
    ax.set_ylim(0, 7)
    ax.axis("off")
    fig.patch.set_facecolor(CREAM)
    ax.set_facecolor(CREAM)

    cajas = [
        (0.5, 5.5, "1. Fuente de datos\n(200+ registros)", LATTE),
        (3.8, 5.5, "2. Preparación\n(limpieza, outliers)", LATTE),
        (7.1, 5.5, "3. Modelado U1-U2\n(descriptiva, dist.)", MATCHA),
        (10.4, 5.5, "4. Modelado U3-U4\n(hipótesis, Bayes)", MATCHA),
        (3.8, 2.5, "5. Aplicación\nStreamlit funcional", ESPRESSO),
        (7.1, 2.5, "6. Salidas\n(PDF, PPTX, CSV)", ESPRESSO),
    ]
    for x, y, texto, color in cajas:
        rect = FancyBboxPatch(
            (x, y), 3.2, 1.2,
            boxstyle="round,pad=0.08,rounding_size=0.2",
            linewidth=1.5, edgecolor=color, facecolor="white"
        )
        ax.add_patch(rect)
        ax.text(
            x + 1.6, y + 0.6, texto, ha="center", va="center",
            fontsize=11, color=color, weight="bold"
        )

    flechas = [
        ((3.7, 6.1), (3.8, 6.1)),
        ((7.0, 6.1), (7.1, 6.1)),
        ((10.3, 6.1), (10.4, 6.1)),
        ((5.4, 5.5), (5.4, 3.7)),
        ((7.0, 3.1), (7.1, 3.1)),
    ]
    for inicio, fin in flechas:
        arrow = FancyArrowPatch(
            inicio, fin, arrowstyle="->", mutation_scale=20,
            linewidth=2, color=ESPRESSO
        )
        ax.add_patch(arrow)

    ax.set_title(
        "Arquitectura del sistema: del dato crudo al reporte",
        fontsize=14, color=ESPRESSO, weight="bold", pad=15
    )
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", dpi=140, bbox_inches="tight",
                facecolor=CREAM)
    plt.close(fig)
    buffer.seek(0)
    return buffer.getvalue()
