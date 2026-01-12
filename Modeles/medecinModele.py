from extensions import db

class Medecin(db.Model):
    __tablename__ = 'medecins'

    id = db.Column(db.Integer, primary_key=True)
    prenom = db.Column(db.String(100), nullable=False)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    mdp = db.Column(db.String(255), nullable=False)
    adresse = db.Column(db.Text)
    telephone = db.Column(db.String(20))
    specialite = db.Column(db.String(100), default="Généraliste")
    date_creation = db.Column(db.DateTime, server_default=db.func.now())

    def to_dict(self):
        return {
            'id': self.id,
            'prenom': self.prenom,
            'nom': self.nom,
            'email': self.email,
            'adresse': self.adresse,
            'telephone': self.telephone,
            'specialite': self.specialite
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            prenom=data.get('prenom'),
            nom=data.get('nom'),
            email=data.get('email'),
            mdp=data.get('mdp'),
            adresse=data.get('adresse'),
            telephone=data.get('telephone'),
            specialite=data.get('specialite', "Généraliste")
        )