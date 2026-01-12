from datetime import datetime

def format_date(date_string, format_from='%Y-%m-%d', format_to='%d/%m/%Y'):
    """Formate une date d'un format à un autre"""
    if not date_string:
        return ""
    try:
        date_obj = datetime.strptime(str(date_string), format_from)
        return date_obj.strftime(format_to)
    except:
        return date_string

def format_datetime(datetime_string, format_from='%Y-%m-%d %H:%M:%S', format_to='%d/%m/%Y %H:%M'):
    """Formate une date/heure d'un format à un autre"""
    if not datetime_string:
        return ""
    try:
        datetime_obj = datetime.strptime(str(datetime_string), format_from)
        return datetime_obj.strftime(format_to)
    except:
        return datetime_string

def calculer_age(date_naissance):
    """Calcule l'âge à partir de la date de naissance"""
    if not date_naissance:
        return None
    try:
        if isinstance(date_naissance, str):
            date_naissance = datetime.strptime(date_naissance, '%Y-%m-%d')
        
        today = datetime.now()
        age = today.year - date_naissance.year - ((today.month, today.day) < (date_naissance.month, date_naissance.day))
        return age
    except:
        return None