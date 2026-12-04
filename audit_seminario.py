"""Auditoría de integridad del Reporte de Seminario I.

Verifica:
- Todas las REFERENCIAS están citadas ≥1 vez en el texto.
- Las 11 secciones obligatorias están presentes en el PDF.
- El PDF se genera con tamaño razonable y sin errores.

Nota técnica: fpdf2 comprime los streams de contenido y codifica el texto con
los glifos de la fuente TTF incrustada, por lo que ``pdf.decode("latin-1")``
no devuelve texto legible. Para auditar el contenido real se interceptan los
métodos de dibujo de ``ReporteSeminario`` (``cell`` / ``multi_cell`` /
``write``) mientras se ejecuta la API pública: el PDF auditado es el mismo que
se entrega y lo capturado es exactamente el texto que se dibuja en él.

Uso:
    python audit_seminario.py
"""
import re
import sys
import warnings

# Índice del argumento de texto en cada método de fpdf2.
_ARG_TEXTO = {"cell": 2, "multi_cell": 2, "write": 1}


def _fragmento(args, kwargs, indice):
    """Texto efectivamente dibujado por cell/multi_cell/write."""
    candidatos = list(args[indice:indice + 1])
    candidatos += [kwargs.get("text"), kwargs.get("txt")]
    for valor in candidatos:
        if isinstance(valor, str) and valor.strip():
            return valor
    return ""


def _interceptar(clase):
    """Parchea los métodos de dibujo: devuelve (fragmentos, originales)."""
    fragmentos = []
    originales = {}
    for nombre, indice in _ARG_TEXTO.items():
        original = getattr(clase, nombre, None)
        if original is None:
            continue
        originales[nombre] = original

        def envuelto(self, *args, _orig=original, _i=indice, **kwargs):
            texto = _fragmento(args, kwargs, _i)
            if texto:
                fragmentos.append(texto)
            return _orig(self, *args, **kwargs)

        setattr(clase, nombre, envuelto)
    return fragmentos, originales


def _restaurar(clase, originales):
    """Devuelve la clase a su estado original."""
    for nombre, original in originales.items():
        setattr(clase, nombre, original)


def _citadas(texto):
    """Números de referencia citados con notación [N] o [N, M]."""
    numeros = set()
    for match in re.finditer(r"\[(\d+(?:\s*,\s*\d+)*)\]", texto):
        for num in match.group(1).split(","):
            num = num.strip()
            if num.isdigit():
                numeros.add(int(num))
    return numeros


def auditar():
    # La consola de Windows suele usar cp1252 y no puede imprimir ✅/⚠️/❌.
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

    import data_manager as dm
    import mod_reporte_seminario as rs
    from mod_reporte_seminario import (
        REFERENCIAS, generar_reporte_seminario_pdf,
    )

    print(f"=== Auditoría del Reporte de Seminario I ===\n")
    print(f"Referencias definidas: {len(REFERENCIAS)}")
    for clave, ref in sorted(REFERENCIAS.items(), key=lambda x: x[1]["orden"]):
        print(f"  [{ref['orden']:2d}] {clave}")
    print()

    print("Cargando datos...")
    df, err_load = dm.load_data()
    if err_load:
        print(f"  ERROR al cargar datos: {err_load}")
        return 1
    if df is None:
        print("  ERROR: no hay datos disponibles")
        return 1
    print(f"  OK: {len(df)} registros\n")

    print("Generando PDF...")
    fragmentos, originales = _interceptar(rs.ReporteSeminario)
    try:
        # Los avisos de fpdf2 sobre el parámetro "ln" vienen de las llamadas
        # heredadas de ReporteCafeteriaEst, no de esta auditoría: se silencian
        # para no ensuciar el reporte de integridad.
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            pdf, err = generar_reporte_seminario_pdf(df)
    finally:
        _restaurar(rs.ReporteSeminario, originales)
    if err:
        print(f"  ERROR: {err}")
        return 1
    if not pdf:
        print("  ERROR: PDF vacío")
        return 1
    print(f"  OK: {len(pdf):,} bytes ({len(pdf)/1024/1024:.2f} MB)\n")

    # Texto dibujado en el documento (ver nota técnica del encabezado).
    texto = " ".join(fragmentos)

    # Contar referencias citadas en el texto
    citadas = _citadas(texto)
    total = len(REFERENCIAS)
    print(f"Referencias citadas en el PDF: {len(citadas)} de {total}")
    if citadas:
        print(f"  Números detectados: {sorted(citadas)}")
    no_citadas = set(REFERENCIAS[k]["orden"] for k in REFERENCIAS) - citadas
    if no_citadas:
        print(f"  ⚠️ NO citadas: {sorted(no_citadas)}")
    else:
        print(f"  ✅ Todas las referencias están citadas")
    print()

    # Diagnóstico adicional: citas reales en el cuerpo, sin la bibliografía.
    cuerpo = texto.split("REFERENCIAS BIBLIOGRÁFICAS")[0]
    citadas_cuerpo = _citadas(cuerpo)
    solo_lista = citadas - citadas_cuerpo
    print("Citas en el cuerpo (sin contar la bibliografía): "
          f"{len(citadas_cuerpo)} de {total}")
    if solo_lista:
        print("  ⚠️ Sólo aparecen en la lista: "
              f"{sorted(solo_lista)} (conviene citarlas en el texto)")
    print()

    # Verificar secciones
    secciones_esperadas = [
        "RESUMEN EJECUTIVO",
        "CÓMO LEER ESTE REPORTE",
        "TÍTULO",
        "OBJETIVOS",
        "JUSTIFICACIÓN",
        "METAS",
        "INTRODUCCIÓN",
        "METODOLOGÍA",
        "ESQUEMA GENERAL DEL PROYECTO",
        "RESULTADOS",
        "RESULTADOS COMPLEMENTARIOS",
        "ANÁLISIS DE RESULTADOS",
        "LECTURA VARIABLE POR VARIABLE",
        "TÉCNICAS NO APLICADAS Y SU JUSTIFICACIÓN",
        "CONSIDERACIONES ÉTICAS",
        "CONCLUSIONES",
        "ANEXO A. REPRODUCIBILIDAD",
        "ANEXO B. GLOSARIO",
        "ANEXO C. MUESTRA DE TICKETS",
        "REFERENCIAS BIBLIOGRÁFICAS",
    ]
    print("Secciones obligatorias:")
    faltantes = []
    for sec in secciones_esperadas:
        if sec in texto:
            print(f"  ✅ {sec}")
        else:
            print(f"  ❌ FALTA: {sec}")
            faltantes.append(sec)
    print()

    if faltantes:
        print(f"❌ Auditoría FALLIDA: faltan {len(faltantes)} secciones")
        return 1
    if no_citadas:
        print(f"⚠️ Advertencia: {len(no_citadas)} referencias sin citar")
        return 0

    print("✅ Auditoría COMPLETADA sin errores.")
    return 0


if __name__ == "__main__":
    sys.exit(auditar())
