from extensions import db
from Modeles.rendezvous import RendezVous
from datetime import datetime

class RendezVousDAO:
    def create(self, rendezvous):
        db.session.add(rendezvous)
        db.session.commit()
        return rendezvous

    def get_all(self):
        return RendezVous.query.order_by(RendezVous.date_heure.asc()).all()

    def get_by_id(self, rv_id):
        return RendezVous.query.get(rv_id)

    def get_by_medecin(self, medecin_id):
        return RendezVous.query.filter_by(medecin_id=medecin_id).order_by(RendezVous.date_heure.asc()).all()

    def get_by_patient(self, patient_id):
        return RendezVous.query.filter_by(patient_id=patient_id).order_by(RendezVous.date_heure.asc()).all()

    def get_today_by_medecin(self, medecin_id):
        today = datetime.now().date()
        return RendezVous.query.filter(
            RendezVous.medecin_id == medecin_id,
            db.func.date(RendezVous.date_heure) == today
        ).order_by(RendezVous.date_heure.asc()).all()

    def update_status(self, rv_id, status):
        rv = self.get_by_id(rv_id)
        if rv:
            rv.statut = status
            db.session.commit()
            return True
        return False

    def update(self, rv):
        db.session.commit()
        return rv

    def delete(self, rv_id):
        rv = self.get_by_id(rv_id)
        if rv:
            db.session.delete(rv)
            db.session.commit()
            return True
        return False
        return False

    def count_today_for_medecin(self, medecin_id):
        today = datetime.now().date()
        return RendezVous.query.filter(
            RendezVous.medecin_id == medecin_id,
            db.func.date(RendezVous.date_heure) == today
        ).count()

    def count_pending(self):
        return RendezVous.query.filter_by(statut='En attente').count()
