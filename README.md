# AI Project Structure Generator

A simple and efficient tool to generate project file structures from text trees or JSON input. This project provides both a Web interface (Flask) and a Desktop interface (Tkinter).

## Features

- **Web Interface**: Built with Flask, allows you to paste a structure and download it as a ZIP file.
- **Desktop Interface**: Built with Tkinter, allows you to generate the structure directly on your local machine.
- **Input Formats**: Supports both JSON and text-based tree structures (like output from the `tree` command).

## How to Use

### 1. Installation

Clone the repository:
```bash
git clone https://github.com/Pragadeeshkumar/AI-Project-Structure-Generator.git
cd AI-Project-Structure-Generator
```

Install dependencies:
```bash
pip install -r requirements.txt
```

### 2. Running the Web App
```bash
python app.py
```
Open `http://127.0.0.1:5000` in your browser.

### 3. Running the Desktop App
```bash
python gen_files.py
```

## Example Input

### Text Tree
```text
MyProject/
  src/
    main.py
    utils.py
  tests/
    test_main.py
  README.md
  requirements.txt
```

### JSON
```json
{
  "MyProject": {
    "src": {
      "main.py": "",
      "utils.py": ""
    },
    "tests": {
      "test_main.py": ""
    },
    "README.md": "",
    "requirements.txt": ""
  }
}
```

## License
MIT
