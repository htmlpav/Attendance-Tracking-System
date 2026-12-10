
# Attendance Tracking System

**An automated attendance tracking system powered by face recognition.**

A Python desktop application developed for an informatics research competition. The project aims to automate student attendance registration using a webcam and face recognition technology.

## About the Project

Attendance Tracking System is a desktop application designed to simplify the process of tracking student attendance without manually filling out attendance records.

The system uses face recognition to identify students. It captures images from a webcam, processes the video stream, and compares detected faces with previously stored data.

Student information and related data are stored in Supabase, while the application provides a graphical user interface built with Tkinter.

## Features

- **Face Recognition:** Detects and identifies students using a webcam.
- **Automated Attendance Tracking:** Records student attendance after successful identification.
- **Student Management:** Stores and retrieves student information from Supabase.
- **Adding New Students:** Allows new student records and images to be added to the system.
- **Attendance History:** Displays previously recorded attendance through a calendar interface.
- **Desktop interface:** The main window is an OpenCV window; Tkinter dialogs are used to add students, and a tkcalendar window shows attendance history.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenCV | Image processing, video stream handling and the main application window |
| face-recognition | Face recognition |
| NumPy | Numerical operations and array processing |
| Supabase | Cloud database and image storage |
| Tkinter | Dialogs for adding students and the attendance-history calendar window |
| tkcalendar | Calendar interface for attendance history |
| CVZone | Additional computer vision utilities |

## How It Works

The application follows this general workflow:

1. Captures a video stream from a webcam.
2. Processes video frames using computer vision tools.
3. Detects and recognizes faces by comparing them with previously stored data.
4. Identifies the corresponding student.
5. Registers attendance and stores the relevant information.
6. Makes attendance records available through the calendar interface.

## Project Structure

```text
Attendance-Tracking-System/
│
├── main.py                 # Main application (OpenCV window + Tkinter dialogs)
├── AddDataToDataBase.py    # Uploads students from a local students.json to Supabase
│
├── background.png          # Background image (the app expects it at resources/background.png)
├── addstudent.png          # "Add student" button icon
├── history.png             # "Attendance history" button icon
├── *.jpg                   # Screenshots of the application (test data)
│
├── .env.example            # Environment configuration example
├── .gitignore              # Git ignored files
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

Not included in the repository: the `resources/` folder with the interface images, `EncodeFile.p` (face encodings) and the local `students.json` / `attendance.json` / `images/` data.

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/Attendance-Tracking-System.git
cd Attendance-Tracking-System
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Supabase

The application requires a Supabase project to store student information and images.

1. Create a new project in Supabase.
2. Create a `Students` table with the structure expected by the application.
3. Create a Storage bucket named `students`.
4. Copy `.env.example` and rename the copy to `.env`.
5. Add your Supabase credentials:

```env
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-supabase-anon-key
```

**Note:** The database schema and Storage configuration must match the queries and data structure used in the application source code.

The code reads and writes these `Students` columns: `id`, `name`, `major`, `starting_year`, `total_attendance`, `last_attendance_time`. Use numeric student IDs, because attendance updates convert the ID to an integer.

### 5. Prepare Local Files

1. Create a `resources/` folder next to `main.py` with `background.png` (the root `background.png` is the background image) and a `Modes/` subfolder with four mode images. The application loads them in filename order and uses them as: 0 idle, 1 student info, 2 attendance marked, 3 already marked (based on the code).
2. `EncodeFile.p` must exist at startup. Create an empty one once:

```bash
python -c "import pickle; pickle.dump([[], []], open('EncodeFile.p', 'wb'))"
```

3. Add students with the "Add student" button in the application. The dialog needs a `.png` photo with a visible face.

### 6. Run the Application

```bash
python main.py
```

Press `q` in the camera window to quit.

## Project Limitations

- The original Supabase project is no longer available.
- Running the application requires configuring a new Supabase project.
- Face recognition accuracy depends on image quality, lighting conditions, and webcam availability.
- `resources/` and `EncodeFile.p` are not part of the repository and must be created locally (see step 5).
- `AddDataToDataBase.py` deletes all rows from the `Students` table before inserting the contents of the JSON file. Use it only on a database you can safely overwrite.
- The application was developed as a research competition project and is not intended to be a production-ready system.

## Data Privacy

The original student records, attendance history, face images, and serialized face encodings have intentionally been excluded from this repository to protect personal and biometric data.

Only the source code, interface icons and screenshots with test data are included.

## Project Background

This project was originally developed for an informatics research competition. It provided an opportunity to work with Python, computer vision, face recognition, desktop application development, and cloud-based data storage.
