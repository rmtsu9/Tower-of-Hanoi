import tkinter as tk
from tkinter import ttk, messagebox
import math
import functools


# Frame-Stewart DP for minimal move counts
@functools.lru_cache(maxsize=None)
def frame_stewart(n_disks, k_pegs):
    if n_disks <= 0:
        return 0
    if n_disks == 1:
        return 1
    if k_pegs <= 2:
        return float('inf')
    if k_pegs == 3:
        return (1 << n_disks) - 1
    best = float('inf')
    for t in range(1, n_disks):
        cost = 2 * frame_stewart(t, k_pegs) + frame_stewart(n_disks - t, k_pegs - 1)
        if cost < best:
            best = cost
    return best

class TowerOfHanoi:
    def __init__(self, root):
        self.root = root
        self.root.title("Tower of Hanoi")
        # Variables
        self.num_disks = tk.IntVar(value=3)
        self.num_towers = tk.IntVar(value=3)
        self.moves = 0
        self.min_moves = 0
        self.towers = []
        self.selected_disk = None
        self.selected_tower = None
        self.tower_buttons = []
        self.tower_button_windows = []
        # GUI Elements
        self.setup_gui()

    def setup_gui(self):
        # Frame for controls
        control_frame = ttk.Frame(self.root)
        control_frame.pack(pady=10)
        # Disks selection
        ttk.Label(control_frame, text="Number of Disks (2-8):").grid(row=0, column=0, padx=5)
        self.disks_spin = ttk.Spinbox(control_frame, from_=2, to=8, textvariable=self.num_disks, width=5)
        self.disks_spin.grid(row=0, column=1, padx=5)
        # Towers selection
        ttk.Label(control_frame, text="Number of Towers (3-5):").grid(row=0, column=2, padx=5)
        self.towers_spin = ttk.Spinbox(control_frame, from_=3, to=5, textvariable=self.num_towers, width=5)
        self.towers_spin.grid(row=0, column=3, padx=5)
        # Start button
        self.start_btn = ttk.Button(control_frame, text="Start Game", command=self.start_game)
        self.start_btn.grid(row=0, column=4, padx=5)
        # Solve button
        self.solve_btn = ttk.Button(control_frame, text="Solve", command=self.show_solution, state=tk.DISABLED)
        self.solve_btn.grid(row=0, column=5, padx=5)
        # Info labels
        info_frame = ttk.Frame(self.root)
        info_frame.pack(pady=5)
        self.moves_label = ttk.Label(info_frame, text="Moves: 0")
        self.moves_label.pack(side=tk.LEFT, padx=10)
        self.min_moves_label = ttk.Label(info_frame, text="Minimum Moves: 0")
        self.min_moves_label.pack(side=tk.LEFT, padx=10)
        # Canvas
        self.canvas = tk.Canvas(self.root, width=600, height=400, bg='white')
        self.canvas.pack(pady=10)
        # Solution text
        self.solution_text = tk.Text(self.root, height=10, width=80, state=tk.DISABLED)
        self.solution_text.pack(pady=5)

    def start_game(self):
        # Initialize game
        self.moves = 0
        self.update_labels()
        self.towers = [[] for _ in range(self.num_towers.get())]
        for i in range(self.num_disks.get(), 0, -1):
            self.towers[0].append(i)
        self.selected_disk = None
        self.selected_tower = None
        self.solve_btn.config(state=tk.NORMAL)
        self.draw_game()
        # Buttons are created on the canvas by draw_game via update_tower_buttons

    def draw_game(self):
        self.canvas.delete("all")
        width = 600
        height = 400
        tower_width = width // (self.num_towers.get() + 1)
        peg_height = height - 100
        disk_height = 20
        max_disk_width = tower_width - 20
        for i in range(self.num_towers.get()):
            x = (i + 1) * tower_width
            # Draw peg
            self.canvas.create_line(x, height - 50, x, height - 50 - peg_height, width=5, fill='black')
            # Draw base
            self.canvas.create_line(x - tower_width//2, height - 50, x + tower_width//2, height - 50, width=3, fill='black')
            # Draw disks
            for j, disk in enumerate(self.towers[i]):
                disk_width = max_disk_width * disk // self.num_disks.get()
                y = height - 50 - (j + 1) * disk_height
                color = ['red', 'green', 'blue', 'yellow', 'purple', 'orange'][disk % 6]
                self.canvas.create_rectangle(x - disk_width//2, y, x + disk_width//2, y + disk_height, fill=color)
                self.canvas.create_text(x, y + disk_height//2, text=str(disk), fill='white')
                if self.selected_tower == i and self.selected_disk == disk:
                    self.canvas.create_rectangle(x - disk_width//2 - 3, y - 3, x + disk_width//2 + 3, y + disk_height + 3, outline='yellow', width=3)
        # Bind clicks
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        # Place tower buttons on the canvas (recreate after redraw)
        self.update_tower_buttons()

    def on_canvas_click(self, event):
        tower_width = 600 // (self.num_towers.get() + 1)
        tower = event.x // tower_width - 1
        if 0 <= tower < self.num_towers.get():
            if self.selected_tower is None:
                if self.towers[tower]:
                    self.selected_tower = tower
                    self.selected_disk = self.towers[tower][-1]
                    self.draw_game()
            elif tower == self.selected_tower:
                self.selected_tower = None
                self.selected_disk = None
                self.draw_game()

    def update_labels(self):
        self.moves_label.config(text=f"Moves: {self.moves}")
        self.min_moves = self.calculate_min_moves()
        self.min_moves_label.config(text=f"Minimum Moves: {self.min_moves}")

    def calculate_min_moves(self):
        n = self.num_disks.get()
        k = self.num_towers.get()
        return frame_stewart(n, k)

    def check_win(self):
        if len(self.towers[-1]) == self.num_disks.get():
            messagebox.showinfo("Congratulations", f"You won in {self.moves} moves!")
            # Reset the game after the user dismisses the dialog
            self.start_game()

    def move_to_tower(self, tower):
        if self.selected_tower is not None and self.selected_disk is not None:
            if tower == self.selected_tower:
                self.selected_tower = None
                self.selected_disk = None
                self.draw_game()
            elif not self.towers[tower] or self.towers[tower][-1] > self.selected_disk:
                # Move
                disk = self.towers[self.selected_tower].pop()
                self.towers[tower].append(disk)
                self.moves += 1
                self.update_labels()
                self.check_win()
                self.selected_tower = None
                self.selected_disk = None
                self.draw_game()
            else:
                messagebox.showerror("Invalid Move", "Cannot place larger disk on smaller disk")
                self.selected_tower = None
                self.selected_disk = None
        else:
            # Select disk from this tower
            if self.towers[tower]:
                self.selected_tower = tower
                self.selected_disk = self.towers[tower][-1]
                self.draw_game()

    def update_tower_buttons(self):
        # Remove previous button windows and widgets
        for win in getattr(self, 'tower_button_windows', []):
            try:
                self.canvas.delete(win)
            except Exception:
                pass
        for btn in getattr(self, 'tower_buttons', []):
            try:
                btn.destroy()
            except Exception:
                pass
        self.tower_buttons = []
        self.tower_button_windows = []

        # Compute positions matching draw_game's peg x positions
        width = 600
        tower_width = width // (self.num_towers.get() + 1)
        top_y = 60  # Y coordinate above pegs to place buttons
        for i in range(self.num_towers.get()):
            x = (i + 1) * tower_width
            # create a small button placed on the canvas above each peg
            btn = ttk.Button(self.root, text=f"Tower {i+1}", command=lambda idx=i: self.move_to_tower(idx))
            win = self.canvas.create_window(x, top_y, window=btn)
            self.tower_buttons.append(btn)
            self.tower_button_windows.append(win)

    def show_solution(self):
        source = 0
        target = self.num_towers.get() - 1
        # aux pegs = all pegs except source and target
        aux_pegs = [i for i in range(self.num_towers.get()) if i not in (source, target)]
        solution = self.solve_hanoi(self.num_disks.get(), source, target, aux_pegs)
        self.solution_text.config(state=tk.NORMAL)
        self.solution_text.delete(1.0, tk.END)
        # If solution length doesn't match computed minimum, show a note
        if not solution:
            self.solution_text.insert(tk.END, "Solution algorithm not available.\n")
        elif len(solution) != self.calculate_min_moves():
            self.solution_text.insert(tk.END, "Note: generated solution length differs from computed minimum (may not be optimal).\n\n")
        for move in solution:
            self.solution_text.insert(tk.END, f"Move disk {move[0]} from tower {move[1]+1} to tower {move[2]+1}\n")
        self.solution_text.config(state=tk.DISABLED)

    def solve_hanoi(self, n, source, target, aux, base=0):
        # Generate an optimal move sequence using Frame-Stewart choices
        # base is the offset to convert local disk numbers (1..n) to global (base+1 .. base+n)
        if n <= 0:
            return []
        if n == 1:
            return [(base + 1, source, target)]
        if not aux:
            return []

        k = 2 + len(aux)
        # classical 3-peg solution
        if k == 3:
            aux_peg = aux[0]
            moves = []
            moves.extend(self.solve_hanoi(n-1, source, aux_peg, [target], base=base))
            moves.append((base + n, source, target))
            moves.extend(self.solve_hanoi(n-1, aux_peg, target, [source], base=base))
            return moves

        # For k>3 use Frame-Stewart split: choose t to minimize cost
        best_t = 1
        best_cost = float('inf')
        for t in range(1, n):
            cost = 2 * frame_stewart(t, k) + frame_stewart(n - t, k - 1)
            if cost < best_cost:
                best_cost = cost
                best_t = t

        aux_peg = aux[0]
        remaining_aux = aux[1:]
        moves = []
        # move best_t smallest (global ids base+1 .. base+best_t) to aux_peg using all k pegs
        moves.extend(self.solve_hanoi(best_t, source, aux_peg, remaining_aux + [target], base=base))
        # move the remaining n-best_t larger disks (global ids base+best_t+1 .. base+n) to target using k-1 pegs
        moves.extend(self.solve_hanoi(n - best_t, source, target, remaining_aux, base=base + best_t))
        # move the best_t disks from aux_peg to target using all k pegs
        moves.extend(self.solve_hanoi(best_t, aux_peg, target, remaining_aux + [source], base=base))
        return moves

if __name__ == "__main__":
    root = tk.Tk()
    app = TowerOfHanoi(root)
    root.mainloop()