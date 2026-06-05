# Script para poblar la base de datos con datos de prueba
import sys
import os
import hashlib
from datetime import datetime, timezone, timedelta
import random

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

from app import crear_app
from models import db, Propuesta, Firma, Comentario, Documento, Expediente
from patterns.facade import ExpedienteFacade


def limpiar_base_datos():
    print("Limpiando base de datos...")
    db.drop_all()
    db.create_all()


def generar_firmas_bulk(propuesta_id, cantidad, inicio_secuencia):
    print(f"Generando {cantidad:,} firmas para propuesta {propuesta_id}...")
    firmas = []
    fecha_base = datetime.now(timezone.utc) - timedelta(days=60)

    for i in range(cantidad):
        dni = f"{inicio_secuencia + i:08d}"
        fecha_firma = fecha_base + timedelta(minutes=i * (60 * 24 / cantidad) if cantidad > 0 else 1)
        timestamp = fecha_firma.isoformat()
        datos_firma = f"{dni}|{propuesta_id}|{timestamp}"
        hash_firma = hashlib.sha256(datos_firma.encode('utf-8')).hexdigest()

        firmas.append({
            'propuesta_id': propuesta_id,
            'dni': dni,
            'fecha': fecha_firma,
            'hash_firma': hash_firma
        })

        if len(firmas) >= 5000:
            db.session.bulk_insert_mappings(Firma, firmas)
            db.session.commit()
            firmas = []

    if firmas:
        db.session.bulk_insert_mappings(Firma, firmas)
        db.session.commit()


