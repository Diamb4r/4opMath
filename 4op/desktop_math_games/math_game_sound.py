import tkinter as tk
import threading
import pygame
from playsound import playsound
import os
import time
from tkinter import messagebox
from math_game import MathGame as BaseMathGame

# Dictionnaire des fichiers sonores (à placer dans le même dossier)
SOUND_FILES = {
    'title': 'title.wav',
    'success': 'success.wav',
    'error': 'error.wav',
    'achievement': 'achievement.wav',
    'alert': 'alert.wav',
    'click': 'click.wav',
}

def play_sound(name):
    file = SOUND_FILES.get(name)
    if file and os.path.exists(file):
        threading.Thread(target=lambda: playsound(file, block=False)).start()

def play_title_loop():
    if os.path.exists(SOUND_FILES['title']):
        pygame.mixer.music.load(SOUND_FILES['title'])
        pygame.mixer.music.play(-1)

def stop_title_loop():
    pygame.mixer.music.stop()

class MathGameSound(BaseMathGame):
    def __init__(self, root):
        pygame.mixer.init()
        super().__init__(root)
        play_title_loop()

    def check_answer(self):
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
            self.save_statistics()
            self.root.after(2500, self.generate_question)
        except ValueError:
            stop_title_loop()
            play_sound('error')
            threading.Timer(0.8, play_title_loop).start()
            self.feedback_label.config(text="Veuillez entrer un nombre valide !", fg='#e74c3c')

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

def main():
    root = tk.Tk()
    game = MathGameSound(root)
    play_title_loop()
    root.mainloop()

if __name__ == "__main__":
    main()