from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from Modeles.medecinModele import Medecin
from Modeles.patients import Patient
from Modeles.consultations import Consultation
from DAO.medecinDAO import MedecinDAO
from DAO.patientDAO import PatientDAO
from DAO.consultationsDAO import ConsultationDAO
from DAO.rendezvousDAO import RendezVousDAO
from Services.auth_service import medecin_required
from Services.utils import format_date, format_datetime, calculer_age
from Services.pdf_service import PDFService
from datetime import datetime, timedelta
import calendar
from flask import Response, send_file, make_response, current_app, send_from_directory
import io
import os
from werkzeug.utils import secure_filename
from Modeles.document import Document
from DAO.documentDAO import DocumentDAO

medecin_bp = Blueprint('medecin', __name__, url_prefix='/medecin')

@medecin_bp.route("/planning")
@medecin_required
def planning():
    try:
        rv_dao = RendezVousDAO()
        # Doctors only see their own planning
        rendezvous = rv_dao.get_by_medecin(session.get('id_medecin'))
        return render_template("rendezvous/planning.html", rendezvous=rendezvous)
    except Exception as e:
        flash(f'Erreur chargement planning: {str(e)}', 'error')
        return redirect(url_for("medecin.dashboardMedecin"))

@medecin_bp.route("/connexionMedecin", methods=["GET", "POST"])
def connexionMedecin():
    error = None
    
    if request.method == "POST":
        email = request.form.get("emailConnexion")
        mdp = request.form.get("mdpConnexion")
        
        try:
            # Validation Email Format
            from Services.auth_service import validate_email_format
            is_valid, msg = validate_email_format(email)
            if not is_valid:
                flash(msg, 'error')
                return render_template("medecin/connexionMedecin.html", error=msg)

            medecin_dao = MedecinDAO()
            medecin = medecin_dao.authenticate(email, mdp)
            
            if medecin:
                session['role'] = 'medecin'
                session['medecin_connecte'] = medecin.email
                session['nom_medecin'] = f"{medecin.prenom} {medecin.nom}"
                session['id_medecin'] = medecin.id
                flash('Connexion réussie!', 'success')
                return redirect(url_for('medecin.dashboardMedecin'))
            else:
                error = "Email ou mot de passe incorrect"
                flash(error, 'error')
        except Exception as e:
            error = f"Erreur de connexion: {str(e)}"
            flash(error, 'error')
    
    return render_template("medecin/connexionMedecin.html", error=error)

@medecin_bp.route("/deconnexionMedecin")
def deconnexionMedecin():
    session.clear()
    flash('Vous avez été déconnecté.', 'info')
    return redirect(url_for('medecin.connexionMedecin'))

@medecin_bp.route("/accueilMedecin")
@medecin_required
def accueilMedecin():
    return render_template("medecin/accueilMedecin.html", 
                         nom_medecin=session.get('nom_medecin'),
                         email=session.get('medecin_connecte'))


