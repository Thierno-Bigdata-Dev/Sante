from extensions import db
from Modeles.adminModele import Admin

class AdminDAO:
    def create(self, admin):
        db.session.add(admin)
        db.session.commit()
        return admin

    def get_by_username(self, username):
        return Admin.query.filter_by(username=username).first()

    def get_by_email(self, email):
        return Admin.query.filter_by(email=email).first()

    def get_all(self):
        return Admin.query.all()

    def authenticate(self, username, password):
        admin = self.get_by_username(username)
        if admin and admin.check_password(password):
            return admin
        return None
    
    def delete(self, admin_id):
        admin = Admin.query.get(admin_id)
        if admin:
            db.session.delete(admin)
            db.session.commit()
            return True
        return False
