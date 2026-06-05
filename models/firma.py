from datetime import datetime, timezone
from models import db


class Firma(db.Model):
    __tablename__ = 'firmas'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    propuesta_id = db.Column(db.Integer, db.ForeignKey('propuestas.id'), nullable=False)
    dni = db.Column(db.String(8), nullable=False)
    fecha = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    hash_firma = db.Column(db.String(64), nullable=False)

    # un DNI solo puede firmar una vez por propuesta
    __table_args__ = (
        db.UniqueConstraint('propuesta_id', 'dni', name='uq_firma_propuesta_dni'),
    )

    def __repr__(self):
        return f'<Firma {self.id}: DNI {self.dni} en Propuesta {self.propuesta_id}>'
