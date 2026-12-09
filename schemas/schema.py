import re
from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
from typing import List, Literal, Optional

'''

Útmutató a fájl használatához:

Az osztályokat a schema alapján ki kell dolgozni.

A schema.py az adatok küldésére és fogadására készített osztályokat tartalmazza.
Az osztályokban az adatok legyenek validálva.
 - az int adatok nem lehetnek negatívak.
 - az email mező csak e-mail formátumot fogadhat el.
 - a Neptun-kód pontosan 6 karakter, csak nagybetű (A-Z) és számjegy (0-9) lehet.
 - a félév (term) formátuma: ÉÉÉÉ/ÉÉ/F, pl. 2026/27/1 (F csak 1 vagy 2 lehet).
 - a tárgy kreditértéke 1 és 30 közötti egész szám.
 - az érdemjegy 1 és 5 közötti egész szám, vagy None (még nincs beírva).
 - egy félévben a felvett tárgyak összkreditje legfeljebb 30 lehet, és egy
   tárgy (course_id) csak egyszer szerepelhet benne (modell szintű validáció,
   lásd: @model_validator a feladatleírásban).
 - a teljes adatállomány (DataStore) legyen ellentmondásmentes (modell szintű validáció):
   egyedi hallgatói azonosítók és Neptun-kódok, egyedi félév-azonosítók, egy hallgatónak
   legfeljebb egy féléve van, és minden félév létező hallgatóhoz tartozik.
 - Hiba esetén ValueErrort kell dobni, lehetőség szerint ezt a
   kliens oldalon is jelezni kell.

'''

UniversityName = 'ELTE Tanulmányi Rendszer'

MAX_CREDITS_PER_SEMESTER = 30


class Course(BaseModel):
    course_id: int
    code: str
    name: str
    credit: int
    grade: Optional[int] = None

    @field_validator("course_id")
    @classmethod
    def validate_course_ids(cls, value: int) -> int:
        if value < 0:
            raise ValueError("Az id nem lehet negatív")
        return value
    
    @field_validator("code")
    @classmethod
    def validate_code(cls, value: str) -> str:
        if len(value) < 3 or len(value) > 20:
            raise ValueError("A tárgy kódja csak 3 és 20 karakter hosszú lehet")
        return value
    
    @field_validator("name")
    @classmethod
    def validate_name(cls, value: str) -> str:
        if value.strip() == "":
            raise ValueError("A tárgy neve nem lehet üres")
        return value
    
    @field_validator("credit")
    @classmethod
    def validate_credit(cls, value: int) -> int:
        if value < 1 or value > 30:
            raise ValueError("A tárgy kredit értéke 1 és 30 közötti szám")
        return value

    @field_validator("grade")
    @classmethod
    def validate_grade(cls, value: Optional[int]) -> Optional[int]:
        if value is not None and not 1 <= value <= 5:
            raise ValueError("A tárgy osztályzata 1 és 5 közötti szám")
        return value


class Semester(BaseModel):
    id: int
    student_id: int
    term: str
    courses: List[Course]

    @field_validator("id")
    @classmethod
    def validate_id(cls, value: int) -> int:
        if value < 0:
            raise ValueError("A félév ID-ja nem lehet negatív")
        return value
    
    @field_validator("student_id")
    @classmethod
    def validate_student_id(cls, value: int) -> int:
        if value < 0:
            raise ValueError("A hallgató ID-ja nem lehet negatív")
        return value
    
    @field_validator("term")
    @classmethod
    def validate_term(cls, value: str) -> str:
        if not re.fullmatch(r"\d{4}/\d{2}/[12]", value):
            raise ValueError("a félév formátuma csak: ÉÉÉÉ/ÉÉ/F, pl. 2026/27/1 (F csak 1 vagy 2) lehet.")
        return value

    @model_validator(mode="after")
    def validate_courses(self) -> "Semester":
        creditSum = 0
        course_ids = set()

        for c in self.courses:
            creditSum += c.credit
            if c.course_id in course_ids:
                raise ValueError(f"A tárgy többször szerepel")
            course_ids.add(c.course_id)
        if creditSum > 30:
            raise ValueError("A félév összkreditje nem haladhatja meg a 30-at")


        return self


class Student(BaseModel):
    id: int
    name: str
    email: EmailStr
    neptun: str

    @field_validator("id")
    @classmethod
    def validate_id(cls, value: int) -> int:
        if value < 0:
            raise ValueError("A hallgató ID-ja nem lehet negatív")
        return value
    
    @field_validator("neptun")
    @classmethod
    def validate_neptun(cls, value: str) -> str:
        value = value.strip().upper()
        if not re.fullmatch(r"[A-Z0-9]{6}", value):
            raise ValueError("Neptun-kód pontosan 6 karakter, csak nagybetű (A-Z) és számjegy (0-9) lehet")
        return value
    


class Statistics(BaseModel):
    student_id: int
    term: str
    total_credits: int
    completed_credits: int
    weighted_average: float

    


class DataStore(BaseModel):
    '''A data.json teljes tartalma - a mentés és visszatöltés ellenőrzéséhez.'''
    Students: List[Student]
    Semesters: List[Semester]

    @model_validator(mode="after")
    def validate_DataStore(self) -> "DataStore":
        student_ids = set()
        neptuns = set()
        for s in self.Students:

            if s.id in student_ids:
                raise ValueError(f"Nem ismétlődhet hallgatók azonosítója: {s.id}")
            if s.neptun in neptuns:
                raise ValueError(f"Nem ismétlődhet hallgatók neptun-kódja: {s.neptun}")
            
            student_ids.add(s.id)
            neptuns.add(s.neptun)

        semester_ids = set()
        semester_students_ids = set()
        
        for s in self.Semesters:

            if s.id in semester_ids:
                raise ValueError(f"Nem ismétlődhet félév azonosítója: {s.id}")
            if s.student_id in semester_students_ids:
                raise ValueError(f"Nem ismétlődhet hallgatók azonosítója: {s.student_id}")
            
            if s.student_id not in student_ids:
                raise ValueError(f"A félév nem létező hallgatóhoz tartozik: {s.student_id}")
            
            semester_ids.add(s.id)
            semester_students_ids.add(s.student_id)
        return self


class ChangeCount(BaseModel):
    '''A visszatöltés során megváltozott rekordok száma fajtánként.'''
    students: int
    semesters: int
    courses: int


class ReloadResult(BaseModel):
    '''A /reload végpont válasza.'''
    message: str
    source: str
    dest: str
    mode: str          # -> Literal["replace", "merge"]
    keep_extra: bool
    added: ChangeCount
    removed: ChangeCount
    updated: ChangeCount
