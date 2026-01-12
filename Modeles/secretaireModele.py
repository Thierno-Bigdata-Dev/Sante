from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash

class Secretaire(db.Model):
    __tablename__ = "secretaires"

    id = db.Column(db.Integer, primary_key=True)
    prenom = db.Column(db.String(100), nullable=False)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    mdp = db.Column(db.String(255), nullable=False)
    adresse = db.Column(db.Text)
    telephone = db.Column(db.String(20))

    def __init__(self, prenom, nom, email, mdp, adresse=None, telephone=None):
        self.prenom = prenom
        self.nom = nom
        self.email = email
        self.set_password(mdp)  
        self.adresse = adresse
        self.telephone = telephone

    def set_password(self, password):
        self.mdp = generate_password_hash(password)

    def check_password(self, password):
        print(self.mdp)
        print(password)
        return check_password_hash(self.mdp, password)

    def to_dict(self):
        return {
            "id": self.id,
            "prenom": self.prenom,
            "nom": self.nom,
            "email": self.email,
            "adresse": self.adresse,
            "telephone": self.telephone
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            prenom=data.get("prenom"),
            nom=data.get("nom"),
            email=data.get("email"),
            mdp=data.get("mdp"),
            adresse=data.get("adresse"),
            telephone=data.get("telephone")
        )