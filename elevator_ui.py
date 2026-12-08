"""
elevator_ui.py
--------------
Tkinter-based Graphical User Interface & Live DFA Visualizer for the
JKUAT Towers Elevator Automaton.

Integrates with `ElevatorDFA` from `elevator.py` to demonstrate both:
1. Physical elevator simulation (cab movement & door animation).
2. Theory of Computing DFA execution (live state diagram & transition log).
"""

import tkinter as tk
from tkinter import messagebox
from elevator import ElevatorDFA


class ElevatorVisualizerApp:
    """
    Main GUI Controller for the JKUAT Towers Elevator DFA Simulator.
    """

    # Color Palette (Modern Dark Theme)
    BG_DARK = "#0F172A"       # Deep slate background
    PANEL_BG = "#1E293B"      # Card/panel background
    ACCENT_BLUE = "#38BDF8"   # Active state / highlight
    ACCENT_GREEN = "#22C55E"  # Door open / accepted status
    ACCENT_AMBER = "#F59E0B"  # Moving / transitioning status
    TEXT_LIGHT = "#F8FAFC"    # Primary text
    TEXT_MUTED = "#94A3B8"    # Secondary text
    SHAFT_BG = "#020617"      # Elevator shaft interior

    # Mapping between DFA states, floor numbers, and Y-coordinates on the shaft canvas
    FLOOR_MAP = {
        'C': {'floor': '2', 'label': 'Floor 2 (Door C)', 'y': 60},
        'B': {'floor': '1', 'label': 'Floor 1 (Door B)', 'y': 190},
        'A': {'floor': '0', 'label': 'Floor 0 (Door A)', 'y': 320},
    }

    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("JKUAT Towers Elevator — DFA Automaton Simulator")
        self.root.geometry("980x660")
        self.root.configure(bg=self.BG_DARK)
        self.root.resizable(False, False)

        # Initialize the underlying DFA engine from elevator.py
        self.dfa = ElevatorDFA()
        self.is_animating = False
        self.current_cab_y = self.FLOOR_MAP[self.dfa.current_state]['y']
        self.door_open_width = 0  # Tracks sliding door animation (0 = closed, 35 = open)

        # Build UI layout
        self._build_header()
        self._build_main_workspace()
        self._build_control_panel()

        # Render initial DFA state and elevator position
        self._draw_dfa_diagram(active_state=self.dfa.current_state)
        self._log_transition("SYSTEM", f"Initialized at Start State q0 = {self.dfa.start_state} (Floor 0)")

    # =========================================================================
    # UI CONSTRUCTION METHODS
    # =========================================================================

    def _build_header(self):
        """Builds the top title bar displaying the formal 5-tuple definition."""
        header = tk.Frame(self.root, bg=self.PANEL_BG, pady=12, padx=20)
        header.pack(fill=tk.X)

        tk.Label(
            header,
            text="JKUAT TOWERS ELEVATOR — DFA SIMULATOR",
            font=("Segoe UI", 16, "bold"),
            fg=self.ACCENT_BLUE,
            bg=self.PANEL_BG
        ).pack(side=tk.LEFT)

        tk.Label(
            header,
            text="M = ({A, B, C}, {0, 1, 2}, δ, A, {A, B, C})",
            font=("Consolas", 11, "bold"),
            fg=self.TEXT_MUTED,
            bg=self.PANEL_BG
        ).pack(side=tk.RIGHT)

    def _build_main_workspace(self):
        """Creates the two-column workspace: Elevator Shaft (Left) & DFA Graph (Right)."""
        workspace = tk.Frame(self.root, bg=self.BG_DARK, padx=20, pady=15)
        workspace.pack(fill=tk.BOTH, expand=True)

        # --- LEFT PANEL: Elevator Shaft Simulation ---
        left_frame = tk.LabelFrame(
            workspace, text=" Physical Elevator Shaft ",
            font=("Segoe UI", 11, "bold"), fg=self.TEXT_LIGHT,
            bg=self.PANEL_BG, bd=1, relief=tk.SOLID, padx=15, pady=10
        )
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        self.shaft_canvas = tk.Canvas(
            left_frame, width=360, height=400, bg=self.SHAFT_BG, highlightthickness=0
        )
        self.shaft_canvas.pack()
        self._init_shaft_graphics()

        # --- RIGHT PANEL: Live DFA State Diagram & Transition Log ---
        right_frame = tk.LabelFrame(
            workspace, text=" Live DFA State Automaton ",
            font=("Segoe UI", 11, "bold"), fg=self.TEXT_LIGHT,
            bg=self.PANEL_BG, bd=1, relief=tk.SOLID, padx=15, pady=10
        )
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))

        self.dfa_canvas = tk.Canvas(
            right_frame, width=480, height=250, bg=self.SHAFT_BG, highlightthickness=0
        )
        self.dfa_canvas.pack(pady=(0, 10))

        # Status badge showing current state & last transition
        self.status_label = tk.Label(
            right_frame,
            text="Current State: A (Floor 0) | Status: IDLE (Doors Closed)",
            font=("Consolas", 10, "bold"),
            fg=self.ACCENT_GREEN,
            bg=self.PANEL_BG
        )
        self.status_label.pack(anchor="w", pady=(0, 5))

        # Scrollable Transition Log
        self.log_box = tk.Text(
            right_frame, height=7, width=58, bg=self.SHAFT_BG,
            fg=self.TEXT_LIGHT, font=("Consolas", 9), state=tk.DISABLED, bd=0, padx=8, pady=6
        )
        self.log_box.pack(fill=tk.X)

    def _build_control_panel(self):
        """Builds the bottom control deck: Floor Buttons & Sequence Input."""
        controls = tk.Frame(self.root, bg=self.PANEL_BG, pady=12, padx=20)
        controls.pack(fill=tk.X, side=tk.BOTTOM)

        # Single Floor Call Buttons
        btn_frame = tk.Frame(controls, bg=self.PANEL_BG)
        btn_frame.pack(side=tk.LEFT)

        tk.Label(
            btn_frame, text="Press Floor Button:", font=("Segoe UI", 10, "bold"),
            fg=self.TEXT_LIGHT, bg=self.PANEL_BG
        ).pack(side=tk.LEFT, padx=(0, 10))

        for symbol, label in [('0', 'Floor 0 (Door A)'), ('1', 'Floor 1 (Door B)'), ('2', 'Floor 2 (Door C)')]:
            tk.Button(
                btn_frame, text=label, font=("Segoe UI", 10, "bold"),
                bg=self.ACCENT_BLUE, fg="#0F172A", activebackground="#7DD3FC",
                relief=tk.FLAT, padx=12, pady=6, cursor="hand2",
                command=lambda s=symbol: self.handle_single_floor(s)
            ).pack(side=tk.LEFT, padx=5)

        # Multi-Floor DFA Sequence Tester
        seq_frame = tk.Frame(controls, bg=self.PANEL_BG)
        seq_frame.pack(side=tk.RIGHT)

        tk.Label(
            seq_frame, text="DFA Sequence (e.g. 120):", font=("Segoe UI", 10, "bold"),
            fg=self.TEXT_LIGHT, bg=self.PANEL_BG
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.seq_entry = tk.Entry(
            seq_frame, width=12, font=("Consolas", 11),
            bg=self.SHAFT_BG, fg=self.TEXT_LIGHT, insertbackground=self.TEXT_LIGHT, relief=tk.FLAT
        )
        self.seq_entry.pack(side=tk.LEFT, ipady=4, padx=(0, 8))

        tk.Button(
            seq_frame, text="Run Sequence", font=("Segoe UI", 10, "bold"),
            bg=self.ACCENT_GREEN, fg="#0F172A", activebackground="#4ADE80",
            relief=tk.FLAT, padx=12, pady=6, cursor="hand2",
            command=self.handle_sequence_input
        ).pack(side=tk.LEFT)

    # =========================================================================
    # GRAPHICS & ANIMATION METHODS
    # =========================================================================

    def _init_shaft_graphics(self):
        """Draws the elevator shaft, floor markers, and the elevator cab."""
        # Vertical guide rails
        self.shaft_canvas.create_line(190, 20, 190, 390, fill="#334155", width=3)
        self.shaft_canvas.create_line(290, 20, 290, 390, fill="#334155", width=3)

        # Floor levels and labels
        for state, info in self.FLOOR_MAP.items():
            y = info['y']
            self.shaft_canvas.create_line(20, y + 60, 340, y + 60, fill="#334155", dash=(4, 4))
            self.shaft_canvas.create_text(
                95, y + 30, text=info['label'],
                fill=self.TEXT_LIGHT, font=("Segoe UI", 11, "bold")
            )

        # Elevator cab exterior + sliding doors (left & right)
        y0 = self.current_cab_y
        self.cab_body = self.shaft_canvas.create_rectangle(
            195, y0, 285, y0 + 60, fill="#1E293B", outline=self.ACCENT_BLUE, width=2
        )
        self.door_left = self.shaft_canvas.create_rectangle(
            197, y0 + 2, 240, y0 + 58, fill="#475569", outline="#94A3B8"
        )
        self.door_right = self.shaft_canvas.create_rectangle(
            240, y0 + 2, 283, y0 + 58, fill="#475569", outline="#94A3B8"
        )
        self.cab_label = self.shaft_canvas.create_text(
            240, y0 + 30, text="A", fill=self.TEXT_LIGHT, font=("Segoe UI", 14, "bold")
        )

    def _draw_dfa_diagram(self, active_state: str, transition_text: str = ""):
        """Renders the formal DFA state diagram with live active-state highlighting."""
        self.dfa_canvas.delete("all")

        # Node coordinates for States A, B, and C
        nodes = {'A': (110, 140), 'B': (240, 75), 'C': (370, 140)}
        radius = 30

        # Draw transition edges between all states (complete graph for elevator)
        edges = [('A', 'B'), ('B', 'C'), ('A', 'C')]
        for u, v in edges:
            x1, y1 = nodes[u]
            x2, y2 = nodes[v]
            self.dfa_canvas.create_line(x1, y1, x2, y2, fill="#475569", width=2)

        # Draw Start State arrow pointing into 'A'
        ax, ay = nodes['A']
        self.dfa_canvas.create_line(35, ay, ax - radius - 2, ay, fill=self.ACCENT_GREEN, width=2, arrow=tk.LAST)
        self.dfa_canvas.create_text(25, ay - 15, text="Start", fill=self.ACCENT_GREEN, font=("Consolas", 9, "bold"))

        # Draw State Nodes (Double circle = Accept State)
        for state, (x, y) in nodes.items():
            is_active = (state == active_state)
            fill_color = self.ACCENT_BLUE if is_active else "#1E293B"
            text_color = "#0F172A" if is_active else self.TEXT_LIGHT
            outline_color = self.ACCENT_GREEN if is_active else "#94A3B8"

            # Outer circle
            self.dfa_canvas.create_oval(
                x - radius, y - radius, x + radius, y + radius,
                fill=fill_color, outline=outline_color, width=3 if is_active else 2
            )
            # Inner circle (denotes Accept State in Theory of Computing)
            self.dfa_canvas.create_oval(
                x - radius + 5, y - radius + 5, x + radius - 5, y + radius - 5,
                outline=outline_color, width=1.5
            )
            self.dfa_canvas.create_text(x, y, text=state, fill=text_color, font=("Segoe UI", 14, "bold"))

        # Display active transition formula at the bottom of the canvas
        if transition_text:
            self.dfa_canvas.create_text(
                240, 220, text=transition_text,
                fill=self.ACCENT_AMBER, font=("Consolas", 11, "bold")
            )

    # =========================================================================
    # DFA EXECUTION & ANIMATION LOGIC
    # =========================================================================

    def handle_single_floor(self, symbol: str):
        """Processes a single floor button press."""
        if self.is_animating:
            return
        self._execute_queue([symbol])

    def handle_sequence_input(self):
        """Validates a multi-floor input string using Francis's DFA.is_valid_floor_sequence()."""
        if self.is_animating:
            return

        sequence = self.seq_entry.get().strip()
        if not sequence:
            messagebox.showwarning("Empty Input", "Enter a floor sequence using 0, 1, and 2 (e.g., 120).")
            return

        # Validate alphabet membership before animating
        try:
            # Preserve current state before running Francis's full-string validator
            saved_state = self.dfa.current_state
            is_accepted = self.dfa.is_valid_floor_sequence(sequence)
            self.dfa.current_state = saved_state

            if is_accepted:
                self._log_transition("SEQUENCE", f"Input '{sequence}' ACCEPTED by DFA. Simulating...")
                self._execute_queue(list(sequence))
        except ValueError as err:
            messagebox.showerror("Invalid Alphabet Symbol", f"{err}\nAllowed alphabet Σ = {{0, 1, 2}}")

    def _execute_queue(self, queue: list):
        """Processes a list of floor inputs sequentially with smooth animations."""
        if not queue:
            self.is_animating = False
            return

        self.is_animating = True
        symbol = queue.pop(0)

        prev_state = self.dfa.current_state
        next_state = self.dfa.transition_function[prev_state][symbol]
        self.dfa.current_state = next_state

        formula = f"δ({prev_state}, '{symbol}') → {next_state}"
        self._log_transition("TRANSITION", f"{formula} | Moving to {self.FLOOR_MAP[next_state]['label']}")
        self._draw_dfa_diagram(active_state=next_state, transition_text=formula)
        self.status_label.config(
            text=f"Transitioning: {formula} | Status: MOVING...",
            fg=self.ACCENT_AMBER
        )

        target_y = self.FLOOR_MAP[next_state]['y']
        self._animate_cab_to(target_y, next_state, on_complete=lambda: self._animate_doors(next_state, queue))

    def _animate_cab_to(self, target_y: int, target_state: str, on_complete):
        """Smoothly moves the elevator cab vertically to target_y."""
        step = 4
        if abs(self.current_cab_y - target_y) <= step:
            dy = target_y - self.current_cab_y
            self._move_cab_items(dy)
            self.current_cab_y = target_y
            self.shaft_canvas.itemconfig(self.cab_label, text=target_state)
            on_complete()
            return

        dy = step if target_y > self.current_cab_y else -step
        self._move_cab_items(dy)
        self.current_cab_y += dy
        self.root.after(15, lambda: self._animate_cab_to(target_y, target_state, on_complete))

    def _move_cab_items(self, dy: int):
        """Shifts all canvas items belonging to the elevator cab by dy pixels."""
        for item in (self.cab_body, self.door_left, self.door_right, self.cab_label):
            self.shaft_canvas.move(item, 0, dy)

    def _animate_doors(self, state: str, remaining_queue: list, opening=True, step=0):
        """Animates the elevator doors sliding open on arrival, pausing, then closing."""
        max_steps = 12
        if opening:
            if step == 0:
                self.status_label.config(
                    text=f"Current State: {state} ({self.FLOOR_MAP[state]['label']}) | DOOR {state} OPEN",
                    fg=self.ACCENT_GREEN
                )
            if step < max_steps:
                self.shaft_canvas.move(self.door_left, -3, 0)
                self.shaft_canvas.move(self.door_right, 3, 0)
                self.root.after(25, lambda: self._animate_doors(state, remaining_queue, True, step + 1))
            else:
                # Pause with doors open so passengers can alight
                self.root.after(700, lambda: self._animate_doors(state, remaining_queue, False, 0))
        else:
            if step < max_steps:
                self.shaft_canvas.move(self.door_left, 3, 0)
                self.shaft_canvas.move(self.door_right, -3, 0)
                self.root.after(25, lambda: self._animate_doors(state, remaining_queue, False, step + 1))
            else:
                self.status_label.config(
                    text=f"Current State: {state} ({self.FLOOR_MAP[state]['label']}) | Status: IDLE",
                    fg=self.ACCENT_BLUE
                )
                self._execute_queue(remaining_queue)

    def _log_transition(self, tag: str, message: str):
        """Appends a formatted entry to the DFA transition log."""
        self.log_box.config(state=tk.NORMAL)
        self.log_box.insert(tk.END, f"[{tag}] {message}\n")
        self.log_box.see(tk.END)
        self.log_box.config(state=tk.DISABLED)


if __name__ == "__main__":
    root = tk.Tk()
    app = ElevatorVisualizerApp(root)
    root.mainloop()