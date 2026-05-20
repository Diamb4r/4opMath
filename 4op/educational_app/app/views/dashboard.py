import os
import json

from flask import Blueprint, render_template, redirect, url_for, flash, abort, request
from flask_login import login_required, current_user
from markdown import markdown
from app.models import Course, Lesson, QuizAttempt, User, db
from app.forms import CourseForm, DeleteForm, LessonForm, TeacherUserForm, UserRoleForm
from app.views.pedago import CONTENT_ROOT, display_title

dash_bp = Blueprint('dashboard', __name__)

def is_teacher_or_admin():
    return current_user.is_authenticated and (current_user.is_teacher() or current_user.is_admin())

def is_admin():
    return current_user.is_authenticated and current_user.is_admin()

def require_admin():
    if not is_admin():
        abort(403)

def quiz_edit_links():
    links = []
    for module in sorted(os.listdir(CONTENT_ROOT)):
        module_path = os.path.join(CONTENT_ROOT, module)
        if not os.path.isdir(module_path):
            continue
        for chapitre in sorted(os.listdir(module_path)):
            chapitre_path = os.path.join(module_path, chapitre)
            if os.path.isdir(chapitre_path):
                links.append({
                    'module': module,
                    'chapitre': chapitre,
                    'module_title': display_title(module),
                    'chapitre_title': display_title(chapitre),
                })
    return links

def grouped_progress(user_id):
    attempts = QuizAttempt.query.filter_by(user_id=user_id).order_by(QuizAttempt.created_at.desc()).all()
    chapters = {}
    for attempt in attempts:
        key = (attempt.module, attempt.chapitre)
        best = chapters.get(key)
        percent = round((attempt.score / attempt.total) * 100) if attempt.total else 0
        if best is None or percent > best['percent']:
            chapters[key] = {
                'module': attempt.module,
                'chapitre': attempt.chapitre,
                'score': attempt.score,
                'total': attempt.total,
                'percent': percent,
                'completed': percent >= 80,
            }
    modules = {}
    for item in chapters.values():
        modules.setdefault(item['module'], []).append(item)
    return modules, attempts[:20]

def payload_to_quiz(payload):
    quiz = []
    data = json.loads(payload or '[]')
    if not isinstance(data, list):
        raise ValueError('Le quiz doit etre une liste de questions.')
    for index, item in enumerate(data, start=1):
        question = (item.get('question') or '').strip()
        choices = [str(choice).strip() for choice in item.get('choix', []) if str(choice).strip()]
        answer = (item.get('reponse') or '').strip()
        if not question and not choices and not answer:
            continue
        if not question or len(choices) < 2 or not answer:
            raise ValueError(f'La question {index} doit avoir un enonce, au moins 2 choix et une bonne reponse.')
        if answer not in choices:
            raise ValueError(f'La bonne reponse de la question {index} doit faire partie des choix.')
        quiz.append({'question': question, 'choix': choices, 'reponse': answer})
    if not quiz:
        raise ValueError('Le quiz doit contenir au moins une question.')
    return quiz

@dash_bp.route('/courses')
@login_required
def course_list():
    courses = Course.query.all()
    return render_template('course_list.html', courses=courses)

@dash_bp.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@dash_bp.route('/progress')
@login_required
def progress():
    modules, recent_attempts = grouped_progress(current_user.id)
    return render_template('progress.html', modules=modules, recent_attempts=recent_attempts)

@dash_bp.route('/admin/users')
@login_required
def admin_users():
    require_admin()
    users = User.query.order_by(User.role, User.username).all()
    role_form = UserRoleForm()
    teacher_form = TeacherUserForm()
    delete_form = DeleteForm()
    return render_template(
        'admin_users.html',
        users=users,
        role_form=role_form,
        teacher_form=teacher_form,
        delete_form=delete_form,
    )

@dash_bp.route('/admin/users/create', methods=['POST'])
@login_required
def admin_create_user():
    require_admin()
    form = TeacherUserForm()
    if form.validate_on_submit():
        if User.query.filter_by(username=form.username.data).first():
            flash('Identifiant deja utilise.', 'danger')
        elif User.query.filter_by(email=form.email.data).first():
            flash('Email deja utilise.', 'danger')
        else:
            user = User(username=form.username.data, email=form.email.data, role=form.role.data)
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.commit()
            flash('Compte cree.', 'success')
    else:
        flash('Formulaire invalide.', 'danger')
    return redirect(url_for('dashboard.admin_users'))

