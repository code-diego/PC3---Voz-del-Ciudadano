"""
Convertidor de Markdown a Word (.docx) para Voz del Ciudadano
=============================================================
Convierte los archivos de documentación .md en docs/ a .docx.
Uso: python convert_docs.py
"""
import os
import re
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

def parse_table_row(line):
    """Parsea una fila de tabla en Markdown separada por '|'."""
    # Quitar los '|' de los extremos y dividir
    parts = line.strip().strip('|').split('|')
    # Limpiar espacios
    return [p.strip() for p in parts]

def convert_md_to_docx(md_path, docx_path):
    """Convierte un archivo .md a .docx."""
    print(f"Convirtiendo {os.path.basename(md_path)} -> {os.path.basename(docx_path)}...")
    doc = Document()
    
    # Configurar márgenes estándar
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)

    # Estilos por defecto
    style_normal = doc.styles['Normal']
    style_normal.font.name = 'Arial'
    style_normal.font.size = Pt(11)

    with open(md_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    in_table = False
    table_lines = []
    
    i = 0
    num_lines = len(lines)
    while i < num_lines:
        line = lines[i]
        stripped = line.strip()
        
        # Detectar Tablas
        if stripped.startswith('|'):
            in_table = True
            table_lines.append(stripped)
            i += 1
            continue
        elif in_table:
            # Procesar la tabla acumulada
            process_table(doc, table_lines)
            in_table = False
            table_lines = []
            # No incrementamos i para procesar la línea actual en el siguiente ciclo
            continue

        # Procesar líneas vacías
        if not stripped:
            i += 1
            continue

        # Encabezados (Headings)
        if stripped.startswith('# '):
            text = stripped[2:]
            doc.add_heading(text, level=1)
        elif stripped.startswith('## '):
            text = stripped[3:]
            doc.add_heading(text, level=2)
        elif stripped.startswith('### '):
            text = stripped[4:]
            doc.add_heading(text, level=3)
        
        # Listas con viñetas
        elif stripped.startswith('- ') or stripped.startswith('* '):
            text = stripped[2:]
            # Limpiar posibles negritas simples dentro de la viñeta
            text = clean_formatting(text)
            doc.add_paragraph(text, style='List Bullet')
            
        # Párrafos regulares
        else:
            text = clean_formatting(stripped)
            # Evitar separadores de Markdown
            if text == '---':
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run('❖   ❖   ❖').bold = True
            else:
                doc.add_paragraph(text)
        
        i += 1

    # Por si quedó una tabla al final del archivo
    if in_table and table_lines:
        process_table(doc, table_lines)

    # Guardar documento
    doc.save(docx_path)


def clean_formatting(text):
    """Limpia la sintaxis básica de negritas y cursivas de Markdown."""
    # Eliminar negrita (**texto**)
    text = re.sub(r'\*\*(.*?)\*\*', r'\1', text)
    # Eliminar cursiva (*texto*)
    text = re.sub(r'\*(.*?)\*', r'\1', text)
    # Eliminar código en línea (`código`)
    text = re.sub(r'`(.*?)`', r'\1', text)
    return text


def process_table(doc, table_lines):
    """Parsea una lista de líneas de tabla Markdown e inserta una tabla en Word."""
    if len(table_lines) < 2:
        return
        
    # Extraer cabecera y filas
    header = parse_table_row(table_lines[0])
    rows = []
    for line in table_lines[2:]: # Omitir la línea 1 que es el separador |---|---|
        rows.append(parse_table_row(line))
        
    num_cols = len(header)
    num_rows = len(rows) + 1
    
    table = doc.add_table(rows=num_rows, cols=num_cols)
    table.style = 'Table Grid'
    
    # Rellenar cabecera
    hdr_cells = table.rows[0].cells
    for col_idx, col_name in enumerate(header):
        hdr_cells[col_idx].text = clean_formatting(col_name)
        # Poner en negrita el texto de la cabecera
        for paragraph in hdr_cells[col_idx].paragraphs:
            for run in paragraph.runs:
                run.bold = True
                
    # Rellenar filas de datos
    for r_idx, row_data in enumerate(rows):
        row_cells = table.rows[r_idx + 1].cells
        for col_idx, val in enumerate(row_data):
            # Asegurar que no nos pasemos del número de columnas
            if col_idx < num_cols:
                row_cells[col_idx].text = clean_formatting(val)


def main():
    docs_dir = os.path.join(os.path.dirname(__file__), 'docs')
    if not os.path.exists(docs_dir):
        print(f"Error: No se encontró el directorio {docs_dir}")
        return
        
    files = [f for f in os.listdir(docs_dir) if f.endswith('.md')]
    
    if not files:
        print("No se encontraron archivos .md para convertir en docs/")
        return
        
    print(f"Se encontraron {len(files)} archivos .md en {docs_dir}")
    
    for f in files:
        md_path = os.path.join(docs_dir, f)
        # Nombre del de salida de Word (.docx)
        name_without_ext = os.path.splitext(f)[0]
        docx_path = os.path.join(docs_dir, f"{name_without_ext}.docx")
        
        try:
            convert_md_to_docx(md_path, docx_path)
        except Exception as e:
            print(f"Error al convertir {f}: {str(e)}")
            
    print("\n¡Conversión terminada!")


if __name__ == '__main__':
    main()
