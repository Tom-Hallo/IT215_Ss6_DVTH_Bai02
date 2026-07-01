from typing import Optional

from fastapi import FastAPI, status, HTTPException
from pydantic import BaseModel, Field, field_validator, EmailStr

app = FastAPI()

students = [
    {"id": 1, "code": "SV001", "name": "Nguyen Van A", "email": "a@gmail.com", "age": 20},
    {"id": 2, "code": "SV002", "name": "Tran Thi B", "email": "b@gmail.com", "age": 22},
    {"id": 3, "code": "SV003", "name": "Le Van C", "email": "c@gmail.com", "age": 18}
]


class StudentRequest(BaseModel):
    code: str = Field(min_length=1)
    name: str = Field(min_length=1)
    email: EmailStr
    age: int = Field(gt=0)

    @field_validator("code", "name")
    @classmethod
    def strip_string(cls, value: str):
        value = value.strip()

        if not value:
            raise ValueError("Không được để trống.")

        return value


@app.get("/students", tags=["Students"], status_code=status.HTTP_200_OK)
def show_students(
    keyword: Optional[str] = None,
    min_age: Optional[int] = None,
    max_age: Optional[int] = None
):
    result = students

    if keyword:
        keyword = keyword.lower()
        result = [
            student
            for student in result
            if keyword in student["code"].lower()
            or keyword in student["name"].lower()
            or keyword in student["email"].lower()
        ]

    if min_age is not None:
        result = [
            student
            for student in result
            if student["age"] >= min_age
        ]

    if max_age is not None:
        result = [
            student
            for student in result
            if student["age"] <= max_age
        ]

    return {
        "status": "success",
        "message": "Lấy danh sách học viên thành công",
        "data": result
    }


@app.get("/students/{student_id}", tags=["Students"], status_code=status.HTTP_200_OK)
def show_student(student_id: int):
    for student in students:
        if student["id"] == student_id:
            return {
                "status": "success",
                "message": "Lấy học viên thành công",
                "data": student
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found."
    )


@app.post("/students", tags=["Students"], status_code=status.HTTP_201_CREATED)
def add_student(student_request: StudentRequest):
    new_student = {
        "id": len(students) + 1,
        "code": student_request.code,
        "name": student_request.name,
        "email": student_request.email,
        "age": student_request.age
    }

    students.append(new_student)

    return {
        "status": "success",
        "message": "Thêm học viên thành công",
        "data": new_student
    }


@app.put("/students/{student_id}", tags=["Students"], status_code=status.HTTP_200_OK)
def update_student(student_id: int, student_request: StudentRequest):
    for index, student in enumerate(students):
        if student["id"] == student_id:
            students[index].update({
                "code": student_request.code,
                "name": student_request.name,
                "email": student_request.email,
                "age": student_request.age
            })

            return {
                "status": "success",
                "message": "Cập nhật học viên thành công",
                "data": students[index]
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found."
    )


@app.delete("/students/{student_id}", tags=["Students"], status_code=status.HTTP_200_OK)
def delete_student(student_id: int):
    for index, student in enumerate(students):
        if student["id"] == student_id:
            deleted_student = students.pop(index)

            return {
                "status": "success",
                "message": "Xóa học viên thành công",
                "data": deleted_student
            }

    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Student not found."
    )