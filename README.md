# Student Management System

A desktop student records manager built with Python, Tkinter and SQLite. It runs on Windows, macOS and Linux with Python 3.10+ and has no third-party dependencies.

## Features

- Add, view, edit and delete student records
- Search by student ID, name, email or course
- SQLite database is created automatically beside the application
- Export the current search results to CSV
- Duplicate student IDs are prevented; student ID and full name are required

## Folder structure

```text
student_management_system/
├── main.py          # Application source code
├── run.bat          # Windows launcher
├── README.md        # Setup and usage guide
├── .gitignore       # Excludes local database and Python cache
└── students.db      # Created automatically on first launch
```

## Run in VS Code

1. Install Python 3.10 or later and Visual Studio Code. On Windows, enable **Add Python to PATH** during installation.
2. Extract the ZIP file, then open the `student_management_system` folder in VS Code (**File → Open Folder**).
3. Open `main.py`, then click **Run Python File** in the top right. Or use the integrated terminal:

   ```powershell
   python main.py
   ```

4. On Windows, you can also double-click `run.bat`.

No `pip install` step is needed. The local database `students.db` appears on first run and holds your records.

## Use the app

- Enter a unique Student ID and a full name, then choose **Save student**.
- Select a row to edit its details; save to apply the changes.
- Select a row and choose **Delete selected** to remove it.
- Type in the search box to filter the table.
- Choose **Export CSV** to save the visible search results.

## Upload to GitHub

1. Sign in at [github.com](https://github.com) and create a new repository. Choose a name such as `student-management-system`. Do not initialize it with a README; this folder already has one.
2. Extract the project ZIP, open the extracted `student_management_system` folder in VS Code.
3. Open **Terminal → New Terminal** and run:

   ```powershell
   git init
   git add .
   git commit -m "Add student management system"
   git branch -M main
   git remote add origin https://github.com/YOUR-USERNAME/student-management-system.git
   git push -u origin main
   ```

4. Replace `YOUR-USERNAME` with your GitHub username. GitHub may prompt you to sign in through a browser or credential manager.

Alternatively, in VS Code select the Source Control icon, choose **Initialize Repository**, commit the files, then use **Publish to GitHub** and select the repository name.

## Data and privacy

Student records remain in the local `students.db` file. The database is excluded from Git by `.gitignore`; CSV exports are also excluded. Back up `students.db` separately if you need to preserve records across machines.
