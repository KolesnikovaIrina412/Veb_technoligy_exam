from flask import render_template, request, redirect, url_for, flash, Blueprint
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User
from utils import validate_password

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('books.index'))

    if request.method == 'POST':
        login = request.form.get('username')
        password = request.form.get('password')
        remember = request.form.get('remember_me') == 'on'

        user = User.query.filter_by(login=login).first()

        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f'Добро пожаловать, {user.full_name}!', 'success')
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('books.index'))
        else:
            flash('Невозможно аутентифицироваться с указанными логином и паролем', 'danger')

    return render_template('login.html', title='Вход')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        login = request.form.get('login')
        password = request.form.get('password')
        confirm = request.form.get('confirm_password')
        last_name = request.form.get('last_name')
        first_name = request.form.get('first_name')
        patronymic = request.form.get('patronymic')

        errors = {}

        # Проверка логина
        if not login or len(login) < 5:
            errors['login'] = 'Логин должен быть не менее 5 символов'
        elif User.query.filter_by(login=login).first():
            errors['login'] = 'Пользователь с таким логином уже существует'

        # Проверка пароля
        valid, msg = validate_password(password)
        if not valid:
            errors['password'] = msg
        elif password != confirm:
            errors['confirm'] = 'Пароли не совпадают'

        if not first_name:
            errors['first_name'] = 'Имя обязательно'

        if not errors:
            from werkzeug.security import generate_password_hash
            user = User(
                login=login,
                password_hash=generate_password_hash(password),
                last_name=last_name,
                first_name=first_name,
                patronymic=patronymic,
                role_id=None
            )
            db.session.add(user)
            db.session.commit()
            flash('Регистрация успешна! Администратор активирует ваш аккаунт', 'success')
            return redirect(url_for('auth.login'))

        return render_template('register.html', errors=errors, form_data=request.form)

    return render_template('register.html', errors={}, form_data={})


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Вы вышли из системы.', 'info')
    return redirect(url_for('books.index'))
