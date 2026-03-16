import os
import json
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext


def create_structure(base_path, structure):
    """
    Recursively create file/folder structure from dictionary.
    """
    for name, content in structure.items():
        path = os.path.join(base_path, name)
        if isinstance(content, dict):  # Folder
            os.makedirs(path, exist_ok=True)
            create_structure(path, content)
        else:  # File
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content if content else "")


def parse_text_tree(text):

    lines = text.strip().splitlines()
    structure = {}
    stack = [(structure, -1)]  # (current_dict, indent_level)

    for line in lines:
        indent = len(line) - len(line.lstrip(" "))
        name = line.strip().rstrip("/")  # remove trailing slash for dirs
        is_dir = line.strip().endswith("/")

        while stack and stack[-1][1] >= indent:
            stack.pop()

        parent_dict, _ = stack[-1]

        if is_dir:
            parent_dict[name] = {}
            stack.append((parent_dict[name], indent))
        else:
            parent_dict[name] = ""

    return structure


def generate_structure():
    user_input = text_area.get("1.0", tk.END).strip()
    output_dir = output_path.get()

    if not user_input:
        messagebox.showerror("Error", "Please paste JSON or text tree structure.")
        return

    if not output_dir:
        messagebox.showerror("Error", "Please select an output folder.")
        return

    try:
        # Try JSON first
        structure = json.loads(user_input)
    except json.JSONDecodeError:
        try:
            structure = parse_text_tree(user_input)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to parse input: {e}")
            return

    try:
        create_structure(output_dir, structure)
        messagebox.showinfo("Success", f"Project structure created at:\n{output_dir}")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to create structure: {e}")


def browse_folder():
    folder = filedialog.askdirectory()
    if folder:
        output_path.set(folder)


# ---------------- GUI ----------------
root = tk.Tk()
root.title("File Structure Generator")
root.geometry("700x500")

# Input Label
tk.Label(root, text="Paste JSON or Text Tree Structure:", font=("Arial", 12, "bold")).pack(anchor="w", padx=10, pady=5)

# Text Area
text_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=80, height=20, font=("Consolas", 10))
text_area.pack(padx=10, pady=5, fill=tk.BOTH, expand=True)

# Output Folder
frame = tk.Frame(root)
frame.pack(fill=tk.X, padx=10, pady=5)

output_path = tk.StringVar()
tk.Label(frame, text="Save To:", font=("Arial", 12, "bold")).pack(side=tk.LEFT, padx=5)
tk.Entry(frame, textvariable=output_path, width=50).pack(side=tk.LEFT, padx=5)
tk.Button(frame, text="Browse", command=browse_folder).pack(side=tk.LEFT)

# Generate Button
tk.Button(root, text="Generate Structure", command=generate_structure, bg="green", fg="white", font=("Arial", 12, "bold")).pack(pady=10)

root.mainloop()