# Beginner Run Guide

This guide assumes you are starting from zero.

## 1. Install Python

1. Open your browser.
2. Go to `https://www.python.org/downloads/windows/`.
3. Download Python for Windows.
4. Open the installer.
5. Tick the checkbox called `Add Python to PATH`.
6. Click `Install Now`.
7. When it finishes, close the installer.

To check it worked:

1. Open VS Code.
2. Click `Terminal`.
3. Click `New Terminal`.
4. Type:

```powershell
python --version
```

If you see a Python version number, Python is ready.

## 2. Open The Project In VS Code

1. Open VS Code.
2. Click `File`.
3. Click `Open Folder`.
4. Select this folder:

```text
C:\Users\theophannycitta\OneDrive\Documents\Domino's Internal AI Assistant (From Scratch)
```

5. Click `Select Folder`.

## 3. Install The Project Locally

In the VS Code terminal, run:

```powershell
python -m pip install -e .
```

This teaches Python where the project code lives.

## 4. Create The Database

Run:

```powershell
python -m dominos_ai.scripts.init_db
```

This creates:

```text
data\dominos_assistant.sqlite3
```

## 5. Start The Chatbot

Run:

```powershell
python -m dominos_ai.cli
```

You will see:

```text
Domino's Internal AI Assistant
Type a question, or type 'exit' to stop.
```

## 6. Ask Test Questions

Try:

```text
Give me customer details for mobile number 9876543210.
```

Then try:

```text
Which product had the maximum sales during the last quarter?
```

Then try:

```text
Which product has the lowest sales, and who was the last customer who bought it?
```

To stop the chatbot, type:

```text
exit
```

## 6. Optional Browser UI

If you want a simple web page instead of typing in the terminal, run:

```powershell
python -m dominos_ai.web_ui
```

Then open your browser and go to:

```text
http://127.0.0.1:8000
```

To stop the web UI, click the terminal and press:

```text
Ctrl+C
```

## 7. Run Tests

Run:

```powershell
python -m unittest discover -s tests
```

If everything is correct, you should see:

```text
OK
```
