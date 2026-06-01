import re
import hashlib
import bleach
import markdown
from flask import flash, redirect, url_for
from flask_login import current_user

ALLOWED_TAGS = ['p', 'strong', 'em', 'u', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
                'ul', 'ol', 'li', 'a', 'code', 'pre', 'blockquote', 'img']


def validate_login(login):
    if not login or len(login) < 5:
        return False, "Логин должен содержать не менее 5 символов"
    if not re.match(r'^[a-zA-Z0-9]+$', login):
        return False, "Логин может содержать только латинские буквы и цифры"
    return True, ""


def validate_password(password):
    if not password or len(password) < 8:
        return False, "Пароль должен содержать не менее 8 символов"
    if ' ' in password:
        return False, "Пароль не должен содержать пробелов"
    if not re.search(r'[A-ZА-Я]', password):
        return False, "Пароль должен содержать заглавную букву"
    if not re.search(r'[a-zа-я]', password):
        return False, "Пароль должен содержать строчную букву"
    if not re.search(r'[0-9]', password):
        return False, "Пароль должен содержать цифру"
    return True, ""


def sanitize_html(text):
    return bleach.clean(text, tags=ALLOWED_TAGS, strip=True)


def markdown_to_html(text):
    safe_text = sanitize_html(text)
    return markdown.markdown(safe_text, extensions=['fenced_code', 'tables'])


def compute_md5(file_data):
    return hashlib.md5(file_data).hexdigest()


def permission_required(action):
    def decorator(f):
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Для выполнения данного действия необходимо пройти процедуру аутентификации', 'warning')
                return redirect(url_for('auth.login'))
            if not current_user.has_permission(action):
                flash('У вас недостаточно прав для выполнения данного действия', 'danger')
                return redirect(url_for('books.index'))
            return f(*args, **kwargs)
        wrapper.__name__ = f.__name__
        return wrapper
    return decorator
