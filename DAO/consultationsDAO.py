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

    def get_monthly_stats(self, num_months=7):
        from sqlalchemy import func
        from datetime import datetime, timedelta
        
        # Calculate start date (first day of the month num_months ago)
        today = datetime.now().date()
        start_date = (today.replace(day=1) - timedelta(days=num_months*30)).replace(day=1) # Approx
        
        # Query: Group by YYYY-MM
        # MySQL specific: date_format(date, '%Y-%m')
        results = db.session.query(
            func.date_format(Consultation.date, '%Y-%m').label('month'),
            func.count(Consultation.id)
        ).filter(Consultation.date >= start_date)\
         .group_by('month')\
         .order_by('month')\
         .all()
         
        return results

    def get_daily_stats(self, num_days=None):
        from sqlalchemy import func
        from datetime import datetime, timedelta
        
        today = datetime.now().date()
        
        query = db.session.query(
            func.date_format(Consultation.date, '%Y-%m-%d').label('day'),
            func.count(Consultation.id)
        )
        
        if num_days:
            start_date = today - timedelta(days=num_days-1)
            query = query.filter(Consultation.date >= start_date)
            
        results = query.group_by('day').order_by('day').all()
         
        return results
        
        # MySQL specific: date_format(date, '%Y-%m-%d')
        results = db.session.query(
            func.date_format(Consultation.date, '%Y-%m-%d').label('day'),
            func.count(Consultation.id)
        ).filter(Consultation.date >= start_date)\
         .group_by('day')\
         .order_by('day')\
         .all()
         
        return results

    def count_all(self):
        return Consultation.query.count()

    def count_today(self):
        from datetime import datetime
        today = datetime.now().date()
        return Consultation.query.filter(db.func.date(Consultation.date) == today).count()

    def count_pending(self):
        return Consultation.query.filter(
            (Consultation.diagnostic == None) | (Consultation.diagnostic == "")
        ).count()