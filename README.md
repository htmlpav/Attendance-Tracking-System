# Attendance Tracking System

A Python desktop application for attendance tracking using face recognition. The original project was developed for an informatics research competition.

## Features

- Face recognition through a webcam
- Attendance registration
- Student information stored in Supabase
- Attendance history displayed in a calendar interface

## Technology stack

- Python
- OpenCV and face-recognition
- Supabase
- Tkinter and tkcalendar

## Configuration

The original Supabase project is no longer available. To run the application, create and configure your own Supabase project, then copy `.env.example` to `.env` and set `SUPABASE_URL` and `SUPABASE_KEY`. Configure the expected `Students` table and `students` Storage bucket before running the application.

Install dependencies with:

```bash
pip install -r requirements.txt
```

Run the application with:

```bash
python main.py
```

## Notes

This repository intentionally excludes the original student records, attendance history, face images, and serialized face encodings because they may contain personal or biometric data. The application requires a separately configured Supabase backend.
