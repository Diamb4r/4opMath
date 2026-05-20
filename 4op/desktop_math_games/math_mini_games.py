import tkinter as tk
from tkinter import messagebox, ttk
import random
import time
import json
import os
from collections import defaultdict

class MathMinigames:
    """Main hub for all math mini-games"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🎪 Mini-jeux mathématiques")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f8ff')
        
        # Game statistics
        self.game_stats = defaultdict(lambda: {"played": 0, "won": 0, "best_score": 0, "total_points": 0})
        self.total_points = 0
        self.achievements = set()
        
        self.load_statistics()
        self.create_main_menu()
    
    def create_main_menu(self):
        """Create the main menu with all mini-games"""
        # Clear the window
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Title
        title_frame = tk.Frame(self.root, bg='#f0f8ff')
        title_frame.pack(pady=20)
        
        tk.Label(title_frame, text="🎪 MINI-JEUX MATHÉMATIQUES 🎪", 
                font=('Comic Sans MS', 24, 'bold'), bg='#f0f8ff', fg='#4169e1').pack()
        
        # Stats display
        stats_frame = tk.Frame(self.root, bg='#e6f3ff', relief=tk.RAISED, bd=2)
        stats_frame.pack(pady=10, padx=50, fill='x')
        
        tk.Label(stats_frame, text=f"🏆 Points totaux: {self.total_points} | 🎖️ Succès débloqués: {len(self.achievements)}", 
                font=('Arial', 12, 'bold'), bg='#e6f3ff', fg='#2e8b57').pack(pady=5)
        
        # Games grid
        games_frame = tk.Frame(self.root, bg='#f0f8ff')
        games_frame.pack(pady=20, expand=True)
        
        # Row 1
        row1 = tk.Frame(games_frame, bg='#f0f8ff')
        row1.pack(pady=10)
        
        self.create_game_button(row1, "🎯 Math Bingo", "Complétez votre carte de bingo!", 
                               "#ff6b6b", self.start_bingo)
        self.create_game_button(row1, "🏃 Course de nombres", "Coursez vers la victoire!", 
                               "#4ecdc4", self.start_number_race)
        self.create_game_button(row1, "❓ Math Jeopardy", "Questions et réponses!", 
                               "#45b7d1", self.start_jeopardy)
        
        # Row 2
        row2 = tk.Frame(games_frame, bg='#f0f8ff')
        row2.pack(pady=10)
        
        self.create_game_button(row2, "🔧 Constructeur d'équations", "Glissez-déposez!", 
                               "#f9ca24", self.start_equation_builder)
        self.create_game_button(row2, "🧠 Mémoire Math", "Mémorisez les séquences!", 
                               "#6c5ce7", self.start_math_memory)
        self.create_game_button(row2, "⚡ Défi Rapide", "Vitesse maximale!", 
                               "#fd79a8", self.start_speed_challenge)
        
        # Bottom buttons
        bottom_frame = tk.Frame(self.root, bg='#f0f8ff')
        bottom_frame.pack(side=tk.BOTTOM, pady=20)
        
        tk.Button(bottom_frame, text="📊 Statistiques", font=('Arial', 12, 'bold'),
                 bg='#74b9ff', fg='white', command=self.show_statistics).pack(side=tk.LEFT, padx=10)
        
        tk.Button(bottom_frame, text="🏆 Succès", font=('Arial', 12, 'bold'),
                 bg='#fdcb6e', fg='white', command=self.show_achievements).pack(side=tk.LEFT, padx=10)
        
        tk.Button(bottom_frame, text="❌ Quitter", font=('Arial', 12, 'bold'),
                 bg='#e17055', fg='white', command=self.root.quit).pack(side=tk.LEFT, padx=10)
    
    def create_game_button(self, parent, title, description, color, command):
        """Create a styled game button"""
        button_frame = tk.Frame(parent, bg=color, relief=tk.RAISED, bd=3)
        button_frame.pack(side=tk.LEFT, padx=15, pady=5)
        
        btn = tk.Button(button_frame, text=title, font=('Arial', 14, 'bold'),
                       bg=color, fg='white', width=18, height=3,
                       command=command, cursor='hand2')
        btn.pack(pady=2)
        
        tk.Label(button_frame, text=description, font=('Arial', 9),
                bg=color, fg='white').pack(pady=(0, 5))
    
    def start_bingo(self):
        BingoGame(self)
    
    def start_number_race(self):
        NumberRaceGame(self)
    
    def start_jeopardy(self):
        JeopardyGame(self)
    
    def start_equation_builder(self):
        EquationBuilderGame(self)
    
    def start_math_memory(self):
        MathMemoryGame(self)
    
    def start_speed_challenge(self):
        SpeedChallengeGame(self)
    
    def award_points(self, game_name, points):
        """Award points for completing games"""
        self.total_points += points
        self.game_stats[game_name]["total_points"] += points
        self.check_achievements()
        self.save_statistics()
    
    def check_achievements(self):
        """Check and unlock achievements"""
        new_achievements = []
        
        # Point-based achievements
        if self.total_points >= 100 and "points_100" not in self.achievements:
            self.achievements.add("points_100")
            new_achievements.append("💯 Collectionneur - 100 points!")
        
        if self.total_points >= 500 and "points_500" not in self.achievements:
            self.achievements.add("points_500")
            new_achievements.append("🏆 Expert - 500 points!")
        
        if self.total_points >= 1000 and "points_1000" not in self.achievements:
            self.achievements.add("points_1000")
            new_achievements.append("👑 Maître - 1000 points!")
        
        # Game variety achievements
        games_played = sum(1 for stats in self.game_stats.values() if stats["played"] > 0)
        if games_played >= 3 and "variety" not in self.achievements:
            self.achievements.add("variety")
            new_achievements.append("🎪 Polyvalent - 3 jeux différents!")
        
        if games_played >= 6 and "completionist" not in self.achievements:
            self.achievements.add("completionist")
            new_achievements.append("🌟 Complétiste - Tous les jeux!")
        
        # Show new achievements
        if new_achievements:
            messagebox.showinfo("🎉 Nouveau succès!", "\n".join(new_achievements))
    
    def show_statistics(self):
        """Show detailed game statistics"""
        stats_window = tk.Toplevel(self.root)
        stats_window.title("📊 Statistiques des mini-jeux")
        stats_window.geometry("500x400")
        stats_window.configure(bg='#f8f9fa')
        
        tk.Label(stats_window, text="📊 Statistiques détaillées", 
                font=('Arial', 16, 'bold'), bg='#f8f9fa').pack(pady=10)
        
        # Create scrollable frame
        canvas = tk.Canvas(stats_window, bg='#f8f9fa')
        scrollbar = ttk.Scrollbar(stats_window, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        scrollbar.pack(side="right", fill="y")
        
        # Overall stats
        overall_text = f"""
        🏆 Points totaux: {self.total_points}
        🎖️ Succès débloqués: {len(self.achievements)}
        🎮 Jeux différents joués: {sum(1 for s in self.game_stats.values() if s['played'] > 0)}
        """
        tk.Label(scrollable_frame, text=overall_text, font=('Arial', 12), 
                justify='left').pack(anchor='w', padx=10, pady=5)
        
        # Individual game stats
        game_names = {
            "bingo": "🎯 Math Bingo",
            "race": "🏃 Course de nombres", 
            "jeopardy": "❓ Math Jeopardy",
            "builder": "🔧 Constructeur",
            "memory": "🧠 Mémoire Math",
            "speed": "⚡ Défi Rapide"
        }
        
        for game_key, game_name in game_names.items():
            stats = self.game_stats[game_key]
            if stats["played"] > 0:
                win_rate = (stats["won"] / stats["played"] * 100) if stats["played"] > 0 else 0
                game_text = f"""
                {game_name}:
                  • Parties jouées: {stats['played']}
                  • Parties gagnées: {stats['won']} ({win_rate:.1f}%)
                  • Meilleur score: {stats['best_score']}
                  • Points totaux: {stats['total_points']}
                """
                tk.Label(scrollable_frame, text=game_text, font=('Arial', 10),
                        justify='left').pack(anchor='w', padx=10, pady=2)
    
    def show_achievements(self):
        """Show achievements window"""
        achieve_window = tk.Toplevel(self.root)
        achieve_window.title("🏆 Succès débloqués")
        achieve_window.geometry("400x300")
        achieve_window.configure(bg='#fff5e6')
        
        tk.Label(achieve_window, text="🏆 VOS SUCCÈS", 
                font=('Arial', 16, 'bold'), bg='#fff5e6').pack(pady=10)
        
        achievements_list = {
            "points_100": "💯 Collectionneur - Gagné 100 points",
            "points_500": "🏆 Expert - Gagné 500 points",
            "points_1000": "👑 Maître - Gagné 1000 points",
            "variety": "🎪 Polyvalent - Joué à 3 jeux différents",
            "completionist": "🌟 Complétiste - Joué à tous les jeux",
            "bingo_master": "🎯 Maître du Bingo - Gagné 5 parties de Bingo",
            "speed_demon": "⚡ Démon de la vitesse - Score parfait en défi rapide",
            "memory_master": "🧠 Maître de la mémoire - Niveau 10 en Mémoire Math"
        }
        
        achieved_text = "Succès débloqués:\n\n"
        locked_text = "\nSuccès à débloquer:\n\n"
        
        for key, description in achievements_list.items():
            if key in self.achievements:
                achieved_text += f"✅ {description}\n"
            else:
                locked_text += f"❌ {description}\n"
        
        text_widget = tk.Text(achieve_window, wrap=tk.WORD, bg='#fff5e6', 
                             font=('Arial', 10), height=15)
        text_widget.pack(padx=20, pady=10, fill='both', expand=True)
        
        text_widget.insert('1.0', achieved_text + locked_text)
        text_widget.config(state='disabled')
    
    def load_statistics(self):
        """Load game statistics"""
        try:
            if os.path.exists('mini_games_stats.json'):
                with open('mini_games_stats.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.total_points = data.get('total_points', 0)
                    self.achievements = set(data.get('achievements', []))
                    saved_stats = data.get('game_stats', {})
                    
                    for game, stats in saved_stats.items():
                        self.game_stats[game].update(stats)
        except Exception as e:
            print(f"Error loading statistics: {e}")
    
    def save_statistics(self):
        """Save game statistics"""
        try:
            data = {
                'total_points': self.total_points,
                'achievements': list(self.achievements),
                'game_stats': dict(self.game_stats)
            }
            with open('mini_games_stats.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving statistics: {e}")


class BingoGame:
    """Math Bingo mini-game"""
    
    def __init__(self, main_app):
        self.main_app = main_app
        self.window = tk.Toplevel(main_app.root)
        self.window.title("🎯 Math Bingo")
        self.window.geometry("600x500")
        self.window.configure(bg='#ff6b6b')
        
        self.bingo_card = []
        self.marked_positions = set()
        self.current_question = ""
        self.current_answer = 0
        self.questions_asked = 0
        self.max_questions = 25
        
        self.setup_game()
        self.generate_bingo_card()
        self.next_question()
    
    def setup_game(self):
        """Setup the bingo game interface"""
        # Title
        tk.Label(self.window, text="🎯 MATH BINGO 🎯", 
                font=('Arial', 18, 'bold'), bg='#ff6b6b', fg='white').pack(pady=10)
        
        # Question area
        self.question_frame = tk.Frame(self.window, bg='white', relief=tk.RAISED, bd=2)
        self.question_frame.pack(pady=10, padx=20, fill='x')
        
        self.question_label = tk.Label(self.question_frame, text="", 
                                      font=('Arial', 14, 'bold'), bg='white', pady=10)
        self.question_label.pack()
        
        # Bingo card frame
        self.card_frame = tk.Frame(self.window, bg='#ff6b6b')
        self.card_frame.pack(pady=10)
        
        # Progress
        self.progress_label = tk.Label(self.window, text="", 
                                      font=('Arial', 12), bg='#ff6b6b', fg='white')
        self.progress_label.pack()
        
        # Buttons
        button_frame = tk.Frame(self.window, bg='#ff6b6b')
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="🔄 Nouvelle carte", font=('Arial', 12),
                 bg='#feca57', command=self.new_card).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="🏠 Menu principal", font=('Arial', 12),
                 bg='#48dbfb', command=self.return_to_menu).pack(side=tk.LEFT, padx=5)
    
    def generate_bingo_card(self):
        """Generate a 5x5 bingo card with math answers"""
        # Generate 24 unique random numbers (plus FREE space)
        numbers = random.sample(range(1, 101), 24)
        
        # Create 5x5 grid
        self.bingo_card = []
        num_index = 0
        
        for row in range(5):
            card_row = []
            for col in range(5):
                if row == 2 and col == 2:  # FREE space
                    card_row.append("FREE")
                    self.marked_positions.add((row, col))  # Mark FREE space
                else:
                    card_row.append(numbers[num_index])
                    num_index += 1
            self.bingo_card.append(card_row)
        
        self.create_bingo_grid()
    
    def create_bingo_grid(self):
        """Create the visual bingo grid"""
        # Clear existing grid
        for widget in self.card_frame.winfo_children():
            widget.destroy()
        
        # BINGO header
        headers = ['B', 'I', 'N', 'G', 'O']
        for col, header in enumerate(headers):
            tk.Label(self.card_frame, text=header, font=('Arial', 16, 'bold'),
                    bg='#ff9ff3', fg='white', width=4, height=1).grid(row=0, column=col, padx=1, pady=1)
        
        # Bingo numbers
        self.card_buttons = {}
        for row in range(5):
            for col in range(5):
                value = self.bingo_card[row][col]
                
                if (row, col) in self.marked_positions:
                    bg_color = '#2ed573'  # Green for marked
                    fg_color = 'white'
                else:
                    bg_color = 'white'
                    fg_color = 'black'
                
                btn = tk.Button(self.card_frame, text=str(value), 
                              font=('Arial', 12, 'bold'),
                              bg=bg_color, fg=fg_color, width=6, height=2,
                              command=lambda r=row, c=col: self.mark_number(r, c))
                btn.grid(row=row+1, column=col, padx=1, pady=1)
                self.card_buttons[(row, col)] = btn
    
    def mark_number(self, row, col):
        """Mark a number on the bingo card"""
        if self.bingo_card[row][col] == self.current_answer or str(self.bingo_card[row][col]) == str(self.current_answer):
            if (row, col) not in self.marked_positions:
                self.marked_positions.add((row, col))
                self.card_buttons[(row, col)].config(bg='#2ed573', fg='white')
                
                # Award points
                self.main_app.award_points("bingo", 10)
                
                # Check for bingo
                if self.check_bingo():
                    self.win_game()
                else:
                    self.next_question()
            else:
                messagebox.showinfo("Déjà marqué", "Cette case est déjà marquée!")
        else:
            messagebox.showwarning("Mauvaise réponse", f"La réponse était {self.current_answer}, pas {self.bingo_card[row][col]}!")
    
    def next_question(self):
        """Generate next math question"""
        if self.questions_asked >= self.max_questions:
            messagebox.showinfo("Fin du jeu", "Nombre maximum de questions atteint!")
            self.return_to_menu()
            return
        
        # Generate random math problem
        operations = ['+', '-', '×']
        op = random.choice(operations)
        
        if op == '+':
            a, b = random.randint(1, 50), random.randint(1, 50)
            self.current_answer = a + b
            self.current_question = f"{a} + {b} = ?"
        elif op == '-':
            a = random.randint(20, 100)
            b = random.randint(1, a)
            self.current_answer = a - b
            self.current_question = f"{a} - {b} = ?"
        elif op == '×':
            a, b = random.randint(1, 12), random.randint(1, 12)
            self.current_answer = a * b
            self.current_question = f"{a} × {b} = ?"
        
        self.questions_asked += 1
        self.question_label.config(text=self.current_question)
        self.progress_label.config(text=f"Question {self.questions_asked}/{self.max_questions} | Cases marquées: {len(self.marked_positions)-1}/24")
    
    def check_bingo(self):
        """Check if player has bingo (5 in a row/column/diagonal)"""
        # Check rows
        for row in range(5):
            if all((row, col) in self.marked_positions for col in range(5)):
                return True
        
        # Check columns
        for col in range(5):
            if all((row, col) in self.marked_positions for row in range(5)):
                return True
        
        # Check diagonals
        if all((i, i) in self.marked_positions for i in range(5)):
            return True
        if all((i, 4-i) in self.marked_positions for i in range(5)):
            return True
        
        return False
    
    def win_game(self):
        """Handle bingo win"""
        self.main_app.game_stats["bingo"]["won"] += 1
        self.main_app.game_stats["bingo"]["best_score"] = max(
            self.main_app.game_stats["bingo"]["best_score"], 
            len(self.marked_positions)
        )
        
        # Bonus points for winning
        self.main_app.award_points("bingo", 50)
        
        messagebox.showinfo("🎉 BINGO!", f"Félicitations! Vous avez fait BINGO en {self.questions_asked} questions!")
        
        # Check for bingo master achievement
        if self.main_app.game_stats["bingo"]["won"] >= 5 and "bingo_master" not in self.main_app.achievements:
            self.main_app.achievements.add("bingo_master")
            messagebox.showinfo("🏆 Succès!", "🎯 Maître du Bingo débloqué - 5 victoires!")
        
        self.return_to_menu()
    
    def new_card(self):
        """Generate a new bingo card"""
        self.marked_positions = set()
        self.questions_asked = 0
        self.generate_bingo_card()
        self.next_question()
    
    def return_to_menu(self):
        """Return to main menu"""
        self.main_app.game_stats["bingo"]["played"] += 1
        self.main_app.save_statistics()
        self.window.destroy()


class NumberRaceGame:
    """Number Race mini-game"""
    
    def __init__(self, main_app):
        self.main_app = main_app
        self.window = tk.Toplevel(main_app.root)
        self.window.title("🏃 Course de nombres")
        self.window.geometry("700x400")
        self.window.configure(bg='#4ecdc4')
        
        self.player_pos = 0
        self.cpu_pos = 0
        self.race_length = 10
        self.current_question = ""
        self.current_answer = 0
        self.questions_answered = 0
        
        self.setup_game()
        self.next_question()
    
    def setup_game(self):
        """Setup the race game interface"""
        # Title
        tk.Label(self.window, text="🏃 COURSE DE NOMBRES 🏃", 
                font=('Arial', 18, 'bold'), bg='#4ecdc4', fg='white').pack(pady=10)
        
        # Race track
        self.track_frame = tk.Frame(self.window, bg='#ffffff', relief=tk.RAISED, bd=3)
        self.track_frame.pack(pady=20, padx=50, fill='x')
        
        # Player track
        self.player_track_frame = tk.Frame(self.track_frame, bg='#a8e6cf')
        self.player_track_frame.pack(fill='x', pady=5)
        
        tk.Label(self.player_track_frame, text="Vous:", font=('Arial', 12, 'bold'),
                bg='#a8e6cf').pack(side=tk.LEFT)
        
        self.player_track = tk.Frame(self.player_track_frame, bg='#ffffff')
        self.player_track.pack(side=tk.LEFT, fill='x', expand=True, padx=10)
        
        # CPU track  
        self.cpu_track_frame = tk.Frame(self.track_frame, bg='#ffaaa5')
        self.cpu_track_frame.pack(fill='x', pady=5)
        
        tk.Label(self.cpu_track_frame, text="CPU:", font=('Arial', 12, 'bold'),
                bg='#ffaaa5').pack(side=tk.LEFT)
        
        self.cpu_track = tk.Frame(self.cpu_track_frame, bg='#ffffff')
        self.cpu_track.pack(side=tk.LEFT, fill='x', expand=True, padx=10)
        
        self.draw_track()
        
        # Question area
        self.question_frame = tk.Frame(self.window, bg='white', relief=tk.RAISED, bd=2)
        self.question_frame.pack(pady=10, padx=50, fill='x')
        
        self.question_label = tk.Label(self.question_frame, text="", 
                                      font=('Arial', 16, 'bold'), bg='white', pady=10)
        self.question_label.pack()
        
        # Answer input
        answer_frame = tk.Frame(self.window, bg='#4ecdc4')
        answer_frame.pack(pady=10)
        
        tk.Label(answer_frame, text="Réponse:", font=('Arial', 12, 'bold'),
                bg='#4ecdc4', fg='white').pack(side=tk.LEFT)
        
        self.answer_entry = tk.Entry(answer_frame, font=('Arial', 14), width=10, justify='center')
        self.answer_entry.pack(side=tk.LEFT, padx=5)
        self.answer_entry.bind('<Return>', self.check_answer)
        
        tk.Button(answer_frame, text="✅ Répondre", font=('Arial', 12),
                 bg='#2ed573', fg='white', command=self.check_answer).pack(side=tk.LEFT, padx=5)
        
        # Status
        self.status_label = tk.Label(self.window, text="", font=('Arial', 12),
                                   bg='#4ecdc4', fg='white')
        self.status_label.pack(pady=5)
        
        # Return button
        tk.Button(self.window, text="🏠 Menu principal", font=('Arial', 12),
                 bg='#48dbfb', command=self.return_to_menu).pack(pady=10)
    
    def draw_track(self):
        """Draw the race track visualization"""
        # Clear tracks
        for widget in self.player_track.winfo_children():
            widget.destroy()
        for widget in self.cpu_track.winfo_children():
            widget.destroy()
        
        # Draw player track
        for i in range(self.race_length + 1):
            if i == self.player_pos:
                tk.Label(self.player_track, text="🏃", font=('Arial', 16),
                        bg='#ffffff').pack(side=tk.LEFT)
            elif i == self.race_length:
                tk.Label(self.player_track, text="🏁", font=('Arial', 16),
                        bg='#ffffff').pack(side=tk.LEFT)
            else:
                tk.Label(self.player_track, text="▢", font=('Arial', 16),
                        bg='#ffffff', fg='#cccccc').pack(side=tk.LEFT)
        
        # Draw CPU track
        for i in range(self.race_length + 1):
            if i == self.cpu_pos:
                tk.Label(self.cpu_track, text="🤖", font=('Arial', 16),
                        bg='#ffffff').pack(side=tk.LEFT)
            elif i == self.race_length:
                tk.Label(self.cpu_track, text="🏁", font=('Arial', 16),
                        bg='#ffffff').pack(side=tk.LEFT)
            else:
                tk.Label(self.cpu_track, text="▢", font=('Arial', 16),
                        bg='#ffffff', fg='#cccccc').pack(side=tk.LEFT)
    
    def next_question(self):
        """Generate next math question"""
        operations = ['+', '-', '×', '÷']
        op = random.choice(operations)
        
        if op == '+':
            a, b = random.randint(1, 50), random.randint(1, 50)
            self.current_answer = a + b
            self.current_question = f"{a} + {b}"
        elif op == '-':
            a = random.randint(20, 100)
            b = random.randint(1, a)
            self.current_answer = a - b
            self.current_question = f"{a} - {b}"
        elif op == '×':
            a, b = random.randint(1, 12), random.randint(1, 12)
            self.current_answer = a * b
            self.current_question = f"{a} × {b}"
        elif op == '÷':
            b = random.randint(2, 12)
            a = b * random.randint(1, 12)
            self.current_answer = a // b
            self.current_question = f"{a} ÷ {b}"
        
        self.question_label.config(text=f"{self.current_question} = ?")
        self.answer_entry.delete(0, tk.END)
        self.answer_entry.focus()
    
    def check_answer(self, event=None):
        """Check the player's answer"""
        try:
            user_answer = int(self.answer_entry.get())
            
            if user_answer == self.current_answer:
                # Player advances
                self.player_pos += 1
                self.main_app.award_points("race", 10)
                self.status_label.config(text="✅ Correct! Vous avancez!", fg='#2ed573')
            else:
                self.status_label.config(text=f"❌ Incorrect! La réponse était {self.current_answer}", fg='#ff6b6b')
            
            # CPU moves (random chance)
            if random.random() < 0.4:  # 40% chance CPU advances
                self.cpu_pos += 1
            
            self.questions_answered += 1
            self.draw_track()
            
            # Check for win/lose
            if self.player_pos >= self.race_length:
                self.win_game()
            elif self.cpu_pos >= self.race_length:
                self.lose_game()
            else:
                self.window.after(1000, self.next_question)
                
        except ValueError:
            self.status_label.config(text="Veuillez entrer un nombre valide!", fg='#ff6b6b')
    
    def win_game(self):
        """Handle race win"""
        self.main_app.game_stats["race"]["won"] += 1
        self.main_app.game_stats["race"]["best_score"] = max(
            self.main_app.game_stats["race"]["best_score"], 
            self.questions_answered
        )
        self.main_app.award_points("race", 50)
        
        messagebox.showinfo("🏆 Victoire!", f"Félicitations! Vous avez gagné la course en {self.questions_answered} questions!")
        self.return_to_menu()
    
    def lose_game(self):
        """Handle race loss"""
        messagebox.showinfo("😔 Défaite", "Le CPU vous a battu! Essayez encore!")
        self.return_to_menu()
    
    def return_to_menu(self):
        """Return to main menu"""
        self.main_app.game_stats["race"]["played"] += 1
        self.main_app.save_statistics()
        self.window.destroy()


