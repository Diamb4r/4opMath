import tkinter as tk
from tkinter import messagebox, ttk
import random
import time
import json
import os
import math
from datetime import datetime, timedelta
from collections import defaultdict, deque

class AILearningEngine:
    """AI engine for adaptive learning and personalized education"""
    
    def __init__(self):
        self.performance_history = defaultdict(list)
        self.learning_velocity = defaultdict(float)  # Rate of improvement per operation
        self.difficulty_adjustment = defaultdict(float)  # Dynamic difficulty per operation
        self.weakness_threshold = 0.6  # Below this accuracy = weakness
        self.mastery_threshold = 0.85  # Above this accuracy = mastery
        self.recent_performance_window = 10  # Last N questions for analysis
        self.learning_patterns = defaultdict(dict)
        
    def analyze_performance(self, operation, correct, time_taken, difficulty_level):
        """Analyze user performance and update AI models"""
        timestamp = time.time()
        
        # Record performance data
        performance_data = {
            'correct': correct,
            'time': time_taken,
            'difficulty': difficulty_level,
            'timestamp': timestamp
        }
        self.performance_history[operation].append(performance_data)
        
        # Keep only recent history (last 50 entries)
        if len(self.performance_history[operation]) > 50:
            self.performance_history[operation] = self.performance_history[operation][-50:]
        
        # Update learning velocity
        self._update_learning_velocity(operation)
        
        # Update difficulty adjustment
        self._update_difficulty_adjustment(operation)
        
        # Analyze learning patterns
        self._analyze_learning_patterns(operation)
    
    def _update_learning_velocity(self, operation):
        """Calculate how quickly the user is improving"""
        history = self.performance_history[operation]
        if len(history) < 5:
            return
        
        # Calculate improvement over time
        recent_accuracy = self._calculate_recent_accuracy(operation, 5)
        older_accuracy = self._calculate_recent_accuracy(operation, 10, offset=5)
        
        if older_accuracy > 0:
            self.learning_velocity[operation] = (recent_accuracy - older_accuracy) / older_accuracy
    
    def _update_difficulty_adjustment(self, operation):
        """Adjust difficulty based on recent performance"""
        recent_accuracy = self._calculate_recent_accuracy(operation, self.recent_performance_window)
        
        if recent_accuracy > self.mastery_threshold:
            # User is doing well, increase difficulty
            self.difficulty_adjustment[operation] = min(self.difficulty_adjustment[operation] + 0.1, 1.0)
        elif recent_accuracy < self.weakness_threshold:
            # User struggling, decrease difficulty
            self.difficulty_adjustment[operation] = max(self.difficulty_adjustment[operation] - 0.1, -1.0)
        else:
            # Maintain current difficulty
            self.difficulty_adjustment[operation] *= 0.95  # Slight decay towards neutral
    
    def _analyze_learning_patterns(self, operation):
        """Identify learning patterns and preferences"""
        history = self.performance_history[operation]
        if len(history) < 10:
            return
        
        # Time-based patterns
        recent_times = [entry['time'] for entry in history[-10:]]
        avg_time = sum(recent_times) / len(recent_times)
        
        # Accuracy trends
        recent_accuracy = self._calculate_recent_accuracy(operation, 10)
        
        # Store patterns
        self.learning_patterns[operation] = {
            'avg_response_time': avg_time,
            'recent_accuracy': recent_accuracy,
            'preferred_difficulty': self._get_optimal_difficulty(operation),
            'learning_trend': self.learning_velocity.get(operation, 0)
        }
    
    def _calculate_recent_accuracy(self, operation, window_size, offset=0):
        """Calculate accuracy for recent performance"""
        history = self.performance_history[operation]
        if len(history) <= offset:
            return 0
        
        start_idx = max(0, len(history) - window_size - offset)
        end_idx = len(history) - offset if offset > 0 else len(history)
        recent_history = history[start_idx:end_idx]
        
        if not recent_history:
            return 0
        
        correct_count = sum(1 for entry in recent_history if entry['correct'])
        return correct_count / len(recent_history)
    
    def _get_optimal_difficulty(self, operation):
        """Calculate optimal difficulty for operation"""
        base_difficulty = 0.5  # Medium difficulty
        adjustment = self.difficulty_adjustment.get(operation, 0)
        return max(0.1, min(0.9, base_difficulty + adjustment))
    
    def detect_weaknesses(self):
        """Identify operations where user needs more practice"""
        weaknesses = []
        
        for operation in ['+', '-', '×', '÷']:
            accuracy = self._calculate_recent_accuracy(operation, self.recent_performance_window)
            if accuracy < self.weakness_threshold and len(self.performance_history[operation]) >= 5:
                weakness_level = (self.weakness_threshold - accuracy) / self.weakness_threshold
                weaknesses.append({
                    'operation': operation,
                    'accuracy': accuracy,
                    'weakness_level': weakness_level,
                    'recommendation': self._get_weakness_recommendation(operation)
                })
        
        return sorted(weaknesses, key=lambda x: x['weakness_level'], reverse=True)
    
    def _get_weakness_recommendation(self, operation):
        """Generate specific recommendations for weak operations"""
        patterns = self.learning_patterns.get(operation, {})
        avg_time = patterns.get('avg_response_time', 0)
        
        recommendations = []
        
        if avg_time > 10:
            recommendations.append("Pratiquez plus pour améliorer la vitesse")
        
        if operation == '+':
            recommendations.append("Essayez de compter sur vos doigts ou utilisez des objets")
        elif operation == '-':
            recommendations.append("Pensez à la soustraction comme 'enlever' des objets")
        elif operation == '×':
            recommendations.append("Mémorisez les tables de multiplication")
        elif operation == '÷':
            recommendations.append("Pensez à combien de fois un nombre va dans un autre")
        
        return " | ".join(recommendations) if recommendations else "Continuez à pratiquer!"
    
    def generate_smart_question(self, preferred_operation=None):
        """Generate questions targeting weak areas"""
        weaknesses = self.detect_weaknesses()
        
        # If user has weaknesses, focus on them 70% of the time
        if weaknesses and random.random() < 0.7:
            target_operation = weaknesses[0]['operation']
        elif preferred_operation:
            target_operation = preferred_operation
        else:
            target_operation = random.choice(['+', '-', '×', '÷'])
        
        # Get optimal difficulty for this operation
        optimal_difficulty = self._get_optimal_difficulty(target_operation)
        
        # Generate question parameters based on difficulty
        if optimal_difficulty < 0.3:
            # Easy
            min_num, max_num = 1, 5
        elif optimal_difficulty < 0.7:
            # Medium  
            min_num, max_num = 1, 20
        else:
            # Hard
            min_num, max_num = 1, 50
        
        return target_operation, min_num, max_num
    
    def get_personalized_feedback(self, operation, correct, time_taken):
        """Generate AI-powered personalized feedback"""
        patterns = self.learning_patterns.get(operation, {})
        recent_accuracy = self._calculate_recent_accuracy(operation, 5)
        learning_trend = self.learning_velocity.get(operation, 0)
        
        feedback_parts = []
        
        if correct:
            if time_taken < patterns.get('avg_response_time', 10):
                feedback_parts.append("⚡ Excellent temps de réponse!")
            
            if learning_trend > 0.1:
                feedback_parts.append("📈 Vous progressez rapidement!")
            elif recent_accuracy > 0.9:
                feedback_parts.append("🏆 Maîtrise parfaite!")
            else:
                feedback_parts.append("✅ Bonne réponse!")
        else:
            if recent_accuracy < 0.3:
                feedback_parts.append("💪 Ne vous découragez pas, continuez!")
            elif time_taken > 15:
                feedback_parts.append("⏰ Prenez votre temps pour réfléchir")
            else:
                feedback_parts.append("🎯 Presque! Essayez encore")
        
        # Add specific tips
        if operation in self.learning_patterns:
            if patterns.get('recent_accuracy', 0) < 0.5:
                feedback_parts.append(f"💡 Conseil: {self._get_weakness_recommendation(operation)}")
        
        return " ".join(feedback_parts)
    
    def get_next_recommendation(self):
        """Recommend what the user should practice next"""
        weaknesses = self.detect_weaknesses()
        
        if weaknesses:
            strongest_weakness = weaknesses[0]
            return {
                'type': 'weakness',
                'operation': strongest_weakness['operation'],
                'message': f"Concentrez-vous sur {strongest_weakness['operation']} ({strongest_weakness['accuracy']*100:.0f}% de réussite)",
                'specific_tip': strongest_weakness['recommendation']
            }
        
        # Check for operations that need maintenance
        for operation in ['+', '-', '×', '÷']:
            if len(self.performance_history[operation]) == 0:
                return {
                    'type': 'new',
                    'operation': operation,
                    'message': f"Essayez l'opération {operation}",
                    'specific_tip': "Commencez par des problèmes faciles"
                }
        
        # All operations are strong, suggest challenge
        return {
            'type': 'challenge',
            'operation': 'mixed',
            'message': "Excellent! Essayez le mode mixte pour un défi",
            'specific_tip': "Mélangez toutes les opérations pour tester vos compétences"
        }