def poblar_datos():
    print("Creando propuestas...")

    p1 = Propuesta(
        titulo="Ley de Transparencia Digital en Municipios",
        descripcion="Esta propuesta busca que las municipalidades publiquen obligatoriamente en sus páginas web todos los sueldos, contratos de obras y gastos que realizan mes a mes, para que cualquier vecino pueda revisarlo fácilmente sin hacer trámites engorrosos.",
        justificacion="Hay mucha corrupción en los municipios y los vecinos no sabemos en qué se gasta el dinero. Si todo se publica en la web de forma simple, se podrá controlar mejor a los alcaldes y regidores.",
        dni_creador="45871296",
        estado="activa",
        fecha_creacion=datetime.now(timezone.utc) - timedelta(days=45)
    )

    p2 = Propuesta(
        titulo="Equipamiento Obligatorio y Medicinas en Hospitales Públicos",
        descripcion="La propuesta exige que todos los hospitales del Estado cuenten con medicamentos básicos en farmacia y equipos de tomografía operativos. Si no hay medicinas, el hospital debe comprarlas en farmacias privadas y entregárselas gratis al paciente.",
        justificacion="Los hospitales públicos siempre dicen que no tienen medicinas y mandan a los pacientes a comprar afuera con su propio dinero. Esto afecta a la gente más pobre que no tiene recursos.",
        dni_creador="70815234",
        estado="activa",
        fecha_creacion=datetime.now(timezone.utc) - timedelta(days=80)
    )

    p3 = Propuesta(
        titulo="Ley para prohibir llamadas de spam telefónico",
        descripcion="Iniciativa para prohibir que los bancos, telefónicas y empresas de publicidad llamen u ofrezcan servicios los fines de semana o fuera de horario de oficina. También sanciona el spam y las llamadas automáticas molestas.",
        justificacion="Las llamadas spam a cualquier hora son insoportables y vulneran la tranquilidad de las personas. Se necesitan multas reales para las empresas que no respeten el registro de No Molestar.",
        dni_creador="12547893",
        estado="activa",
        fecha_creacion=datetime.now(timezone.utc) - timedelta(days=85)
    )

    p4 = Propuesta(
        titulo="Internet y Computadoras en Colegios Rurales",
        descripcion="Propuesta para destinar un porcentaje del presupuesto regional para equipar con internet satelital y computadoras a los colegios de zonas rurales del ande y la selva que no tienen acceso a servicios básicos.",
        justificacion="Los alumnos de zonas rurales están en desventaja porque no tienen tecnología. Con internet satelital podrán estudiar mejor y tener las mismas oportunidades que los de la ciudad.",
        dni_creador="32659841",
        estado="activa",
        fecha_creacion=datetime.now(timezone.utc) - timedelta(days=20)
    )

    p5 = Propuesta(
        titulo="Promoción del uso de paneles solares en hogares",
        descripcion="Busca dar incentivos fiscales y descuentos en el impuesto predial a las viviendas que instalen paneles solares para su consumo de energía eléctrica, reduciendo la dependencia de la red convencional.",
        justificacion="Queremos fomentar las energías limpias en el país. Si se apoya a las familias a instalar paneles, bajará el costo de la luz y cuidaremos el medio ambiente de manera práctica.",
        dni_creador="98653214",
        estado="activa",
        fecha_creacion=datetime.now(timezone.utc) - timedelta(days=89)
    )

    db.session.add_all([p1, p2, p3, p4, p5])
    db.session.commit()

    generar_firmas_bulk(p1.id, 150, 10000001)
    generar_firmas_bulk(p2.id, 24990, 20000001)
    generar_firmas_bulk(p3.id, 25000, 30000001)
    generar_firmas_bulk(p4.id, 5000, 40000001)
    generar_firmas_bulk(p5.id, 25000, 50000001)

    print("Insertando comentarios...")
    comentarios = [
        Comentario(propuesta_id=p1.id, dni="12457896", texto="buena propuesta, ojala se apruebe rapido para ver en que gastan la plata", fecha=datetime.now(timezone.utc) - timedelta(days=40)),
        Comentario(propuesta_id=p1.id, dni="98745612", texto="es necesario que se transparente todo en la municipalidad, hay mucho secreto", fecha=datetime.now(timezone.utc) - timedelta(days=30)),
        Comentario(propuesta_id=p2.id, dni="32651478", texto="en mi provincia no hay medicinas, ojalá sirva para mejorar las postas", fecha=datetime.now(timezone.utc) - timedelta(days=70)),
        Comentario(propuesta_id=p2.id, dni="65478932", texto="muy de acuerdo, no es justo que tengamos que comprar las recetas afuera", fecha=datetime.now(timezone.utc) - timedelta(days=55)),
        Comentario(propuesta_id=p2.id, dni="78965412", texto="Apoyo la propuesta, la salud es lo primero. Ojalá llegue a las firmas.", fecha=datetime.now(timezone.utc) - timedelta(days=5)),
        Comentario(propuesta_id=p3.id, dni="54127896", texto="apoyo la iniciativa. no mas spam en mi celular a las 8 de la noche", fecha=datetime.now(timezone.utc) - timedelta(days=80)),
        Comentario(propuesta_id=p3.id, dni="25896314", texto="Ojalá el congreso no la archive, esas llamadas molestan todos los días", fecha=datetime.now(timezone.utc) - timedelta(days=60)),
        Comentario(propuesta_id=p4.id, dni="85214796", texto="hace falta internet en los colegios de la sierra, los niños lo necesitan para sus tareas", fecha=datetime.now(timezone.utc) - timedelta(days=15)),
        Comentario(propuesta_id=p5.id, dni="96325874", texto="deberían bajar el precio de los paneles solares, buena iniciativa", fecha=datetime.now(timezone.utc) - timedelta(days=75)),
        Comentario(propuesta_id=p5.id, dni="14785236", texto="ayudaría un montón a bajar el recibo de luz de la casa. firmo de todas maneras.", fecha=datetime.now(timezone.utc) - timedelta(days=40))
    ]
    db.session.add_all(comentarios)
    db.session.commit()

    print("Creando documentos...")
    docs = [
        Documento(propuesta_id=p1.id, nombre="Proyecto_Ley_Transparencia_Texto_Final.pdf", tipo="Texto Normativo", ruta="/static/uploads/p1_texto.pdf"),
        Documento(propuesta_id=p1.id, nombre="Informe_Tecnico_Transparencia_Internacional.pdf", tipo="Sustento Técnico", ruta="/static/uploads/p1_informe.pdf"),
        Documento(propuesta_id=p2.id, nombre="Estudio_Integracion_Sistemas_Salud_Latam.pdf", tipo="Sustento Técnico", ruta="/static/uploads/p2_estudio.pdf"),
        Documento(propuesta_id=p3.id, nombre="Texto_Iniciativa_Proteccion_Datos.pdf", tipo="Texto Normativo", ruta="/static/uploads/p3_texto.pdf"),
        Documento(propuesta_id=p4.id, nombre="Informe_Defensoria_Educacion_Rural_2025.pdf", tipo="Sustento Técnico", ruta="/static/uploads/p4_informe.pdf"),
        Documento(propuesta_id=p5.id, nombre="Propuesta_Ley_Energias_Limpias.pdf", tipo="Texto Normativo", ruta="/static/uploads/p5_texto.pdf")
    ]
    db.session.add_all(docs)
    db.session.commit()

    print("Generando expedientes...")
    facade = ExpedienteFacade()
    expediente_p3 = facade.procesar_expediente(p3.id)
    expediente_p3.fecha_congelamiento = datetime.now(timezone.utc) - timedelta(days=10)
    p3.fecha_cierre = datetime.now(timezone.utc) - timedelta(days=10)
    db.session.commit()

    expediente_p5 = facade.procesar_expediente(p5.id)
    expediente_p5.fecha_congelamiento = datetime.now(timezone.utc) - timedelta(days=25)
    expediente_p5.estado = 'derivado'
    expediente_p5.comision_derivada = 'Comisión de Pueblos Andinos, Amazónicos y Afroperuanos, Ambiente y Ecología'
    p5.estado = 'derivada'
    p5.fecha_cierre = datetime.now(timezone.utc) - timedelta(days=25)
    db.session.commit()

    print("Seed finalizado.")
    print(f"  Propuestas: {Propuesta.query.count()}")
    print(f"  Firmas: {Firma.query.count():,}")
    print(f"  Comentarios: {Comentario.query.count()}")
    print(f"  Expedientes: {Expediente.query.count()}")


if __name__ == '__main__':
    app = crear_app()
    with app.app_context():
        limpiar_base_datos()
        poblar_datos()
