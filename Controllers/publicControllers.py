from flask import Blueprint, request, redirect, url_for, flash, render_template
from Modeles.rendezvous import RendezVous
from DAO.rendezvousDAO import RendezVousDAO
from DAO.medecinDAO import MedecinDAO
from datetime import datetime

public_bp = Blueprint('public', __name__)

@public_bp.route("/reserver", methods=["POST"])
def reserver():
    try:
        nom = request.form.get("nom")
        tel = request.form.get("tel")
        medecin_id = request.form.get("medecin_id")
        date_str = request.form.get("date")
        heure_str = request.form.get("heure")
        motif = request.form.get("motif")
        
        date_heure = datetime.strptime(f"{date_str} {heure_str}", "%Y-%m-%d %H:%M")
        
        rv = RendezVous(
            medecin_id=medecin_id,
            date_heure=date_heure,
            motif=motif,
            nom_invite=nom,
            tel_invite=tel,
            statut="En attente"
        )
        
        rv_dao = RendezVousDAO()
        rv_dao.create(rv)
        
        flash("Votre demande de rendez-vous a été envoyée. Un secrétaire vous contactera pour confirmer.", "success")
    except Exception as e:
        flash(f"Erreur lors de la réservation : {str(e)}", "error")
        
    return redirect(url_for("index"))
