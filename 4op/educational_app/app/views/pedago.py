import os
import json
from flask import Blueprint, render_template, abort, request, jsonify
from flask_login import current_user
from markdown import markdown
from sqlalchemy.exc import SQLAlchemyError
from app.extensions import csrf, db
from app.models import QuizAttempt

CONTENT_ROOT = os.path.join(os.path.dirname(__file__), '../content/mathematiques')

pedago_bp = Blueprint('pedago', __name__)

def display_title(value):
    return value.replace('_', ' ').capitalize()

def module_progress(module_id):
    if not current_user.is_authenticated:
        return None
    attempts = QuizAttempt.query.filter_by(user_id=current_user.id, module=module_id).all()
    if not attempts:
        return None
    total_score = sum(attempt.score for attempt in attempts)
    total_questions = sum(attempt.total for attempt in attempts)
    if total_questions == 0:
        return None
    return round((total_score / total_questions) * 100)

# Liste des modules
@pedago_bp.route('/mathematiques/')
def modules():
    modules = []
    for name in os.listdir(CONTENT_ROOT):
        path = os.path.join(CONTENT_ROOT, name)
        if os.path.isdir(path):
            chapters = [item for item in os.listdir(path) if os.path.isdir(os.path.join(path, item))]
            modules.append({
                'id': name,
                'titre': display_title(name),
                'chapters': len(chapters),
                'progress': module_progress(name),
            })
    return render_template('mathematiques/modules.html', modules=modules)

@pedago_bp.route('/jeux/')
def games():
    return render_template('games.html')

# Liste des chapitres d'un module
@pedago_bp.route('/mathematiques/<module>/')
def chapitres(module):
    module_path = os.path.join(CONTENT_ROOT, module)
    if not os.path.isdir(module_path):
        abort(404)
    chapitres = []
    for name in os.listdir(module_path):
        path = os.path.join(module_path, name)
        if os.path.isdir(path):
            chapitres.append({
                'id': name,
                'titre': display_title(name),
                'has_quiz': os.path.exists(os.path.join(path, 'quiz.json')),
            })
    return render_template('mathematiques/chapitres.html', module=module, chapitres=chapitres)

# Affichage du contenu d'un chapitre
@pedago_bp.route('/mathematiques/<module>/<chapitre>/')
def chapitre(module, chapitre):
    chapitre_path = os.path.join(CONTENT_ROOT, module, chapitre)
    if not os.path.isdir(chapitre_path):
        abort(404)
    # Lecture des fichiers
    cours_md = ''
    exemples = []
    formules = ''
    quiz = []
    try:
        with open(os.path.join(chapitre_path, 'cours.md'), encoding='utf-8') as f:
            cours_md = markdown(f.read(), extensions=['extra', 'tables', 'fenced_code', 'nl2br'])
    except Exception:
        pass
    try:
        with open(os.path.join(chapitre_path, 'exemples.json'), encoding='utf-8') as f:
            exemples = json.load(f)
    except Exception:
        pass
    try:
        with open(os.path.join(chapitre_path, 'formules.txt'), encoding='utf-8') as f:
            formules = f.read()
    except Exception:
        pass
    try:
        with open(os.path.join(chapitre_path, 'quiz.json'), encoding='utf-8') as f:
            quiz = json.load(f)
    except Exception:
        pass
    return render_template('mathematiques/chapitre.html', module=module, chapitre=chapitre, cours_md=cours_md, exemples=exemples, formules=formules, quiz=quiz)

@pedago_bp.route('/mathematiques/<module>/<chapitre>/quiz', methods=['POST'])
@csrf.exempt
def quiz_correction(module, chapitre):
    import os, json
    chapitre_path = os.path.join(CONTENT_ROOT, module, chapitre)
    if not os.path.isdir(chapitre_path):
        abort(404)
    try:
        with open(os.path.join(chapitre_path, 'quiz.json'), encoding='utf-8') as f:
            quiz = json.load(f)
    except Exception:
        quiz = []
    user_answers = []
    score = 0
    total = len(quiz)
    for i, q in enumerate(quiz):
        user_answer = request.form.get(f'q{i}') or (request.json and request.json.get(f'q{i}'))
        user_answers.append(user_answer)
        if user_answer == q['reponse']:
            score += 1
    if current_user.is_authenticated and total > 0:
        try:
            db.session.add(QuizAttempt(
                user_id=current_user.id,
                module=module,
                chapitre=chapitre,
                score=score,
                total=total,
            ))
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
    # Si AJAX, renvoyer JSON
    if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        feedback = "Bravo !" if score == total else ("Bon travail !" if score >= total // 2 else "Continue a t'entrainer !")
        return jsonify({
            'score': score,
            'total': total,
            'feedback': feedback,
            'correction': [
                {
                    'question': q['question'],
                    'user_answer': user_answers[i],
                    'good_answer': q['reponse'],
                    'is_good': user_answers[i] == q['reponse']
                } for i, q in enumerate(quiz)
            ]
        })
    # Sinon, fallback HTML
    return render_template('mathematiques/quiz_result.html', module=module, chapitre=chapitre, quiz=quiz, user_answers=user_answers, score=score, total=total) 
