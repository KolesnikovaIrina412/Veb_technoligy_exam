from app import app, db
from models import User, Role, Book, Genre, Cover, Review

with app.app_context():
    db.create_all()
    print("✅ Все таблицы созданы!")