@dash_bp.route('/admin/users/<int:user_id>/role', methods=['POST'])
@login_required
def admin_update_user_role(user_id):
    require_admin()
    user = User.query.get_or_404(user_id)
    form = UserRoleForm()
    if form.validate_on_submit():
        user.role = form.role.data
        db.session.commit()
        flash('Role mis a jour.', 'success')
    return redirect(url_for('dashboard.admin_users'))

@dash_bp.route('/admin/users/<int:user_id>/delete', methods=['POST'])
@login_required
def admin_delete_user(user_id):
    require_admin()
    user = User.query.get_or_404(user_id)
    form = DeleteForm()
    if form.validate_on_submit():
        if user.id == current_user.id:
            flash('Tu ne peux pas supprimer ton propre compte.', 'danger')
        else:
            db.session.delete(user)
            db.session.commit()
            flash('Compte supprime.', 'success')
    return redirect(url_for('dashboard.admin_users'))

@dash_bp.route('/teacher')
@login_required
def teacher_home():
    if not is_teacher_or_admin():
        abort(403)
    stats = {
        'courses': Course.query.count(),
        'lessons': Lesson.query.count(),
        'students': User.query.filter_by(role='Student').count(),
        'attempts': QuizAttempt.query.count(),
    }
    recent_attempts = QuizAttempt.query.order_by(QuizAttempt.created_at.desc()).limit(10).all()
    return render_template(
        'teacher_dashboard.html',
        stats=stats,
        recent_attempts=recent_attempts,
        quiz_edit_links=quiz_edit_links(),
        delete_form=DeleteForm(),
    )

