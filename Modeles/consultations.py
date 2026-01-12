from extensions import db

class Consultation(db.Model):
    __tablename__ = "consultations"

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("patients.id"), nullable=False)
    medecin_id = db.Column(db.Integer, db.ForeignKey("medecins.id"), nullable=False)
    date = db.Column(db.DateTime, server_default=db.func.now())
    symptomes = db.Column(db.Text)
    diagnostic = db.Column(db.Text)
    prescription = db.Column(db.Text)

    patient = db.relationship("Patient", backref="consultations", lazy=True)
    medecin = db.relationship("Medecin", backref="consultations", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "patient_id": self.patient_id,
            "medecin_id": self.medecin_id,
            "date": str(self.date) if self.date else None,
            "symptomes": self.symptomes,
            "diagnostic": self.diagnostic,
            "prescription": self.prescription,
            "patient_nom": self.patient.nom if self.patient else None,
            "patient_prenom": self.patient.prenom if self.patient else None,
            "medecin_nom": self.medecin.nom if self.medecin else None,
            "medecin_prenom": self.medecin.prenom if self.medecin else None,
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            patient_id=data.get("patient_id"),
            medecin_id=data.get("medecin_id"),
            symptomes=data.get("symptomes"),
            diagnostic=data.get("diagnostic"),
            prescription=data.get("prescription"),
        )