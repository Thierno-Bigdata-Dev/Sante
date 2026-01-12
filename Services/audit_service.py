from datetime import datetime
from flask import session
import logging

# Configure logging for audit
logging.basicConfig(
    filename='audit_log.txt',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class AuditService:
    @staticmethod
    def log_action(action_type, details):
        user_id = session.get('id_medecin') or session.get('id_secretaire') or 'System'
        role = session.get('role', 'Unknown')
        
        log_entry = f"User: {user_id} | Role: {role} | Action: {action_type} | Details: {details}"
        logging.info(log_entry)
        print(f"[AUDIT] {log_entry}") 

    @staticmethod
    def log_view_dossier(patient_id):
        AuditService.log_action("VIEW_DOSSIER", f"Consulted dossier for patient ID: {patient_id}")

    @staticmethod
    def log_export_pdf(patient_id):
        AuditService.log_action("EXPORT_PDF", f"Exported PDF for patient ID: {patient_id}")

    @staticmethod
    def log_login(email, role):
        AuditService.log_action("LOGIN", f"Login successful for {email} as {role}")
