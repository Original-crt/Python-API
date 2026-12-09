import json
import os
from typing import Dict, Any, List

'''
Útmutató a fájl használatához:

Hallgató adatainak lekérdezése:

student_id = 1
student = get_student_by_id(student_id)
print(f"Hallgató adatai: {student}")

Hallgató félévének (teljes rekord) lekérdezése:

semester = get_semester_by_student_id(student_id)
print(f"Hallgató féléve: {semester}")

Hallgató félévében felvett tárgyak lekérdezése:

courses = get_courses_by_student_id(student_id)
print(f"Felvett tárgyak: {courses}")

Összes hallgató lekérdezése:

students = get_all_students()
print(f"Összes hallgató: {students}")

Hallgató kreditstatisztikájának lekérdezése:

stats = get_statistics(student_id)
print(f"Statisztika: {stats}")

A statisztika számítása:
 - total_credits: az összes felvett tárgy kreditjének összege
 - completed_credits: a legalább 2-es jeggyel rendelkező tárgyak kreditjének összege
 - weighted_average: a jeggyel rendelkező tárgyak kreditsúlyozott átlaga,
   két tizedesjegyre kerekítve: sum(kredit * jegy) / sum(kredit)
   (ha egyetlen tárgynak sincs jegye, az értéke 0.0)

Hogyan futtasd?

Importáld a függvényeket a filereader.py modulból:

from data.filereader import (
    get_student_by_id,
    get_semester_by_student_id,
    get_courses_by_student_id,
    get_all_students,
    get_statistics
)

 - Hiba esetén ValueErrort kell dobni, lehetőség szerint ezt a
   kliens oldalon is jelezni kell.

'''

# A JSON fájl elérési útja
JSON_FILE_PATH = os.path.join(os.path.dirname(__file__), "data.json")

def load_json() -> Dict[str, Any]:
    with open(JSON_FILE_PATH, "r", encoding="utf-8") as data:
        return json.load(data)

def get_student_by_id(student_id: int) -> Dict[str, Any]:
    data = load_json()
    for s in data["Students"]:
        if s["id"] == student_id:
            return s
    raise ValueError("Nem létezik a hallgató")


def get_semester_by_student_id(student_id: int) -> Dict[str, Any]:
    data = load_json()
    for s in data["Semesters"]:
        if s["student_id"] == student_id:
            return s
    raise ValueError("Nem tartozik a hallgatóhoz félév")

def get_courses_by_student_id(student_id: int) -> List[Dict[str, Any]]:
    data = load_json()
    for s in data["Semesters"]:
        if s["student_id"] == student_id:
            return s["courses"]
    raise ValueError(f"A hallgatónak nincs féléve: {student_id}")

def get_all_students() -> List[Dict[str, Any]]:
    data = load_json()
    return data["Students"]

def get_statistics(student_id: int) -> Dict[str, Any]:
    
    total_credits = 0
    completed_credits = 0
    weighted_average = 0.0
    graded_credit = 0
    weighted_sum = 0

    semester = get_semester_by_student_id(student_id)
    if semester is None:
        raise ValueError(f"A hallgatónak nincs féléve: {student_id}")

    for c in semester["courses"]:
        total_credits += c["credit"]
        if(c["grade"] != None):

            weighted_sum += c["grade"] * c["credit"]
            graded_credit += c["credit"]
            if(c["grade"] >= 2):
                completed_credits += c["credit"]
    if graded_credit > 0:
        weighted_average = round(weighted_sum / graded_credit, 2)

    statistics = {
        "student_id": student_id,
        "term": semester["term"],
        "total_credits": total_credits,
        "completed_credits": completed_credits,
        "weighted_average": weighted_average,
    }

    return statistics
            