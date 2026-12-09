from supabase import create_client, Client
from dotenv import load_dotenv
import json
import os

load_dotenv()
url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

if not url or not key:
    raise RuntimeError("Set SUPABASE_URL and SUPABASE_KEY in your .env file.")

supabase: Client = create_client(url, key)

with open("output\\main\\students.json", "r", encoding="utf-8") as f:
    data = json.load(f)

supabase.table("Students").delete().neq("id", 0).execute()

for student_id, student_data in data.items():
    student_data["id"] = student_id
    response = supabase.table("Students").insert(student_data).execute()
    print(response)
