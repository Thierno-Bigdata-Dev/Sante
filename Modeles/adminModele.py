from extensions import db
from werkzeug.security import generate_password_hash, check_password_hash

class Admin(db.Model):
    __tablename__ = 'admins'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    mdp = db.Column(db.String(255), nullable=False)
    date_creation = db.Column(db.DateTime, server_default=db.func.now())

    def __init__(self, username, email, mdp):
        self.username = username
        self.email = email
        self.set_password(mdp)

    def set_password(self, password):
        self.mdp = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.mdp, password)
