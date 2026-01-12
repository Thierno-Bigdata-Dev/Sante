from extensions import db
from datetime import datetime

class Patient(db.Model):
    __tablename__ = "patients"

    id = db.Column(db.Integer, primary_key=True)
    matricule = db.Column(db.String(20), unique=True, nullable=True) 
    prenom = db.Column(db.String(100), nullable=False)
    nom = db.Column(db.String(100), nullable=False)
    adresse = db.Column(db.Text)
    date_naissance = db.Column(db.Date)
    lieu_naissance = db.Column(db.String(100))
    telephone = db.Column(db.String(20))
    sexe = db.Column(db.String(10))
    date_creation = db.Column(db.DateTime, default=datetime.now)

    @property
    def health_score(self):
        """Calculate a health score from 0 to 100."""
        score = 100
        count = len(self.consultations)
        
        # Simple logic: more consultations = lower score (indicates health issues)
        # In a real app, this would be based on diagnostic severity
        score -= (count * 5)
        
        # Adjust based on frequency (recent visits impact more)
        now = datetime.now()
        recent_count = 0
        for c in self.consultations:
            if c.date and (now - c.date).days < 30:
                recent_count += 1
        
        score -= (recent_count * 10)
        
        return max(0, min(100, score))

    def to_dict(self):
        return {
            'id': self.id,
            'matricule': self.matricule,
            'prenom': self.prenom,
            'nom': self.nom,
            'adresse': self.adresse,
            'date_naissance': str(self.date_naissance) if self.date_naissance else None,
            'lieu_naissance': self.lieu_naissance,
            'telephone': self.telephone,
            'sexe': self.sexe,
            'health_score': self.health_score
        }

    @classmethod
    def from_dict(cls, data):
        date_str = data.get('date_naissance')
        date_obj = None
        if date_str:
            try:
                date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                date_obj = None  

        return cls(
            prenom=data.get('prenom'),
            nom=data.get('nom'),
            adresse=data.get('adresse'),
            date_naissance=date_obj,
            lieu_naissance=data.get('lieu_naissance'),
            telephone=data.get('telephone'),
            sexe=data.get('sexe')
        )