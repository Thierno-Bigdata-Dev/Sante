from extensions import db
from Modeles.patients import Patient
from datetime import datetime
from sqlalchemy import func

class PatientDAO:
    def create(self, patient):
        db.session.add(patient)
        db.session.flush() 
        patient.matricule = f"PAT-{patient.id:04d}" 
        db.session.commit()
        return patient

    def get_all(self):
        return Patient.query.order_by(Patient.nom, Patient.prenom).all()

    def get_all_paginated(self, page=1, per_page=10):
        return Patient.query.order_by(Patient.nom, Patient.prenom).paginate(
            page=page, per_page=per_page, error_out=False
        )

    def search(self, query):
        if not query:
            return self.get_all()
        
        return Patient.query.filter(
            (Patient.nom.ilike(f"%{query}%")) |
            (Patient.prenom.ilike(f"%{query}%")) |
            (Patient.matricule.ilike(f"%{query}%")) |
            (Patient.telephone.ilike(f"%{query}%"))
        ).order_by(Patient.nom, Patient.prenom).all()

    def get_by_id(self, patient_id):
        return Patient.query.get(patient_id)

    def update(self, patient):
        db.session.commit()
        return patient

    def delete(self, patient_id):
        patient = self.get_by_id(patient_id)
        if patient:
            db.session.delete(patient)
            db.session.commit()
            return True
        return False

    def count_all(self):
        return Patient.query.count()

    def count_created_today(self):
        today = datetime.now().date()
        return Patient.query.filter(db.func.date(Patient.date_creation) == today).count()

    def get_recent(self, limit=5):
        return Patient.query.order_by(Patient.date_creation.desc()).limit(limit).all()