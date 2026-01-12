from app import create_app
from extensions import db
from Modeles.medecinModele import Medecin
from Modeles.secretaireModele import Secretaire
from Modeles.patients import Patient
from Modeles.consultations import Consultation
from Modeles.rendezvous import RendezVous
from Modeles.document import Document
from werkzeug.security import generate_password_hash

def init_db():
    app = create_app('development')
    with app.app_context():
        db.create_all()
        
        # Check if an admin exists or create a default one if needed
        # Note: The current model doesn't seem to have an Admin model, 
        # it uses blueprints for 'admin'. Assuming admin might be a Medecin or just a role.
        # Let's check for a default admin entry if possible.
        
        print("Base de données initialisée avec succès.")

if __name__ == "__main__":
    init_db()
