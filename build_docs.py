from docx import Document
from docx.shared import Pt, RGBColor
import os

OUT = os.path.join(os.path.dirname(__file__), "docs")

for old in ["1_requisitos.docx", "2_casos_uso_historias.docx",
            "3_pruebas_patrones.docx", "4_patrones.docx"]:
    p = os.path.join(OUT, old)
    if os.path.exists(p):
        os.remove(p)


def nota(doc, texto):
    """Recuadro visual para indicar donde insertar diagrama o captura."""
    p = doc.add_paragraph()
    run = p.add_run(f"[ {texto} ]")
    run.bold = True
    run.font.color.rgb = RGBColor(0xCC, 0x44, 0x00)
    run.font.size = Pt(10)


def build_requisitos():
    doc = Document()
    doc.add_heading("Requisitos del Sistema", 0)
    doc.add_paragraph("Sistema web para gestionar iniciativas legislativas ciudadanas — Voz del Ciudadano.")

    doc.add_heading("Requisitos Funcionales", 1)
    t = doc.add_table(rows=1, cols=3)
    t.style = "Table Grid"
    h = t.rows[0].cells
    h[0].text, h[1].text, h[2].text = "ID", "Nombre", "Descripción"
    for row in [
        ("RF-01", "Crear propuesta", "Registrar propuesta con título, descripción, justificación y DNI."),
        ("RF-02", "Validar DNI", "Rechazar DNIs que no sean exactamente 8 dígitos numéricos."),
        ("RF-03", "Firmar propuesta", "Firmar una propuesta activa una sola vez por DNI."),
        ("RF-04", "Congelar expediente", "Al llegar a 25,000 firmas generar expediente con hash SHA-256."),
        ("RF-05", "Adjuntar documento", "Adjuntar archivos PDF o imagen a una propuesta activa."),
        ("RF-06", "Comentar", "Dejar comentarios en propuestas activas."),
        ("RF-07", "Revisar expediente", "Ver propuesta, firmas, comentarios y documentos del expediente."),
        ("RF-08", "Verificar integridad", "Recalcular hash SHA-256 y comparar con el almacenado."),
        ("RF-09", "Aprobar expediente", "Cambiar estado del expediente a aprobado."),
        ("RF-10", "Rechazar expediente", "Rechazar expediente con justificación."),
        ("RF-11", "Derivar a comisión", "Asignar expediente aprobado a una comisión parlamentaria."),
    ]:
        r = t.add_row().cells
        r[0].text, r[1].text, r[2].text = row

    doc.add_paragraph()
    doc.add_heading("Requisitos No Funcionales", 1)
    t2 = doc.add_table(rows=1, cols=3)
    t2.style = "Table Grid"
    h2 = t2.rows[0].cells
    h2[0].text, h2[1].text, h2[2].text = "ID", "Categoría", "Descripción"
    for row in [
        ("RNF-01", "Seguridad", "Firmas almacenadas con hash SHA-256."),
        ("RNF-02", "Usabilidad", "Interfaz navegable sin capacitación previa."),
        ("RNF-03", "Disponibilidad", "Sistema disponible en horario 8h–20h."),
        ("RNF-04", "Rendimiento", "Consultas responden en menos de 2 segundos."),
        ("RNF-05", "Mantenibilidad", "Código estructurado con patrones GoF."),
    ]:
        r = t2.add_row().cells
        r[0].text, r[1].text, r[2].text = row

    doc.add_paragraph()
    nota(doc, "DIAGRAMA: insertar aquí el ERD (diagrama entidad-relación de la BD) — archivo docs/capturas/diagramas/erd.png")

    doc.save(os.path.join(OUT, "1_requisitos.docx"))
    print("1_requisitos.docx OK")


