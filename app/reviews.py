from flask import render_template, request, redirect, url_for, flash, Blueprint
from flask_login import login_required, current_user
from models import db, Book, Review
from utils import sanitize_html

reviews_bp = Blueprint('reviews', __name__)


@reviews_bp.route('/review/create/<int:book_id>', methods=['GET', 'POST'])
@login_required
def create(book_id):
    book = Book.query.get_or_404(book_id)

    # Проверяем, не писал ли пользователь уже рецензию
    existing = Review.query.filter_by(book_id=book.id, user_id=current_user.id).first()
    if existing:
        flash('Вы уже оставляли рецензию на эту книгу', 'warning')
        return redirect(url_for('books.view', book_id=book.id))

    if request.method == 'POST':
        rating = request.form.get('rating', type=int)
        text = request.form.get('text', '').strip()

        errors = {}

        if rating is None or rating < 0 or rating > 5:
            errors['rating'] = 'Укажите корректную оценку'
        if not text or len(text) < 5:
            errors['text'] = 'Текст рецензии должен содержать не менее 5 символов'

        if errors:
            return render_template('review_form.html',
                                   book=book,
                                   errors=errors,
                                   form_data=request.form), 400

        # Сохраняем рецензию
        review = Review(
            book_id=book.id,
            user_id=current_user.id,
            rating=rating,
            text=sanitize_html(text)
        )
        db.session.add(review)
        db.session.commit()

        flash('Рецензия успешно добавлена', 'success')
        return redirect(url_for('books.view', book_id=book.id))

    return render_template('review_form.html',
                           book=book,
                           errors={},
                           form_data={})
