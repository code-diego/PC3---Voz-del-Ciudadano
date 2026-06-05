# Patron Composite: estructura jerarquica del expediente legislativo
from abc import ABC, abstractmethod


class ComponenteExpediente(ABC):
    @abstractmethod
    def obtener_detalle(self):
        pass

    @abstractmethod
    def obtener_tipo(self):
        pass


class PropuestaComponente(ComponenteExpediente):
    def __init__(self, propuesta):
        self.propuesta = propuesta

    def obtener_detalle(self):
        return {
            'titulo': self.propuesta.titulo,
            'descripcion': self.propuesta.descripcion,
            'justificacion': self.propuesta.justificacion,
            'estado': self.propuesta.estado,
            'dni_creador': self.propuesta.dni_creador,
            'fecha_creacion': self.propuesta.fecha_creacion.strftime('%d/%m/%Y %H:%M')
                if self.propuesta.fecha_creacion else 'N/A'
        }

    def obtener_tipo(self):
        return 'propuesta'


class FirmaComponente(ComponenteExpediente):
    def __init__(self, firma):
        self.firma = firma

    def obtener_detalle(self):
        return {
            'dni': self.firma.dni,
            'fecha': self.firma.fecha.strftime('%d/%m/%Y %H:%M') if self.firma.fecha else 'N/A',
            'hash_firma': self.firma.hash_firma
        }

    def obtener_tipo(self):
        return 'firma'


class ComentarioComponente(ComponenteExpediente):
    def __init__(self, comentario):
        self.comentario = comentario

    def obtener_detalle(self):
        return {
            'dni': self.comentario.dni,
            'texto': self.comentario.texto,
            'fecha': self.comentario.fecha.strftime('%d/%m/%Y %H:%M')
                if self.comentario.fecha else 'N/A'
        }

    def obtener_tipo(self):
        return 'comentario'


class DocumentoComponente(ComponenteExpediente):
    def __init__(self, documento):
        self.documento = documento

    def obtener_detalle(self):
        return {
            'nombre': self.documento.nombre,
            'tipo': self.documento.tipo,
            'ruta': self.documento.ruta,
            'fecha': self.documento.fecha.strftime('%d/%m/%Y %H:%M')
                if self.documento.fecha else 'N/A'
        }

    def obtener_tipo(self):
        return 'documento'


class ExpedienteComposite(ComponenteExpediente):
    """Composite: agrupa todos los componentes del expediente."""

    def __init__(self):
        self._componentes = []

    def agregar(self, componente):
        self._componentes.append(componente)

    def remover(self, componente):
        self._componentes.remove(componente)

    def obtener_detalle(self):
        return {
            'componentes': [c.obtener_detalle() for c in self._componentes],
            'total_componentes': len(self._componentes)
        }

    def obtener_tipo(self):
        return 'expediente'

    def obtener_resumen(self):
        resumen = {}
        for comp in self._componentes:
            tipo = comp.obtener_tipo()
            resumen.setdefault(tipo, []).append(comp.obtener_detalle())
        return resumen

    def contar_por_tipo(self):
        conteo = {}
        for comp in self._componentes:
            tipo = comp.obtener_tipo()
            conteo[tipo] = conteo.get(tipo, 0) + 1
        return conteo