def build_casos_uso_historias():
    doc = Document()
    doc.add_heading("Casos de Uso e Historias de Usuario", 0)

    nota(doc, "DIAGRAMA: insertar aquí el diagrama de casos de uso — archivo docs/capturas/diagramas/casos_uso.png")
    doc.add_paragraph()

    doc.add_heading("Historias de Usuario", 1)
    for id_, titulo, historia, criterios in [
        ("HU-01", "Crear propuesta",
         "Como ciudadano quiero registrar una propuesta legislativa para iniciar la recolección de firmas.",
         ["El formulario pide título, descripción, justificación y DNI.",
          "DNI inválido → error, no se crea la propuesta.",
          "La propuesta aparece en el listado con estado activa."]),
        ("HU-02", "Firmar propuesta",
         "Como ciudadano quiero firmar una propuesta activa para apoyarla.",
         ["Solo se puede firmar propuestas activas.",
          "No se puede firmar dos veces la misma propuesta con el mismo DNI.",
          "Al llegar a 25,000 firmas se genera el expediente automáticamente."]),
        ("HU-03", "Adjuntar documentos",
         "Como ciudadano quiero adjuntar archivos de respaldo a mi propuesta.",
         ["Se aceptan PDF e imágenes.",
          "El archivo queda visible en el detalle de la propuesta."]),
        ("HU-04", "Revisar expediente",
         "Como Oficina del Congreso quiero ver el detalle de un expediente congelado.",
         ["Muestra propuesta, firmas, comentarios y documentos.",
          "Muestra el hash SHA-256 y el estado de integridad."]),
        ("HU-05", "Aprobar o rechazar",
         "Como Oficina del Congreso quiero emitir una decisión sobre el expediente.",
         ["Puedo aprobar si la integridad es válida.",
          "Puedo rechazar ingresando una justificación."]),
        ("HU-06", "Derivar a comisión",
         "Como Oficina del Congreso quiero asignar el expediente a una comisión.",
         ["Solo expedientes aprobados pueden derivarse.",
          "Debo seleccionar una comisión de la lista.",
          "El estado cambia a derivado y se registra la fecha."]),
    ]:
        doc.add_heading(f"{id_}: {titulo}", 2)
        doc.add_paragraph(historia)
        doc.add_paragraph("Criterios:").runs[0].bold = True
        for c in criterios:
            doc.add_paragraph(c, style="List Bullet")
        doc.add_paragraph()

    doc.add_heading("Casos de Uso", 1)
    for id_, titulo, actor, flujo, excepciones in [
        ("CU-01", "Crear propuesta normativa", "Ciudadano",
         ["Ir a Crear nueva propuesta.",
          "Completar formulario y enviar.",
          "CiudadanoProxy valida el DNI.",
          "PropuestaService guarda la propuesta con estado activa.",
          "Sistema redirige al detalle."],
         "DNI inválido → Proxy rechaza. Campo vacío → mensaje de error."),
        ("CU-02", "Firmar propuesta", "Ciudadano",
         ["Ir al detalle de una propuesta activa.",
          "Ingresar DNI y presionar Firmar.",
          "Proxy valida DNI; FirmaService verifica que no sea duplicado.",
          "Se registra la firma con hash SHA-256.",
          "Si se alcanzan 25,000 firmas el Facade congela el expediente."],
         "DNI inválido → error. Firma duplicada → mensaje. Propuesta no activa → no acepta."),
        ("CU-03", "Revisar y aprobar expediente", "Oficina del Congreso",
         ["Abrir el panel del Congreso y seleccionar un expediente.",
          "El sistema muestra todos los componentes usando el patrón Composite.",
          "Verificar integridad criptográfica (hash SHA-256).",
          "Aprobar o rechazar el expediente."],
         "Hashes distintos → alerta de integridad comprometida."),
        ("CU-04", "Derivar a comisión", "Oficina del Congreso",
         ["Abrir expediente aprobado.",
          "Seleccionar una comisión de la lista.",
          "CongresoService registra la comisión y cambia el estado a derivado."],
         "Expediente no aprobado → no se puede derivar. Sin comisión → error."),
    ]:
        doc.add_heading(f"{id_}: {titulo}", 2)
        doc.add_paragraph(f"Actor: {actor}")
        doc.add_paragraph("Flujo:").runs[0].bold = True
        for i, paso in enumerate(flujo, 1):
            doc.add_paragraph(f"{i}. {paso}")
        doc.add_paragraph(f"Excepciones: {excepciones}")
        doc.add_paragraph()

    nota(doc, "CAPTURA: tomar screenshot de /propuestas/crear con el formulario visible (muestra CU-01)")
    doc.add_paragraph()
    nota(doc, "CAPTURA: tomar screenshot de una propuesta activa con el formulario de firma (muestra CU-02)")

    doc.save(os.path.join(OUT, "2_casos_uso_historias.docx"))
    print("2_casos_uso_historias.docx OK")


