# Voz del Ciudadano

Plataforma web para gestionar iniciativas legislativas ciudadanas. PC3 2026-I.

## Stack

- Python 3 + Flask
- SQLite con Flask-SQLAlchemy
- Jinja2 + CSS

## Patrones de diseño

- **Proxy** (`patterns/proxy.py`): valida el DNI del ciudadano antes de crear propuestas, firmar o comentar.
- **Facade** (`patterns/facade.py`): al llegar a 25,000 firmas ejecuta en un solo método todo el proceso de congelamiento del expediente.
- **Composite** (`patterns/composite.py`): el expediente agrupa propuesta, firmas, comentarios y documentos bajo una misma interfaz para mostrarlo en el panel del Congreso.

## Cómo correrlo

```bash
pip install -r requirements.txt
python seed.py
python app.py
```

Abrir `http://127.0.0.1:5000`

## Documentación

En la carpeta `docs/` están los documentos Word del proyecto:
- `1_requisitos.docx`
- `2_casos_uso_historias.docx`
- `3_casos_prueba.docx`
- `4_patrones.docx`
