import tkinter as tk
from tkinter import messagebox, ttk
import random
import time
import json
import os

class MathGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Jeu d'apprentissage des maths")
        self.root.geometry("700x750")
        self.root.configure(bg='#f0f0f0')
        
        # Game variables
        self.score = 0
        self.total_questions = 0
        self.current_answer = 0
        self.operation = "+"
        self.difficulty = "Facile"
        
        # Gamification variables
        self.streak = 0
        self.best_streak = 0
        self.total_correct = 0
        self.achievements = set()
        
        # Statistics variables
        self.start_time = time.time()
        self.question_start_time = 0
        self.operation_stats = {"+": {"correct": 0, "total": 0, "time": []},
                               "-": {"correct": 0, "total": 0, "time": []},
                               "×": {"correct": 0, "total": 0, "time": []},
                               "÷": {"correct": 0, "total": 0, "time": []}}
        
        # Learning Enhancement variables
        self.hints_enabled = True
        self.explanations_enabled = True
        self.mixed_mode = False
        self.hint_used = False
        
        # Challenge Mode variables
        self.challenge_mode = "Normal"
        self.timer_mode = False
        self.time_limit = 30
        self.time_remaining = 0
        self.survival_mode = False
        self.survival_lives = 3
        self.speed_round = False
        self.speed_questions = 0
        self.challenge_timer_id = None
        
        self.load_statistics()
        
        # Create main frame
        self.main_frame = tk.Frame(root, bg='#f0f0f0')
        self.main_frame.pack(expand=True, fill='both', padx=10, pady=10)
        
        self.create_widgets()
        self.generate_question()
        self.update_achievements()
        
        # Initialize challenge mode display
        self.update_challenge_display()
        
    def create_widgets(self):
        # Title
        title_label = tk.Label(self.main_frame, text="🧮 Jeu d'apprentissage des maths 🧮", 
                              font=('Arial', 20, 'bold'), bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=5)
        
        # Score display
        self.score_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        self.score_frame.pack(pady=5)
        
        self.score_label = tk.Label(self.score_frame, text=f"Score : {self.score}/{self.total_questions}", 
                                   font=('Arial', 12), bg='#f0f0f0', fg='#27ae60')
        self.score_label.pack(side=tk.LEFT, padx=5)
        
        # Streak and achievement display
        self.streak_label = tk.Label(self.score_frame, text=f"Série : {self.streak} 🔥", 
                                   font=('Arial', 12), bg='#f0f0f0', fg='#e67e22')
        self.streak_label.pack(side=tk.LEFT, padx=5)
        
        self.achievement_label = tk.Label(self.score_frame, text="", 
                                        font=('Arial', 10), bg='#f0f0f0', fg='#9b59b6')
        self.achievement_label.pack(side=tk.LEFT, padx=5)
        
        # Difficulty selection
        difficulty_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        difficulty_frame.pack(pady=5)
        
        tk.Label(difficulty_frame, text="Difficulté :", font=('Arial', 10), bg='#f0f0f0').pack(side=tk.LEFT)
        
        self.difficulty_var = tk.StringVar(value="Facile")
        difficulty_options = ["Facile", "Moyen", "Difficile"]
        difficulty_menu = tk.OptionMenu(difficulty_frame, self.difficulty_var, *difficulty_options, command=self.change_difficulty)
        difficulty_menu.config(bg='#ecf0f1', font=('Arial', 10))
        difficulty_menu.pack(side=tk.LEFT, padx=5)
        
        # Challenge mode selection
        tk.Label(difficulty_frame, text="Mode :", font=('Arial', 10), bg='#f0f0f0').pack(side=tk.LEFT, padx=(20,5))
        
        self.challenge_var = tk.StringVar(value="Normal")
        challenge_options = ["Normal", "Chronométré", "Survie", "Vitesse", "Mixte"]
        challenge_menu = tk.OptionMenu(difficulty_frame, self.challenge_var, *challenge_options, command=self.change_challenge_mode)
        challenge_menu.config(bg='#ecf0f1', font=('Arial', 10))
        challenge_menu.pack(side=tk.LEFT, padx=5)
        
        # Operation selection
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
        
        # Question display
        self.question_frame = tk.Frame(self.main_frame, bg='white', relief=tk.RAISED, bd=2)
        self.question_frame.pack(pady=10, padx=10, fill='x')
        
        self.question_label = tk.Label(self.question_frame, text="", font=('Arial', 18, 'bold'), 
                                      bg='white', fg='#2c3e50', pady=20)
        self.question_label.pack()
        
        # Timer and lives display (for challenge modes)
        self.challenge_info_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        self.challenge_info_frame.pack(pady=5)
        
        self.timer_label = tk.Label(self.challenge_info_frame, text="", font=('Arial', 14, 'bold'), 
                                   bg='#f0f0f0', fg='#e74c3c')
        self.timer_label.pack(side=tk.LEFT, padx=10)
        
        self.lives_label = tk.Label(self.challenge_info_frame, text="", font=('Arial', 12), 
                                   bg='#f0f0f0', fg='#e74c3c')
        self.lives_label.pack(side=tk.LEFT, padx=10)
        
        # Learning enhancement frame
        self.learning_frame = tk.Frame(self.main_frame, bg='#fff3cd', relief=tk.RAISED, bd=1)
        self.learning_frame.pack(pady=5, padx=10, fill='x')

        # Add toggles for hints and explanations
        toggles_frame = tk.Frame(self.learning_frame, bg='#fff3cd')
        toggles_frame.pack(pady=(4,0), anchor='w')
        self.hints_var = tk.BooleanVar(value=self.hints_enabled)
        self.explanations_var = tk.BooleanVar(value=self.explanations_enabled)
        hints_check = tk.Checkbutton(toggles_frame, text="Afficher les indices", variable=self.hints_var, bg='#fff3cd', command=self.toggle_hints)
        hints_check.pack(side=tk.LEFT, padx=(0,10))
        explanations_check = tk.Checkbutton(toggles_frame, text="Afficher les explications", variable=self.explanations_var, bg='#fff3cd', command=self.toggle_explanations)
        explanations_check.pack(side=tk.LEFT)

        self.hint_label = tk.Label(self.learning_frame, text="", font=('Arial', 10), 
                                  bg='#fff3cd', fg='#856404', wraplength=650)
        self.hint_label.pack(pady=8)
        
        self.explanation_label = tk.Label(self.learning_frame, text="", font=('Arial', 10), 
                                         bg='#fff3cd', fg='#856404', wraplength=650)
        self.explanation_label.pack(pady=8)
        
        # Answer input
        answer_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        answer_frame.pack(pady=5)
        
        tk.Label(answer_frame, text="Votre réponse :", font=('Arial', 12), bg='#f0f0f0').pack()
        
        self.answer_entry = tk.Entry(answer_frame, font=('Arial', 14), width=15, justify='center')
        self.answer_entry.pack(pady=5)
        self.answer_entry.bind('<Return>', lambda e: self.check_answer())
        
        # Feedback label (moved above buttons)
        self.feedback_label = tk.Label(self.main_frame, text="", font=('Arial', 11, 'bold'), bg='#f0f0f0')
        self.feedback_label.pack(pady=5)
        
        # Buttons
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
        
    def set_operation(self, op):
        self.operation = op
        self.generate_question()
        
    def change_difficulty(self, value):
        self.difficulty = value
        self.generate_question()
    
    def change_challenge_mode(self, mode):
        """Change the challenge mode"""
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
        """Reset challenge mode variables"""
        if self.challenge_timer_id:
            self.root.after_cancel(self.challenge_timer_id)
            self.challenge_timer_id = None
        
        self.timer_label.config(text="")
        self.lives_label.config(text="")
        self.time_remaining = 0
    
    def start_timer(self):
        """Start the challenge timer"""
        self.time_remaining = self.time_limit
        self.update_timer()
    
    def update_timer(self):
        """Update the timer display"""
        if self.time_remaining > 0:
            mins = self.time_remaining // 60
            secs = self.time_remaining % 60
            self.timer_label.config(text=f"⏱️ {mins:02d}:{secs:02d}")
            self.time_remaining -= 1
            self.challenge_timer_id = self.root.after(1000, self.update_timer)
        else:
            self.timer_expired()
    
    def timer_expired(self):
        """Handle timer expiration"""
        if self.speed_round:
            messagebox.showinfo("Temps écoulé !", 
                              f"Temps écoulé ! Vous avez répondu à {self.speed_questions} questions !")
        else:
            messagebox.showinfo("Temps écoulé !", "Le temps est écoulé ! Essayez encore !")
        
        self.reset_challenge_mode()
        self.change_challenge_mode("Normal")
        self.challenge_var.set("Normal")
    
    def update_lives_display(self):
        """Update the lives display for survival mode"""
        if self.survival_mode:
            hearts = "❤️" * self.survival_lives
            self.lives_label.config(text=f"Vies: {hearts}")
    
    def update_challenge_display(self):
        """Update challenge mode displays"""
        if self.timer_mode or self.speed_round:
            # Timer will be updated by update_timer method
            pass
        else:
            self.timer_label.config(text="")
            
        if self.survival_mode:
            self.update_lives_display()
        else:
            self.lives_label.config(text="")
    
    def lose_life(self):
        """Handle losing a life in survival mode"""
        if self.survival_mode:
            self.survival_lives -= 1
            self.update_lives_display()
            
            if self.survival_lives <= 0:
                messagebox.showinfo("Game Over!", 
                                  f"Game Over ! Score final: {self.score}/{self.total_questions}")
                self.reset_challenge_mode()
                self.change_challenge_mode("Normal")
                self.challenge_var.set("Normal")
    
    def show_hint(self):
        """Show a hint for the current question"""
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
        # Clear hint after showing explanation
        self.root.after(8000, lambda: self.hint_label.config(text=""))
    
    def parse_current_question(self):
        """Parse the current question to extract numbers"""
        question_text = self.question_label.cget("text")
        parts = question_text.replace(" = ?", "").split()
        if len(parts) >= 3:
            try:
                return int(parts[0]), int(parts[2])
            except:
                return 0, 0
        return 0, 0
    
    def show_explanation(self, user_answer, correct_answer):
        """Show explanation after answering"""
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
        # Clear explanation after delay
        self.root.after(4000, lambda: self.explanation_label.config(text=""))
        
    def get_number_range(self):
        if self.difficulty == "Facile":
            return 1, 10
        elif self.difficulty == "Moyen":
            return 1, 50
        else:  # Difficile
            return 1, 100
            
    def generate_question(self):
        self.answer_entry.delete(0, tk.END)
        # Don't clear feedback immediately, let user see it
        # self.feedback_label.config(text="", fg='black')
        self.hint_label.config(text="")  # Clear previous hints
        self.explanation_label.config(text="")  # Clear previous explanations
        self.hint_used = False
        
        # Clear feedback from previous question after delay
        self.root.after(100, lambda: self.feedback_label.config(text=""))
        
        # Choose operation (mixed mode or selected operation)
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
            num2 = random.randint(min_num, num1)  # Ensure positive result
            self.current_answer = num1 - num2
            question = f"{num1} - {num2} = ?"
            
        elif current_op == "×":
            # Smaller numbers for multiplication
            range_mult = min_num, min(max_num // 2, 12)
            num1 = random.randint(*range_mult)
            num2 = random.randint(*range_mult)
            self.current_answer = num1 * num2
            question = f"{num1} × {num2} = ?"
            
        elif current_op == "÷":
            # Generate division with whole number results
            divisor = random.randint(2, 12)
            quotient = random.randint(min_num, max_num // 2)
            dividend = divisor * quotient
            self.current_answer = quotient
            question = f"{dividend} ÷ {divisor} = ?"
        
        # Store current operation for mixed mode
        self.current_operation = current_op
            
        self.question_label.config(text=question)
        self.answer_entry.focus()
        self.question_start_time = time.time()  # Start timing the question
        
    def check_answer(self):
        try:
            user_answer = float(self.answer_entry.get())
            self.total_questions += 1
            
            # Calculate time taken
            time_taken = time.time() - self.question_start_time if self.question_start_time else 0
            
            # Update operation statistics (use current_operation for mixed mode)
            current_op = getattr(self, 'current_operation', self.operation)
            self.operation_stats[current_op]["total"] += 1
            self.operation_stats[current_op]["time"].append(time_taken)
            
            if abs(user_answer - self.current_answer) < 0.01:  # Allow for small floating point errors
                self.score += 1
                self.total_correct += 1
                self.streak += 1
                self.operation_stats[current_op]["correct"] += 1
                
                # Update best streak
                if self.streak > self.best_streak:
                    self.best_streak = self.streak
                
                # Dynamic feedback based on streak
                if self.streak >= 10:
                    feedback = f"🔥 INCROYABLE ! Série de {self.streak} ! Réponse: {self.current_answer} 🔥"
                elif self.streak >= 5:
                    feedback = f"🎆 Fantastique ! Série de {self.streak} ! Réponse: {self.current_answer} 🎆"
                else:
                    feedback = f"🎉 Correct ! Bon travail ! La réponse était {self.current_answer}."
                    
                self.feedback_label.config(text=feedback, fg='#27ae60')
                
                # Check for achievements
                self.check_achievements()
                
            else:
                self.streak = 0  # Reset streak on wrong answer
                self.feedback_label.config(text=f"❌ Incorrect. La réponse est {self.current_answer}", fg='#e74c3c')
                
                # Lose life in survival mode
                self.lose_life()
                
            # Show explanation
            self.show_explanation(user_answer, self.current_answer)
            
            # Update displays
            self.update_displays()
            
            # Update speed round counter
            if self.speed_round and abs(user_answer - self.current_answer) < 0.01:
                self.speed_questions += 1
            
            # Save statistics
            self.save_statistics()
            
            # Automatically go to next question after a longer delay to see feedback
            self.root.after(2500, self.generate_question)  # 2.5 second delay
            
        except ValueError:
            self.feedback_label.config(text="Veuillez entrer un nombre valide !", fg='#e74c3c')
    
    def update_displays(self):
        """Update all display elements"""
        percentage = (self.score / self.total_questions * 100) if self.total_questions > 0 else 0
        self.score_label.config(text=f"Score : {self.score}/{self.total_questions} ({percentage:.1f}%)")
        
        # Update streak display with visual effects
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
        """Check and unlock achievements"""
        new_achievements = []
        
        # First correct answer
        if self.total_correct == 1 and "first_correct" not in self.achievements:
            self.achievements.add("first_correct")
            new_achievements.append("🌟 Premier succès !")
        
        # 10 correct answers
        if self.total_correct == 10 and "ten_correct" not in self.achievements:
            self.achievements.add("ten_correct")
            new_achievements.append("🏆 10 bonnes réponses !")
        
        # 50 correct answers
        if self.total_correct == 50 and "fifty_correct" not in self.achievements:
            self.achievements.add("fifty_correct")
            new_achievements.append("🥇 Champion des maths !")
        
        # Streak achievements
        if self.streak == 5 and "streak_5" not in self.achievements:
            self.achievements.add("streak_5")
            new_achievements.append("🔥 Série de 5 !")
        
        if self.streak == 10 and "streak_10" not in self.achievements:
            self.achievements.add("streak_10")
            new_achievements.append("🔥🔥 Série de 10 !")
        
        # Speed achievement (answer in under 3 seconds)
        if hasattr(self, 'question_start_time') and self.question_start_time:
            time_taken = time.time() - self.question_start_time
            if time_taken < 3 and "speed_demon" not in self.achievements:
                self.achievements.add("speed_demon")
                new_achievements.append("⚡ Éclair de rapidité !")
        
        # Display new achievements
        if new_achievements:
            achievement_text = " | ".join(new_achievements)
            self.achievement_label.config(text=achievement_text)
            # Clear achievement display after 3 seconds
            self.root.after(3000, lambda: self.achievement_label.config(text=""))
    
    def update_achievements(self):
        """Update achievement display on startup"""
        if len(self.achievements) > 0:
            total_achievements = ["🌟", "🏆", "🥇", "🔥", "🔥🔥", "⚡"]
            unlocked_count = len(self.achievements)
            display_text = f"Succès débloqués: {unlocked_count}"
            self.achievement_label.config(text=display_text)
    
    def show_statistics(self):
        """Show detailed statistics window"""
        stats_window = tk.Toplevel(self.root)
        stats_window.title("Statistiques détaillées")
        stats_window.geometry("600x500")
        stats_window.configure(bg='#f8f9fa')
        
        # Create notebook for tabs
        notebook = ttk.Notebook(stats_window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Overall statistics tab
        overall_frame = ttk.Frame(notebook)
        notebook.add(overall_frame, text='Statistiques générales')
        
        # Overall stats content
        tk.Label(overall_frame, text="📊 Statistiques Générales", 
                font=('Arial', 16, 'bold'), bg='#f8f9fa').pack(pady=10)
        
        stats_text = f"""
        🎯 Questions totales: {self.total_questions}
        ✅ Bonnes réponses: {self.total_correct}
        📈 Précision: {(self.total_correct/max(self.total_questions,1)*100):.1f}%
        🔥 Meilleure série: {self.best_streak}
        🔥 Série actuelle: {self.streak}
        ⏱️ Temps de jeu: {int((time.time() - self.start_time)/60)} minutes
        🏆 Succès débloqués: {len(self.achievements)}/6
        """
        
        tk.Label(overall_frame, text=stats_text, font=('Arial', 12), 
                bg='#f8f9fa', justify='left').pack(pady=20)
        
        # Operation statistics tab
        ops_frame = ttk.Frame(notebook)
        notebook.add(ops_frame, text='Par opération')
        
        tk.Label(ops_frame, text="🔢 Statistiques par Opération", 
                font=('Arial', 16, 'bold'), bg='#f8f9fa').pack(pady=10)
        
        # Create statistics for each operation
        ops_text = ""
        for op, stats in self.operation_stats.items():
            if stats["total"] > 0:
                accuracy = (stats["correct"] / stats["total"] * 100)
                avg_time = sum(stats["time"]) / len(stats["time"]) if stats["time"] else 0
                
                op_names = {"+": "Addition", "-": "Soustraction", "×": "Multiplication", "÷": "Division"}
                ops_text += f"""
        {op} {op_names[op]}:
           Questions: {stats["total"]}
           Réussies: {stats["correct"]}
           Précision: {accuracy:.1f}%
           Temps moyen: {avg_time:.1f}s
        
        """
        
        tk.Label(ops_frame, text=ops_text, font=('Arial', 11), 
                bg='#f8f9fa', justify='left').pack(pady=20)
        
        # Achievements tab
        achieve_frame = ttk.Frame(notebook)
        notebook.add(achieve_frame, text='Succès')
        
        tk.Label(achieve_frame, text="🏆 Succès", 
                font=('Arial', 16, 'bold'), bg='#f8f9fa').pack(pady=10)
        
        achievements_list = {
            "first_correct": "🌟 Premier succès - Première bonne réponse",
            "ten_correct": "🏆 Apprenti mathématicien - 10 bonnes réponses", 
            "fifty_correct": "🥇 Champion des maths - 50 bonnes réponses",
            "streak_5": "🔥 En feu - Série de 5 bonnes réponses",
            "streak_10": "🔥🔥 Inarrêtable - Série de 10 bonnes réponses",
            "speed_demon": "⚡ Éclair - Réponse en moins de 3 secondes"
        }
        
        achieve_text = ""
        for key, description in achievements_list.items():
            status = "✅" if key in self.achievements else "❌"
            achieve_text += f"{status} {description}\n\n"
        
        tk.Label(achieve_frame, text=achieve_text, font=('Arial', 11), 
                bg='#f8f9fa', justify='left').pack(pady=20)
    
    def load_statistics(self):
        """Load statistics from file"""
        try:
            if os.path.exists('math_game_stats.json'):
                with open('math_game_stats.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.total_correct = data.get('total_correct', 0)
                    self.best_streak = data.get('best_streak', 0)
                    self.achievements = set(data.get('achievements', []))
                    self.operation_stats = data.get('operation_stats', self.operation_stats)
        except Exception as e:
            print(f"Error loading statistics: {e}")
    
    def save_statistics(self):
        """Save statistics to file"""
        try:
            data = {
                'total_correct': self.total_correct,
                'best_streak': self.best_streak,
                'achievements': list(self.achievements),
                'operation_stats': self.operation_stats
            }
            with open('math_game_stats.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving statistics: {e}")
    
    def exit_game(self):
        self.save_statistics()  # Save before exiting
        if messagebox.askquestion("Quitter le jeu", "Êtes-vous sûr de vouloir quitter ?") == 'yes':
            self.root.quit()
            
    def toggle_hints(self):
        self.hints_enabled = self.hints_var.get()
        self.generate_question() # Regenerate question to apply new hint setting

    def toggle_explanations(self):
        self.explanations_enabled = self.explanations_var.get()
        self.generate_question() # Regenerate question to apply new explanation setting

def main():
    root = tk.Tk()
    game = MathGame(root)
    root.mainloop()

if __name__ == "__main__":
    main()
