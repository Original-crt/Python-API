from typing import Literal
from schemas.schema import Student, Semester, Course, Statistics, DataStore, ReloadResult
from fastapi.responses import JSONResponse
from fastapi import HTTPException, APIRouter
from pydantic import ValidationError
from data.filehandler import add_student, add_semester, add_course_to_semester, update_course_in_semester, remove_course_from_semester, load_json_file, load_json_file_or_empty, save_json_file, merge_data, diff_counts, get_file_path
from data.filereader import get_student_by_id, get_semester_by_student_id, get_courses_by_student_id, get_all_students, get_statistics, load_json

'''

Útmutató a fájl használatához:

- Minden route esetén adjuk meg a response_modell értékét (típus)
- Ügyeljünk a típusok megadására
- A függvények visszatérési értéke JSONResponse() legyen
- Minden függvény tartalmazzon hibakezelést, hiba esetén dobjon egy HTTPException-t
- Az adatokat a data.json fájlba kell menteni.
- A HTTP válaszok minden esetben tartalmazzák a
  megfelelő Státus Code-ot, pl. 201 - Created, 200 - OK, 400 - Bad Request,
  404 - Not Found, 409 - Conflict, 422 - Unprocessable Entity

'''

routers = APIRouter()

@routers.post('/addstudent',response_model=Student, status_code=201)
def addstudent(student: Student) -> Student:
    try:
        add_student(student.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=409,detail=str(e))
    return JSONResponse(content=student.model_dump(), status_code=201)

@routers.post('/addsemester', response_model=str, status_code=201)
def addsemester(studentid: int, term: str) -> str:
    try:
        get_student_by_id(studentid)

    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    data = load_json()
    maxIndex = 0

    for s in data["Semesters"]:
        if s["id"] > maxIndex:
            maxIndex = s["id"]
    new_semester = {"id": maxIndex + 1, "student_id": studentid, "term": term, "courses": []}

    try:
        Semester.model_validate(new_semester)

    except ValidationError as e:
        raise HTTPException(status_code=422, detail=str(e))

    try:
        add_semester(new_semester)
    except ValueError as e:
        raise HTTPException(status_code=409, detail=str(e))

    return JSONResponse(content="Sikeres félév létrehozás.", status_code=201)

@routers.post('/enrollcourse', response_model=Semester, status_code=201)
def enrollcourse(studentid: int, course: Course) -> Semester:
    try:
        sem = get_semester_by_student_id(studentid)
        for c in sem["courses"]:
            if c["course_id"] == course.course_id:
                raise HTTPException(status_code=409, detail=f"A tárgy már fel van véve: {course.course_id}")
    except ValueError as e:
        raise HTTPException(status_code=404,detail=str(e))

    try:
        Semester.model_validate({**sem, "courses": sem["courses"] + 
        [course.model_dump()]})
    except ValidationError as e:
        raise HTTPException(status_code=400,detail=str(e))
    try:
        sem = add_course_to_semester(studentid, course.model_dump())
    

    except ValueError as e:
        raise HTTPException(status_code=409,detail=str(e))
    return JSONResponse(content=sem,status_code=201)
    

@routers.put('/updatecourse', response_model=Semester)
def updatecourse(studentid: int, courseid: int, course: Course) -> Semester:

    if course.course_id != courseid:
        raise HTTPException(status_code=400, detail="A paraméterként kapott tárgyak azonosítója nem egyezik")

    try:
        sem = get_semester_by_student_id(studentid)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


    found = False
    new_courses = []
    for c in sem["courses"]:

        if c["course_id"] == courseid:
            new_courses.append(course.model_dump())
            found = True
        else:
            new_courses.append(c)

    if found == False:
        raise HTTPException(status_code=404, detail=f"A hallgatónak nincs ilyen kurzusa: {courseid}")

    try:
        Semester.model_validate({**sem, "courses": new_courses})
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        sem = update_course_in_semester(studentid, courseid, course.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

    return JSONResponse(status_code=200, content=sem)

@routers.delete('/dropcourse', response_model=Semester)
def dropcourse(studentid: int, courseid: int) -> Semester:
    try:

        sem = remove_course_from_semester(studentid, courseid)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return JSONResponse(content=sem, status_code=200)

@routers.get('/student',response_model=Student)
def student(studentid: int) -> Student:
    try:
        student = get_student_by_id(studentid)
    except ValueError as e:
        raise HTTPException(status_code=404,detail=str(e))
    return JSONResponse(content=student,status_code=200)

@routers.get('/students',response_model=list[Student])
def students() -> list[Student]:

    students = get_all_students()

    return JSONResponse(content=students,status_code=200)

@routers.get('/semester',response_model=list[Course])
def semester(studentid: int) -> list[Course]:
    try:
        courses = get_semester_by_student_id(studentid)["courses"]
    except ValueError as e:
        raise HTTPException(status_code=404,detail=str(e))
    return JSONResponse(content=courses,status_code=200)

@routers.get('/getaverage',response_model=Statistics)
def getaverage(studentid: int) -> Statistics:
    try:
        Statistics = get_statistics(studentid)
    except ValueError as e:
        raise HTTPException(status_code=404,detail=str(e))
    return JSONResponse(content=Statistics,status_code=200)
    

@routers.post('/save', status_code=201)
def save(source: str = "data.json", dest: str = "backup.json") -> dict:
    try:
        get_file_path(source)
        get_file_path(dest)

        if source == dest:
            raise HTTPException(status_code=400, detail="A forrás és a cél fájl nem lehet azonos")
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    try:
        data = load_json_file(source)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Nem található file: {source}")

    
    try:
        DataStore.model_validate(data)
    except ValidationError as e:
        raise HTTPException(status_code=422,detail=f"A file nem felel meg a sémának")

    save_json_file(data, dest)
    return JSONResponse(status_code=201, content={"message": "Sikeres mentés.", "source": source, "dest": dest})



@routers.post('/reload', response_model=ReloadResult)
def reload(source: str = "backup.json", dest: str = "data.json",
    mode: Literal["replace", "merge"] = "replace", keep_extra: bool = True) -> ReloadResult:
    
    try:
        get_file_path(source)
        get_file_path(dest)

        if source == dest:
            raise HTTPException(status_code=400, detail="A forrás és a cél fájl nem lehet azonos")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        backup = load_json_file(source)

    except FileNotFoundError:
        raise HTTPException(status_code=404, detail=f"Nem található file: {source}")


    try:
        DataStore.model_validate(backup)

    except ValidationError as e:
        raise HTTPException(status_code=422, detail="A file nem felel meg a sémának")

    current = load_json_file_or_empty(dest)

    if mode == "replace":
        new_data = backup

    else:
        new_data = merge_data(current, backup, keep_extra)
        try:
            DataStore.model_validate(new_data)

        except ValidationError as e:
            raise HTTPException(status_code=409, detail="Az összefésült adatok ellentmondanak egymásnak")

    changes = diff_counts(current, new_data)

    save_json_file(new_data, dest)


    return JSONResponse(status_code=200, content={
        "message": "Sikeres visszatöltés.",
        "source": source,
        "dest": dest,
        "mode": mode,
        "keep_extra": keep_extra,
        "added": changes["added"],
        "removed": changes["removed"],
        "updated": changes["updated"]

    })
