from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

from models.propuesta import Propuesta
from models.firma import Firma
from models.comentario import Comentario
from models.documento import Documento
from models.expediente import Expediente

__all__ = ['db', 'Propuesta', 'Firma', 'Comentario', 'Documento', 'Expediente']
