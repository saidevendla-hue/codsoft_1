import customtkinter as ctk
from tkinter import messagebox
from datetime import datetime
import json
import os

# ---------------------------
# APP SETTINGS
# ---------------------------
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

FILE_NAME = "tasks.json"


class ColorfulTodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🌈 Colorful To-Do List Pro")
        self.root.geometry("1100x700")
        self.root.minsize(1000, 650)

        self.tasks = []
        self.selected_index = None

        self.load_tasks()
        self.create_ui()
        self.refresh_tasks()

    # ---------------------------
    # UI
    # ---------------------------
    def create_ui(self):

        # Header
        header = ctk.CTkFrame(
            self.root,
            corner_radius=20,
            fg_color=("#2563EB", "#1D4ED8")
        )
        header.pack(fill="x", padx=15, pady=15)

        ctk.CTkLabel(
            header,
            text="🚀 TO-DO LIST PRO",
            font=("Segoe UI", 30, "bold"),
            text_color="white"
        ).pack(side="left", padx=20, pady=15)

        self.stats_label = ctk.CTkLabel(
            header,
            text="Total: 0",
            font=("Segoe UI", 16, "bold"),
            text_color="white"
        )
        self.stats_label.pack(side="right", padx=20)

        # Progress Bar
        self.progress = ctk.CTkProgressBar(
            self.root,
            height=18,
            progress_color="#22C55E"
        )
        self.progress.pack(fill="x", padx=20, pady=(0, 10))
        self.progress.set(0)

        # Main Layout
        main = ctk.CTkFrame(self.root, corner_radius=20)
        main.pack(fill="both", expand=True, padx=15, pady=10)

        # ---------------- LEFT PANEL ----------------
        left = ctk.CTkFrame(
            main,
            width=320,
            corner_radius=20,
            fg_color=("#1E293B", "#0F172A")
        )
        left.pack(side="left", fill="y", padx=15, pady=15)

        ctk.CTkLabel(
            left,
            text="📝 Task Details",
            font=("Segoe UI", 24, "bold")
        ).pack(pady=(20, 15))

        self.task_entry = ctk.CTkEntry(
            left,
            height=45,
            placeholder_text="Enter task..."
        )
        self.task_entry.pack(fill="x", padx=15, pady=10)

        self.search_entry = ctk.CTkEntry(
            left,
            height=45,
            placeholder_text="🔍 Search task..."
        )
        self.search_entry.pack(fill="x", padx=15, pady=10)
        self.search_entry.bind(
            "<KeyRelease>",
            lambda e: self.refresh_tasks()
        )

        self.priority_menu = ctk.CTkOptionMenu(
            left,
            values=["Low", "Medium", "High"]
        )
        self.priority_menu.pack(fill="x", padx=15, pady=10)

        # Buttons
        buttons = [
            ("➕ Add Task", self.add_task, "#22C55E"),
            ("✏️ Update Task", self.edit_task, "#3B82F6"),
            ("✔️ Complete", self.complete_task, "#F59E0B"),
            ("🗑 Delete", self.delete_task, "#EF4444"),
            ("🧹 Clear", self.clear_selection, "#8B5CF6"),
        ]

        for text, command, color in buttons:
            ctk.CTkButton(
                left,
                text=text,
                height=45,
                fg_color=color,
                hover_color=color,
                command=command
            ).pack(fill="x", padx=15, pady=6)

        self.clock_label = ctk.CTkLabel(
            left,
            text="",
            font=("Segoe UI", 14)
        )
        self.clock_label.pack(pady=20)

        self.update_clock()

        # ---------------- RIGHT PANEL ----------------
        right = ctk.CTkFrame(main, corner_radius=20)
        right.pack(
            side="right",
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        ctk.CTkLabel(
            right,
            text="📋 Your Tasks",
            font=("Segoe UI", 24, "bold")
        ).pack(anchor="w", padx=20, pady=15)

        self.task_container = ctk.CTkScrollableFrame(
            right,
            corner_radius=15
        )
        self.task_container.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=(0, 15)
        )

    # ---------------------------
    # DATA
    # ---------------------------
    def load_tasks(self):
        try:
            if os.path.exists(FILE_NAME):
                with open(FILE_NAME, "r") as f:
                    self.tasks = json.load(f)
        except:
            self.tasks = []

    def save_tasks(self):
        with open(FILE_NAME, "w") as f:
            json.dump(self.tasks, f, indent=4)

    # ---------------------------
    # TASK FUNCTIONS
    # ---------------------------
    def add_task(self):
        task = self.task_entry.get().strip()

        if not task:
            messagebox.showwarning(
                "Warning",
                "Enter a task first."
            )
            return

        self.tasks.append({
            "task": task,
            "priority": self.priority_menu.get(),
            "completed": False,
            "created": datetime.now().strftime(
                "%d-%m-%Y %H:%M"
            )
        })

        self.save_tasks()
        self.task_entry.delete(0, "end")
        self.refresh_tasks()

    def edit_task(self):
        if self.selected_index is None:
            return

        new_task = self.task_entry.get().strip()

        if not new_task:
            return

        self.tasks[self.selected_index]["task"] = new_task

        self.save_tasks()
        self.refresh_tasks()

    def complete_task(self):
        if self.selected_index is None:
            return

        self.tasks[self.selected_index]["completed"] = (
            not self.tasks[self.selected_index]["completed"]
        )

        self.save_tasks()
        self.refresh_tasks()

    def delete_task(self):
        if self.selected_index is None:
            return

        if messagebox.askyesno(
            "Delete",
            "Delete selected task?"
        ):
            del self.tasks[self.selected_index]

            self.selected_index = None
            self.save_tasks()
            self.refresh_tasks()

    def clear_selection(self):
        self.selected_index = None
        self.task_entry.delete(0, "end")

    def select_task(self, index):
        self.selected_index = index

        self.task_entry.delete(0, "end")
        self.task_entry.insert(
            0,
            self.tasks[index]["task"]
        )

    # ---------------------------
    # DISPLAY
    # ---------------------------
    def refresh_tasks(self):

        for widget in self.task_container.winfo_children():
            widget.destroy()

        search = self.search_entry.get().lower()

        priority_colors = {
            "High": "#EF4444",
            "Medium": "#F59E0B",
            "Low": "#22C55E"
        }

        completed = 0

        for index, task in enumerate(self.tasks):

            if search and search not in task["task"].lower():
                continue

            if task["completed"]:
                completed += 1

            card = ctk.CTkFrame(
                self.task_container,
                corner_radius=15
            )
            card.pack(
                fill="x",
                padx=5,
                pady=6
            )

            text = task["task"]

            if task["completed"]:
                text = "✅ " + text

            info = (
                f"{text}\n"
                f"Priority: {task['priority']}\n"
                f"Created: {task['created']}"
            )

            btn = ctk.CTkButton(
                card,
                text=info,
                anchor="w",
                height=85,
                fg_color="transparent",
                hover_color=priority_colors[task["priority"]],
                command=lambda i=index: self.select_task(i)
            )

            btn.pack(
                fill="x",
                padx=5,
                pady=5
            )

        total = len(self.tasks)

        self.stats_label.configure(
            text=f"Total: {total} | Completed: {completed}"
        )

        self.progress.set(
            completed / total if total else 0
        )

    # ---------------------------
    # CLOCK
    # ----------------python codsoft_-----------
    def update_clock(self):
        self.clock_label.configure(
            text=datetime.now().strftime(
                "📅 %d %b %Y\n⏰ %I:%M:%S %p"
            )
        )
        self.root.after(1000, self.update_clock)


if __name__ == "__main__":
    root = ctk.CTk()
    app = ColorfulTodoApp(root)
    root.mainloop()