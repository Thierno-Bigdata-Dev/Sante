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


@medecin_bp.route('/api/dashboard_stats')
@medecin_required
def api_dashboard_stats():
    try:
        consultation_dao = ConsultationDAO()
        patient_dao = PatientDAO()
        rv_dao = RendezVousDAO()

        # Stats basics
        stats = {
            'total_patients': patient_dao.count_all(),
            'total_consultations': consultation_dao.count_all(),
            'todays_appointments': rv_dao.count_today_for_medecin(session.get('id_medecin')),
            'pending_requests': consultation_dao.count_pending()
        }

        # Daily Volume Analysis data (Full History)
        raw_stats = consultation_dao.get_daily_stats(num_days=None)
        
        day_labels = []
        appointments_by_day = []
        
        if not raw_stats:
            day_labels = [datetime.now().strftime('%a %d')]
            appointments_by_day = [0]
        else:
            for r in raw_stats:
                day_name = r[0] # Default
                try:
                    d = datetime.strptime(r[0], '%Y-%m-%d')
                    day_name = d.strftime('%a %d')
                except:
                    pass
                day_labels.append(day_name)
                appointments_by_day.append(r[1])
            
        stats['chart_labels'] = day_labels
        stats['chart_data'] = appointments_by_day

        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@medecin_bp.route('/dashboardMedecin')
@medecin_required
def dashboardMedecin():
    try:
        print("DEBUG: Accessing Dashboard Medecin")
        consultation_dao = ConsultationDAO()
        patient_dao = PatientDAO()
        rv_dao = RendezVousDAO()

        # Stats
        total_consultations = consultation_dao.count_all()
        total_patients = patient_dao.count_all()
        
        # Today's appointments for this doctor
        todays_appointments = rv_dao.count_today_for_medecin(session.get('id_medecin'))

        # Pending diagnostics
        pending_requests = consultation_dao.count_pending()
        
        # Get data for lists (keep limited query for recent)
        consultations = consultation_dao.get_all() # Optimization: Ideally rename get_all or use get_recent if list is long
        
        # ... (rest of the code for charts/lists)

        today = datetime.now().date()

        # Real-time Volume Analysis (Full History)
        raw_stats = consultation_dao.get_daily_stats(num_days=None)
        
        day_labels = []
        appointments_by_day = []
        
        # If no data, provide at least today
        if not raw_stats:
            day_labels = [datetime.now().strftime('%a %d')]
            appointments_by_day = [0]
        else:
            for r in raw_stats:
                # r[0] is 'YYYY-MM-DD'
                day_name = format_date(r[0], format_from='%Y-%m-%d', format_to='%a %d')
                if not day_name or day_name == r[0]:
                    try:
                        d = datetime.strptime(r[0], '%Y-%m-%d')
                        day_name = d.strftime('%a %d')
                    except:
                        day_name = r[0]
                
                day_labels.append(day_name)
                appointments_by_day.append(r[1])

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
            months=day_labels, # Kept variable name 'months' in template for compatibility, but passed days
            appointments_data=appointments_by_day,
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
    
    # Calculate limits for template
    now = datetime.now()
    max_date_str = now.strftime("%Y-%m-%dT%H:%M")
    min_date_str = (now - timedelta(days=365*120)).strftime("%Y-%m-%dT%H:%M")

    if request.method == 'POST':
        try:
            consultation_dao = ConsultationDAO()
            
            date_str = request.form.get('date')
            date_obj = None
            if date_str:
                try:
                    # Try parsing datetime-local format first
                    date_obj = datetime.strptime(date_str, "%Y-%m-%dT%H:%M")
                except ValueError:
                    try:
                        # Fallback to date only
                        date_obj = datetime.strptime(date_str, "%Y-%m-%d")
                    except ValueError:
                        flash("Format de date invalide.", "error")
                        return render_template('medecin/ajoutConsultation.html', patient=patient.to_dict() if patient else None, max_date=max_date_str, min_date=min_date_str)
            
            # Validation: No future dates, no ancient dates
            if date_obj:
                if date_obj > datetime.now():
                    flash("La date de consultation ne peut pas être dans le futur.", "error")
                    return render_template('medecin/ajoutConsultation.html', patient=patient.to_dict() if patient else None, max_date=max_date_str, min_date=min_date_str)
                
                # Arbitrary old limit (e.g., 5 years ago? or keep 120 years consistent?)
                # Expert Audit suggests harmonizing with 0-120 years rule generally, 
                # but for consultations, maybe 1-2 years ago is enough? 
                # Let's keep it consistent: 120 years max for historical data entry.
                if date_obj < (datetime.now() - timedelta(days=365*120)):
                    flash("Date trop ancienne (> 120 ans).", "error")
                    return render_template('medecin/ajoutConsultation.html', patient=patient.to_dict() if patient else None, max_date=max_date_str, min_date=min_date_str)

            p_id = request.form.get('patient_id')
            try:
                p_id = int(p_id)
            except (ValueError, TypeError):
                flash("ID Patient invalide. Veuillez saisir un nombre.", "error")
                return render_template('medecin/ajoutConsultation.html', patient=patient.to_dict() if patient else None, max_date=max_date_str, min_date=min_date_str)

            # Check if patient exists
            patient_dao = PatientDAO()
            existing_patient = patient_dao.get_by_id(p_id)
            if not existing_patient:
                flash(f"Patient avec l'ID {p_id} introuvable.", "error")
                return render_template('medecin/ajoutConsultation.html', patient=patient.to_dict() if patient else None, max_date=max_date_str, min_date=min_date_str)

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
    
    return render_template('medecin/ajoutConsultation.html', patient=patient.to_dict() if patient else None, max_date=max_date_str, min_date=min_date_str)