@medecin_bp.route('/dashboardMedecin')
@medecin_required
def dashboardMedecin():
    try:
        print("DEBUG: Accessing Dashboard Medecin")
        consultation_dao = ConsultationDAO()
        patient_dao = PatientDAO()

        consultations = consultation_dao.get_all()
        patients = patient_dao.get_all()

        total_consultations = len(consultations)
        total_patients = len(patients)

        today = datetime.now().date()
        todays_appointments = sum(
            1 for c in consultations
            if c.date and c.date.date() == today
        )

        pending_requests = sum(
            1 for c in consultations
            if not c.diagnostic or c.diagnostic.strip() == ''
        )

        months = []
        appointments_by_month = []

        for i in range(6, -1, -1):
            target_date = datetime.now().date()
            # Approximation simple pour reculer de i mois
            # On recule de i * 30 jours et on se place au début du mois résultant
            # Mais une approche plus robuste est de manipuler mois/année
            
            m = datetime.now().month - i
            y = datetime.now().year
            while m <= 0:
                m += 12
                y -= 1
                
            month_name = calendar.month_abbr[m]
            months.append(month_name)

            month_count = sum(
                1 for c in consultations
                if c.date and c.date.year == y and c.date.month == m
            )
            appointments_by_month.append(month_count)

        # Recent consultations for the table
        recent_consultations = consultations[:5]
        
        # Today's detailed consultations
        todays_detailed = [c for c in consultations if c.date and c.date.date() == today]

        return render_template(
            'medecin/dashboardMedecin.html',
            total_patients=total_patients,
            total_consultations=total_consultations,
            todays_appointments=todays_appointments,
            pending_requests=pending_requests,
            months=months,
            appointments_data=appointments_by_month,
            recent_consultations=[c.to_dict() for c in recent_consultations],
            todays_consultations=[c.to_dict() for c in todays_detailed]
        )

    except Exception as e:
        import traceback
        print("Erreur Dashboard Medecin:")
        traceback.print_exc()
        return render_template(
            'medecin/dashboardMedecin.html',
            total_patients=0,
            total_consultations=0,
            todays_appointments=0,
            pending_requests=0,
            months=[],
            appointments_data=[]
        )


# ---------------- Ajouter une consultation ----------------
@medecin_bp.route('/ajouter_consultation', methods=['GET', 'POST'])
@medecin_required
def ajouter_consultation():
    patient_id = request.args.get('patient_id', '')
    patient = None
    
    if patient_id:
        try:
            patient_dao = PatientDAO()
            patient = patient_dao.get_by_id(patient_id)
            if not patient:
                flash('Patient non trouvé', 'error')
        except Exception as e:
            flash(f'Erreur: {str(e)}', 'error')
    
    if request.method == 'POST':
        try:
            consultation_dao = ConsultationDAO()
            
            date_str = request.form.get('date')
            date_obj = None
            if date_str:
                try:
                    date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                except ValueError:
                    flash("Format de date invalide. Utilisez AAAA-MM-JJ.", "error")
                    return render_template('medecin/ajoutConsultation.html', patient=patient.to_dict() if patient else None)
            
            p_id = request.form.get('patient_id')
            try:
                p_id = int(p_id)
            except (ValueError, TypeError):
                flash("ID Patient invalide. Veuillez saisir un nombre.", "error")
                return render_template('medecin/ajoutConsultation.html', patient=patient.to_dict() if patient else None)

            consultation = Consultation(
                patient_id=p_id,
                date=date_obj,
                symptomes=request.form.get('symptomes'),
                diagnostic=request.form.get('diagnostic'),
                prescription=request.form.get('prescription'),
                medecin_id=session.get('id_medecin')
            )
            
            consultation_dao.create(consultation)
            flash('Consultation ajoutée avec succès!', 'success')
            return redirect(url_for('medecin.liste_consultations_patient', patient_id=consultation.patient_id))
        
        except Exception as e:
            flash(f'Erreur: {str(e)}', 'error')
    
    return render_template('medecin/ajoutConsultation.html', patient=patient.to_dict() if patient else None)


@medecin_bp.route('/modifier_consultation/<int:id>', methods=['GET', 'POST'])
@medecin_required
def modifier_consultation(id):
    try:
        consultation_dao = ConsultationDAO()
        consultation = consultation_dao.get_by_id(id)
        if not consultation:
            flash('Consultation non trouvée', 'error')
            return redirect(url_for('medecin.liste_consultations'))
        
        if request.method == 'POST':
            consultation.symptomes = request.form.get('symptomes')
            consultation.diagnostic = request.form.get('diagnostic')
            consultation.prescription = request.form.get('prescription')
            
            consultation_dao.update(consultation)
            flash('Consultation mise à jour avec succès!', 'success')
            return redirect(url_for('medecin.liste_consultations_patient', patient_id=consultation.patient_id))
            
        return render_template('medecin/modifierConsultation.html', consultation=consultation.to_dict())
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return redirect(url_for('medecin.liste_consultations'))
@medecin_bp.route('/liste_consultations')
@medecin_required
def liste_consultations():
    try:
        consultation_dao = ConsultationDAO()
        consultations = consultation_dao.get_all()
        
        consultations_dicts = []
        for consultation in consultations:
            c_dict = consultation.to_dict()
            if consultation.date:
                c_dict['date_fmt'] = format_datetime(consultation.date)
            consultations_dicts.append(c_dict)
        
        return render_template('medecin/listeConsultation.html', consultations=consultations_dicts)
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return render_template('medecin/listeConsultation.html', consultations=[])


