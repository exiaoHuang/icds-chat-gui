# minesweeper.py
import tkinter as tk
from tkinter import messagebox
import random
import time
from leaderboard import Leaderboard
from tkinter import *
from tkinter import font
from tkinter import ttk

class Minesweeper:
    def __init__(self, root, on_close_callback,username,rows,cols,mines):
        self.root = root
        self.on_close_callback = on_close_callback
        self.root.geometry("500x600")
        self.root.resizable(False, False)
        self.username = username
        self.rows = rows
        self.cols = cols
        self.mines = mines
        self.root.title(f"Minesweeper - Player: {username}")
        self.root.geometry(f"{self.cols * 30}x{self.rows * 30 + 100}")  # Adjust width/height dynamically

        # Game variables

        self.flags = set()
        self.revealed = set()
        self.mine_positions = set()
        self.first_click = True
        self.game_over = False
        
        # Create UI elements
        self.create_header()
        self.create_board()
        self.create_buttons()
        
        # Start timer
        self.timer = 0
        self.running = True
        self.start_time = time.time()
        self.update_timer()
        
        # Handle window close
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def create_header(self):
        # Create header frame
        self.header_frame = tk.Frame(self.root)
        self.header_frame.pack(pady=10)
        
        # Create timer label
        self.timer_label = tk.Label(
            self.header_frame, 
            text="Time: 0", 
            font=("Helvetica", 14)
        )
        self.timer_label.pack(side=tk.LEFT, padx=20)
        
        # Create mines counter
        self.mines_label = tk.Label(
            self.header_frame, 
            text=f"Mines: {self.mines}", 
            font=("Helvetica", 14)
        )
        self.mines_label.pack(side=tk.RIGHT, padx=20)

    def create_board(self):
        # Initialize game board
        self.board = [[0 for _ in range(self.cols)] for _ in range(self.rows)]

    def create_buttons(self):

        button_width = max(1, 50 // self.cols)  # Adjust width to fit columns
        button_height = max(1, 30 // self.rows)  # Adjust height to fit rows
        # Create game grid frame
        self.game_frame = tk.Frame(self.root)
        self.game_frame.pack()

        # Create grid of buttons
        self.buttons = []
        for r in range(self.rows):
            row_buttons = []
            for c in range(self.cols):
                btn = tk.Button(
                    self.game_frame,
                    width=button_width,
                    height=button_height,
                    command=lambda r=r, c=c: self.reveal_cell(r, c)
                )
                btn.bind("<Button-3>", lambda event, r=r, c=c: self.flag_cell(r, c))
                btn.grid(row=r, column=c)
                btn.bind("<Double-Button-1>", lambda event, r=r, c=c: self.flag_cell(r, c))
                row_buttons.append(btn)
            self.buttons.append(row_buttons)

        for r in range(self.rows):
                self.game_frame.grid_rowconfigure(r, weight=1)
        for c in range(self.cols):
                self.game_frame.grid_columnconfigure(c, weight=1)

    def place_mines(self, first_row, first_col):
        # Place mines avoiding first click
        while len(self.mine_positions) < self.mines:
            r, c = random.randint(0, self.rows - 1), random.randint(0, self.cols - 1)
            outside_safe_area = abs(r - first_row) > 1 or abs(c - first_col) > 1
            if (r, c) not in self.mine_positions and outside_safe_area:
                self.mine_positions.add((r, c))
                self.board[r][c] = -1
                self.update_neighbors(r, c)

    def update_neighbors(self, row, col):
        # Update numbers in neighboring cells
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                new_row, new_col = row + dr, col + dc
                if 0 <= new_row < self.rows and 0 <= new_col < self.cols and \
                   self.board[new_row][new_col] != -1:
                    self.board[new_row][new_col] += 1

    def reveal_cell(self, row, col):

        if self.game_over or (row, col) in self.flags:
            return

        if self.first_click:
            self.first_click = False
            self.place_mines(row, col)

        if (row, col) in self.mine_positions:
            self.game_over = True
            messagebox.showerror("Game Over", "You clicked on a mine! Better luck next time.")
            self.show_leaderboard()  # 调用方法显示排行榜
            self.on_close()

        self.flood_fill(row, col)
        if len(self.revealed) == self.rows * self.cols - self.mines:
            self.game_over = True
            final_time = int(time.time() - self.start_time)
            messagebox.showinfo("Congratulations!",
                                f"You won!\nTime: {final_time} seconds")

            # 添加到排行榜
            Leaderboard.update(self.username, final_time)
            self.show_leaderboard()
            self.on_close()

    def game_over(self, win):
        self.game_over = True
        if win:
            messagebox.showinfo("Game Over", f"Congratulations {self.username}, You Won!")
        else:
            messagebox.showinfo("Game Over", f"Sorry {self.username}, You Lost!")

        # 更新排行榜并显示
        leaderboard = Leaderboard()
        Leaderboard.update(self.username, self.get_score())
        leaderboard.display()

    def get_score(self):
        # 定义如何计算得分，例如基于时间和已揭示的单元格
        return len(self.revealed) - len(self.flags)
    def show_leaderboard(self):
        leaderboard_window = Toplevel(self.root.master)
        leaderboard_window.title("Leaderboard")
        leaderboard_window.geometry("400x400")
        leaderboard_window.configure(bg="white")
        leaderboard = Leaderboard.load()

        Label(
            leaderboard_window, text="Leaderboard", font=("Helvetica", 16, "bold"),
            bg="white", fg="black"
        ).pack(pady=10)

        for idx, entry in enumerate(leaderboard, start=1):
            text = f"{idx}. {entry['username']} - {entry['time']} seconds"
            Label(
                leaderboard_window, text=text, font=("Helvetica", 12),
                bg="white", fg="black"
            ).pack(anchor="w", padx=20)

        ok_button = Button(
            leaderboard_window, text="OK", font=("Helvetica", 14, "bold"),
            fg="black", bg="white", activebackground="#2980B9", command=leaderboard_window.destroy
        )
        ok_button.pack(pady=20)
    def flood_fill(self, row, col):
        if self.game_over:
            return

        if not (0 <= row < self.rows and 0 <= col < self.cols) or \
           (row, col) in self.revealed or (row, col) in self.flags:
            return

        self.revealed.add((row, col))
        self.buttons[row][col].config(
            relief=tk.SUNKEN,
            state=tk.DISABLED
        )

        if self.board[row][col] > 0:
            self.buttons[row][col].config(
                text=str(self.board[row][col]),
                disabledforeground=self.get_number_color(self.board[row][col])
            )
        elif self.board[row][col] == 0:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    self.flood_fill(row + dr, col + dc)

    def flag_cell(self, row, col, event=None):
        if self.game_over or (row, col) in self.revealed:
            return

        if (row, col) in self.flags:
            self.flags.remove((row, col))
            self.buttons[row][col].config(text="")
        else:
            self.flags.add((row, col))
            self.buttons[row][col].config(text="🚩")
        
        self.mines_label.config(
            text=f"Mines: {self.mines - len(self.flags)}"
        )

    def show_all_mines(self):
        for row, col in self.mine_positions:
            self.buttons[row][col].config(
                text="💣",
                relief=tk.SUNKEN,
                state=tk.DISABLED
            )

    def get_number_color(self, number):
        colors = {
            1: "blue",
            2: "green",
            3: "red",
            4: "purple",
            5: "maroon",
            6: "turquoise",
            7: "black",
            8: "gray"
        }
        return colors.get(number, "black")

    def update_timer(self):
        if self.running and not self.game_over:
            self.timer = int(time.time() - self.start_time)
            self.timer_label.config(text=f"Time: {self.timer}")
            self.root.after(1000, self.update_timer)

    def on_close(self):
        self.running = False
        if self.on_close_callback:
            self.on_close_callback()
        else:
            self.root.destroy()

