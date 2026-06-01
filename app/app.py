from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_required, current_user
from models import db, User, Role
from auth import auth_bp
from books import books_bp
from reviews import reviews_bp


app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB

# Инициализация БД
db.init_app(app)

# Инициализация Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Для выполнения данного действия необходимо пройти процедуру аутентификации'
login_manager.login_message_category = 'warning'

# Регистрация blueprint'ов
app.register_blueprint(auth_bp)
app.register_blueprint(books_bp)
app.register_blueprint(reviews_bp)


@login_manager.user_loader
def load_user(user_id):
    from models import User
    return User.query.get(int(user_id))


# Автоматическое логирование посещений
@app.before_request
def log_visit():
    from flask import request
    from flask_login import current_user
    from models import VisitLog, db
    if request.endpoint not in ['static', 'auth.login', 'auth.logout']:
        try:
            log = VisitLog(
                path=request.path,
                user_id=current_user.id if current_user.is_authenticated else None
            )
            db.session.add(log)
            db.session.commit()
        except:
            db.session.rollback()


# Основные маршруты
@app.route('/')
def index():
    return redirect(url_for('books_list.html'))


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/users')
@login_required
def user_list():
    if current_user.role.name != 'admin':
        flash('Доступ только для администратора', 'danger')
        return redirect(url_for('index'))

    users = User.query.all()
    return render_template('user_list.html', users=users)


@app.route('/user/<int:user_id>/edit_role', methods=['GET', 'POST'])
@login_required
def edit_role(user_id):
    if current_user.role.name != 'admin':
        flash('Доступ только для администратора', 'danger')
        return redirect(url_for('index'))

    user = User.query.get_or_404(user_id)
    roles = Role.query.all()

    if request.method == 'POST':
        role_id = request.form.get('role_id')
        user.role_id = int(role_id) if role_id else None
        db.session.commit()
        flash(f'Роль пользователя {user.full_name} изменена', 'success')
        return redirect(url_for('user_list'))

    return render_template('edit_role.html', user=user, roles=roles)


@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


# Инициализация БД с начальными данными
def init_db():
    with app.app_context():
        db.create_all()

        from models import Role, Genre

        # Добавляем роли
        if Role.query.first() is None:
            roles = [
                Role(name='admin', description='Полный доступ: создание, редактирование, удаление книг'),
                Role(name='moderator', description='Может редактировать книги и модерировать рецензии'),
                Role(name='user', description='Может оставлять рецензии'),
                Role(name='guest', description='Только просмотр'),
            ]
            db.session.add_all(roles)

            # Создаём тестового администратора
            from werkzeug.security import generate_password_hash
            admin = User(
                login='admin',
                password_hash=generate_password_hash('admin123'),
                last_name='Колесникова',
                first_name='Ирина',
                patronymic='Владимировна',
                role_id=1  # admin
            )
            db.session.add(admin)
            db.session.commit()

        # Добавляем начальные жанры
        if Genre.query.first() is None:
            genres = [
                'Фентази', 'Детектив', 'Повседневность',
                'Научная литература', 'Приключения', 'Триллер',
                'Исторический', 'Фантастика', 'Комедия'
            ]
            for genre_name in genres:
                db.session.add(Genre(name=genre_name))
            db.session.commit()


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        init_db()
    app.run(debug=True)