@medecin_bp.route('/consultations/patient/<int:patient_id>')
@medecin_required
def liste_consultations_patient(patient_id):
    try:
        from Services.audit_service import AuditService
        AuditService.log_view_dossier(patient_id)
        
        patient_dao = PatientDAO()
        consultation_dao = ConsultationDAO()
        
        patient = patient_dao.get_by_id(patient_id)
        if not patient:
            flash('Patient introuvable', 'error')
            return redirect(url_for('medecin.liste_patients'))
        
        consultations = consultation_dao.get_by_patient_id(patient_id)
        
        consultations_dicts = []
        for consultation in consultations:
            c_dict = consultation.to_dict()
            if consultation.date:
                c_dict['date_fmt'] = format_datetime(consultation.date)
            consultations_dicts.append(c_dict)
        
        document_dao = DocumentDAO()
        documents = document_dao.get_by_patient_id(patient_id)
        
        return render_template(
            'medecin/ficheConsultationPatient.html',
            patient=patient.to_dict(),
            consultations=consultations_dicts,
            documents=documents
        )
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return redirect(url_for('medecin.liste_patients'))

@medecin_bp.route("/exporter_pdf/<int:patient_id>")
@medecin_required
def exporter_pdf(patient_id):
    try:
        from Services.audit_service import AuditService
        AuditService.log_export_pdf(patient_id)
        
        patient_dao = PatientDAO()
        consultation_dao = ConsultationDAO()
        
        patient = patient_dao.get_by_id(patient_id)
        if not patient:
            flash("Patient introuvable", "error")
            return redirect(url_for("medecin.liste_patients"))
            
        consultations = consultation_dao.get_by_patient_id(patient_id)
        
        pdf_service = PDFService()
        pdf_content = pdf_service.generate_patient_report(patient, consultations)
        
        if not pdf_content or len(pdf_content) == 0:
            flash("Erreur: Le PDF généré est vide.", "error")
            return redirect(url_for("medecin.liste_patients"))

        print(f"DEBUG: Controller sending PDF ({len(pdf_content)} bytes)")
        
        # Sanitize filename for headers
        import re
        safe_filename = f"dossier_{patient.nom}_{patient.prenom}.pdf"
        safe_filename = re.sub(r'[^\x00-\x7f]', r'', safe_filename).replace(' ', '_')
        
        # Use make_response for more direct control/debugging
        response = make_response(pdf_content)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename="{safe_filename}"'
        response.headers['Content-Length'] = str(len(pdf_content))
        return response
    except Exception as e:
        flash(f"Erreur PDF: {str(e)}", "error")
        return redirect(url_for("medecin.liste_patients"))

@medecin_bp.route("/imprimer_dossier/<int:patient_id>")
@medecin_required
def imprimer_dossier(patient_id):
    try:
        patient_dao = PatientDAO()
        consultation_dao = ConsultationDAO()
        
        patient = patient_dao.get_by_id(patient_id)
        if not patient:
            flash("Patient introuvable", "error")
            return redirect(url_for("medecin.liste_patients"))
            
        consultations = consultation_dao.get_by_patient_id(patient_id)
        
        return render_template(
            'medecin/fichePatientPrint.html',
            patient=patient,
            consultations=consultations,
            date_actuelle=datetime.now().strftime('%d/%m/%Y %H:%M')
        )
    except Exception as e:
        flash(f"Erreur d'impression: {str(e)}", "error")
        return redirect(url_for("medecin.liste_patients"))