def build_patrones():
    doc = Document()
    doc.add_heading("Patrones de Diseño", 0)
    doc.add_paragraph("Se implementaron tres patrones estructurales GoF: Proxy, Facade y Composite.")

    # Proxy
    doc.add_heading("Patrón Proxy", 1)
    doc.add_paragraph(
        "Controla el acceso al servicio del ciudadano. "
        "Antes de crear una propuesta, firmar o comentar, valida que el DNI tenga "
        "exactamente 8 dígitos numéricos. Si no cumple, rechaza la operación."
    )
    doc.add_paragraph("Archivo: patterns/proxy.py").runs[0].italic = True
    doc.add_paragraph("Clases involucradas:").runs[0].bold = True
    for item in [
        "CiudadanoProxy — intercepta la llamada y valida el DNI con re.match(r'^\\d{8}$', dni)",
        "CiudadanoReal — recibe la llamada solo si el DNI es válido",
        "ICiudadanoService — interfaz que implementan ambas clases",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_paragraph()
    nota(doc, "DIAGRAMA: insertar aquí diagrama de clases Proxy — docs/capturas/diagramas/proxy.png")
    doc.add_paragraph()
    nota(doc, "CAPTURA DE CÓDIGO: abrir patterns/proxy.py — capturar la clase CiudadanoProxy completa (método validar_dni y crear_propuesta)")
    doc.add_paragraph()
    nota(doc, "CAPTURA DE APP: ir a /propuestas/crear, ingresar DNI '123' y enviar — capturar el mensaje de error que muestra el Proxy")
    doc.add_paragraph()

    # Facade
    doc.add_heading("Patrón Facade", 1)
    doc.add_paragraph(
        "Simplifica el proceso de congelamiento del expediente. "
        "Cuando FirmaService detecta que se alcanzaron 25,000 firmas, llama a un solo método "
        "(procesar_expediente) que internamente valida, cierra la recolección, "
        "genera el hash SHA-256 y crea el expediente."
    )
    doc.add_paragraph("Archivo: patterns/facade.py").runs[0].italic = True
    doc.add_paragraph("Clases involucradas:").runs[0].bold = True
    for item in [
        "ExpedienteFacade — método principal procesar_expediente(propuesta_id)",
        "FirmaService — lo invoca cuando conteo >= 25000",
        "HashService — genera el hash SHA-256 del expediente",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_paragraph()
    nota(doc, "DIAGRAMA: insertar aquí diagrama de clases Facade — docs/capturas/diagramas/facade.png")
    doc.add_paragraph()
    nota(doc, "CAPTURA DE CÓDIGO: abrir patterns/facade.py — capturar la clase ExpedienteFacade y el método procesar_expediente")
    doc.add_paragraph()
    nota(doc, "CAPTURA DE CÓDIGO: abrir services/firma_service.py — capturar las líneas donde se llama al Facade cuando conteo >= 25000")
    doc.add_paragraph()
    nota(doc, "CAPTURA DE APP: ir a /propuestas, entrar a una propuesta con estado CONGELADA — capturar el detalle con el hash SHA-256 visible")
    doc.add_paragraph()

    # Composite
    doc.add_heading("Patrón Composite", 1)
    doc.add_paragraph(
        "Representa el expediente como una estructura de árbol: propuesta, firmas, comentarios "
        "y documentos implementan todos la misma interfaz ComponenteExpediente. "
        "El panel del Congreso los trata de manera uniforme sin distinguir el tipo de cada elemento."
    )
    doc.add_paragraph("Archivo: patterns/composite.py").runs[0].italic = True
    doc.add_paragraph("Clases involucradas:").runs[0].bold = True
    for item in [
        "ComponenteExpediente — interfaz con obtener_detalle() y obtener_tipo()",
        "PropuestaComponente, FirmaComponente, ComentarioComponente, DocumentoComponente — hojas",
        "ExpedienteComposite — contenedor, lo usa CongresoService.revisar_expediente()",
    ]:
        doc.add_paragraph(item, style="List Bullet")

    doc.add_paragraph()
    nota(doc, "DIAGRAMA: insertar aquí diagrama de clases Composite — docs/capturas/diagramas/composite.png")
    doc.add_paragraph()
    nota(doc, "CAPTURA DE CÓDIGO: abrir patterns/composite.py — capturar la clase ComponenteExpediente y ExpedienteComposite")
    doc.add_paragraph()
    nota(doc, "CAPTURA DE CÓDIGO: abrir services/congreso_service.py — capturar el método revisar_expediente donde se construye el composite")
    doc.add_paragraph()
    nota(doc, "CAPTURA DE APP: ir a /congreso, presionar Revisar en cualquier expediente — capturar la sección 'Componentes del Expediente'")

    doc.save(os.path.join(OUT, "4_patrones.docx"))
    print("4_patrones.docx OK")


def build_pruebas():
    doc = Document()
    doc.add_heading("Casos de Prueba", 0)
    doc.add_paragraph("Plan de pruebas para los cuatro casos de uso del sistema.")

    t = doc.add_table(rows=1, cols=5)
    t.style = "Table Grid"
    hdr = t.rows[0].cells
    for i, txt in enumerate(["ID", "Tipo", "CU", "Entrada", "Resultado esperado"]):
        hdr[i].text = txt
        hdr[i].paragraphs[0].runs[0].bold = True

    for row in [
        ("CP-01", "Positivo", "CU-01",
         "DNI 12345678, todos los campos completos",
         "Propuesta creada con estado activa, visible en el listado."),
        ("CP-02", "Negativo", "CU-01",
         "DNI = 1234 (4 dígitos)",
         "Proxy rechaza. Mensaje: DNI debe tener 8 dígitos. No se crea."),
        ("CP-03", "Negativo", "CU-01",
         "Título y descripción vacíos",
         "Mensaje de campos obligatorios. No se crea la propuesta."),
        ("CP-04", "Positivo", "CU-02",
         "DNI 87654321, propuesta activa sin firma previa",
         "Firma registrada, contador sube en 1."),
        ("CP-05", "Negativo", "CU-02",
         "DNI = ABCD5678 (letras)",
         "Proxy rechaza. Mensaje de error. Contador sin cambio."),
        ("CP-06", "Negativo", "CU-02",
         "DNI 12345678 que ya firmó la propuesta",
         "Mensaje: Ya firmaste esta propuesta. No se registra."),
        ("CP-07", "Positivo", "CU-03",
         "Expediente congelado con 25,000 firmas",
         "Estado cambia a aprobado. Disponible para derivación."),
        ("CP-08", "Negativo", "CU-03",
         "Expediente con datos alterados post-congelamiento",
         "Hash recalculado distinto al almacenado. Alerta de integridad."),
        ("CP-09", "Positivo", "CU-03",
         "Expediente ID=3, se ingresa justificación de rechazo",
         "Estado cambia a rechazado, se registra la justificación."),
        ("CP-10", "Positivo", "CU-04",
         "Expediente aprobado, comisión: Medio Ambiente",
         "Estado derivado, comisión y fecha registradas."),
        ("CP-11", "Negativo", "CU-04",
         "Expediente con estado congelado",
         "Error: solo se pueden derivar expedientes aprobados."),
        ("CP-12", "Negativo", "CU-04",
         "Expediente aprobado, campo comisión vacío",
         "Error: debe seleccionar una comisión parlamentaria."),
    ]:
        r = t.add_row().cells
        for i, val in enumerate(row):
            r[i].text = val

    doc.add_paragraph()
    nota(doc, "CAPTURA DE APP: ir a /propuestas/crear, ingresar DNI '123' y enviar — muestra CP-02 (Proxy rechazando)")
    doc.add_paragraph()
    nota(doc, "CAPTURA DE APP: ir a /propuestas, entrar a una propuesta activa e ingresar un DNI que ya firmó — muestra CP-06")
    doc.add_paragraph()
    nota(doc, "CAPTURA DE APP: ir a /congreso, presionar Revisar en un expediente congelado — muestra CP-07")

    doc.save(os.path.join(OUT, "3_casos_prueba.docx"))
    print("3_casos_prueba.docx OK")


if __name__ == "__main__":
    build_requisitos()
    build_casos_uso_historias()
    build_pruebas()
    build_patrones()
    print("Listo.")
