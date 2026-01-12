from extensions import db
from Modeles.medecinModele import Medecin
from werkzeug.security import generate_password_hash, check_password_hash

class MedecinDAO:
    def create(self, medecin):
        medecin.mdp = generate_password_hash(medecin.mdp)
        db.session.add(medecin)
        db.session.commit()
        return medecin

    def get_all(self):
        return Medecin.query.order_by(Medecin.nom, Medecin.prenom).all()

    def get_by_id(self, medecin_id):
        return Medecin.query.get(medecin_id)

    def get_by_email(self, email):
        return Medecin.query.filter_by(email=email).first()

    def authenticate(self, email, password):
        medecin = self.get_by_email(email)
        if medecin and check_password_hash(medecin.mdp, password):
            return medecin
        return None

    def update(self, medecin):
        db.session.commit()
        return medecin

    def delete(self, medecin_id):
        medecin = Medecin.query.get(medecin_id)
        if medecin:
            db.session.delete(medecin)
            db.session.commit()
            return True
        return False