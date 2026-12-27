"""Запуск: python main.py. Python 3.10+, Tkinter, SQLite."""
import sqlite3
import time
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from logic import SnakeGame
from storage import Repository

SPEEDS = {'Низкая': 180, 'Средняя': 120, 'Высокая': 75}
BG, PANEL, TEXT, GREEN = '#101c25', '#1d303c', '#edf5f2', '#8de083'

class SnakeApp(tk.Tk):
    def __init__(self, db_path=None):
        super().__init__()
        self.title('Змейка — курсовой проект')
        self.configure(bg=BG)
        self.resizable(False, False)
        self.game = SnakeGame()
        self.repo = None
        self.db_path = db_path or Path(__file__).resolve().with_name('snake.db')
        try:
            self.repo = Repository(self.db_path)
        except (sqlite3.Error, OSError) as error:
            messagebox.showwarning('История недоступна', str(error), parent=self)
        self.job = None
        self.elapsed = 0.0
        self.segment_start = None
        self.saved = False
        self.speed = tk.StringVar(value='Средняя')
        self.info = tk.StringVar()
        tk.Label(self, text='ЗМЕЙКА', bg=BG, fg=GREEN, font=('Arial', 26, 'bold')).pack(anchor='w', padx=22, pady=(16, 4))
        tk.Label(self, text='Собирайте еду. Планируйте следующий поворот.', bg=BG, fg=TEXT).pack(anchor='w', padx=22)
        bar = tk.Frame(self, bg=BG)
        bar.pack(padx=20, pady=12)
        for text, command in [('Новая игра', self.new_game), ('Старт / пауза', self.toggle), ('История', self.history)]:
            ttk.Button(bar, text=text, command=command).pack(side='left', padx=3)
        self.speed_box = ttk.Combobox(bar, textvariable=self.speed, values=list(SPEEDS), width=10, state='readonly')
        self.speed_box.pack(side='left', padx=6)
        tk.Label(self, textvariable=self.info, bg=PANEL, fg=TEXT, pady=10).pack(fill='x', padx=22)
        self.canvas = tk.Canvas(self, width=500, height=500, bg=BG, highlightthickness=0)
        self.canvas.pack(padx=22, pady=12)
        tk.Label(self, text='Стрелки или WASD — движение  •  Пробел — старт / пауза\nN — новая игра  •  Столкновение со стеной или телом завершает партию', bg=BG, fg=TEXT, pady=8).pack()
        self.bind('<KeyPress>', self.key)
        self.bind('<FocusOut>', self.focus_out)
        self.protocol('WM_DELETE_WINDOW', self.close)
        self.draw()

    def key(self, event):
        mapping = {'w':'Up','a':'Left','s':'Down','d':'Right','ц':'Up','ф':'Left','ы':'Down','в':'Right'}
        if event.keysym == 'space':
            self.toggle()
            return 'break'
        if event.keysym.lower() == 'n':
            self.new_game()
            return 'break'
        self.game.turn(mapping.get(event.char.lower(), event.keysym))

    def seconds(self):
        return int(self.elapsed + (time.monotonic()-self.segment_start if self.segment_start is not None else 0))

    def stop_clock(self):
        if self.segment_start is not None:
            self.elapsed += time.monotonic()-self.segment_start
            self.segment_start = None

    def cancel(self):
        if self.job is not None:
            self.after_cancel(self.job)
            self.job = None

    def focus_out(self, event):
        if self.game.state == 'running':
            self.toggle()

    def toggle(self):
        if self.game.state in ('lost', 'won'):
            return
        if self.game.state == 'running':
            self.game.pause()
            self.stop_clock()
            self.cancel()
        else:
            if self.game.state == 'ready':
                self.game.start()
                self.speed_box.configure(state='disabled')
            else:
                self.game.pause()
            self.segment_start = time.monotonic()
            self.job = self.after(SPEEDS[self.speed.get()], self.tick)
        self.canvas.focus_set()
        self.draw()

    def tick(self):
        self.job = None
        state = self.game.step()
        if state in ('lost', 'won'):
            self.stop_clock()
            self.persist('Победа' if state == 'won' else 'Поражение')
            self.speed_box.configure(state='readonly')
        elif state == 'running':
            self.job = self.after(SPEEDS[self.speed.get()], self.tick)
        self.draw()

    def persist(self, result):
        if self.saved:
            return
        self.saved = True
        if self.repo:
            try:
                self.repo.save(self.game.score, self.seconds(), self.speed.get(), result)
            except (sqlite3.Error, OSError) as error:
                messagebox.showwarning('Результат не сохранён', str(error), parent=self)

    def new_game(self):
        self.cancel()
        self.stop_clock()
        if self.game.state in ('running', 'paused'):
            self.persist('Прервана')
        self.game.reset()
        self.elapsed, self.segment_start, self.saved = 0.0, None, False
        self.speed_box.configure(state='readonly')
        self.canvas.focus_set()
        self.draw()

    def draw(self):
        self.canvas.delete('all')
        for i in range(21):
            self.canvas.create_line(i*25,0,i*25,500,fill=PANEL)
            self.canvas.create_line(0,i*25,500,i*25,fill=PANEL)
        for i, (x,y) in enumerate(self.game.snake):
            self.canvas.create_rectangle(x*25+2,y*25+2,x*25+23,y*25+23,fill=GREEN if i==0 else '#459868',outline='')
        if self.game.food:
            x,y = self.game.food
            self.canvas.create_oval(x*25+4,y*25+4,x*25+21,y*25+21,fill='#ffb46a',outline='')
        labels = {'ready':'Нажмите «Старт»','paused':'Пауза','lost':'Игра окончена','won':'Победа! Поле заполнено'}
        if self.game.state in labels:
            self.canvas.create_rectangle(40,210,460,290,fill=PANEL,outline=GREEN)
            self.canvas.create_text(250,250,text=labels[self.game.state],fill=TEXT,font=('Arial',22,'bold'))
        self.info.set(f'Счёт: {self.game.score}     Длина: {len(self.game.snake)}     Время: {self.seconds()} с')

    def history(self):
        if self.game.state == 'running':
            self.toggle()
        if not self.repo:
            messagebox.showinfo('История', 'База данных недоступна', parent=self)
            return
        try:
            rows = self.repo.history()
        except sqlite3.Error as error:
            messagebox.showerror('Ошибка базы данных', str(error), parent=self)
            return
        window = tk.Toplevel(self)
        window.title('История — последние 50 партий')
        table = ttk.Treeview(window, columns=('score','time','speed','result','date'), show='headings', height=12)
        for col, title in zip(table['columns'], ['Счёт','Секунды','Скорость','Результат','Дата']):
            table.heading(col, text=title)
            table.column(col, width=140 if col=='date' else 100)
        table.pack(fill='both', expand=True, padx=12, pady=12)
        for row in rows:
            table.insert('', 'end', values=row)

    def close(self):
        self.cancel()
        self.stop_clock()
        if self.game.state in ('running','paused'):
            self.persist('Прервана')
        self.destroy()

if __name__ == '__main__':
    SnakeApp().mainloop()
