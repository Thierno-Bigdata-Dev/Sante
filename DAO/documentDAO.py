from extensions import db
from Modeles.document import Document

class DocumentDAO:
    def create(self, document):
        try:
            db.session.add(document)
            db.session.commit()
            return document
        except Exception as e:
            db.session.rollback()
            raise e

    def get_by_patient_id(self, patient_id):
        return Document.query.filter_by(patient_id=patient_id).order_by(Document.date_upload.desc()).all()

    def get_by_id(self, document_id):
        return Document.query.get(document_id)

    def delete(self, document):
        try:
            db.session.delete(document)
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            raise e
