from datetime import datetime, timezone
from models import db


class Propuesta(db.Model):
    __tablename__ = 'propuestas'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    justificacion = db.Column(db.Text, nullable=False)
    fecha_creacion = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    dni_creador = db.Column(db.String(8), nullable=False)
    estado = db.Column(db.String(20), default='activa')
    fecha_cierre = db.Column(db.DateTime, nullable=True)

    firmas = db.relationship('Firma', backref='propuesta', lazy=True, cascade='all, delete-orphan')
    comentarios = db.relationship('Comentario', backref='propuesta', lazy=True, cascade='all, delete-orphan')
    documentos = db.relationship('Documento', backref='propuesta', lazy=True, cascade='all, delete-orphan')
    expediente = db.relationship('Expediente', backref='propuesta', uselist=False, cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Propuesta {self.id}: {self.titulo}>'