@medecin_bp.route('/api/search_patients')
@medecin_required
def api_search_patients():
    query = request.args.get('q', '')
    patient_dao = PatientDAO()
    patients = patient_dao.search(query)
    return jsonify([p.to_dict() for p in patients])

@medecin_bp.route("/listePatients")
@medecin_required
def liste_patients():
    try:
        page = request.args.get('page', 1, type=int)
        search_query = request.args.get('q', '')
        patient_dao = PatientDAO()
        pagination = None
        
        if search_query:
            patients = patient_dao.search(search_query)
        else:
            pagination = patient_dao.get_all_paginated(page=page, per_page=10)
            patients = pagination.items
            
        return render_template("listePatient.html", patients=patients, role="medecin", query=search_query, pagination=pagination)
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return render_template("listePatient.html", patients=[], role="medecin", query='')

@medecin_bp.route("/importer_document", methods=['POST'])
@medecin_required
def importer_document():
    try:
        if 'document' not in request.files:
            flash('Aucun fichier sélectionné', 'error')
            return redirect(request.referrer)
            
        file = request.files['document']
        if file.filename == '':
            flash('Aucun fichier sélectionné', 'error')
            return redirect(request.referrer)
            
        if file:
            patient_id = request.form.get('patient_id')
            titre = request.form.get('titre')
            type_doc = request.form.get('type_document')
            
            filename = secure_filename(f"{datetime.now().strftime('%Y%m%d_%H%M%S')}_{file.filename}")
            filepath = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            
            file.save(filepath)
            
            doc = Document(
                titre=titre,
                filename=filename,
                filepath=filepath,
                patient_id=patient_id,
                type_document=type_doc
            )
            
            document_dao = DocumentDAO()
            document_dao.create(doc)
            
            flash('Document importé avec succès', 'success')
            return redirect(request.referrer)
            
    except Exception as e:
        flash(f"Erreur d'importation: {str(e)}", 'error')
        return redirect(request.referrer)

@medecin_bp.route('/documents/<filename>')
@medecin_required
def voir_document(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename)

@medecin_bp.route('/generer_orientation/<int:patient_id>', methods=['POST'])
@medecin_required
def generer_orientation(patient_id):
    try:
        patient_dao = PatientDAO()
        medecin_dao = MedecinDAO()
        
        patient = patient_dao.get_by_id(patient_id)
        if not patient:
            flash("Patient introuvable", "error")
            return redirect(url_for("medecin.liste_patients"))
        
        medecin = medecin_dao.get_by_id(session.get('id_medecin'))
        if not medecin:
            flash("Médecin introuvable", "error")
            return redirect(url_for("medecin.liste_patients"))
        
        specialite_cible = request.form.get('specialite_cible')
        motif = request.form.get('motif_orientation')
        
        if not specialite_cible or not motif:
            flash("Veuillez remplir tous les champs", "error")
            return redirect(request.referrer)
        
        pdf_service = PDFService()
        pdf_content = pdf_service.generate_referral_letter(patient, medecin, specialite_cible, motif)
        
        print(f"PDF Content Type: {type(pdf_content)}")
        print(f"PDF Content Length: {len(pdf_content) if pdf_content else 0}")
        
        if not pdf_content or len(pdf_content) == 0:
            flash("Erreur: Le PDF généré est vide.", "error")
            return redirect(request.referrer)
        
        import re
        safe_filename = f"orientation_{patient.nom}_{patient.prenom}_{specialite_cible}.pdf"
        safe_filename = re.sub(r'[^\x00-\x7f]', r'', safe_filename).replace(' ', '_')
        
        response = make_response(pdf_content)
        response.headers['Content-Type'] = 'application/pdf'
        response.headers['Content-Disposition'] = f'attachment; filename="{safe_filename}"'
        response.headers['Content-Length'] = str(len(pdf_content))
        return response
    except Exception as e:
        print(f"ERREUR ORIENTATION: {str(e)}")
        import traceback
        traceback.print_exc()
        flash(f"Erreur: {str(e)}", "error")
        return redirect(request.referrer)
