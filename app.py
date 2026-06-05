import os
from flask import Flask, render_template, request, redirect, url_for, flash

from config import Config
from models import db, Propuesta, Firma, Expediente
from patterns.proxy import CiudadanoProxy
from patterns.facade import ExpedienteFacade
from services.propuesta_service import PropuestaService
from services.firma_service import FirmaService
from services.congreso_service import CongresoService, COMISIONES_PARLAMENTARIAS


def crear_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    os.makedirs(os.path.join(os.path.dirname(__file__), 'instance'), exist_ok=True)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    registrar_rutas(app)

    return app


def registrar_rutas(app):
    proxy = CiudadanoProxy()
    propuesta_service = PropuestaService()
    firma_service = FirmaService()
    congreso_service = CongresoService()

    @app.route('/')
    def index():
        total_propuestas = Propuesta.query.count()
        total_firmas = Firma.query.count()
        propuestas_activas = Propuesta.query.filter_by(estado='activa').count()
        expedientes_enviados = Expediente.query.count()

        propuestas_recientes = Propuesta.query.order_by(
            Propuesta.fecha_creacion.desc()
        ).limit(5).all()

        firmas_por_propuesta = {}
        for p in propuestas_recientes:
            firmas_por_propuesta[p.id] = firma_service.contar_firmas(p.id)

        return render_template('index.html',
                               total_propuestas=total_propuestas,
                               total_firmas=total_firmas,
                               propuestas_activas=propuestas_activas,
                               expedientes_enviados=expedientes_enviados,
                               propuestas_recientes=propuestas_recientes,
                               firmas_por_propuesta=firmas_por_propuesta)

    @app.route('/propuestas')
    def listar_propuestas():
        estado_filtro = request.args.get('estado', None)
        propuestas = propuesta_service.listar_propuestas(estado=estado_filtro)

        firmas_por_propuesta = {}
        for p in propuestas:
            firmas_por_propuesta[p.id] = firma_service.contar_firmas(p.id)

        return render_template('propuestas/lista.html',
                               propuestas=propuestas,
                               firmas_por_propuesta=firmas_por_propuesta,
                               estado_filtro=estado_filtro)

    @app.route('/propuestas/crear', methods=['GET'])
    def formulario_crear_propuesta():
        return render_template('propuestas/crear.html')

    @app.route('/propuestas/crear', methods=['POST'])
    def crear_propuesta():
        datos = {
            'titulo': request.form.get('titulo', '').strip(),
            'descripcion': request.form.get('descripcion', '').strip(),
            'justificacion': request.form.get('justificacion', '').strip(),
            'dni_creador': request.form.get('dni_creador', '').strip()
        }

        if not all([datos['titulo'], datos['descripcion'],
                    datos['justificacion'], datos['dni_creador']]):
            flash('Todos los campos son obligatorios.', 'error')
            return redirect(url_for('formulario_crear_propuesta'))

        try:
            propuesta = proxy.crear_propuesta(datos)
            flash('Propuesta creada exitosamente.', 'success')
            return redirect(url_for('ver_propuesta', propuesta_id=propuesta.id))
        except ValueError as e:
            flash(str(e), 'error')
            return redirect(url_for('formulario_crear_propuesta'))

    @app.route('/propuestas/<int:propuesta_id>')
    def ver_propuesta(propuesta_id):
        propuesta = propuesta_service.obtener_propuesta(propuesta_id)
        if not propuesta:
            flash('La propuesta no fue encontrada.', 'error')
            return redirect(url_for('listar_propuestas'))

        conteo_firmas = firma_service.contar_firmas(propuesta_id)
        comentarios = propuesta_service.obtener_comentarios(propuesta_id)
        firmas_recientes = firma_service.obtener_firmas(propuesta_id, limite=10)

        progreso = min((conteo_firmas / 25000) * 100, 100)

        return render_template('propuestas/detalle.html',
                               propuesta=propuesta,
                               conteo_firmas=conteo_firmas,
                               comentarios=comentarios,
                               firmas_recientes=firmas_recientes,
                               progreso=progreso)

    @app.route('/propuestas/<int:propuesta_id>/firmar', methods=['POST'])
    def firmar_propuesta(propuesta_id):
        dni = request.form.get('dni', '').strip()

        try:
            resultado = proxy.firmar_propuesta(propuesta_id, dni)

            if resultado['expediente_creado']:
                flash(
                    'Firma registrada. Se alcanzaron las 25,000 firmas y el expediente fue enviado al Congreso.',
                    'success'
                )
            else:
                flash(
                    f'Firma registrada. Total: {resultado["conteo_firmas"]:,}',
                    'success'
                )
        except ValueError as e:
            flash(str(e), 'error')

        return redirect(url_for('ver_propuesta', propuesta_id=propuesta_id))

    @app.route('/propuestas/<int:propuesta_id>/comentar', methods=['POST'])
    def comentar_propuesta(propuesta_id):
        dni = request.form.get('dni', '').strip()
        texto = request.form.get('texto', '').strip()

        if not texto:
            flash('El comentario no puede estar vacío.', 'error')
            return redirect(url_for('ver_propuesta', propuesta_id=propuesta_id))

        try:
            proxy.comentar_propuesta(propuesta_id, dni, texto)
            flash('Comentario agregado.', 'success')
        except ValueError as e:
            flash(str(e), 'error')

        return redirect(url_for('ver_propuesta', propuesta_id=propuesta_id))

    @app.route('/congreso')
    def panel_congreso():
        estado_filtro = request.args.get('estado', None)
        expedientes = congreso_service.obtener_expedientes(estado=estado_filtro)

        return render_template('congreso/panel.html',
                               expedientes=expedientes,
                               estado_filtro=estado_filtro)

    @app.route('/congreso/expediente/<int:expediente_id>')
    def revisar_expediente(expediente_id):
        try:
            datos = congreso_service.revisar_expediente(expediente_id)
            comisiones = congreso_service.obtener_comisiones()

            return render_template('congreso/revisar.html',
                                   expediente=datos['expediente'],
                                   resumen=datos['resumen'],
                                   conteo=datos['conteo'],
                                   total_firmas=datos['total_firmas'],
                                   comisiones=comisiones)
        except ValueError as e:
            flash(str(e), 'error')
            return redirect(url_for('panel_congreso'))

    @app.route('/congreso/expediente/<int:expediente_id>/aprobar', methods=['POST'])
    def aprobar_expediente(expediente_id):
        try:
            congreso_service.aprobar_expediente(expediente_id)
            flash('Expediente aprobado.', 'success')
        except ValueError as e:
            flash(str(e), 'error')

        return redirect(url_for('revisar_expediente', expediente_id=expediente_id))

    @app.route('/congreso/expediente/<int:expediente_id>/derivar', methods=['POST'])
    def derivar_expediente(expediente_id):
        comision = request.form.get('comision', '').strip()

        if not comision:
            flash('Debe seleccionar una comisión parlamentaria.', 'error')
            return redirect(url_for('revisar_expediente', expediente_id=expediente_id))

        try:
            congreso_service.derivar_a_comision(expediente_id, comision)
            flash(f'Expediente derivado a: {comision}', 'success')
        except ValueError as e:
            flash(str(e), 'error')

        return redirect(url_for('revisar_expediente', expediente_id=expediente_id))


app = crear_app()

if __name__ == '__main__':
    print("Servidor corriendo en http://127.0.0.1:5000")
    app.run(debug=True, port=5000)
