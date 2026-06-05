# Patron Facade: simplifica el proceso de congelamiento del expediente
import hashlib
import json
from datetime import datetime, timezone

from models import db, Propuesta, Firma, Expediente, Comentario, Documento


class ExpedienteFacade:
    UMBRAL_FIRMAS = 25000

    def procesar_expediente(self, propuesta_id):
        propuesta = self._obtener_propuesta(propuesta_id)
        conteo_firmas = self._validar_firmas(propuesta_id)
        self._cerrar_recoleccion(propuesta)
        hash_expediente = self._generar_hash(propuesta, conteo_firmas)
        expediente = self._crear_expediente(propuesta_id, hash_expediente)
        self._congelar_propuesta(propuesta)
        db.session.commit()
        return expediente

    def _obtener_propuesta(self, propuesta_id):
        propuesta = Propuesta.query.get(propuesta_id)
        if not propuesta:
            raise ValueError(f'No se encontró la propuesta con ID {propuesta_id}')
        if propuesta.estado != 'activa':
            raise ValueError(f'La propuesta no está activa. Estado actual: {propuesta.estado}')
        if propuesta.expediente:
            raise ValueError('La propuesta ya tiene un expediente asociado')
        return propuesta

    def _validar_firmas(self, propuesta_id):
        conteo = Firma.query.filter_by(propuesta_id=propuesta_id).count()
        if conteo < self.UMBRAL_FIRMAS:
            raise ValueError(
                f'La propuesta necesita al menos {self.UMBRAL_FIRMAS:,} firmas. '
                f'Actualmente tiene {conteo:,} firmas.'
            )
        return conteo

    def _cerrar_recoleccion(self, propuesta):
        propuesta.fecha_cierre = datetime.now(timezone.utc)
        propuesta.estado = 'cerrada'

    def _generar_hash(self, propuesta, conteo_firmas):
        firmas = Firma.query.filter_by(propuesta_id=propuesta.id).all()
        comentarios = Comentario.query.filter_by(propuesta_id=propuesta.id).all()
        documentos = Documento.query.filter_by(propuesta_id=propuesta.id).all()

        datos_expediente = {
            'propuesta': {
                'id': propuesta.id,
                'titulo': propuesta.titulo,
                'descripcion': propuesta.descripcion,
                'justificacion': propuesta.justificacion,
                'dni_creador': propuesta.dni_creador,
                'fecha_creacion': str(propuesta.fecha_creacion)
            },
            'total_firmas': conteo_firmas,
            'hashes_firmas': [f.hash_firma for f in firmas],
            'comentarios': [{'dni': c.dni, 'texto': c.texto, 'fecha': str(c.fecha)} for c in comentarios],
            'documentos': [{'nombre': d.nombre, 'tipo': d.tipo} for d in documentos],
            'fecha_congelamiento': str(datetime.now(timezone.utc))
        }

        datos_json = json.dumps(datos_expediente, sort_keys=True, ensure_ascii=False)
        return hashlib.sha256(datos_json.encode('utf-8')).hexdigest()

    def _crear_expediente(self, propuesta_id, hash_expediente):
        expediente = Expediente(
            propuesta_id=propuesta_id,
            hash_criptografico=hash_expediente,
            fecha_congelamiento=datetime.now(timezone.utc),
            estado='congelado'
        )
        db.session.add(expediente)
        return expediente

    def _congelar_propuesta(self, propuesta):
        propuesta.estado = 'congelada'
