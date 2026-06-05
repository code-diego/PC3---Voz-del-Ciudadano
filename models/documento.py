from datetime import datetime, timezone
from models import db


class Documento(db.Model):
    __tablename__ = 'documentos'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    propuesta_id = db.Column(db.Integer, db.ForeignKey('propuestas.id'), nullable=False)
    nombre = db.Column(db.String(200), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)
    ruta = db.Column(db.String(500), nullable=False)
    fecha = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Documento {self.id}: {self.nombre}>'
