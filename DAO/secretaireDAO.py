from extensions import db
from Modeles.secretaireModele import Secretaire
from werkzeug.security import generate_password_hash, check_password_hash

class SecretaireDAO:
    def create(self, secretaire):
        db.session.add(secretaire)
        db.session.commit()
        return secretaire

    def get_all(self):
        return Secretaire.query.order_by(Secretaire.nom, Secretaire.prenom).all()

    def get_by_id(self, secretaire_id):
        return Secretaire.query.get(secretaire_id)

    def get_by_email(self, email):     
        return Secretaire.query.filter_by(email=email).first()

    def authenticate(self, email, password):
        secretaire = self.get_by_email(email)
        if secretaire and secretaire.check_password(password):
            return secretaire
        return None

    def update(self, secretaire):
        db.session.commit()
        return secretaire

    def delete(self, secretaire_id):
        secretaire = self.get_by_id(secretaire_id)
        if secretaire:
            db.session.delete(secretaire)
            db.session.commit()
            return True
        return False