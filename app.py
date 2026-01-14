from flask import Flask, render_template
from config import config
from extensions import db, csrf
from Modeles.secretaireModele import Secretaire
from Modeles.medecinModele import Medecin
from Controllers.adminControllers import admin_bp
from Controllers.medecinControllers import medecin_bp
from Controllers.secretaireControllers import secretaire_bp
from Controllers.publicControllers import public_bp

def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    csrf.init_app(app)

    app.register_blueprint(admin_bp)
    app.register_blueprint(medecin_bp)
    app.register_blueprint(secretaire_bp)
    app.register_blueprint(public_bp)

    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('500.html'), 500

    @app.route('/favicon.ico')
    def favicon():
        return "", 204

    @app.route("/")
    def index():
        from DAO.medecinDAO import MedecinDAO
        medecins = MedecinDAO().get_all()
        return render_template("index.html", medecins=medecins)

    with app.app_context():
        db.create_all()

    return app

if __name__ == "__main__":
    app = create_app('development')
    app.run(debug=True)