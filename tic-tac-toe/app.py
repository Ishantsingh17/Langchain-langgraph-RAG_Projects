import tkinter as tk
from tkinter import messagebox
import random

class TicTacToeGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("Tic-Tac-Toe")
        self.board = [[" " for _ in range(3)] for _ in range(3)]
        self.current_player = "X"
        self.buttons = [[None for _ in range(3)] for _ in range(3)]
        self.create_widgets()

    def create_widgets(self):
        self.button_frame = tk.Frame(self.master)
        self.button_frame.pack()

        for i in range(3):
            for j in range(3):
                self.buttons[i][j] = tk.Button(
                    self.button_frame,
                    text="",
                    font=("Helvetica", 24),
                    width=5,
                    height=2,
                    command=lambda row=i, col=j: self.on_button_click(row, col),
                )
                self.buttons[i][j].grid(row=i, column=j)

        self.new_game_button = tk.Button(
            self.master, text="New Game", command=self.reset_game
        )
        self.new_game_button.pack()

    def on_button_click(self, row, col):
        if self.board[row][col] == " ":
            self.board[row][col] = self.current_player
            self.buttons[row][col].config(text=self.current_player)

            if self.check_win(self.current_player):
                self.show_winner_message()
            elif self.is_draw():
                self.show_draw_message()
            else:
                self.switch_player()
                if self.current_player == "O":
                    self.computer_move()

    def computer_move(self):
        move = self.find_best_move()
        if move:
            row, col = move
            self.board[row][col] = "O"
            self.buttons[row][col].config(text="O")
            if self.check_win("O"):
                self.show_winner_message()
            elif self.is_draw():
                self.show_draw_message()
            else:
                self.switch_player()

    def find_best_move(self):
        # Check for computer win
        for i in range(3):
            for j in range(3):
                if self.board[i][j] == ' ':
                    self.board[i][j] = 'O'
                    if self.check_win('O'):
                        self.board[i][j] = ' '
                        return (i, j)
                    self.board[i][j] = ' '

        # Check for player win to block
        for i in range(3):
            for j in range(3):
                if self.board[i][j] == ' ':
                    self.board[i][j] = 'X'
                    if self.check_win('X'):
                        self.board[i][j] = ' '
                        return (i, j)
                    self.board[i][j] = ' '

        # Try to take the center
        if self.board[1][1] == ' ':
            return (1, 1)

        # Try to take a corner
        corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
        random.shuffle(corners)
        for r, c in corners:
            if self.board[r][c] == ' ':
                return (r, c)

        # Try to take a side
        sides = [(0, 1), (1, 0), (1, 2), (2, 1)]
        random.shuffle(sides)
        for r, c in sides:
            if self.board[r][c] == ' ':
                return (r, c)
        
        return None

    def check_win(self, player):
        for i in range(3):
            if all([self.board[i][j] == player for j in range(3)]) or \
               all([self.board[j][i] == player for j in range(3)]):
                return True
        if all([self.board[i][i] == player for i in range(3)]) or \
           all([self.board[i][2 - i] == player for i in range(3)]):
            return True
        return False

    def is_draw(self):
        for row in self.board:
            if " " in row:
                return False
        return True

    def switch_player(self):
        self.current_player = "O" if self.current_player == "X" else "X"

    def show_winner_message(self):
        winner = "Player" if self.current_player == "X" else "Computer"
        messagebox.showinfo("Game Over", f"{winner} wins!")
        self.disable_buttons()

    def show_draw_message(self):
        messagebox.showinfo("Game Over", "It's a draw!")
        self.disable_buttons()

    def disable_buttons(self):
        for i in range(3):
            for j in range(3):
                self.buttons[i][j].config(state=tk.DISABLED)

    def reset_game(self):
        self.board = [[" " for _ in range(3)] for _ in range(3)]
        self.current_player = "X"
        for i in range(3):
            for j in range(3):
                self.buttons[i][j].config(text="", state=tk.NORMAL)

if __name__ == "__main__":
    root = tk.Tk()
    app = TicTacToeGUI(root)
    root.mainloop()