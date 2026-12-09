import pickle
import cv2
import numpy as np
import face_recognition
import cvzone
from datetime import datetime, timedelta
from supabase import create_client, Client
from dotenv import load_dotenv
from tkinter import *
from tkcalendar import Calendar
import json
import os
from tkinter import filedialog, simpledialog, messagebox
import re
import sys
import requests

def add_new_student():
    try:
        file_path = filedialog.askopenfilename(
            title="Выберите фото студента",
            filetypes=[("Изображения", "*.png")]
        )
        if not file_path:
            return

        student_id_raw = simpledialog.askstring("ID", "Введите ID студента:")
        student_name = simpledialog.askstring("Имя", "Введите имя студента:")
        student_major = simpledialog.askstring("Специальность", "Введите специальность:")

        if not student_id_raw or not student_name or not student_major:
            messagebox.showwarning("Ошибка", "ID, имя и специальность обязательны!")
            return

        safe_id = re.sub(r'[^A-Za-z0-9_-]', '_', student_id_raw.strip())
        if safe_id != student_id_raw:
            messagebox.showinfo("Внимание", f"ID изменён на допустимый формат: {safe_id}")

        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))

        images_dir = os.path.join(base_dir, "images")
        os.makedirs(images_dir, exist_ok=True)
        save_path = os.path.join(images_dir, f"{safe_id}.png")

        img = cv2.imread(file_path)
        if img is None:
            messagebox.showerror("Ошибка", "Не удалось открыть изображение. Проверьте файл.")
            return

        img_resized = cv2.resize(img, (216, 216), interpolation=cv2.INTER_AREA)

        img_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
        encodings = face_recognition.face_encodings(img_rgb)
        if not encodings:
            messagebox.showerror("Ошибка", "На фото не найдено лицо. Добавление отменено.")
            return

        cv2.imwrite(save_path, img_resized)

        try:
            with open(save_path, "rb") as f:
                supabase.storage.from_("students").upload(
                    f"images/{safe_id}.png", f, {"content-type": "image/png"}
                )
        except Exception as e:
            os.remove(save_path)
            messagebox.showerror("Ошибка", f"Не удалось загрузить фото в Supabase: {e}\nОперация отменена.")
            return

        current_year = datetime.now().year
        student_info = {
            "id": safe_id,
            "name": student_name,
            "major": student_major,
            "total_attendance": 1,
            "last_attendance_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "starting_year": current_year
        }

        try:
            supabase.table("Students").upsert(student_info).execute()
        except Exception as e:
            os.remove(save_path)
            messagebox.showerror("Ошибка", f"Не удалось добавить данные в базу Supabase: {e}\nОперация отменена.")
            return

        try:
            update_students_json(safe_id, student_info)
            update_attendance_json(safe_id, student_name, datetime.now())
        except Exception as e:
            os.remove(save_path)
            messagebox.showerror("Ошибка", f"Не удалось обновить локальные JSON-файлы: {e}\nОперация отменена.")
            return

        try:
            efp = os.path.join(base_dir, "EncodeFile.p")
            if os.path.exists(efp):
                with open(efp, "rb") as f:
                    encodeListKnownWithIds = pickle.load(f)
                    encodeListKnown, studentIds = encodeListKnownWithIds
            else:
                encodeListKnown, studentIds = [], []

            encodeListKnown.append(encodings[0])
            studentIds.append(safe_id)

            with open(efp, "wb") as f:
                pickle.dump([encodeListKnown, studentIds], f)
        except Exception as e:
            os.remove(save_path)
            messagebox.showerror("Ошибка", f"Ошибка при обновлении EncodeFile.p: {e}\nОперация отменена.")
            return

        messagebox.showinfo("Успех", f"Студент {student_name} ({student_major}) успешно добавлен!")

    except Exception as e:
        messagebox.showerror("Критическая ошибка", f"Произошла непредвиденная ошибка: {e}")
        return


