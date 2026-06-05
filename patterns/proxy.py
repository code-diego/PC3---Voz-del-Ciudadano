# Patron Proxy: valida el DNI antes de delegar al objeto real
import re


class CiudadanoReal:
    def crear_propuesta(self, datos):
        from services.propuesta_service import PropuestaService
        servicio = PropuestaService()
        return servicio.crear_propuesta(
            titulo=datos['titulo'],
            descripcion=datos['descripcion'],
            justificacion=datos['justificacion'],
            dni_creador=datos['dni_creador']
        )

    def firmar_propuesta(self, propuesta_id, dni):
        from services.firma_service import FirmaService
        servicio = FirmaService()
        return servicio.firmar(propuesta_id, dni)

    def comentar_propuesta(self, propuesta_id, dni, texto):
        from services.propuesta_service import PropuestaService
        servicio = PropuestaService()
        return servicio.agregar_comentario(propuesta_id, dni, texto)


class CiudadanoProxy:
    def __init__(self):
        self._ciudadano_real = CiudadanoReal()

    def validar_dni(self, dni):
        # DNI peruano: exactamente 8 digitos numericos
        if not dni or not re.match(r'^\d{8}$', dni):
            raise ValueError('El DNI debe tener exactamente 8 dígitos numéricos')
        return True

    def crear_propuesta(self, datos):
        self.validar_dni(datos.get('dni_creador'))
        return self._ciudadano_real.crear_propuesta(datos)

    def firmar_propuesta(self, propuesta_id, dni):
        self.validar_dni(dni)
        return self._ciudadano_real.firmar_propuesta(propuesta_id, dni)

    def comentar_propuesta(self, propuesta_id, dni, texto):
        self.validar_dni(dni)
        return self._ciudadano_real.comentar_propuesta(propuesta_id, dni, texto)
