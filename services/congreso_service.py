from models import db, Expediente, Propuesta
from patterns.composite import (
    ExpedienteComposite, PropuestaComponente,
    FirmaComponente, ComentarioComponente, DocumentoComponente
)


COMISIONES_PARLAMENTARIAS = [
    'Comisión de Constitución y Reglamento',
    'Comisión de Justicia y Derechos Humanos',
    'Comisión de Economía, Banca y Finanzas',
    'Comisión de Educación, Juventud y Deporte',
    'Comisión de Salud y Población',
    'Comisión de Defensa Nacional',
    'Comisión de Trabajo y Seguridad Social',
    'Comisión de Pueblos Andinos, Amazónicos y Afroperuanos, Ambiente y Ecología',
]


class CongresoService:

    def obtener_expedientes(self, estado=None):
        query = Expediente.query
        if estado:
            query = query.filter_by(estado=estado)
        return query.order_by(Expediente.fecha_congelamiento.desc()).all()

    def revisar_expediente(self, expediente_id):
        expediente = Expediente.query.get(expediente_id)
        if not expediente:
            raise ValueError('El expediente no existe')

        propuesta = expediente.propuesta

        # construir el composite con todos los componentes del expediente
        composite = ExpedienteComposite()
        composite.agregar(PropuestaComponente(propuesta))

        for firma in propuesta.firmas[:20]:
            composite.agregar(FirmaComponente(firma))

        for comentario in propuesta.comentarios:
            composite.agregar(ComentarioComponente(comentario))

        for documento in propuesta.documentos:
            composite.agregar(DocumentoComponente(documento))

        return {
            'expediente': expediente,
            'composite': composite,
            'resumen': composite.obtener_resumen(),
            'conteo': composite.contar_por_tipo(),
            'total_firmas': len(propuesta.firmas)
        }

    def aprobar_expediente(self, expediente_id):
        expediente = Expediente.query.get(expediente_id)
        if not expediente:
            raise ValueError('El expediente no existe')
        if expediente.estado not in ('congelado', 'enviado'):
            raise ValueError(
                f'El expediente no puede ser aprobado en su estado actual: {expediente.estado}'
            )

        expediente.estado = 'aprobado'
        expediente.propuesta.estado = 'enviada'
        db.session.commit()

        return expediente

    def derivar_a_comision(self, expediente_id, nombre_comision):
        expediente = Expediente.query.get(expediente_id)
        if not expediente:
            raise ValueError('El expediente no existe')

        if nombre_comision not in COMISIONES_PARLAMENTARIAS:
            raise ValueError(f'La comisión "{nombre_comision}" no es válida')

        expediente.comision_derivada = nombre_comision
        expediente.estado = 'derivado'
        expediente.propuesta.estado = 'derivada'
        db.session.commit()

        return expediente

    def obtener_comisiones(self):
        return COMISIONES_PARLAMENTARIAS

    def contar_expedientes(self):
        return Expediente.query.count()
