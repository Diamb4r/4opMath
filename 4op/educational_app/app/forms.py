from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional

class RegistrationForm(FlaskForm):
    username = StringField('Identifiant', validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Mot de passe', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirmation', validators=[DataRequired(), EqualTo('password')])
    role = SelectField('Role', choices=[('Student', 'Eleve'), ('Teacher', 'Professeur')], validators=[DataRequired()])
    submit = SubmitField('Creer le compte')

class LoginForm(FlaskForm):
    username = StringField('Identifiant', validators=[DataRequired()])
    password = PasswordField('Mot de passe', validators=[DataRequired()])
    submit = SubmitField('Se connecter')

class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Mot de passe actuel', validators=[DataRequired()])
    new_password = PasswordField('Nouveau mot de passe', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirmation', validators=[DataRequired(), EqualTo('new_password')])
    submit = SubmitField('Changer le mot de passe')

class CourseForm(FlaskForm):
    title = StringField('Titre', validators=[DataRequired(), Length(min=3, max=128)])
    description = TextAreaField('Description')
    submit = SubmitField('Enregistrer le cours')

class LessonForm(FlaskForm):
    title = StringField('Titre', validators=[DataRequired(), Length(min=3, max=128)])
    content = TextAreaField('Contenu')
    submit = SubmitField('Enregistrer la lecon')

class DeleteForm(FlaskForm):
    submit = SubmitField('Supprimer')

class UserRoleForm(FlaskForm):
    role = SelectField('Role', choices=[('Student', 'Eleve'), ('Teacher', 'Professeur'), ('Admin', 'Administrateur')], validators=[DataRequired()])
    submit = SubmitField('Mettre a jour')

class TeacherUserForm(FlaskForm):
    username = StringField('Identifiant', validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Mot de passe temporaire', validators=[DataRequired(), Length(min=6)])
    role = SelectField('Role', choices=[('Teacher', 'Professeur'), ('Admin', 'Administrateur')], validators=[DataRequired()])
    submit = SubmitField('Creer le compte')

class QuizEditorForm(FlaskForm):
    q1_question = StringField('Question 1', validators=[Optional(), Length(max=500)])
    q1_choices = StringField('Choix 1, separes par des points-virgules', validators=[Optional(), Length(max=800)])
    q1_answer = StringField('Bonne reponse 1', validators=[Optional(), Length(max=200)])
    q2_question = StringField('Question 2', validators=[Optional(), Length(max=500)])
    q2_choices = StringField('Choix 2, separes par des points-virgules', validators=[Optional(), Length(max=800)])
    q2_answer = StringField('Bonne reponse 2', validators=[Optional(), Length(max=200)])
    q3_question = StringField('Question 3', validators=[Optional(), Length(max=500)])
    q3_choices = StringField('Choix 3, separes par des points-virgules', validators=[Optional(), Length(max=800)])
    q3_answer = StringField('Bonne reponse 3', validators=[Optional(), Length(max=200)])
    q4_question = StringField('Question 4', validators=[Optional(), Length(max=500)])
    q4_choices = StringField('Choix 4, separes par des points-virgules', validators=[Optional(), Length(max=800)])
    q4_answer = StringField('Bonne reponse 4', validators=[Optional(), Length(max=200)])
    q5_question = StringField('Question 5', validators=[Optional(), Length(max=500)])
    q5_choices = StringField('Choix 5, separes par des points-virgules', validators=[Optional(), Length(max=800)])
    q5_answer = StringField('Bonne reponse 5', validators=[Optional(), Length(max=200)])
    submit = SubmitField('Enregistrer le quiz')
