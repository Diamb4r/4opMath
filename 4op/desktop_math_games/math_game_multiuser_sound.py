# Copie complète du jeu multi-profils avec intégration des sons
import tkinter as tk
from tkinter import messagebox, ttk, simpledialog, filedialog
import random
import time
import json
import os
import csv
import threading
try:
    from fpdf import FPDF
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False
from playsound import playsound
import sys
import winsound
import pygame  # pip install pygame

def stop_sound():
    try:
        import winsound
        winsound.PlaySound(None, winsound.SND_PURGE)
    except Exception:
        pass  # SND_PURGE only works on Windows, ignore elsewhere

# Modifie play_sound pour sons forts si disponibles
SOUND_FILES = {
    'title': 'title.wav',
    'success': 'success.wav',
    'error': 'error_loud.wav' if os.path.exists('error_loud.wav') else 'error.wav',
    'achievement': 'achievement.wav',
    'alert': 'alert.wav',
    'click': 'click_loud.wav' if os.path.exists('click_loud.wav') else 'click.wav',
}

def play_sound(name):
    file = SOUND_FILES.get(name)
    print(f"play_sound called: {name} -> {file}")
    if file and os.path.exists(file):
        threading.Thread(target=lambda: playsound(file, block=False)).start()

def play_title_loop():
    if os.path.exists('title.wav'):
        pygame.mixer.music.load('title.wav')
        pygame.mixer.music.play(-1)  # -1 = boucle infinie

def stop_title_loop():
    pygame.mixer.music.stop()

