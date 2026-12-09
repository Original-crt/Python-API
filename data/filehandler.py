import copy
import json
import os
from typing import Dict, Any, List


'''
Útmutató a fájl függvényeinek a használatához

Új hallgató hozzáadása:

new_student = {
    "id": 4,  # Egyedi hallgatói azonosító
    "name": "Szabó Szilvia",
    "email": "szilvia.szabo@student.elte.hu",
    "neptun": "SZSZ44"
}

Hallgató hozzáadása a JSON fájlhoz:

add_student(new_student)

Hozzáadunk egy új félévet egy meglévő hallgatóhoz:

new_semester = {
    "id": 104,  # Egyedi félév azonosító
    "student_id": 4,  # Az a hallgató, akihez a félév tartozik
    "term": "2026/27/1",
    "courses": []  # Kezdetben nincs felvett tárgy
}

add_semester(new_semester)

Új tárgy felvétele egy hallgató félévébe:

student_id = 4
new_course = {
    "course_id": 206,
    "code": "IP-18SZAMEA",
    "name": "Számítógépes architektúrák",
    "credit": 4,
    "grade": None
}

add_course_to_semester(student_id, new_course)

Tárgy módosítása (pl. jegy beírása) és törlése a félévből:

update_course_in_semester(student_id, 206, {...a tárgy új adatai...})
remove_course_from_semester(student_id, 206)

Mentés és visszatöltés tetszőleges (a data könyvtárban lévő) JSON fájlba/fájlból:

data = load_json_file("data.json")
save_json_file(data, "backup.json")

A get_file_path() csak egyszerű fájlnevet fogadjon el (könyvtárak nélkül),
.json kiterjesztéssel, és a data könyvtáron belüli elérési utat adja vissza.

A load_json_file_or_empty() ugyanaz, mint a load_json_file(), de nem létező fájl
esetén üres adatállományt ad vissza: {"Students": [], "Semesters": []}

Visszatöltés összefésüléssel (merge):

merged = merge_data(current, backup, keep_extra=True)

 - current: a cél (data.json) jelenlegi tartalma, backup: a mentés tartalma
 - a mentésből csak azok a rekordok kerülnek be, amelyek a célban nincsenek meg:
     hallgató: azonosító (id) alapján,
     félév: hallgató (student_id) alapján,
     tárgy: egy mindkét helyen meglévő félévben a course_id alapján
 - a mindkét helyen meglévő rekordokból a cél (data.json) változata marad meg
 - keep_extra=True: a csak a célban lévő rekordok (hallgató, félév, tárgy) megmaradnak
   keep_extra=False: a csak a célban lévő rekordok törlődnek
 - a bemenő adatokat a függvény nem módosíthatja (másolatot kell készíteni)

A változások összeszámolása (a visszatöltés előtti és utáni állapot összevetése):

changes = diff_counts(old, new)
# {"added":   {"students": 1, "semesters": 1, "courses": 3},
#  "removed": {"students": 0, "semesters": 0, "courses": 0},
#  "updated": {"students": 0, "semesters": 0, "courses": 1}}

 - added: az új állapotban meglévő, a régiben nem szereplő rekordok száma
 - removed: a régi állapotban meglévő, az újból hiányzó rekordok száma
 - updated: a mindkettőben meglévő, de eltérő tartalmú rekordok száma
   (a félévnél a tárgylista nélkül, csak az id és a term számít)
 - a tárgyakat a (student_id, course_id) pár azonosítja

Hogyan használd a fájlt?

Importáld a függvényeket a filehandler.py modulból:

from data.filehandler import (
    add_student,
    add_semester,
    add_course_to_semester,
)

 - Hiba esetén ValueErrort kell dobni, lehetőség szerint ezt a
   kliens oldalon is jelezni kell.

'''

DATA_DIR = os.path.dirname(__file__)
JSON_FILE_PATH = os.path.join(DATA_DIR, "data.json")

def load_json() -> Dict[str, Any]:

    with open(JSON_FILE_PATH, "r", encoding="utf-8") as data:
        return json.load(data)

def save_json(data: Dict[str, Any]) -> None:

    with open(JSON_FILE_PATH, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent = 2)

