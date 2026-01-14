from app import create_app
from extensions import db
from DAO.adminDAO import AdminDAO
from Modeles.adminModele import Admin

app = create_app('development')

with app.app_context():
    print("--- Démarrage de la vérification Multi-Admin ---")
    
    dao = AdminDAO()
    
    # 1. Vérifier si l'admin par défaut a été créé (Bootstrap)
    # On simule un premier accès (normalement fait par la route connexionAdmin)
    # Mais ici on va juste vérifier s'il existe ou le créer pour le test
    default_admin = dao.get_by_username('admin')
    if default_admin:
        print(f"[OK] Admin par défaut trouvé: {default_admin.username}")
    else:
        print("[INFO] Admin par défaut non trouvé (Normal si connexionAdmin n'a pas été appelé).")

    # 2. Création d'un second admin
    test_user = "admin_test"
    test_email = "test@sante.sn"
    test_pass = "Admin123!"
    
    # Nettoyage préalable si existe
    existing = dao.get_by_username(test_user)
    if existing:
        dao.delete(existing.id)
        print(f"[INFO] Admin de test précédent supprimé.")

    try:
        new_admin = Admin(username=test_user, email=test_email, mdp=test_pass)
        dao.create(new_admin)
        print(f"[OK] Nouvel admin '{test_user}' créé avec succès.")
    except Exception as e:
        print(f"[ERREUR] Création échouée: {e}")

    # 3. Vérification de l'authentification
    auth_admin = dao.authenticate(test_user, test_pass)
    if auth_admin:
        print(f"[OK] Authentification réussie pour '{test_user}'.")
    else:
        print(f"[ERREUR] Authentification échouée pour '{test_user}'.")

    # 4. Vérification de l'unicité (tentative de doublon)
    try:
        dup_admin = Admin(username=test_user, email="autre@sante.sn", mdp="Admin123!")
        dao.create(dup_admin)
        print(f"[ERREUR] Le doublon de username n'a pas été bloqué !")
    except Exception as e:
        print(f"[OK] Le doublon de username a été bloqué correctement.")
        db.session.rollback() # Important après une exception SQL

    # Nettoyage
    created_admin = dao.get_by_username(test_user)
    if created_admin:
        dao.delete(created_admin.id)
        print(f"[INFO] Admin de test supprimé pour laisser la base propre.")

    print("--- Fin de la vérification ---")
