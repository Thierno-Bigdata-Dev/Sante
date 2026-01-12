from extensions import db
from datetime import datetime

class RendezVous(db.Model):
    __tablename__ = "rendezvous"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=True) # Null for new/guest requests
    medecin_id = db.Column(db.Integer, db.ForeignKey("medecins.id"), nullable=False)
    date_heure = db.Column(db.DateTime, nullable=False)
    motif = db.Column(db.String(255))
    statut = db.Column(db.String(50), default="En attente") # En attente, Confirmé, Annulé, Terminé
    
    # Guest fields for unregistered patients
    nom_invite = db.Column(db.String(100), nullable=True)
    tel_invite = db.Column(db.String(20), nullable=True)
    
    date_creation = db.Column(db.DateTime, default=datetime.now)

    patient = db.relationship("Patient", backref="rendezvous", lazy=True)
    medecin = db.relationship("Medecin", backref="rendezvous", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "medecin_id": self.medecin_id,
            "date_heure": self.date_heure.strftime("%Y-%m-%d %H:%M") if self.date_heure else None,
            "motif": self.motif,
            "statut": self.statut,
            "patient_nom": self.patient.nom if self.patient else (self.nom_invite or "Invité"),
            "patient_prenom": self.patient.prenom if self.patient else "",
            "medecin_nom": self.medecin.nom if self.medecin else "Inconnu",
            "is_guest": self.patient_id is None,
            "tel_guest": self.tel_invite
        }