def get_file_path(filename: str) -> str:

    if not filename or "/" in filename or "\\" in filename or ".." in filename:
        raise ValueError(f"Hibás filenév : {filename}")
    if not filename.endswith(".json"):
        raise ValueError(f"Hibás filenév : {filename}")
    return os.path.join(DATA_DIR, filename)

def load_json_file(filename: str) -> Dict[str, Any]:

    path = get_file_path(filename)
    with open(path, "r", encoding="utf-8") as data:
        return json.load(data)

def save_json_file(data: Dict[str, Any], filename: str) -> None:

    path = get_file_path(filename)
    with open(path, "w", encoding="utf-8") as file:
            
        json.dump(data, file, ensure_ascii=False, indent = 2)

EMPTY_DATA = {"Students": [], "Semesters": []}

def load_json_file_or_empty(filename: str) -> Dict[str, Any]:
    try:
        return load_json_file(filename)
    except FileNotFoundError:
        return copy.deepcopy(EMPTY_DATA)

def merge_data(current: Dict[str, Any], backup: Dict[str, Any], keep_extra: bool = True) -> Dict[str, Any]:
    students = []
    semesters = []
    backup_ids = []
    current_ids = []
    backup_sem_ids = []
    current_sem_ids = []

    for b in backup["Students"]:
        backup_ids.append(b["id"])

    for c in current["Students"]:
        current_ids.append(c["id"])

    for b in backup["Semesters"]:
        backup_sem_ids.append(b["student_id"])
    
    for c in current["Semesters"]:
        current_sem_ids.append(c["student_id"])

    
    for c in current["Students"]:
        if c["id"] in backup_ids or keep_extra == True:
            students.append(copy.deepcopy(c))

    for b in backup["Students"]:
        if b["id"] not in current_ids:
            students.append(copy.deepcopy(b))

    for c in current["Semesters"]:
        if c["student_id"] in backup_sem_ids or keep_extra == True:
            semesters.append(copy.deepcopy(c))
    
    for b in backup["Semesters"]:
        if b["student_id"] not in current_sem_ids:
            semesters.append(copy.deepcopy(b))

    for s in semesters:
        for b in backup["Semesters"]:
            if b["student_id"] == s["student_id"]:
                current_cuorse_ids = [c["course_id"] for c in s["courses"]]
                backup_course_ids = [c["course_id"] for c in b["courses"]]

                courses =  []
                for c in s["courses"]:
                    if c["course_id"] in backup_course_ids or keep_extra:
                        courses.append(copy.deepcopy(c))
                for c in b["courses"]:
                    if c["course_id"] not in current_cuorse_ids:
                        courses.append(copy.deepcopy(c))

                s["courses"] = courses

    return {"Students": students, "Semesters": semesters}





def diff_counts(old: Dict[str, Any], new: Dict[str, Any]) -> Dict[str, Dict[str, int]]:
    st_added = 0
    st_removed = 0
    st_updated = 0

    sem_added = 0
    sem_removed = 0
    sem_updated = 0

    course_added = 0
    course_removed = 0
    course_updated = 0


    old_student = {s["id"]: s for s in old["Students"]}
    new_student = {s["id"]: s for s in new["Students"]}

    for i in new_student:
        if i not in old_student:
            st_added += 1
    for i in old_student:
        if i not in new_student:
            st_removed += 1
        else:
            if old_student[i] != new_student[i]:
                st_updated += 1



    old_semesters = {s["student_id"]: (s["id"], s["term"]) for s in old["Semesters"]}
    new_semesters = {s["student_id"]: (s["id"], s["term"]) for s in new["Semesters"]}


    for i in new_semesters:
        if i not in old_semesters:
            sem_added += 1
    for i in old_semesters:
        if i not in new_semesters:
            sem_removed += 1
        else:
            if old_semesters[i] != new_semesters[i]:
                sem_updated += 1

    old_courses = {}
    for s in old["Semesters"]:
        for c in s["courses"]:
            old_courses[(s["student_id"], c["course_id"])] = c

    new_courses = {}
    for s in new["Semesters"]:
        for c in s["courses"]:
            new_courses[(s["student_id"], c["course_id"])] = c

    for i in new_courses:
        if i not in old_courses:
            course_added += 1
    for i in old_courses:
        if i not in new_courses:
            course_removed += 1
        else:
            if old_courses[i] != new_courses[i]:
                course_updated += 1

    return {
        "added":   {"students": st_added,   "semesters": sem_added,   "courses": course_added},
        "removed": {"students": st_removed, "semesters": sem_removed, "courses": course_removed},
        "updated": {"students": st_updated, "semesters": sem_updated, "courses": course_updated},
    }


    