class AIEnhancedMathGame:
    def __init__(self, root):
        self.root = root
        self.root.title("🤖 Jeu d'apprentissage des maths IA")
        self.root.geometry("750x650")
        self.root.configure(bg='#f0f0f0')
        
        # Game variables
        self.score = 0
        self.total_questions = 0
        self.current_answer = 0
        self.operation = "+"
        self.difficulty = "Adaptatif"
        
        # AI Engine
        self.ai_engine = AILearningEngine()
        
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
        self.ai_recommendations_enabled = True
        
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
        self.generate_ai_question()
        self.update_achievements()
        self.update_challenge_display()
        
        # Show initial AI recommendation
        self.show_ai_recommendation()
        
    def create_widgets(self):
        # Title with AI indicator
        title_label = tk.Label(self.main_frame, text="🤖 Jeu d'apprentissage des maths IA 🧠", 
                              font=('Arial', 16, 'bold'), bg='#f0f0f0', fg='#2c3e50')
        title_label.pack(pady=5)
        
        # AI Status Panel
        self.ai_panel = tk.Frame(self.main_frame, bg='#e8f4f8', relief=tk.RAISED, bd=2)
        self.ai_panel.pack(pady=3, padx=15, fill='x')
        
        self.ai_status_label = tk.Label(self.ai_panel, text="🧠 IA: Analyse en cours...", 
                                       font=('Arial', 9, 'bold'), bg='#e8f4f8', fg='#2980b9')
        self.ai_status_label.pack(pady=3)
        
        self.ai_recommendation_label = tk.Label(self.ai_panel, text="", 
                                              font=('Arial', 8), bg='#e8f4f8', fg='#2980b9', wraplength=650)
        self.ai_recommendation_label.pack(pady=2)
        
        # Score display
        self.score_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        self.score_frame.pack(pady=3)
        
        self.score_label = tk.Label(self.score_frame, text=f"Score : {self.score}/{self.total_questions}", 
                                   font=('Arial', 10), bg='#f0f0f0', fg='#27ae60')
        self.score_label.pack(side=tk.LEFT, padx=5)
        
        # Streak and achievement display
        self.streak_label = tk.Label(self.score_frame, text=f"Série : {self.streak} 🔥", 
                                   font=('Arial', 10), bg='#f0f0f0', fg='#e67e22')
        self.streak_label.pack(side=tk.LEFT, padx=5)
        
        self.achievement_label = tk.Label(self.score_frame, text="", 
                                        font=('Arial', 9), bg='#f0f0f0', fg='#9b59b6')
        self.achievement_label.pack(side=tk.LEFT, padx=5)
        
        # Difficulty selection
        difficulty_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        difficulty_frame.pack(pady=3)
        
        tk.Label(difficulty_frame, text="Difficulté :", font=('Arial', 10), bg='#f0f0f0').pack(side=tk.LEFT)
        
        self.difficulty_var = tk.StringVar(value="Adaptatif")
        difficulty_options = ["Adaptatif", "Facile", "Moyen", "Difficile"]
        difficulty_menu = tk.OptionMenu(difficulty_frame, self.difficulty_var, *difficulty_options, command=self.change_difficulty)
        difficulty_menu.config(bg='#e8f4f8', font=('Arial', 10))
        difficulty_menu.pack(side=tk.LEFT, padx=5)
        
        # Challenge mode selection
        tk.Label(difficulty_frame, text="Mode :", font=('Arial', 10), bg='#f0f0f0').pack(side=tk.LEFT, padx=(10,3))
        
        self.challenge_var = tk.StringVar(value="Normal")
        challenge_options = ["Normal", "Chronométré", "Survie", "Vitesse", "Mixte", "IA Ciblé"]
        challenge_menu = tk.OptionMenu(difficulty_frame, self.challenge_var, *challenge_options, command=self.change_challenge_mode)
        challenge_menu.config(bg='#e8f4f8', font=('Arial', 10))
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
            btn = tk.Button(button_frame, text=f"{op}\n{name}", font=('Arial', 9, 'bold'),
                           bg=color, fg='white', width=10, height=2,
                           command=lambda o=op: self.set_operation(o))
            btn.pack(side=tk.LEFT, padx=3)
        
        # Question display
        self.question_frame = tk.Frame(self.main_frame, bg='white', relief=tk.RAISED, bd=2)
        self.question_frame.pack(pady=10, padx=15, fill='x')
        
        self.question_label = tk.Label(self.question_frame, text="", font=('Arial', 16, 'bold'), 
                                      bg='white', fg='#2c3e50', pady=15)
        self.question_label.pack()
        
        # Timer and lives display (for challenge modes)
        self.challenge_info_frame = tk.Frame(self.main_frame, bg='#f0f0f0')
        self.challenge_info_frame.pack(pady=3)
        
        self.timer_label = tk.Label(self.challenge_info_frame, text="", font=('Arial', 12, 'bold'), 
                                   bg='#f0f0f0', fg='#e74c3c')
        self.timer_label.pack(side=tk.LEFT, padx=5)
        
        self.lives_label = tk.Label(self.challenge_info_frame, text="", font=('Arial', 11), 
                                   bg='#f0f0f0', fg='#e74c3c')
        self.lives_label.pack(side=tk.LEFT, padx=5)
        
        # Learning enhancement frame
        self.learning_frame = tk.Frame(self.main_frame, bg='#fff3cd', relief=tk.RAISED, bd=1)
        self.learning_frame.pack(pady=5, padx=15, fill='x')
        
        self.hint_label = tk.Label(self.learning_frame, text="", font=('Arial', 9), 
                                  bg='#fff3cd', fg='#856404', wraplength=600)
        self.hint_label.pack(pady=5)
        
        self.explanation_label = tk.Label(self.learning_frame, text="", font=('Arial', 9), 
                                         bg='#fff3cd', fg='#856404', wraplength=600)
        self.explanation_label.pack(pady=5)
        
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
        
        ai_btn = tk.Button(button_frame2, text="Conseil IA 🤖", font=('Arial', 10, 'bold'),
                          bg='#2980b9', fg='white', command=self.show_ai_analysis)
        ai_btn.pack(side=tk.LEFT, padx=5)
        
        stats_btn = tk.Button(button_frame2, text="Statistiques", font=('Arial', 10, 'bold'),
                             bg='#9b59b6', fg='white', command=self.show_statistics)
        stats_btn.pack(side=tk.LEFT, padx=5)
        
        exit_btn = tk.Button(button_frame2, text="Quitter le jeu", font=('Arial', 10, 'bold'),
                            bg='#e74c3c', fg='white', command=self.exit_game)
        exit_btn.pack(side=tk.LEFT, padx=5)
    
    def show_ai_recommendation(self):
        """Show AI-powered learning recommendation"""
        if not self.ai_recommendations_enabled:
            return
        
        recommendation = self.ai_engine.get_next_recommendation()
        
        if recommendation['type'] == 'weakness':
            self.ai_status_label.config(text="🎯 IA: Faiblesse détectée", fg='#e74c3c')
            self.ai_recommendation_label.config(
                text=f"{recommendation['message']} - {recommendation['specific_tip']}"
            )
        elif recommendation['type'] == 'challenge':
            self.ai_status_label.config(text="🚀 IA: Prêt pour un défi!", fg='#27ae60')
            self.ai_recommendation_label.config(text=recommendation['message'])
        else:
            self.ai_status_label.config(text="📚 IA: Nouveau défi suggéré", fg='#f39c12')
            self.ai_recommendation_label.config(text=recommendation['message'])
    
    def show_ai_analysis(self):
        """Show detailed AI analysis window"""
        analysis_window = tk.Toplevel(self.root)
        analysis_window.title("🤖 Analyse IA détaillée")
        analysis_window.geometry("600x500")
        analysis_window.configure(bg='#f8f9fa')
        
        # Create notebook for tabs
        notebook = ttk.Notebook(analysis_window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Weaknesses tab
        weakness_frame = ttk.Frame(notebook)
        notebook.add(weakness_frame, text='🎯 Faiblesses détectées')
        
        tk.Label(weakness_frame, text="🤖 Analyse IA des faiblesses", 
                font=('Arial', 14, 'bold'), bg='#f8f9fa').pack(pady=10)
        
        weaknesses = self.ai_engine.detect_weaknesses()
        if weaknesses:
            weakness_text = "Domaines nécessitant plus de pratique:\n\n"
            for i, weakness in enumerate(weaknesses[:3], 1):
                op_names = {"+": "Addition", "-": "Soustraction", "×": "Multiplication", "÷": "Division"}
                weakness_text += f"{i}. {op_names[weakness['operation']]} ({weakness['operation']})\n"
                weakness_text += f"   Précision actuelle: {weakness['accuracy']*100:.1f}%\n"
                weakness_text += f"   Niveau de faiblesse: {'🔴 Critique' if weakness['weakness_level'] > 0.7 else '🟡 Modéré'}\n"
                weakness_text += f"   Recommandation: {weakness['recommendation']}\n\n"
        else:
            weakness_text = "🎉 Félicitations! Aucune faiblesse majeure détectée.\nToutes vos compétences semblent bien maîtrisées."
        
        tk.Label(weakness_frame, text=weakness_text, font=('Arial', 10), 
                bg='#f8f9fa', justify='left', wraplength=550).pack(pady=20)
        
        # Learning patterns tab
        patterns_frame = ttk.Frame(notebook)
        notebook.add(patterns_frame, text='📊 Modèles d\'apprentissage')
        
        tk.Label(patterns_frame, text="🧠 Analyse des modèles d'apprentissage", 
                font=('Arial', 14, 'bold'), bg='#f8f9fa').pack(pady=10)
        
        patterns_text = ""
        for operation in ['+', '-', '×', '÷']:
            patterns = self.ai_engine.learning_patterns.get(operation, {})
            if patterns:
                op_names = {"+": "Addition", "-": "Soustraction", "×": "Multiplication", "÷": "Division"}
                patterns_text += f"\n{op_names[operation]} ({operation}):\n"
                patterns_text += f"  • Temps moyen de réponse: {patterns.get('avg_response_time', 0):.1f}s\n"
                patterns_text += f"  • Précision récente: {patterns.get('recent_accuracy', 0)*100:.1f}%\n"
                patterns_text += f"  • Difficulté optimale: {patterns.get('preferred_difficulty', 0.5)*100:.0f}%\n"
                
                trend = patterns.get('learning_trend', 0)
                if trend > 0.1:
                    patterns_text += f"  • Tendance: 📈 Amélioration rapide (+{trend*100:.1f}%)\n"
                elif trend < -0.1:
                    patterns_text += f"  • Tendance: 📉 Besoin de plus de pratique ({trend*100:.1f}%)\n"
                else:
                    patterns_text += f"  • Tendance: ➡️ Performance stable\n"
        
        if not patterns_text:
            patterns_text = "Pas assez de données pour analyser les modèles d'apprentissage.\nContinuez à pratiquer pour obtenir des analyses plus détaillées!"
        
        tk.Label(patterns_frame, text=patterns_text, font=('Arial', 10), 
                bg='#f8f9fa', justify='left', wraplength=550).pack(pady=20)
        
        # Recommendations tab
        recommendations_frame = ttk.Frame(notebook)
        notebook.add(recommendations_frame, text='💡 Recommandations IA')
        
        tk.Label(recommendations_frame, text="🎯 Recommandations personnalisées", 
                font=('Arial', 14, 'bold'), bg='#f8f9fa').pack(pady=10)
        
        recommendation = self.ai_engine.get_next_recommendation()
        
        rec_text = f"Recommandation principale:\n{recommendation['message']}\n\n"
        rec_text += f"Conseil spécifique:\n{recommendation['specific_tip']}\n\n"
        
        # Additional recommendations
        rec_text += "Conseils supplémentaires:\n"
        rec_text += "• Pratiquez régulièrement 10-15 minutes par jour\n"
        rec_text += "• Concentrez-vous sur une opération à la fois\n"
        rec_text += "• Utilisez les indices lorsque vous êtes bloqué\n"
        rec_text += "• Essayez différents modes de défi pour rester engagé\n"
        
        if self.ai_engine.detect_weaknesses():
            rec_text += "• Travaillez d'abord sur vos faiblesses identifiées\n"
        
        tk.Label(recommendations_frame, text=rec_text, font=('Arial', 10), 
                bg='#f8f9fa', justify='left', wraplength=550).pack(pady=20)

    def set_operation(self, op):
        self.operation = op
        self.generate_ai_question()
        
    def change_difficulty(self, value):
        self.difficulty = value
        self.generate_ai_question()
    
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
        elif mode == "IA Ciblé":
            # AI-targeted mode focuses on weaknesses
            self.mixed_mode = True
            self.ai_recommendations_enabled = True
        else:
            self.timer_mode = False
            self.survival_mode = False
            self.speed_round = False
            self.mixed_mode = False
            
        self.generate_ai_question()
    
    def generate_ai_question(self):
        """Generate AI-powered question based on learning analytics"""
        self.answer_entry.delete(0, tk.END)
        self.hint_label.config(text="")
        self.explanation_label.config(text="")
        self.hint_used = False
        
        # Clear feedback from previous question after delay
        self.root.after(100, lambda: self.feedback_label.config(text=""))
        
        # Choose operation using AI if in adaptive mode or IA Ciblé mode
        if self.difficulty == "Adaptatif" or self.challenge_mode == "IA Ciblé":
            current_op, min_num, max_num = self.ai_engine.generate_smart_question(
                self.operation if not self.mixed_mode else None
            )
        else:
            # Use traditional difficulty selection
            if self.mixed_mode:
                current_op = random.choice(["+", "-", "×", "÷"])
            else:
                current_op = self.operation
            
            min_num, max_num = self.get_number_range()
        
        # Generate question based on operation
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
            mult_max = min(max_num // 2, 12)
            num1 = random.randint(min_num, mult_max)
            num2 = random.randint(min_num, mult_max)
            self.current_answer = num1 * num2
            question = f"{num1} × {num2} = ?"
            
        elif current_op == "÷":
            # Generate division with whole number results
            divisor = random.randint(2, min(max_num, 12))
            quotient = random.randint(min_num, max_num // 2)
            dividend = divisor * quotient
            self.current_answer = quotient
            question = f"{dividend} ÷ {divisor} = ?"
        
        # Store current operation for mixed mode
        self.current_operation = current_op
            
        self.question_label.config(text=question)
        self.answer_entry.focus()
        self.question_start_time = time.time()
        
        # Update AI status
        if self.difficulty == "Adaptatif":
            difficulty_level = self.ai_engine._get_optimal_difficulty(current_op)
            self.ai_status_label.config(
                text=f"🧠 IA: Difficulté adaptée ({difficulty_level*100:.0f}%) pour {current_op}"
            )

    def check_answer(self):
        try:
            user_answer = float(self.answer_entry.get())
            self.total_questions += 1
            
            # Calculate time taken
            time_taken = time.time() - self.question_start_time if self.question_start_time else 0
            
            # Get current operation and difficulty level
            current_op = getattr(self, 'current_operation', self.operation)
            difficulty_level = self.ai_engine._get_optimal_difficulty(current_op) if self.difficulty == "Adaptatif" else 0.5
            
            # Update operation statistics
            self.operation_stats[current_op]["total"] += 1
            self.operation_stats[current_op]["time"].append(time_taken)
            
            # Determine if answer is correct
            is_correct = abs(user_answer - self.current_answer) < 0.01
            
            # Feed data to AI engine
            self.ai_engine.analyze_performance(current_op, is_correct, time_taken, difficulty_level)
            
            if is_correct:
                self.score += 1
                self.total_correct += 1
                self.streak += 1
                self.operation_stats[current_op]["correct"] += 1
                
                # Update best streak
                if self.streak > self.best_streak:
                    self.best_streak = self.streak
                
                # Get AI-powered personalized feedback
                ai_feedback = self.ai_engine.get_personalized_feedback(current_op, True, time_taken)
                self.feedback_label.config(text=ai_feedback, fg='#27ae60')
                
                # Check for achievements
                self.check_achievements()
                
            else:
                self.streak = 0  # Reset streak on wrong answer
                
                # Get AI-powered personalized feedback
                ai_feedback = self.ai_engine.get_personalized_feedback(current_op, False, time_taken)
                base_feedback = f"❌ Incorrect. La réponse est {self.current_answer}"
                self.feedback_label.config(text=f"{base_feedback} - {ai_feedback}", fg='#e74c3c')
                
                # Lose life in survival mode
                self.lose_life()
                
            # Show explanation
            self.show_explanation(user_answer, self.current_answer)
            
            # Update displays
            self.update_displays()
            
            # Update speed round counter
            if self.speed_round and is_correct:
                self.speed_questions += 1
            
            # Update AI recommendation
            self.show_ai_recommendation()
            
            # Save statistics
            self.save_statistics()
            
            # Automatically go to next question after delay
            self.root.after(3000, self.generate_ai_question)  # 3 second delay for AI feedback
            
        except ValueError:
            self.feedback_label.config(text="Veuillez entrer un nombre valide !", fg='#e74c3c')

    # Include all other methods from the original game (with minor adaptations)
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
            return
        
        num1, num2 = self.parse_current_question()
        current_op = getattr(self, 'current_operation', self.operation)
        
        if current_op == "+":
            explanation = f"🎯 Explication: {num1} + {num2} = {correct_answer} (addition)"
        elif current_op == "-":
            explanation = f"🎯 Explication: {num1} - {num2} = {correct_answer} (soustraction)"
        elif current_op == "×":
            explanation = f"🎯 Explication: {num1} × {num2} = {correct_answer} (multiplication)"
        elif current_op == "÷":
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
        elif self.difficulty == "Difficile":
            return 1, 100
        else:  # Adaptatif
            return 1, 25  # Default range for adaptive mode
    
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
        
        # Include all achievement logic from original game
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
        
        # AI-specific achievements
        if self.difficulty == "Adaptatif" and self.total_questions >= 20 and "ai_user" not in self.achievements:
            self.achievements.add("ai_user")
            new_achievements.append("🤖 Utilisateur IA !")
        
        if new_achievements:
            achievement_text = " | ".join(new_achievements)
            self.achievement_label.config(text=achievement_text)
            self.root.after(3000, lambda: self.achievement_label.config(text=""))
    
    def update_achievements(self):
        """Update achievement display on startup"""
        if len(self.achievements) > 0:
            unlocked_count = len(self.achievements)
            display_text = f"Succès débloqués: {unlocked_count}"
            self.achievement_label.config(text=display_text)
    
    def show_statistics(self):
        """Show detailed statistics window"""
        stats_window = tk.Toplevel(self.root)
        stats_window.title("📊 Statistiques détaillées")
        stats_window.geometry("600x500")
        stats_window.configure(bg='#f8f9fa')
        
        # Include all statistics functionality from original game
        notebook = ttk.Notebook(stats_window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Overall statistics tab
        overall_frame = ttk.Frame(notebook)
        notebook.add(overall_frame, text='Statistiques générales')
        
        tk.Label(overall_frame, text="📊 Statistiques Générales", 
                font=('Arial', 16, 'bold'), bg='#f8f9fa').pack(pady=10)
        
        stats_text = f"""
        🎯 Questions totales: {self.total_questions}
        ✅ Bonnes réponses: {self.total_correct}
        📈 Précision: {(self.total_correct/max(self.total_questions,1)*100):.1f}%
        🔥 Meilleure série: {self.best_streak}
        🔥 Série actuelle: {self.streak}
        ⏱️ Temps de jeu: {int((time.time() - self.start_time)/60)} minutes
        🏆 Succès débloqués: {len(self.achievements)}/7
        🤖 Mode IA activé: {'Oui' if self.difficulty == 'Adaptatif' else 'Non'}
        """
        
        tk.Label(overall_frame, text=stats_text, font=('Arial', 12), 
                bg='#f8f9fa', justify='left').pack(pady=20)
    
    def load_statistics(self):
        """Load statistics from file"""
        try:
            if os.path.exists('math_game_ai_stats.json'):
                with open('math_game_ai_stats.json', 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.total_correct = data.get('total_correct', 0)
                    self.best_streak = data.get('best_streak', 0)
                    self.achievements = set(data.get('achievements', []))
                    self.operation_stats = data.get('operation_stats', self.operation_stats)
                    
                    # Load AI engine data
                    if 'ai_data' in data:
                        ai_data = data['ai_data']
                        self.ai_engine.performance_history = defaultdict(list, ai_data.get('performance_history', {}))
                        self.ai_engine.learning_velocity = defaultdict(float, ai_data.get('learning_velocity', {}))
                        self.ai_engine.difficulty_adjustment = defaultdict(float, ai_data.get('difficulty_adjustment', {}))
                        self.ai_engine.learning_patterns = defaultdict(dict, ai_data.get('learning_patterns', {}))
        except Exception as e:
            print(f"Error loading statistics: {e}")
    
    def save_statistics(self):
        """Save statistics to file"""
        try:
            data = {
                'total_correct': self.total_correct,
                'best_streak': self.best_streak,
                'achievements': list(self.achievements),
                'operation_stats': self.operation_stats,
                'ai_data': {
                    'performance_history': dict(self.ai_engine.performance_history),
                    'learning_velocity': dict(self.ai_engine.learning_velocity),
                    'difficulty_adjustment': dict(self.ai_engine.difficulty_adjustment),
                    'learning_patterns': dict(self.ai_engine.learning_patterns)
                }
            }
            with open('math_game_ai_stats.json', 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving statistics: {e}")
    
    def exit_game(self):
        self.save_statistics()  # Save before exiting
        if messagebox.askquestion("Quitter le jeu", "Êtes-vous sûr de vouloir quitter ?") == 'yes':
            self.root.quit()


def main():
    root = tk.Tk()
    game = AIEnhancedMathGame(root)
    root.mainloop()

if __name__ == "__main__":
    main()