def update_students_json(student_id, student_info):
    file_path = "students.json"

    data = {}
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if content:
                data = json.loads(content)

    data[str(student_id)] = student_info

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def update_attendance_json(student_id, student_name, attendance_time):
    file_path = "attendance.json"

    data = {}
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if content:
                data = json.loads(content)

    if str(student_id) not in data:
        data[str(student_id)] = {
            "name": student_name,
            "attendance": []
        }

    data[str(student_id)]["attendance"].append(attendance_time.strftime("%Y-%m-%d"))

    data[str(student_id)]["attendance"] = list(set(data[str(student_id)]["attendance"]))

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
def open_calendar():
    win = Tk()
    win.title("История посещаемости")
    win.geometry("450x320")

    file_path = "attendance.json"
    data = {}
    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if content:
                data = json.loads(content)

    cal = Calendar(win, selectmode="day", date_pattern="yyyy-mm-dd")
    cal.pack(pady=20)

    cal.tag_config("present", background="green", foreground="white")

    name_to_id = {info["name"]: sid for sid, info in data.items()}

    def show_attendance(event=None):
        cal.calevent_remove('all')
        student_name = student_var.get()
        student_id = name_to_id[student_name]
        if student_id in data:
            for date_str in data[student_id]["attendance"]:
                date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
                cal.calevent_create(date_obj, "Посещение", "present")

    student_var = StringVar(win)
    student_names = list(name_to_id.keys())
    if student_names:
        student_var.set(student_names[0])

    option_menu = OptionMenu(win, student_var, *student_names, command=lambda _: show_attendance())
    option_menu.pack(pady=10)

    Label(win, text="Выберите студента").pack(pady=10)

    show_attendance()

    win.mainloop()


load_dotenv()
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

if not url or not key:
    raise RuntimeError("Set SUPABASE_URL and SUPABASE_KEY in your .env file.")

supabase: Client = create_client(url, key)
cap = cv2.VideoCapture(0)
cap.set(3, 645)
cap.set(4, 490)

imgBackground = cv2.imread("resources/background.png")

folderModePath = "resources/Modes"
modePath = os.listdir(folderModePath)
imgModeList = []
for path in modePath:
    imgModeList.append(cv2.imread(os.path.join(folderModePath, path)))

file = open("EncodeFile.p","rb")
encodeListKnownWithIds = pickle.load(file)
file.close()
encodeListKnown, studentIds = encodeListKnownWithIds

modeType = 0
counter = 0
id = -1

btn_x1, btn_y1, btn_w, btn_h = 1200, 50, 50, 50
btn_x2, btn_y2 = 1140, 50