def add_student(student: Dict[str, Any]) -> None:
    data = load_json()

    for s in data["Students"]:
        if s["id"] == student["id"]:
            raise ValueError(f"Már létezik hallgató ezzel az azonosítóval: {student['id']}")
        if s["neptun"] == student["neptun"]:
            raise ValueError(f"Már létezik hallgató ezzel a Neptun-kóddal: {student['neptun']}")
    data["Students"].append(student)

    save_json(data)

def add_semester(semester: Dict[str, Any]) -> None:
    data = load_json()
    exists = False
    
    for s in data["Students"]:
        if s["id"] == semester["student_id"]:
            exists = True

    if exists == False:
        raise ValueError(f"Nem található hallgató a megadott ID-val: {semester['student_id']}")

    
    for s in data["Semesters"]:
        if s["student_id"] == semester["student_id"]:
            raise ValueError(f"A hallgatónak már van féléve: {semester['student_id']}")
        
    data["Semesters"].append(semester)
    
    save_json(data)


def add_course_to_semester(student_id: int, course: Dict[str, Any]) -> Dict[str, Any]:
    data = load_json()
    exists = False
    semester = None

    for s in data["Students"]:
        if s["id"] == student_id:
            exists = True
    if  not exists:
        raise ValueError(f"Nem található hallgató a megadott ID-val: {student_id}")
    
    for s in data["Semesters"]:
        if student_id == s["student_id"]:
            semester = s
    if semester == None:
        raise ValueError(f"A hallgatónak nincs aktív féléve: {student_id}")
    course_ids = []
    for c in semester["courses"]:
        course_ids.append(c["course_id"])
    if course["course_id"] not in course_ids:
        semester["courses"].append(course)
    else:
        raise ValueError(f"A hallgató már jelentkezett a kurzusra: {course['course_id']}")

    save_json(data)
    return semester
            



def update_course_in_semester(student_id: int, course_id: int, course: Dict[str, Any]) -> Dict[str, Any]:
    data = load_json()
    exists = False
    semester = None
    searched_course = None

    
    for s in data["Students"]:
        if s["id"] == student_id:
            exists = True
    if  not exists:
        raise ValueError(f"Nem található hallgató a megadott ID-val: {student_id}")
    
        
    for s in data["Semesters"]:
        if student_id == s["student_id"]:
            semester = s
    if semester == None:
        raise ValueError(f"A hallgatónak nincs aktív féléve: {student_id}")
    
    course_index = -1
    for c in semester["courses"]:
        course_index += 1
        if course_id == c["course_id"]:
            searched_course = c
            break
    if searched_course == None:
        raise ValueError(f"A hallgatónak nincs ilyen kurzusa: {course_id}")
    
    semester["courses"][course_index] = course


    save_json(data)
    return semester
            


def remove_course_from_semester(student_id: int, course_id: int) -> Dict[str, Any]:
    data = load_json()
    exists = False
    semester = None
    searched_course = None
    
        
    for s in data["Students"]:
        if s["id"] == student_id:
            exists = True
    if  not exists:
        raise ValueError(f"Nem található hallgató a megadott ID-val: {student_id}")
        
            
    for s in data["Semesters"]:
        if student_id == s["student_id"]:
            semester = s
    if semester == None:
        raise ValueError(f"A hallgatónak nincs aktív féléve: {student_id}")
        
    course_index = -1
    for c in semester["courses"]:
        course_index += 1
        if course_id == c["course_id"]:
            searched_course = c
            break
    if searched_course == None:
        raise ValueError(f"A hallgatónak nincs ilyen kurzusa: {course_id}")

    semester["courses"].remove(semester["courses"][course_index])
    save_json(data)
    return semester
