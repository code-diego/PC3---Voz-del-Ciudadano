from datetime import datetime, timezone
from models import db


class Expediente(db.Model):
    __tablename__ = 'expedientes'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    propuesta_id = db.Column(db.Integer, db.ForeignKey('propuestas.id'), unique=True, nullable=False)
    hash_criptografico = db.Column(db.String(64), nullable=False)
    fecha_congelamiento = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    estado = db.Column(db.String(20), default='congelado')
    comision_derivada = db.Column(db.String(200), nullable=True)

    def __repr__(self):
        return f'<Expediente {self.id} - Propuesta {self.propuesta_id}>'
