import os
import io
import json
import tempfile
import zipfile
from flask import Flask, render_template, request, send_file

app = Flask(__name__)

def create_structure(base_path, structure):
    for name, content in structure.items():
        path = os.path.join(base_path, name)
        if isinstance(content, dict):
            os.makedirs(path, exist_ok=True)
            create_structure(path, content)
        else:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(content if content else "")

def parse_text_tree(text):
    lines = text.strip().splitlines()
    structure = {}
    stack = [(structure, -1)]
    for line in lines:
        # Remove tree characters
        clean_line = line.replace("├─", "").replace("└─", "").replace("│", "").strip()
        if not clean_line:
            continue
        indent = len(line) - len(line.lstrip(" "))
        name = clean_line.rstrip("/")
        is_dir = clean_line.endswith("/")
        while stack and stack[-1][1] >= indent:
            stack.pop()
        parent_dict, _ = stack[-1]
        if is_dir:
            parent_dict[name] = {}
            stack.append((parent_dict[name], indent))
        else:
            parent_dict[name] = ""
    return structure

@app.route("/", methods=["GET", "POST"])
def index():
    error_message = None

    if request.method == "POST":
        user_input = request.form.get("structure", "").strip()

        if not user_input:
            error_message = "Please paste a structure!"
            return render_template("index.html", error=error_message)

        # Try parsing JSON first
        try:
            structure = json.loads(user_input)
            if not isinstance(structure, dict) or not structure:
                raise ValueError("JSON must have at least one root folder.")
            root_name = list(structure.keys())[0]
        except Exception:
            # If JSON fails, try text tree
            try:
                structure = parse_text_tree(user_input)
                if not isinstance(structure, dict) or not structure:
                    raise ValueError("Text tree must have at least one root folder.")
                root_name = list(structure.keys())[0]
            except Exception:
                # Input is neither valid JSON nor text tree
                error_message = (
                    "Invalid input! ❌ Please paste a **valid JSON** or a **text tree** "
                    "representing your project file structure."
                )
                return render_template("index.html", error=error_message)

        # Safety check before creating structure
        if not isinstance(structure, dict):
            error_message = "Unexpected error: structure must be a dictionary."
            return render_template("index.html", error=error_message)

        # Create ZIP in memory
        try:
            with tempfile.TemporaryDirectory() as tmpdirname:
                base_path = os.path.join(tmpdirname, root_name)
                os.makedirs(base_path, exist_ok=True)
                create_structure(base_path, structure[root_name] if isinstance(structure, dict) else structure)

                zip_buffer = io.BytesIO()
                with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zipf:
                    for root, _, files in os.walk(tmpdirname):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, tmpdirname)
                            zipf.write(file_path, arcname)

                zip_buffer.seek(0)
                return send_file(
                    zip_buffer,
                    as_attachment=True,
                    download_name=f"{root_name}.zip",
                    mimetype="application/zip"
                )
        except Exception as e:
            error_message = f"Error creating ZIP: The input should be a valid JSON or text tree. Details"
            return render_template("index.html", error=error_message)

    return render_template("index.html", error=error_message)

if __name__ == "__main__":
    app.run(debug=True)
