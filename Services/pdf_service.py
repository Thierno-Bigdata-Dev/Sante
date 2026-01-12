from fpdf import FPDF
import os

class PDFService:
    def _safe_str(self, s):
        """Sanitize string for CP1252 encoding used by FPDF core fonts."""
        if s is None:
            return ""
        try:
            # CP1252 is a superset of latin-1 that covers more French chars/punctuation.
            # Core fonts in many PDF readers handle CP1252 better.
            return str(s).encode('cp1252', 'replace').decode('cp1252')
        except Exception:
            try:
                return str(s).encode('latin-1', 'replace').decode('latin-1')
            except Exception:
                return str(s)

    def generate_patient_report(self, patient, consultations):
        # We use Helvetica which is a standard PDF core font.
        pdf = FPDF()
        pdf.add_page()
        
        # Header
        pdf.set_font("Helvetica", "B", 20)
        pdf.set_text_color(26, 95, 122) # Primary color
        pdf.cell(0, 15, "DOSSIER MEDICAL - SANTE", 0, 1, "C")
        pdf.ln(10)
        
        # Patient Info
        pdf.set_font("Helvetica", "B", 14)
        pdf.set_text_color(0, 0, 0)
        patient_name = f"Patient: {self._safe_str(patient.prenom)} {self._safe_str(patient.nom)}"
        pdf.cell(0, 10, patient_name, 0, 1)
        
        pdf.set_font("Helvetica", "", 12)
        pdf.cell(100, 8, f"Matricule: {self._safe_str(patient.matricule)}", 0, 0)
        pdf.cell(0, 8, f"Date de naissance: {self._safe_str(patient.date_naissance)}", 0, 1)
        pdf.cell(100, 8, f"Telephone: {self._safe_str(patient.telephone)}", 0, 0)
        pdf.cell(0, 8, f"Sexe: {self._safe_str(patient.sexe)}", 0, 1)
        pdf.cell(0, 8, f"Adresse: {self._safe_str(patient.adresse)}", 0, 1)
        pdf.ln(10)
        
        # Consultations
        pdf.set_font("Helvetica", "B", 16)
        pdf.set_text_color(21, 152, 149) # Secondary color
        pdf.cell(0, 10, "HISTORIQUE DES CONSULTATIONS", 0, 1)
        pdf.ln(5)
        
        if not consultations:
            pdf.set_font("Helvetica", "I", 12)
            pdf.set_text_color(100, 116, 139)
            pdf.cell(0, 10, "Aucune consultation enregistree pour ce patient.", 0, 1)
        else:
            for consult in consultations:
                pdf.set_fill_color(248, 250, 252)
                pdf.set_font("Helvetica", "B", 12)
                pdf.set_text_color(30, 41, 59)
                
                # Check for date existance and type
                date_str = "N/A"
                if hasattr(consult, 'date') and consult.date:
                    try:
                        date_str = consult.date.strftime("%d/%m/%Y %H:%M")
                    except Exception:
                        date_str = str(consult.date)
                
                medecin_name = "N/A"
                if hasattr(consult, 'medecin') and consult.medecin:
                    medecin_name = f"{self._safe_str(consult.medecin.prenom)} {self._safe_str(consult.medecin.nom)}"
                
                header_text = f"Date: {date_str} - Dr. {medecin_name}"
                pdf.cell(0, 10, header_text, 1, 1, "L", True)
                
                # Content sections
                sections = [
                    ("Symptomes", consult.symptomes),
                    ("Diagnostic", consult.diagnostic),
                    ("Prescription", consult.prescription)
                ]
                
                for title, content in sections:
                    pdf.set_font("Helvetica", "B", 10)
                    pdf.set_text_color(71, 85, 105)
                    pdf.cell(0, 8, f"{title}:", 0, 1)
                    
                    pdf.set_font("Helvetica", "", 10)
                    pdf.set_text_color(30, 41, 59)
                    text = self._safe_str(content) if content else "Non renseigne"
                    pdf.multi_cell(0, 6, text)
                    pdf.ln(2)
                
                pdf.ln(5)
            
        # Footer
        pdf.set_y(-20)
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(156, 163, 175)
        pdf.cell(0, 10, "Document genere par SANTE - Dakar Institute of Technology", 0, 0, "C")
        
        # Final robust output handling
        result = pdf.output()
        if result is None:
            return b""
        
        # In fpdf2, output() without name returns a bytearray
        if isinstance(result, (bytearray, bytes)):
            return bytes(result)
        
        # Fallback for older versions or unexpected return types
        if isinstance(result, str):
            return result.encode('cp1252', 'replace')
            
        return bytes(result)

    def generate_referral_letter(self, patient, medecin_source, specialite_cible, motif):
        """Generate a professional referral letter from GP to specialist."""
        from datetime import datetime
        
        pdf = FPDF()
        pdf.add_page()
        
        # Header
        pdf.set_font("Helvetica", "B", 18)
        pdf.set_text_color(26, 95, 122)
        pdf.cell(0, 15, "LETTRE D'ORIENTATION MEDICALE", 0, 1, "C")
        pdf.ln(10)
        
        # Date and reference
        pdf.set_font("Helvetica", "", 11)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 8, f"Date: {datetime.now().strftime('%d/%m/%Y')}", 0, 1, "R")
        pdf.cell(0, 8, f"Reference: ORI-{patient.matricule}-{datetime.now().strftime('%Y%m%d')}", 0, 1, "R")
        pdf.ln(10)
        
        # From section
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "DE:", 0, 1)
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 6, f"Dr. {self._safe_str(medecin_source.prenom)} {self._safe_str(medecin_source.nom)}", 0, 1)
        pdf.cell(0, 6, f"Specialite: {self._safe_str(medecin_source.specialite)}", 0, 1)
        pdf.cell(0, 6, f"Email: {self._safe_str(medecin_source.email)}", 0, 1)
        pdf.cell(0, 6, f"Tel: {self._safe_str(medecin_source.telephone)}", 0, 1)
        pdf.ln(8)
        
        # To section
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, f"A L'ATTENTION D'UN CONFRERE {self._safe_str(specialite_cible).upper()}:", 0, 1)
        pdf.ln(5)
        
        # Patient info
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "CONCERNANT LE PATIENT:", 0, 1)
        pdf.set_font("Helvetica", "", 11)
        pdf.cell(0, 6, f"Nom: {self._safe_str(patient.prenom)} {self._safe_str(patient.nom)}", 0, 1)
        pdf.cell(0, 6, f"Date de naissance: {self._safe_str(patient.date_naissance)}", 0, 1)
        pdf.cell(0, 6, f"Matricule: {self._safe_str(patient.matricule)}", 0, 1)
        pdf.cell(0, 6, f"Telephone: {self._safe_str(patient.telephone)}", 0, 1)
        pdf.ln(10)
        
        # Reason for referral
        pdf.set_font("Helvetica", "B", 12)
        pdf.cell(0, 8, "MOTIF DE L'ORIENTATION:", 0, 1)
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 6, self._safe_str(motif))
        pdf.ln(15)
        
        # Closing
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 6, "Je vous serais reconnaissant de bien vouloir examiner ce patient et me tenir informe de votre diagnostic et de votre prise en charge.")
        pdf.ln(10)
        
        pdf.cell(0, 6, "Avec mes salutations confraternelles,", 0, 1)
        pdf.ln(10)
        
        pdf.set_font("Helvetica", "B", 11)
        pdf.cell(0, 6, f"Dr. {self._safe_str(medecin_source.prenom)} {self._safe_str(medecin_source.nom)}", 0, 1)
        pdf.set_font("Helvetica", "", 10)
        pdf.cell(0, 6, f"{self._safe_str(medecin_source.specialite)}", 0, 1)
        
        # Output - PyFPDF 1.7.2 requires dest='S' to return content as string
        try:
            result = pdf.output(dest='S')
            print(f"DEBUG: Result type: {type(result)}, Length: {len(result) if result else 0}")
            
            # PyFPDF 1.7.2 returns a string, we need to convert to bytes
            if isinstance(result, str):
                # The string is already in latin-1/cp1252 encoding
                return result.encode('latin-1')
            if isinstance(result, (bytearray, bytes)):
                return bytes(result)
            return b""
        except Exception as e:
            print(f"ERROR in PDF generation: {e}")
            import traceback
            traceback.print_exc()
            return b""
