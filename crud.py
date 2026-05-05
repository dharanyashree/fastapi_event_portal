import models

def create_user(db, username, password):
    user = models.User(username=username, password=password)
    db.add(user)
    db.commit()

def get_user(db, username):
    return db.query(models.User).filter(models.User.username == username).first()

def get_events(db):
    return db.query(models.Event).all()

def create_event(db, title, description, date):
    event = models.Event(title=title, description=description, date=date)
    db.add(event)
    db.commit()