@medecin_bp.route('/modifier_consultation/<int:id>', methods=['GET', 'POST'])
@medecin_required
def modifier_consultation(id):
    try:
        consultation_dao = ConsultationDAO()
        consultation = consultation_dao.get_by_id(id)
        if not consultation:
            flash('Consultation non trouvée', 'error')
            return redirect(url_for('medecin.liste_consultations'))
        
        # Calculate limits for template
        now = datetime.now()
        max_date_str = now.strftime("%Y-%m-%dT%H:%M")
        min_date_str = (now - timedelta(days=365*120)).strftime("%Y-%m-%dT%H:%M")
        
        if request.method == 'POST':
            # Parse Date
            date_str = request.form.get('date')
            new_date = None
            if date_str:
                try:
                     new_date = datetime.strptime(date_str, "%Y-%m-%dT%H:%M")
                except ValueError:
                    # Fallback or ignore if invalid
                    pass
            
            if new_date:
                if new_date > datetime.now():
                    flash("La date de consultation ne peut pas être dans le futur.", "error")
                    date_value = consultation.date.strftime("%Y-%m-%dT%H:%M") if consultation.date else ""
                    return render_template('medecin/modifierConsultation.html', consultation=consultation.to_dict(), date_value=date_value, max_date=max_date_str, min_date=min_date_str)
                
                if new_date < (datetime.now() - timedelta(days=365*120)):
                    flash("Date trop ancienne (> 120 ans).", "error")
                    date_value = consultation.date.strftime("%Y-%m-%dT%H:%M") if consultation.date else ""
                    return render_template('medecin/modifierConsultation.html', consultation=consultation.to_dict(), date_value=date_value, max_date=max_date_str, min_date=min_date_str)
            
                consultation.date = new_date

            consultation.symptomes = request.form.get('symptomes')
            consultation.diagnostic = request.form.get('diagnostic')
            consultation.prescription = request.form.get('prescription')
            
            consultation_dao.update(consultation)
            flash('Consultation mise à jour avec succès!', 'success')
            return redirect(url_for('medecin.liste_consultations_patient', patient_id=consultation.patient_id))
        
        # Prepare date for input (YYYY-MM-DDTHH:MM)
        date_value = ""
        if consultation.date:
            date_value = consultation.date.strftime("%Y-%m-%dT%H:%M")

        return render_template('medecin/modifierConsultation.html', consultation=consultation.to_dict(), date_value=date_value, max_date=max_date_str, min_date=min_date_str)
    except Exception as e:
        flash(f'Erreur: {str(e)}', 'error')
        return redirect(url_for('medecin.liste_consultations'))