class SpeedChallengeGame:
    """Speed Challenge mini-game"""
    
    def __init__(self, main_app):
        self.main_app = main_app
        self.window = tk.Toplevel(main_app.root)
        self.window.title("⚡ Défi Rapide")
        self.window.geometry("500x400")
        self.window.configure(bg='#fd79a8')
        
        self.score = 0
        self.time_left = 60  # 60 seconds
        self.current_answer = 0
        self.questions_answered = 0
        self.correct_answers = 0
        
        self.setup_game()
        self.start_timer()
        self.next_question()
    
    def setup_game(self):
        """Setup the speed challenge interface"""
        # Title
        tk.Label(self.window, text="⚡ DÉFI RAPIDE ⚡", 
                font=('Arial', 18, 'bold'), bg='#fd79a8', fg='white').pack(pady=10)
        
        # Timer and score
        info_frame = tk.Frame(self.window, bg='#fd79a8')
        info_frame.pack(pady=10)
        
        self.timer_label = tk.Label(info_frame, text="", font=('Arial', 14, 'bold'),
                                   bg='#fd79a8', fg='white')
        self.timer_label.pack(side=tk.LEFT, padx=20)
        
        self.score_label = tk.Label(info_frame, text="Score: 0", font=('Arial', 14, 'bold'),
                                   bg='#fd79a8', fg='white')
        self.score_label.pack(side=tk.RIGHT, padx=20)
        
        # Question area
        self.question_frame = tk.Frame(self.window, bg='white', relief=tk.RAISED, bd=3)
        self.question_frame.pack(pady=20, padx=50, fill='x')
        
        self.question_label = tk.Label(self.question_frame, text="", 
                                      font=('Arial', 24, 'bold'), bg='white', pady=20)
        self.question_label.pack()
        
        # Answer input
        answer_frame = tk.Frame(self.window, bg='#fd79a8')
        answer_frame.pack(pady=10)
        
        self.answer_entry = tk.Entry(answer_frame, font=('Arial', 18), width=10, justify='center')
        self.answer_entry.pack(pady=5)
        self.answer_entry.bind('<Return>', self.check_answer)
        
        # Status
        self.status_label = tk.Label(self.window, text="Répondez le plus vite possible!", 
                                   font=('Arial', 12), bg='#fd79a8', fg='white')
        self.status_label.pack(pady=10)
        
        # Return button
        tk.Button(self.window, text="🏠 Menu principal", font=('Arial', 12),
                 bg='#48dbfb', command=self.return_to_menu).pack(pady=20)
    
    def start_timer(self):
        """Start the countdown timer"""
        self.update_timer()
    
    def update_timer(self):
        """Update the countdown timer"""
        if self.time_left > 0:
            self.timer_label.config(text=f"Temps: {self.time_left}s")
            self.time_left -= 1
            self.window.after(1000, self.update_timer)
        else:
            self.end_game()
    
    def next_question(self):
        """Generate next math question"""
        operations = ['+', '-', '×']
        op = random.choice(operations)
        
        if op == '+':
            a, b = random.randint(1, 20), random.randint(1, 20)
            self.current_answer = a + b
            question = f"{a} + {b} = ?"
        elif op == '-':
            a = random.randint(10, 50)
            b = random.randint(1, a)
            self.current_answer = a - b
            question = f"{a} - {b} = ?"
        elif op == '×':
            a, b = random.randint(1, 10), random.randint(1, 10)
            self.current_answer = a * b
            question = f"{a} × {b} = ?"
        
        self.question_label.config(text=question)
        self.answer_entry.delete(0, tk.END)
        self.answer_entry.focus()
    
    def check_answer(self, event=None):
        """Check the player's answer"""
        try:
            user_answer = int(self.answer_entry.get())
            self.questions_answered += 1
            
            if user_answer == self.current_answer:
                self.correct_answers += 1
                self.score += 10
                self.main_app.award_points("speed", 10)
                self.status_label.config(text="✅ Correct!", fg='#2ed573')
            else:
                self.status_label.config(text=f"❌ Incorrect! ({self.current_answer})", fg='#ff6b6b')
            
            self.score_label.config(text=f"Score: {self.score}")
            
            if self.time_left > 0:
                self.next_question()
                
        except ValueError:
            self.status_label.config(text="Nombre invalide!", fg='#ff6b6b')
    
    def end_game(self):
        """End the speed challenge"""
        accuracy = (self.correct_answers / max(self.questions_answered, 1)) * 100
        
        self.main_app.game_stats["speed"]["best_score"] = max(
            self.main_app.game_stats["speed"]["best_score"], 
            self.score
        )
        
        if accuracy == 100 and self.questions_answered > 10:
            self.main_app.game_stats["speed"]["won"] += 1
            if "speed_demon" not in self.main_app.achievements:
                self.main_app.achievements.add("speed_demon")
                messagebox.showinfo("🏆 Succès!", "⚡ Démon de la vitesse débloqué!")
        
        # Bonus for high performance
        if accuracy >= 80:
            bonus = int(self.score * 0.5)
            self.main_app.award_points("speed", bonus)
        
        messagebox.showinfo("⏱️ Temps écoulé!", 
                          f"Résultats:\n"
                          f"Questions répondues: {self.questions_answered}\n"
                          f"Bonnes réponses: {self.correct_answers}\n"
                          f"Précision: {accuracy:.1f}%\n"
                          f"Score final: {self.score}")
        
        self.return_to_menu()
    
    def return_to_menu(self):
        """Return to main menu"""
        self.main_app.game_stats["speed"]["played"] += 1
        self.main_app.save_statistics()
        self.window.destroy()


# Placeholder classes for other mini-games
class JeopardyGame:
    def __init__(self, main_app):
        messagebox.showinfo("Bientôt disponible!", "Math Jeopardy sera bientôt disponible!")

class EquationBuilderGame:
    def __init__(self, main_app):
        messagebox.showinfo("Bientôt disponible!", "Constructeur d'équations sera bientôt disponible!")

class MathMemoryGame:
    def __init__(self, main_app):
        messagebox.showinfo("Bientôt disponible!", "Mémoire Math sera bientôt disponible!")


def main():
    root = tk.Tk()
    app = MathMinigames(root)
    root.mainloop()

if __name__ == "__main__":
    main()
