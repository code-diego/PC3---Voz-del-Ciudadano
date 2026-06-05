from models import db, Propuesta, Comentario


class PropuestaService:

    def crear_propuesta(self, titulo, descripcion, justificacion, dni_creador):
        propuesta = Propuesta(
            titulo=titulo,
            descripcion=descripcion,
            justificacion=justificacion,
            dni_creador=dni_creador
        )
        db.session.add(propuesta)
        db.session.commit()
        return propuesta

    def obtener_propuesta(self, propuesta_id):
        return Propuesta.query.get(propuesta_id)

    def listar_propuestas(self, estado=None):
        query = Propuesta.query
        if estado:
            query = query.filter_by(estado=estado)
        return query.order_by(Propuesta.fecha_creacion.desc()).all()

    def agregar_comentario(self, propuesta_id, dni, texto):
        propuesta = Propuesta.query.get(propuesta_id)
        if not propuesta:
            raise ValueError('La propuesta no existe')

        comentario = Comentario(
            propuesta_id=propuesta_id,
            dni=dni,
            texto=texto
        )
        db.session.add(comentario)
        db.session.commit()
        return comentario

    def obtener_comentarios(self, propuesta_id):
        return Comentario.query.filter_by(
            propuesta_id=propuesta_id
        ).order_by(Comentario.fecha.desc()).all()

    def contar_propuestas_por_estado(self):
        resultados = db.session.query(
            Propuesta.estado, db.func.count(Propuesta.id)
        ).group_by(Propuesta.estado).all()
        return dict(resultados)
