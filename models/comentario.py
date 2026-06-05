from datetime import datetime, timezone
from models import db


class Comentario(db.Model):
    __tablename__ = 'comentarios'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    propuesta_id = db.Column(db.Integer, db.ForeignKey('propuestas.id'), nullable=False)
    dni = db.Column(db.String(8), nullable=False)
    texto = db.Column(db.Text, nullable=False)
    fecha = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<Comentario {self.id} en Propuesta {self.propuesta_id}>'
