import hashlib
from datetime import datetime, timezone

from models import db, Firma, Propuesta
from patterns.facade import ExpedienteFacade


class FirmaService:
    # umbral para activar el congelamiento automatico
    UMBRAL_FIRMAS = 25000

    def firmar(self, propuesta_id, dni):
        propuesta = Propuesta.query.get(propuesta_id)
        if not propuesta:
            raise ValueError('La propuesta no existe')
        if propuesta.estado != 'activa':
            raise ValueError('La propuesta no está activa y no acepta más firmas')

        if self.verificar_firma_existente(propuesta_id, dni):
            raise ValueError('Ya has firmado esta propuesta anteriormente')

        timestamp = datetime.now(timezone.utc).isoformat()
        datos_firma = f"{dni}|{propuesta_id}|{timestamp}"
        hash_firma = hashlib.sha256(datos_firma.encode('utf-8')).hexdigest()

        firma = Firma(
            propuesta_id=propuesta_id,
            dni=dni,
            hash_firma=hash_firma
        )
        db.session.add(firma)
        db.session.commit()

        expediente_creado = False
        conteo = self.contar_firmas(propuesta_id)
        if conteo >= self.UMBRAL_FIRMAS:
            try:
                facade = ExpedienteFacade()
                facade.procesar_expediente(propuesta_id)
                expediente_creado = True
            except ValueError:
                pass

        return {
            'firma': firma,
            'conteo_firmas': conteo,
            'expediente_creado': expediente_creado
        }

    def contar_firmas(self, propuesta_id):
        return Firma.query.filter_by(propuesta_id=propuesta_id).count()

    def verificar_firma_existente(self, propuesta_id, dni):
        firma = Firma.query.filter_by(
            propuesta_id=propuesta_id,
            dni=dni
        ).first()
        return firma is not None

    def obtener_firmas(self, propuesta_id, limite=None):
        query = Firma.query.filter_by(
            propuesta_id=propuesta_id
        ).order_by(Firma.fecha.desc())

        if limite:
            query = query.limit(limite)

        return query.all()

    def contar_firmas_totales(self):
        return Firma.query.count()