@medecin_bp.route('/liste_consultations')
@medecin_required
def liste_consultations():
    try:
        filter_status = request.args.get('filter')
        consultation_dao = ConsultationDAO()
        consultations = consultation_dao.get_all()
        
        # Apply Filter
        if filter_status == 'pending':
            consultations = [c for c in consultations if not c.diagnostic or c.diagnostic.strip() == '']

        consultations_dicts = []
        for consultation in consultations:
            c_dict = consultation.to_dict()
            if consultation.date:
                c_dict['date_fmt'] = format_datetime(consultation.date)
            consultations_dicts.append(c_dict)
        
        return render_template('medecin/listeConsultation.html', consultations=consultations_dicts, filter_status=filter_status)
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
        try:
            pdf_content = pdf_service.generate_patient_report(patient, consultations)
        except Exception as e:
            print(f"ERREUR CRITIQUE GENERATION PDF (Dossier): {str(e)}")
            import traceback
            traceback.print_exc()
            flash("Erreur interne lors de la création du PDF. Veuillez contacter le support.", "error")
            return redirect(url_for("medecin.liste_patients"))
        
        if not pdf_content or len(pdf_content) == 0:
            print("ERREUR: PDF généré vide (0 bytes).")
            flash("Erreur: Le document PDF généré est vide.", "error")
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
        print(f"ERREUR EXPORT PDF ROUTE: {str(e)}")
        flash(f"Erreur inattendue: {str(e)}", "error")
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
    def allowed_file(filename):
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

    try:
        if 'document' not in request.files:
            flash('Aucun fichier sélectionné', 'error')
            return redirect(request.referrer)
            
        file = request.files['document']
        if file.filename == '':
            flash('Aucun fichier sélectionné', 'error')
            return redirect(request.referrer)
            
        if file:
            if not allowed_file(file.filename):
                flash('Type de fichier non autorisé. Extensions acceptées: PDF, JPG, PNG.', 'error')
                return redirect(request.referrer)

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
        try:
            pdf_content = pdf_service.generate_referral_letter(patient, medecin, specialite_cible, motif)
        except Exception as e:
            print(f"ERREUR CRITIQUE GENERATION PDF (Orientation): {str(e)}")
            import traceback
            traceback.print_exc()
            flash("Erreur interne lors de la création de la lettre d'orientation.", "error")
            return redirect(request.referrer)
        
        if not pdf_content or len(pdf_content) == 0:
            print("ERREUR: PDF Orientation vide.")
            flash("Erreur: Le document PDF généré est vide.", "error")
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
        flash(f"Erreur inattendue: {str(e)}", "error")
        return redirect(request.referrer)

@medecin_bp.route("/modifier_profil", methods=["GET", "POST"])
@medecin_required
def modifier_profil():
    medecin_dao = MedecinDAO()
    medecin_id = session.get('id_medecin')
    medecin = medecin_dao.get_by_id(medecin_id)
    
    if not medecin:
        flash("Médecin introuvable.", 'error')
        return redirect(url_for('medecin.dashboardMedecin'))

    if request.method == "POST":
        try:
            from Services.auth_service import validate_email_format, validate_phone_format, validate_password_strength
            from DAO.secretaireDAO import SecretaireDAO
            from DAO.adminDAO import AdminDAO

            email = request.form.get("emailMedecin")
            
            # Validation Email Format
            is_valid_email, msg_email = validate_email_format(email)
            if not is_valid_email:
                flash(msg_email, 'error')
                return render_template("medecin/modifierProfil.html", medecin=medecin)

            # Verification Unicité (Si email a changé)
            if email != medecin.email:
                secretaire_dao_check = SecretaireDAO()
                if medecin_dao.get_by_email(email) or secretaire_dao_check.get_by_email(email) or email == current_app.config['ADMIN_EMAIL']:
                    flash("Cet email est déjà pris par un autre compte.", 'error')
                    return render_template("medecin/modifierProfil.html", medecin=medecin)

            # Validation Téléphone
            telephone = request.form.get("telMedecin")
            is_valid_phone, msg_phone = validate_phone_format(telephone)
            if not is_valid_phone:
                flash(msg_phone, 'error')
                return render_template("medecin/modifierProfil.html", medecin=medecin)

            # Mise à jour champs
            medecin.prenom = request.form.get("prenomMedecin")
            medecin.nom = request.form.get("nomMedecin")
            medecin.email = email
            medecin.telephone = telephone
            medecin.adresse = request.form.get("adresseMedecin")
            medecin.specialite = request.form.get("specialiteMedecin")

            # Password Check
            pwd = request.form.get("mdpMedecin")
            if pwd:
                is_valid_pwd, msg_pwd = validate_password_strength(pwd)
                if not is_valid_pwd:
                    flash(msg_pwd, 'error')
                    return render_template("medecin/modifierProfil.html", medecin=medecin)
                from werkzeug.security import generate_password_hash
                medecin.mdp = generate_password_hash(pwd)

            medecin_dao.update(medecin)
            
            # Mise à jour de la session si le nom a changé
            session['nom_medecin'] = f"{medecin.prenom} {medecin.nom}"
            session['medecin_connecte'] = medecin.email
            
            flash("Profil mis à jour avec succès.", 'success')
            return redirect(url_for('medecin.dashboardMedecin'))

        except Exception as e:
            flash(f"Erreur lors de la mise à jour : {str(e)}", 'error')
            
    return render_template("medecin/modifierProfil.html", medecin=medecin)