class MathGameMultiUserSound:
    def __init__(self, root):
        pygame.mixer.init()
        self.root = root
        self.root.title("Jeu d'apprentissage des maths (Multi-profils)")
        self.root.geometry("700x750")
        self.root.configure(bg='#f0f0f0')
        self.users_file = 'math_game_users.json'
        self.current_user = None
        self.users_data = self.load_users_data()
        self.select_user()

    def select_user(self):
        play_title_loop()
        users = list(self.users_data.keys())
        def set_user(user):
            stop_title_loop()
            self.current_user = user
            self.stats = self.users_data[user]
            self.init_game_vars()
            self.create_main_ui()
            self.generate_question()
            self.update_achievements()
            self.update_challenge_display()
            select_win.destroy()
        select_win = tk.Toplevel(self.root)
        select_win.title("Sélection du profil")
        select_win.geometry("350x250")
        tk.Label(select_win, text="Choisissez un profil :", font=('Arial', 12, 'bold')).pack(pady=10)
        for user in users:
            tk.Button(select_win, text=user, font=('Arial', 11), width=20, command=lambda u=user: set_user(u)).pack(pady=2)
        tk.Button(select_win, text="Créer un nouveau profil", font=('Arial', 11, 'bold'), fg='#2980b9', command=lambda: [play_sound('click'), self.create_new_user(select_win)]).pack(pady=10)
        select_win.transient(self.root)
        select_win.grab_set()
        self.root.wait_window(select_win)

    def create_new_user(self, win):
        play_sound('click')
        name = simpledialog.askstring("Nouveau profil", "Entrez le nom du nouvel utilisateur :", parent=win)
        if name and name not in self.users_data:
            self.users_data[name] = self.default_stats()
            self.save_users_data()
            win.destroy()
            self.select_user()
        elif name:
            messagebox.showerror("Erreur", "Ce nom existe déjà.")

    def default_stats(self):
        return {
            'score': 0,
            'total_questions': 0,
            'current_answer': 0,
            'operation': "+",
            'difficulty': "Facile",
            'streak': 0,
            'best_streak': 0,
            'total_correct': 0,
            'achievements': [],
            'operation_stats': {"+": {"correct": 0, "total": 0, "time": []}, "-": {"correct": 0, "total": 0, "time": []}, "×": {"correct": 0, "total": 0, "time": []}, "÷": {"correct": 0, "total": 0, "time": []}},
            'history': []
        }

    def load_users_data(self):
        if os.path.exists(self.users_file):
            with open(self.users_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def save_users_data(self):
        with open(self.users_file, 'w', encoding='utf-8') as f:
            json.dump(self.users_data, f, indent=2, ensure_ascii=False)

    def init_game_vars(self):
        s = self.stats
        self.score = s.get('score', 0)
        self.total_questions = s.get('total_questions', 0)
        self.current_answer = s.get('current_answer', 0)
        self.operation = s.get('operation', "+")
        self.difficulty = s.get('difficulty', "Facile")
        self.streak = s.get('streak', 0)
        self.best_streak = s.get('best_streak', 0)
        self.total_correct = s.get('total_correct', 0)
        self.achievements = set(s.get('achievements', []))
        self.operation_stats = s.get('operation_stats', {"+": {"correct": 0, "total": 0, "time": []}, "-": {"correct": 0, "total": 0, "time": []}, "×": {"correct": 0, "total": 0, "time": []}, "÷": {"correct": 0, "total": 0, "time": []}})
        self.history = s.get('history', [])
        self.start_time = time.time()
        self.question_start_time = 0
        self.hints_enabled = True
        self.explanations_enabled = True
        self.mixed_mode = False
        self.hint_used = False
        self.challenge_mode = "Normal"
        self.timer_mode = False
        self.time_limit = 30
        self.time_remaining = 0
        self.survival_mode = False
        self.survival_lives = 3
        self.speed_round = False
        self.speed_questions = 0
        self.challenge_timer_id = None

    def create_main_ui(self):
        play_title_loop()
        for widget in self.root.winfo_children():
            if widget != self.root:
                widget.destroy()
        self.main_frame = tk.Frame(self.root, bg='#f0f0f0')
        self.main_frame.pack(expand=True, fill='both', padx=10, pady=10)
        topbar = tk.Frame(self.main_frame, bg='#f0f0f0')
        topbar.pack(fill='x', pady=(0,5))
        tk.Label(topbar, text=f"Profil : {self.current_user}", font=('Arial', 11, 'bold'), bg='#f0f0f0').pack(side=tk.LEFT, padx=5)
        tk.Button(topbar, text="Changer de profil", font=('Arial', 10), command=lambda: [play_sound('click'), self.change_profile()]).pack(side=tk.LEFT, padx=5)
        tk.Button(topbar, text="Classement local", font=('Arial', 10), command=lambda: [play_sound('click'), self.show_leaderboard()]).pack(side=tk.LEFT, padx=5)
        tk.Button(topbar, text="Exporter stats", font=('Arial', 10), command=lambda: [play_sound('click'), self.export_stats()]).pack(side=tk.LEFT, padx=5)
        tk.Button(topbar, text="Réinitialiser les stats", font=('Arial', 10), command=lambda: [play_sound('click'), self.reset_stats()]).pack(side=tk.LEFT, padx=5)
        # --- UI du jeu (identique à math_game_multiuser.py) ---
        title_label = tk.Label(self.main_frame, text="🧮 Jeu d'apprentissage des maths 🧮", 
                              font=('Arial', 20, 'bold'), bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=5)
        self.score_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        self.score_frame.pack(pady=5)
        self.score_label = tk.Label(self.score_frame, text=f"Score : {self.score}/{self.total_questions}", 
                                   font=('Arial', 12), bg='#f0f0f0', fg='#27ae60')
        self.score_label.pack(side=tk.LEFT, padx=5)
        self.streak_label = tk.Label(self.score_frame, text=f"Série : {self.streak} 🔥", 
                                   font=('Arial', 12), bg='#f0f0f0', fg='#e67e22')
        self.streak_label.pack(side=tk.LEFT, padx=5)
        self.achievement_label = tk.Label(self.score_frame, text="", 
                                        font=('Arial', 10), bg='#f0f0f0', fg='#9b59b6')
        self.achievement_label.pack(side=tk.LEFT, padx=5)
        difficulty_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        difficulty_frame.pack(pady=5)
        tk.Label(difficulty_frame, text="Difficulté :", font=('Arial', 10), bg='#f0f0f0').pack(side=tk.LEFT)
        self.difficulty_var = tk.StringVar(value=self.difficulty)
        difficulty_options = ["Facile", "Moyen", "Difficile"]
        difficulty_menu = tk.OptionMenu(difficulty_frame, self.difficulty_var, *difficulty_options, command=self.change_difficulty)
        difficulty_menu.config(bg='#ecf0f1', font=('Arial', 10))
        difficulty_menu.pack(side=tk.LEFT, padx=5)
        tk.Label(difficulty_frame, text="Mode :", font=('Arial', 10), bg='#f0f0f0').pack(side=tk.LEFT, padx=(20,5))
        self.challenge_var = tk.StringVar(value=self.challenge_mode)
        challenge_options = ["Normal", "Chronométré", "Survie", "Vitesse", "Mixte"]
        challenge_menu = tk.OptionMenu(difficulty_frame, self.challenge_var, *challenge_options, command=self.change_challenge_mode)
        challenge_menu.config(bg='#ecf0f1', font=('Arial', 10))
        challenge_menu.pack(side=tk.LEFT, padx=5)
        operation_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        operation_frame.pack(pady=5)
        tk.Label(operation_frame, text="Choisissez l'opération :", font=('Arial', 12, 'bold'), bg='#f0f0f0').pack()
        button_frame = tk.Frame(operation_frame, bg='#f0f0f0')
        button_frame.pack(pady=5)
        operations = [
            ("+", "Addition", "#3498db"),
            ("-", "Soustraction", "#e74c3c"),
            ("×", "Multiplication", "#f39c12"),
            ("÷", "Division", "#9b59b6")
        ]
        for op, name, color in operations:
            btn = tk.Button(button_frame, text=f"{op}\n{name}", font=('Arial', 10, 'bold'),
                           bg=color, fg='white', width=12, height=2,
                           command=lambda o=op: self.set_operation(o))
            btn.pack(side=tk.LEFT, padx=5)
        self.question_frame = tk.Frame(self.main_frame, bg='white', relief=tk.RAISED, bd=2)
        self.question_frame.pack(pady=10, padx=10, fill='x')
        self.question_label = tk.Label(self.question_frame, text="", font=('Arial', 18, 'bold'), 
                                      bg='white', fg='#2c3e50', pady=20)
        self.question_label.pack()
        self.challenge_info_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        self.challenge_info_frame.pack(pady=5)
        self.timer_label = tk.Label(self.challenge_info_frame, text="", font=('Arial', 14, 'bold'), 
                                   bg='#f0f0f0', fg='#e74c3c')
        self.timer_label.pack(side=tk.LEFT, padx=10)
        self.lives_label = tk.Label(self.challenge_info_frame, text="", font=('Arial', 12), 
                                   bg='#f0f0f0', fg='#e74c3c')
        self.lives_label.pack(side=tk.LEFT, padx=10)
        self.learning_frame = tk.Frame(self.main_frame, bg='#fff3cd', relief=tk.RAISED, bd=1)
        self.learning_frame.pack(pady=5, padx=10, fill='x')
        toggles_frame = tk.Frame(self.learning_frame, bg='#fff3cd')
        toggles_frame.pack(pady=(4,0), anchor='w')
        self.hints_var = tk.BooleanVar(value=self.hints_enabled)
        self.explanations_var = tk.BooleanVar(value=self.explanations_enabled)
        hints_check = tk.Checkbutton(toggles_frame, text="Afficher les indices", variable=self.hints_var, bg='#fff3cd', command=self.toggle_hints)
        hints_check.pack(side=tk.LEFT, padx=(0,10))
        explanations_check = tk.Checkbutton(toggles_frame, text="Afficher les explications", variable=self.explanations_var, bg='#fff3cd', command=self.toggle_explanations)
        explanations_check.pack(side=tk.LEFT)
        self.hint_label = tk.Label(self.learning_frame, text="", font=('Arial', 9), 
                                  bg='#fff3cd', fg='#856404', wraplength=350)
        self.hint_label.pack(pady=2)
        self.explanation_label = tk.Label(self.learning_frame, text="", font=('Arial', 10), 
                                         bg='#fff3cd', fg='#856404', wraplength=650)
        self.explanation_label.pack(pady=8)
        answer_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        answer_frame.pack(pady=5)
        tk.Label(answer_frame, text="Votre réponse :", font=('Arial', 12), bg='#f0f0f0').pack()
        self.answer_entry = tk.Entry(answer_frame, font=('Arial', 14), width=15, justify='center')
        self.answer_entry.pack(pady=5)
        self.answer_entry.bind('<Return>', lambda e: self.check_answer())
        self.feedback_label = tk.Label(self.main_frame, text="", font=('Arial', 11, 'bold'), bg='#f0f0f0')
        self.feedback_label.pack(pady=5)
        button_frame2 = tk.Frame(self.main_frame, bg='#f0f0f0')
        button_frame2.pack(pady=5)
        check_btn = tk.Button(button_frame2, text="Vérifier la réponse", font=('Arial', 10, 'bold'),
                             bg='#27ae60', fg='white', command=self.check_answer)
        check_btn.pack(side=tk.LEFT, padx=5)
        hint_btn = tk.Button(button_frame2, text="Indice 💡", font=('Arial', 10, 'bold'),
                            bg='#f39c12', fg='white', command=self.show_hint)
        hint_btn.pack(side=tk.LEFT, padx=5)
        stats_btn = tk.Button(button_frame2, text="Statistiques", font=('Arial', 10, 'bold'),
                             bg='#9b59b6', fg='white', command=self.show_statistics)
        stats_btn.pack(side=tk.LEFT, padx=5)
        exit_btn = tk.Button(button_frame2, text="Quitter le jeu", font=('Arial', 10, 'bold'),
                            bg='#e74c3c', fg='white', command=self.exit_game)
        exit_btn.pack(side=tk.LEFT, padx=5)

    def change_profile(self):
        self.save_current_user_stats()
        self.select_user()

    def save_current_user_stats(self):
        self.stats['score'] = self.score
        self.stats['total_questions'] = self.total_questions
        self.stats['current_answer'] = self.current_answer
        self.stats['operation'] = self.operation
        self.stats['difficulty'] = self.difficulty
        self.stats['streak'] = self.streak
        self.stats['best_streak'] = self.best_streak
        self.stats['total_correct'] = self.total_correct
        self.stats['achievements'] = list(self.achievements)
        self.stats['operation_stats'] = self.operation_stats
        self.stats['history'] = getattr(self, 'history', [])
        self.users_data[self.current_user] = self.stats
        self.save_users_data()

    def show_leaderboard(self):
        play_sound('click')
        leaderboard = sorted(
            ((user, data.get('score', 0), data.get('total_questions', 0), data.get('best_streak', 0)) for user, data in self.users_data.items()),
            key=lambda x: (-x[1], x[0])
        )
        win = tk.Toplevel(self.root)
        win.title("Classement local")
        win.geometry("400x350")
        tk.Label(win, text="🏆 Classement local des profils", font=('Arial', 14, 'bold')).pack(pady=10)
        tree = ttk.Treeview(win, columns=("score", "questions", "streak"), show='headings')
        tree.heading("score", text="Score")
        tree.heading("questions", text="Questions")
        tree.heading("streak", text="Meilleure série")
        tree.column("score", width=80)
        tree.column("questions", width=100)
        tree.column("streak", width=120)
        for user, score, questions, streak in leaderboard:
            tree.insert('', 'end', values=(user, score, questions, streak))
        tree.pack(expand=True, fill='both', padx=10, pady=10)
        tk.Button(win, text="Fermer", command=win.destroy).pack(pady=5)

    def export_stats(self):
        play_sound('click')
        # Demande le format à l'utilisateur
        if PDF_AVAILABLE:
            format_choice = tk.simpledialog.askstring("Export", "Format d'export : 'csv' ou 'pdf' ?", initialvalue='csv')
            if not format_choice:
                return
            format_choice = format_choice.strip().lower()
        else:
            format_choice = 'csv'
        if format_choice == 'csv':
            file = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV', '*.csv'), ('All files', '*.*')], title="Exporter les stats en CSV")
            if file:
                with open(file, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    writer.writerow(["Profil", "Score", "Questions", "Meilleure série", "Précision (%)"])
                    for user, data in self.users_data.items():
                        score = data.get('score', 0)
                        questions = data.get('total_questions', 0)
                        best_streak = data.get('best_streak', 0)
                        precision = (data.get('total_correct', 0) / max(1, questions)) * 100 if questions else 0
                        writer.writerow([user, score, questions, best_streak, f"{precision:.1f}"])
                messagebox.showinfo("Export CSV", f"Statistiques exportées dans {file}")
        elif format_choice == 'pdf' and PDF_AVAILABLE:
            file_pdf = filedialog.asksaveasfilename(defaultextension='.pdf', filetypes=[('PDF', '*.pdf')], title="Exporter les stats en PDF")
            if file_pdf:
                pdf = FPDF()
                pdf.add_page()
                pdf.set_font("Arial", size=12)
                pdf.cell(200, 10, txt="Classement local des profils", ln=True, align='C')
                pdf.ln(10)
                pdf.set_font("Arial", size=10)
                pdf.cell(40, 10, "Profil", 1)
                pdf.cell(30, 10, "Score", 1)
                pdf.cell(40, 10, "Questions", 1)
                pdf.cell(40, 10, "Meilleure série", 1)
                pdf.cell(40, 10, "Précision (%)", 1)
                pdf.ln()
                for user, data in self.users_data.items():
                    score = data.get('score', 0)
                    questions = data.get('total_questions', 0)
                    best_streak = data.get('best_streak', 0)
                    precision = (data.get('total_correct', 0) / max(1, questions)) * 100 if questions else 0
                    pdf.cell(40, 10, user, 1)
                    pdf.cell(30, 10, str(score), 1)
                    pdf.cell(40, 10, str(questions), 1)
                    pdf.cell(40, 10, str(best_streak), 1)
                    pdf.cell(40, 10, f"{precision:.1f}", 1)
                    pdf.ln()
                pdf.output(file_pdf)
                messagebox.showinfo("Export PDF", f"Statistiques exportées dans {file_pdf}")
        else:
            messagebox.showinfo("Export", "Format non reconnu ou PDF non disponible.")

    def set_operation(self, op):
        play_sound('click')
        self.operation = op
        self.generate_question()

    def change_difficulty(self, value):
        play_sound('click')
        self.difficulty = value
        self.generate_question()

    def change_challenge_mode(self, mode):
        play_sound('click')
        self.challenge_mode = mode
        self.reset_challenge_mode()
        if mode == "Chronométré":
            self.timer_mode = True
            self.time_limit = 30
            self.start_timer()
        elif mode == "Survie":
            self.survival_mode = True
            self.survival_lives = 3
            self.update_lives_display()
        elif mode == "Vitesse":
            self.speed_round = True
            self.speed_questions = 0
            self.time_limit = 60
            self.start_timer()
        elif mode == "Mixte":
            self.mixed_mode = True
        else:
            self.timer_mode = False
            self.survival_mode = False
            self.speed_round = False
            self.mixed_mode = False
        self.generate_question()

    def reset_challenge_mode(self):
        if hasattr(self, 'challenge_timer_id') and self.challenge_timer_id:
            self.root.after_cancel(self.challenge_timer_id)
            self.challenge_timer_id = None
        self.timer_label.config(text="")
        self.lives_label.config(text="")
        self.time_remaining = 0

    def start_timer(self):
        self.time_remaining = self.time_limit
        self.update_timer()

    def update_timer(self):
        if self.time_remaining > 0:
            mins = self.time_remaining // 60
            secs = self.time_remaining % 60
            self.timer_label.config(text=f"⏱️ {mins:02d}:{secs:02d}")
            self.time_remaining -= 1
            self.challenge_timer_id = self.root.after(1000, self.update_timer)
        else:
            self.timer_expired()

    def timer_expired(self):
        stop_title_loop()
        play_sound('alert')
        threading.Timer(0.8, play_title_loop).start()
        if self.speed_round:
            messagebox.showinfo("Temps écoulé !", f"Temps écoulé ! Vous avez répondu à {self.speed_questions} questions !")
        else:
            messagebox.showinfo("Temps écoulé !", "Le temps est écoulé ! Essayez encore !")
        self.reset_challenge_mode()
        self.change_challenge_mode("Normal")
        self.challenge_var.set("Normal")

    def update_lives_display(self):
        if self.survival_mode:
            hearts = "❤️" * self.survival_lives
            self.lives_label.config(text=f"Vies: {hearts}")

    def update_challenge_display(self):
        if self.timer_mode or self.speed_round:
            pass
        else:
            self.timer_label.config(text="")
        if self.survival_mode:
            self.update_lives_display()
        else:
            self.lives_label.config(text="")

    def lose_life(self):
        if self.survival_mode:
            self.survival_lives -= 1
            self.update_lives_display()
            if self.survival_lives <= 0:
                stop_title_loop()
                play_sound('alert')
                threading.Timer(0.8, play_title_loop).start()
                messagebox.showinfo("Game Over!", f"Game Over ! Score final: {self.score}/{self.total_questions}")
                self.reset_challenge_mode()
                self.change_challenge_mode("Normal")
                self.challenge_var.set("Normal")

    def show_hint(self):
        # stop_title_loop()  # Ne pas arrêter le fond sonore ici
        stop_sound()
        play_sound('click')
        if not self.hints_enabled:
            self.hint_label.config(text="")
            return
        self.hint_used = True
        num1, num2 = self.parse_current_question()
        if self.operation == "+":
            hint = f"💡 Astuce: Ajoutez {num2} à {num1}. Comptez: {num1} + 1 + 1 + ... = ?"
        elif self.operation == "-":
            hint = f"💡 Astuce: Enlevez {num2} de {num1}. Comptez à rebours: {num1} - 1 - 1 - ... = ?"
        elif self.operation == "×":
            hint = f"💡 Astuce: {num1} fois {num2} = {num1} + {num1} + ... ({num2} fois)"
        elif self.operation == "÷":
            hint = f"💡 Astuce: Combien de fois {num2} va dans {num1} ? Essayez les tables !"
        self.hint_label.config(text=hint)
        self.root.after(8000, lambda: self.hint_label.config(text=""))

    def parse_current_question(self):
        question_text = self.question_label.cget("text")
        parts = question_text.replace(" = ?", "").split()
        if len(parts) >= 3:
            try:
                return int(parts[0]), int(parts[2])
            except:
                return 0, 0
        return 0, 0

    def show_explanation(self, user_answer, correct_answer):
        if not self.explanations_enabled:
            self.explanation_label.config(text="")
            return
        num1, num2 = self.parse_current_question()
        if self.operation == "+":
            explanation = f"🎯 Explication: {num1} + {num2} = {correct_answer} (addition)"
        elif self.operation == "-":
            explanation = f"🎯 Explication: {num1} - {num2} = {correct_answer} (soustraction)"
        elif self.operation == "×":
            explanation = f"🎯 Explication: {num1} × {num2} = {correct_answer} (multiplication)"
        elif self.operation == "÷":
            explanation = f"🎯 Explication: {num1} ÷ {num2} = {correct_answer} (division)"
        if user_answer != correct_answer:
            explanation += f" | Votre réponse: {user_answer}"
        self.explanation_label.config(text=explanation)
        self.root.after(4000, lambda: self.explanation_label.config(text=""))

    def get_number_range(self):
        if self.difficulty == "Facile":
            return 1, 10
        elif self.difficulty == "Moyen":
            return 1, 50
        else:
            return 1, 100

    def generate_question(self):
        self.answer_entry.delete(0, tk.END)
        self.hint_label.config(text="")
        self.explanation_label.config(text="")
        self.hint_used = False
        self.root.after(100, lambda: self.feedback_label.config(text=""))
        if self.mixed_mode:
            current_op = random.choice(["+", "-", "×", "÷"])
        else:
            current_op = self.operation
        min_num, max_num = self.get_number_range()
        if current_op == "+":
            num1 = random.randint(min_num, max_num)
            num2 = random.randint(min_num, max_num)
            self.current_answer = num1 + num2
            question = f"{num1} + {num2} = ?"
        elif current_op == "-":
            num1 = random.randint(min_num, max_num)
            num2 = random.randint(min_num, num1)
            self.current_answer = num1 - num2
            question = f"{num1} - {num2} = ?"
        elif current_op == "×":
            range_mult = min_num, min(max_num // 2, 12)
            num1 = random.randint(*range_mult)
            num2 = random.randint(*range_mult)
            self.current_answer = num1 * num2
            question = f"{num1} × {num2} = ?"
        elif current_op == "÷":
            divisor = random.randint(2, 12)
            quotient = random.randint(min_num, max_num // 2)
            dividend = divisor * quotient
            self.current_answer = quotient
            question = f"{dividend} ÷ {divisor} = ?"
        self.current_operation = current_op
        self.question_label.config(text=question)
        self.answer_entry.focus()
        self.question_start_time = time.time()

    def check_answer(self):
        # stop_title_loop()  # Ne pas arrêter le fond sonore ici
        stop_sound()
        try:
            user_answer = float(self.answer_entry.get())
            self.total_questions += 1
            time_taken = time.time() - self.question_start_time if self.question_start_time else 0
            current_op = getattr(self, 'current_operation', self.operation)
            self.operation_stats[current_op]["total"] += 1
            self.operation_stats[current_op]["time"].append(time_taken)
            if abs(user_answer - self.current_answer) < 0.01:
                stop_title_loop()
                play_sound('success')
                threading.Timer(2.0, play_title_loop).start()
                self.score += 1
                self.total_correct += 1
                self.streak += 1
                self.operation_stats[current_op]["correct"] += 1
                if self.streak > self.best_streak:
                    self.best_streak = self.streak
                if self.streak >= 10:
                    feedback = f"🔥 INCROYABLE ! Série de {self.streak} ! Réponse: {self.current_answer} 🔥"
                elif self.streak >= 5:
                    feedback = f"🎆 Fantastique ! Série de {self.streak} ! Réponse: {self.current_answer} 🎆"
                else:
                    feedback = f"🎉 Correct ! Bon travail ! La réponse était {self.current_answer}."
                self.feedback_label.config(text=feedback, fg='#27ae60')
                self.check_achievements()
            else:
                stop_title_loop()
                play_sound('error')
                threading.Timer(0.8, play_title_loop).start()
                self.streak = 0
                self.feedback_label.config(text=f"❌ Incorrect. La réponse est {self.current_answer}", fg='#e74c3c')
                self.lose_life()
            self.show_explanation(user_answer, self.current_answer)
            self.update_displays()
            if self.speed_round and abs(user_answer - self.current_answer) < 0.01:
                self.speed_questions += 1
            self.save_current_user_stats()
            self.root.after(2500, self.generate_question)
        except ValueError:
            stop_title_loop()
            play_sound('error')
            threading.Timer(0.8, play_title_loop).start()
            self.feedback_label.config(text="Veuillez entrer un nombre valide !", fg='#e74c3c')

    def update_displays(self):
        percentage = (self.score / self.total_questions * 100) if self.total_questions > 0 else 0
        self.score_label.config(text=f"Score : {self.score}/{self.total_questions} ({percentage:.1f}%)")
        if self.streak >= 10:
            streak_text = f"SÉRIE : {self.streak} 🔥🔥🔥"
            streak_color = '#e74c3c'
        elif self.streak >= 5:
            streak_text = f"Série : {self.streak} 🔥🔥"
            streak_color = '#f39c12'
        elif self.streak >= 3:
            streak_text = f"Série : {self.streak} 🔥"
            streak_color = '#e67e22'
        else:
            streak_text = f"Série : {self.streak}"
            streak_color = '#7f8c8d'
        self.streak_label.config(text=streak_text, fg=streak_color)

    def check_achievements(self):
        new_achievements = []
        if self.total_correct == 1 and "first_correct" not in self.achievements:
            self.achievements.add("first_correct")
            new_achievements.append("🌟 Premier succès !")
        if self.total_correct == 10 and "ten_correct" not in self.achievements:
            self.achievements.add("ten_correct")
            new_achievements.append("🏆 10 bonnes réponses !")
        if self.total_correct == 50 and "fifty_correct" not in self.achievements:
            self.achievements.add("fifty_correct")
            new_achievements.append("🥇 Champion des maths !")
        if self.streak == 5 and "streak_5" not in self.achievements:
            self.achievements.add("streak_5")
            new_achievements.append("🔥 Série de 5 !")
        if self.streak == 10 and "streak_10" not in self.achievements:
            self.achievements.add("streak_10")
            new_achievements.append("🔥🔥 Série de 10 !")
        if hasattr(self, 'question_start_time') and self.question_start_time:
            time_taken = time.time() - self.question_start_time
            if time_taken < 3 and "speed_demon" not in self.achievements:
                self.achievements.add("speed_demon")
                new_achievements.append("⚡ Éclair de rapidité !")
        if new_achievements:
            stop_title_loop()
            play_sound('achievement')
            threading.Timer(2.0, play_title_loop).start()
            achievement_text = " | ".join(new_achievements)
            self.achievement_label.config(text=achievement_text)
            self.root.after(3000, lambda: self.achievement_label.config(text=""))

    def update_achievements(self):
        if len(self.achievements) > 0:
            unlocked_count = len(self.achievements)
            display_text = f"Succès débloqués: {unlocked_count}"
            self.achievement_label.config(text=display_text)

    def show_statistics(self):
        play_sound('click')
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Statistiques détaillées")
        stats_window.geometry("650x520")
        stats_window.configure(bg='#f8f9fa')
        notebook = ttk.Notebook(stats_window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        overall_frame = ttk.Frame(notebook)
        notebook.add(overall_frame, text='Général')
        tk.Label(overall_frame, text="📊 Statistiques Générales", font=('Arial', 16, 'bold'), fg='#2980b9', bg='#f8f9fa').pack(pady=(10,2))
        stats_box = tk.Frame(overall_frame, bg='#f8f9fa')
        stats_box.pack(pady=5)
        precision = (self.total_correct/max(1, self.total_questions))*100 if self.total_questions else 0
        tk.Label(stats_box, text=f"Précision : {precision:.1f}%", font=('Arial', 12, 'bold'), bg='#f8f9fa').pack(anchor='w')
        progress = ttk.Progressbar(stats_box, length=250, value=precision, maximum=100)
        progress.pack(anchor='w', pady=(0,8))
        tk.Label(stats_box, text=f"Questions totales : {self.total_questions}", font=('Arial', 11), bg='#f8f9fa').pack(anchor='w')
        tk.Label(stats_box, text=f"Bonnes réponses : {self.total_correct}", font=('Arial', 11), bg='#f8f9fa').pack(anchor='w')
        tk.Label(stats_box, text=f"Meilleure série : {self.best_streak}", font=('Arial', 11), bg='#f8f9fa').pack(anchor='w')
        tk.Label(stats_box, text=f"Série actuelle : {self.streak}", font=('Arial', 11), bg='#f8f9fa').pack(anchor='w')
        tk.Label(stats_box, text=f"Temps de jeu : {int((time.time() - self.start_time)/60)} min", font=('Arial', 11), bg='#f8f9fa').pack(anchor='w')
        tk.Label(stats_box, text=f"Succès débloqués : {len(self.achievements)}/6", font=('Arial', 11), bg='#f8f9fa').pack(anchor='w')
        tk.Button(overall_frame, text="Exporter ces stats", command=lambda: [play_sound('click'), self.export_stats()], bg='#2980b9', fg='white', font=('Arial', 10, 'bold')).pack(pady=8)
        ops_frame = ttk.Frame(notebook)
        notebook.add(ops_frame, text='Par opération')
        tk.Label(ops_frame, text="🔢 Statistiques par Opération", font=('Arial', 16, 'bold'), fg='#16a085', bg='#f8f9fa').pack(pady=(10,2))
        tree = ttk.Treeview(ops_frame, columns=("op", "questions", "correct", "precision", "avgtime"), show='headings', height=5)
        tree.heading("op", text="Opération")
        tree.heading("questions", text="Questions")
        tree.heading("correct", text="Réussies")
        tree.heading("precision", text="Précision (%)")
        tree.heading("avgtime", text="Temps moyen (s)")
        tree.column("op", width=110)
        tree.column("questions", width=90)
        tree.column("correct", width=90)
        tree.column("precision", width=110)
        tree.column("avgtime", width=120)
        op_names = {"+": "Addition", "-": "Soustraction", "×": "Multiplication", "÷": "Division"}
        for op, stats in self.operation_stats.items():
            if stats["total"] > 0:
                accuracy = (stats["correct"] / stats["total"] * 100)
                avg_time = sum(stats["time"]) / len(stats["time"]) if stats["time"] else 0
                tree.insert('', 'end', values=(f"{op} {op_names[op]}", stats["total"], stats["correct"], f"{accuracy:.1f}", f"{avg_time:.1f}"))
        tree.pack(padx=10, pady=10)
        achieve_frame = ttk.Frame(notebook)
        notebook.add(achieve_frame, text='Succès')
        tk.Label(achieve_frame, text="🏆 Succès", font=('Arial', 16, 'bold'), fg='#e67e22', bg='#f8f9fa').pack(pady=(10,2))
        achievements_list = {
            "first_correct": "🌟 Premier succès - Première bonne réponse",
            "ten_correct": "🏆 Apprenti mathématicien - 10 bonnes réponses", 
            "fifty_correct": "🥇 Champion des maths - 50 bonnes réponses",
            "streak_5": "🔥 En feu - Série de 5 bonnes réponses",
            "streak_10": "🔥🔥 Inarrêtable - Série de 10 bonnes réponses",
            "speed_demon": "⚡ Éclair - Réponse en moins de 3 secondes"
        }
        achieve_box = tk.Frame(achieve_frame, bg='#f8f9fa')
        achieve_box.pack(pady=10)
        for key, description in achievements_list.items():
            status = "✅" if key in self.achievements else "❌"
            color = '#27ae60' if status == "✅" else '#c0392b'
            tk.Label(achieve_box, text=f"{status} {description}", font=('Arial', 11, 'bold'), fg=color, bg='#f8f9fa').pack(anchor='w', pady=2)
        tk.Button(stats_window, text="Fermer", command=stats_window.destroy, bg='#e74c3c', fg='white', font=('Arial', 10, 'bold')).pack(pady=8)

    def exit_game(self):
        play_sound('alert')
        self.save_current_user_stats()
        if messagebox.askquestion("Quitter le jeu", "Êtes-vous sûr de vouloir quitter ?") == 'yes':
            self.root.quit()

    def toggle_hints(self):
        play_sound('click')
        self.hints_enabled = self.hints_var.get()
        self.generate_question()

    def toggle_explanations(self):
        play_sound('click')
        self.explanations_enabled = self.explanations_var.get()
        self.generate_question()

    def reset_stats(self):
        if messagebox.askyesno("Réinitialiser", "Voulez-vous vraiment réinitialiser toutes vos statistiques ?"):
            self.users_data[self.current_user] = self.default_stats()
            self.stats = self.users_data[self.current_user]
            self.save_users_data()
            self.init_game_vars()
            self.create_main_ui()
            self.generate_question()
            self.update_achievements()
            self.update_challenge_display()

if __name__ == "__main__":
    root = tk.Tk()
    app = MathGameMultiUserSound(root)
    root.mainloop() 