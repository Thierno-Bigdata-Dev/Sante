from extensions import db
from Modeles.consultations import Consultation
from Modeles.patients import Patient

class ConsultationDAO:
    def create(self, consultation):
        db.session.add(consultation)
        db.session.commit()
        return consultation
    
    def get_all(self):
        # We need to perform a join to get patient names if the model doesn't handle it
        # But a simple way is to use SQLAlchemy's relationship if defined
        # Given the previous DAO used a JOIN, let's look at the model or perform the join here
        return db.session.query(Consultation).order_by(Consultation.date.desc()).all()
    
    def get_by_id(self, consultation_id):
        return Consultation.query.get(consultation_id)
    
    def get_by_patient_id(self, patient_id):
        return Consultation.query.filter_by(patient_id=patient_id).order_by(Consultation.date.desc()).all()
    
    def update(self, consultation):
        db.session.commit()
        return consultation
    
    def delete(self, consultation_id):
        consultation = self.get_by_id(consultation_id)
        if consultation:
            db.session.delete(consultation)
            db.session.commit()
            return True
        return False