@dash_bp.route('/teacher/math/<module>/<chapitre>/quiz', methods=['GET', 'POST'])
@login_required
def edit_math_quiz(module, chapitre):
    if not is_teacher_or_admin():
        abort(403)
    chapitre_path = os.path.join(CONTENT_ROOT, module, chapitre)
    if not os.path.isdir(chapitre_path):
        abort(404)
    quiz_path = os.path.join(chapitre_path, 'quiz.json')
    if os.path.exists(quiz_path):
        with open(quiz_path, encoding='utf-8') as f:
            quiz = json.load(f)
    else:
        quiz = []
    form = DeleteForm()
    if request.method == 'POST':
        try:
            data = payload_to_quiz(request.form.get('quiz_payload', '[]'))
            with open(quiz_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            flash('Quiz enregistre.', 'success')
            return redirect(url_for('dashboard.teacher_home'))
        except json.JSONDecodeError:
            flash('Quiz invalide : donnees illisibles.', 'danger')
        except PermissionError:
            flash("Impossible d'ecrire le fichier quiz. Verifie les droits OneDrive du dossier.", 'danger')
        except ValueError as exc:
            flash(f'Quiz invalide : {exc}', 'danger')
    return render_template(
        'math_quiz_form.html',
        module=module,
        chapitre=chapitre,
        form=form,
        quiz=quiz,
    )

@dash_bp.route('/courses/import-math', methods=['POST'])
@login_required
def import_math_courses():
    if not is_teacher_or_admin():
        abort(403)
    created_courses = 0
    created_lessons = 0
    for module in sorted(os.listdir(CONTENT_ROOT)):
        module_path = os.path.join(CONTENT_ROOT, module)
        if not os.path.isdir(module_path):
            continue
        course = Course.query.filter_by(title=display_title(module)).first()
        if course is None:
            course = Course(
                title=display_title(module),
                description="Cours importe depuis les contenus de mathematiques.",
                owner_id=current_user.id,
            )
            db.session.add(course)
            db.session.flush()
            created_courses += 1
        for chapitre in sorted(os.listdir(module_path)):
            chapitre_path = os.path.join(module_path, chapitre)
            if not os.path.isdir(chapitre_path):
                continue
            title = display_title(chapitre)
            exists = Lesson.query.filter_by(course_id=course.id, title=title).first()
            if exists:
                continue
            content = ''
            cours_path = os.path.join(chapitre_path, 'cours.md')
            if os.path.exists(cours_path):
                with open(cours_path, encoding='utf-8') as f:
                    content = f.read()
            db.session.add(Lesson(title=title, content=content, course_id=course.id))
            created_lessons += 1
    db.session.commit()
    flash(f'Import termine : {created_courses} cours et {created_lessons} lecons ajoutes.', 'success')
    return redirect(url_for('dashboard.teacher_home'))

@dash_bp.route('/courses/create', methods=['GET', 'POST'])
@login_required
def create_course():
    if not is_teacher_or_admin():
        abort(403)
    form = CourseForm()
    if form.validate_on_submit():
        course = Course(title=form.title.data, description=form.description.data, owner_id=current_user.id)
        db.session.add(course)
        db.session.commit()
        flash('Course created!', 'success')
        return redirect(url_for('dashboard.course_list'))
    return render_template('course_form.html', form=form)

@dash_bp.route('/courses/<int:course_id>')
@login_required
def course_detail(course_id):
    course = Course.query.get_or_404(course_id)
    lessons = Lesson.query.filter_by(course_id=course.id).all()
    delete_form = DeleteForm()
    return render_template('course_detail.html', course=course, lessons=lessons, delete_form=delete_form)

@dash_bp.route('/courses/<int:course_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_course(course_id):
    if not is_teacher_or_admin():
        abort(403)
    course = Course.query.get_or_404(course_id)
    form = CourseForm(obj=course)
    if form.validate_on_submit():
        course.title = form.title.data
        course.description = form.description.data
        db.session.commit()
        flash('Course updated!', 'success')
        return redirect(url_for('dashboard.course_detail', course_id=course.id))
    return render_template('course_form.html', form=form, course=course)

@dash_bp.route('/courses/<int:course_id>/delete', methods=['POST'])
@login_required
def delete_course(course_id):
    if not is_teacher_or_admin():
        abort(403)
    course = Course.query.get_or_404(course_id)
    form = DeleteForm()
    if form.validate_on_submit():
        Lesson.query.filter_by(course_id=course.id).delete()
        db.session.delete(course)
        db.session.commit()
        flash('Cours supprime.', 'success')
    return redirect(url_for('dashboard.course_list'))

@dash_bp.route('/courses/<int:course_id>/lessons/create', methods=['GET', 'POST'])
@login_required
def create_lesson(course_id):
    if not is_teacher_or_admin():
        abort(403)
    course = Course.query.get_or_404(course_id)
    form = LessonForm()
    if form.validate_on_submit():
        lesson = Lesson(title=form.title.data, content=form.content.data, course_id=course.id)
        db.session.add(lesson)
        db.session.commit()
        flash('Lesson created!', 'success')
        return redirect(url_for('dashboard.course_detail', course_id=course.id))
    return render_template('lesson_form.html', form=form, course=course)

@dash_bp.route('/lessons/<int:lesson_id>')
@login_required
def lesson_detail(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    course = Course.query.get(lesson.course_id)
    lesson_html = markdown(lesson.content or '', extensions=['extra', 'tables', 'fenced_code', 'nl2br'])
    delete_form = DeleteForm()
    return render_template('lesson_detail.html', lesson=lesson, course=course, lesson_html=lesson_html, delete_form=delete_form)

@dash_bp.route('/lessons/<int:lesson_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_lesson(lesson_id):
    if not is_teacher_or_admin():
        abort(403)
    lesson = Lesson.query.get_or_404(lesson_id)
    form = LessonForm(obj=lesson)
    if form.validate_on_submit():
        lesson.title = form.title.data
        lesson.content = form.content.data
        db.session.commit()
        flash('Lesson updated!', 'success')
        return redirect(url_for('dashboard.lesson_detail', lesson_id=lesson.id))
    course = Course.query.get(lesson.course_id)
    return render_template('lesson_form.html', form=form, course=course, lesson=lesson) 

@dash_bp.route('/lessons/<int:lesson_id>/delete', methods=['POST'])
@login_required
def delete_lesson(lesson_id):
    if not is_teacher_or_admin():
        abort(403)
    lesson = Lesson.query.get_or_404(lesson_id)
    course_id = lesson.course_id
    form = DeleteForm()
    if form.validate_on_submit():
        db.session.delete(lesson)
        db.session.commit()
        flash('Lecon supprimee.', 'success')
    return redirect(url_for('dashboard.course_detail', course_id=course_id))