def mouse_callback(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        if btn_x1 <= x <= btn_x1+btn_w and btn_y1 <= y <= btn_y1+btn_h:
            print("Календарь открыт!")
            open_calendar()
        elif btn_x2 <= x <= btn_x2+btn_w and btn_y2 <= y <= btn_y2+btn_h:
            print("Добавление нового студента...")
            add_new_student()

cv2.namedWindow("Face Attendance")
cv2.setMouseCallback("Face Attendance", mouse_callback)

while True:
    success, img = cap.read()
    icon = cv2.imread("history.png", cv2.IMREAD_UNCHANGED)
    if icon is not None:
        icon_resized = cv2.resize(icon, (btn_w, btn_h))
        imgBackground[btn_y1:btn_y1 + btn_h, btn_x1:btn_x1 + btn_w] = icon_resized[:, :, :3]

    icon2 = cv2.imread("addstudent.png", cv2.IMREAD_UNCHANGED)
    if icon2 is not None:
        icon_resized2 = cv2.resize(icon2, (btn_w, btn_h))
        imgBackground[btn_y2:btn_y2 + btn_h, btn_x2:btn_x2 + btn_w] = icon_resized2[:, :, :3]
    imgS = cv2.resize(img, (0,0), None, 0.25, 0.25)
    imgS = cv2.cvtColor(imgS, cv2.COLOR_BGR2RGB)

    faceCurFrame = face_recognition.face_locations(imgS)
    encodeCurFrame = face_recognition.face_encodings(imgS, faceCurFrame)

    img_resized = cv2.resize(img, (547, 465))
    imgBackground[194:194 + 465, 642:642 + 547] = img_resized

    imgBackground[178:178 + 491, 51:51 + 542] = imgModeList[modeType]
    if faceCurFrame:

        for encodeFace, faceLoc in zip(encodeCurFrame, faceCurFrame):
            matches = face_recognition.compare_faces(encodeListKnown, encodeFace, tolerance=0.55)
            faceDis = face_recognition.face_distance(encodeListKnown, encodeFace)

            matchIndex = np.argmin(faceDis)

            if matches[matchIndex]:
                y1, x2, y2, x1 = faceLoc
                y1, x2, y2, x1 = y1 * 4, x2 * 4, y2 * 4, x1 * 4

                orig_h, orig_w = 480, 640
                new_w, new_h = 547, 465
                scale_x = new_w / orig_w
                scale_y = new_h / orig_h

                x1 = int(x1 * scale_x)
                x2 = int(x2 * scale_x)
                y1 = int(y1 * scale_y)
                y2 = int(y2 * scale_y)

                offset_x = 642
                offset_y = 194

                bbox = offset_x + x1, offset_y + y1, x2 - x1, y2 - y1
                imgBackground = cvzone.cornerRect(imgBackground, bbox, rt=0)

                id = studentIds[matchIndex]
                if counter == 0:
                    counter = 1
                    modeType = 1

        if counter!=0:
            if counter==1:
                response = supabase.table("Students").select("*").eq("id", id).single().execute()
                studentInfo = response.data
                print(studentInfo)
                response = supabase.storage.from_("students").download(f'images/{id}.png')
                array = np.frombuffer(response, np.uint8)
                imgStudent = cv2.imdecode(array, cv2.IMREAD_COLOR)
                datetimeObject = datetime.strptime(studentInfo['last_attendance_time'], "%Y-%m-%dT%H:%M:%S")
                secondsElapsed = (datetime.now() - datetimeObject).total_seconds()
                print(secondsElapsed)

                datetimeObject = datetime.strptime(studentInfo['last_attendance_time'], "%Y-%m-%dT%H:%M:%S")

                secondsElapsed = (datetime.now() - datetimeObject).total_seconds()

                end_of_day = datetime.combine(datetime.now().date(), datetime.max.time()).replace(microsecond=0)

                seconds_to_end_of_day = (end_of_day - datetime.now()).total_seconds()
                if secondsElapsed > seconds_to_end_of_day:
                    studentInfo['total_attendance'] += 1
                    studentInfo['last_attendance_time'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    supabase.table("Students").update({
                        "total_attendance": studentInfo['total_attendance'],
                        "last_attendance_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    }).eq("id", int(id)).execute()
                    update_students_json(id, studentInfo)
                    update_attendance_json(id, studentInfo['name'], datetime.now())
                else:
                    modeType = 3
                    counter = 0
                    imgBackground[178:178 + 491, 51:51 + 542] = imgModeList[modeType]

            if modeType != 3:
                if 10 < counter < 40:
                    modeType = 2
                imgBackground[178:178 + 491, 51:51 + 542] = imgModeList[modeType]

                if counter <= 10:
                    cv2.putText(imgBackground, str(studentInfo['total_attendance']), (445, 610),
                                cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 1)
                    cv2.putText(imgBackground, str(studentInfo['major']), (360, 540),
                                cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1)
                    cv2.putText(imgBackground, "ID: " + str(id), (87, 540),
                                cv2.FONT_HERSHEY_COMPLEX, 0.5, (255, 255, 255), 1)
                    cv2.putText(imgBackground, str(studentInfo['starting_year']), (87, 610),
                                cv2.FONT_HERSHEY_COMPLEX, 0.6, (255, 255, 255), 1)

                    cv2.putText(imgBackground, str(studentInfo['name']), (205, 475),
                                cv2.FONT_HERSHEY_COMPLEX, 1, (255, 255, 255), 1)

                    imgBackground[201:201 + 216, 215:215 + 216] = imgStudent

                counter += 1

                if counter >= 20:
                    counter = 0
                    modeType = 0
                    studentInfo = []
                    imgStudent = []
                    imgBackground[178:178 + 491, 51:51 + 542] = imgModeList[modeType]
            else:
                modeType = 0
                counter = 0

    cv2.imshow("Face Attendance", imgBackground)
    cv2.waitKey(1)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()