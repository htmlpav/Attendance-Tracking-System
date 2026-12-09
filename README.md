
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
- **Desktop GUI:** Provides an intuitive graphical interface for interacting with the application.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| OpenCV | Image processing and video stream handling |
| face-recognition | Face recognition |
| NumPy | Numerical operations and array processing |
| Supabase | Cloud database and image storage |
| Tkinter | Desktop graphical user interface |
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
├── main.py                 # Main application
├── AddDataToDataBase.py    # Database data management
│
├── resources/              # Interface resources
│
├── background.png          # Background image
├── addstudent.png          # Add student interface image
├── history.png             # Attendance history interface image
│
├── .env.example            # Environment configuration example
├── .gitignore              # Git ignored files
├── requirements.txt        # Python dependencies
└── README.md               # Project documentation
```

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

### 5. Run the Application

```bash
python main.py
```

## Project Limitations

- The original Supabase project is no longer available.
- Running the application requires configuring a new Supabase project.
- Face recognition accuracy depends on image quality, lighting conditions, and webcam availability.
- The application was developed as a research competition project and is not intended to be a production-ready system.

## Data Privacy

The original student records, attendance history, face images, and serialized face encodings have intentionally been excluded from this repository to protect personal and biometric data.

Only the source code and resources required to understand the project are included.

## Project Background

This project was originally developed for an informatics research competition. It provided an opportunity to work with Python, computer vision, face recognition, desktop application development, and cloud-based data storage.
