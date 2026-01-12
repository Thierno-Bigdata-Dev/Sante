from datetime import datetime
from extensions import db

class Document(db.Model):
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(100), nullable=False)
    filename = db.Column(db.String(255), nullable=False)
    filepath = db.Column(db.String(255), nullable=False)
    date_upload = db.Column(db.DateTime, default=datetime.utcnow)
    type_document = db.Column(db.String(50))  # 'Ordonnance', 'Analyse', 'Imagerie', 'Autre'
    
    # Foreign Key
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    
    # Relationship
    patient = db.relationship('Patient', backref=db.backref('documents', lazy=True))

    def __init__(self, titre, filename, filepath, patient_id, type_document='Autre'):
        self.titre = titre
        self.filename = filename
        self.filepath = filepath
        self.patient_id = patient_id
        self.type_document = type_document

    def to_dict(self):
        return {
            'id': self.id,
            'titre': self.titre,
            'filename': self.filename,
            'date_upload': self.date_upload.strftime('%d/%m/%Y %H:%M'),
            'type_document': self.type_document
        }
