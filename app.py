import json
import os
import re
from functools import wraps
from typing import Dict, List, Optional

from flask import Flask, flash, redirect, render_template, request, session, url_for

app = Flask(__name__)
app.secret_key = "change-this-secret-key"

DATA_FILE = os.path.join(os.path.dirname(__file__), "data", "students.json")
VALID_USERNAME = "admin"
VALID_PASSWORD = "admin123"
ID_PATTERN = re.compile(r"^\d{12}$")
NAME_PATTERN = re.compile(r"^[A-Za-z ]{3,50}$")
EMAIL_PATTERN = re.compile(r"^[\w\.-]+@[\w\.-]+\.\w+$")
MAJOR_PATTERN = re.compile(r"^[A-Za-z ]{2,50}$")


class ValidationError(Exception):
    """Custom exception for input validation errors."""


class Student:
    """Encapsulasi data mahasiswa dengan properti yang aman."""

    def __init__(self, student_id: str, name: str, email: str, major: str) -> None:
        self._student_id = student_id
        self._name = name
        self._email = email
        self._major = major

    @property
    def student_id(self) -> str:
        return self._student_id

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        self._name = value

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, value: str) -> None:
        self._email = value

    @property
    def major(self) -> str:
        return self._major

    @major.setter
    def major(self, value: str) -> None:
        self._major = value

    def to_dict(self) -> Dict[str, str]:
        return {
            "student_id": self.student_id,
            "name": self.name,
            "email": self.email,
            "major": self.major,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, str]) -> "Student":
        return cls(
            student_id=data["student_id"],
            name=data["name"],
            email=data["email"],
            major=data["major"],
        )


class BaseDataManager:
    """Kelas dasar untuk mengelola operasi file dan objek."""

    def load_data(self) -> List[Student]:
        raise NotImplementedError

    def save_data(self, students: List[Student]) -> None:
        raise NotImplementedError


class StudentManager(BaseDataManager):
    """Manajemen data mahasiswa dengan pewarisan dan polymorphism."""

    def load_data(self) -> List[Student]:
        # File I/O: Membaca data mahasiswa dari file JSON.
        if not os.path.exists(DATA_FILE):
            return []

        with open(DATA_FILE, "r", encoding="utf-8") as file:
            try:
                raw_data = json.load(file)
            except json.JSONDecodeError:
                return []

        return [Student.from_dict(entry) for entry in raw_data]

    def save_data(self, students: List[Student]) -> None:
        # File I/O: Menyimpan data mahasiswa ke file JSON.
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            data_list = [student.to_dict() for student in students]
            json.dump(data_list, file, indent=2)

    def validate_student(self, student_id: str, name: str, email: str, major: str) -> None:
        # Validasi regex untuk memastikan data sesuai format yang diharapkan.
        if not ID_PATTERN.match(student_id):
            raise ValidationError("Format NIM tidak valid. Contoh: 241011450454")
        if not NAME_PATTERN.match(name):
            raise ValidationError("Nama harus alphabet dan 3-50 karakter.")
        if not EMAIL_PATTERN.match(email):
            raise ValidationError("Email tidak valid.")
        if not MAJOR_PATTERN.match(major):
            raise ValidationError("Jurusan harus alphabet dan 2-50 karakter.")

    def find_by_id(self, students: List[Student], student_id: str) -> Optional[Student]:
        # Linear Search: O(n)
        for student in students:
            if student.student_id == student_id:
                return student
        return None

    def linear_search_by_name(self, students: List[Student], name_query: str) -> List[Student]:
        # Linear Search: O(n)
        return [student for student in students if name_query.lower() in student.name.lower()]

    def sequential_search_by_email(self, students: List[Student], email_query: str) -> Optional[Student]:
        # Sequential Search: O(n) - mirip linear search, digunakan untuk email.
        for student in students:
            if student.email.lower() == email_query.lower():
                return student
        return None

    def binary_search_by_id(self, students: List[Student], student_id: str) -> Optional[Student]:
        # Binary Search: O(log n)
        sorted_students = self.sort_by_id_insertion(students.copy())
        left = 0
        right = len(sorted_students) - 1

        while left <= right:
            mid = (left + right) // 2
            if sorted_students[mid].student_id == student_id:
                return sorted_students[mid]
            if sorted_students[mid].student_id < student_id:
                left = mid + 1
            else:
                right = mid - 1
        return None

    def sort_by_id_insertion(self, students: List[Student]) -> List[Student]:
        # Insertion Sort: O(n^2)
        for i in range(1, len(students)):
            key_student = students[i]
            j = i - 1
            while j >= 0 and students[j].student_id > key_student.student_id:
                students[j + 1] = students[j]
                j -= 1
            students[j + 1] = key_student
        return students

    def sort_by_name_merge(self, students: List[Student]) -> List[Student]:
        # Merge Sort: O(n log n)
        if len(students) <= 1:
            return students

        mid = len(students) // 2
        left = self.sort_by_name_merge(students[:mid])
        right = self.sort_by_name_merge(students[mid:])
        return self._merge_by_name(left, right)

    def _merge_by_name(self, left: List[Student], right: List[Student]) -> List[Student]:
        merged: List[Student] = []
        left_index = 0
        right_index = 0

        while left_index < len(left) and right_index < len(right):
            if left[left_index].name.lower() <= right[right_index].name.lower():
                merged.append(left[left_index])
                left_index += 1
            else:
                merged.append(right[right_index])
                right_index += 1

        merged.extend(left[left_index:])
        merged.extend(right[right_index:])
        return merged

    def bubble_sort_by_name(self, students: List[Student]) -> List[Student]:
        # Bubble Sort: O(n^2)
        n = len(students)
        for i in range(n):
            swapped = False
            for j in range(0, n - i - 1):
                if students[j].name.lower() > students[j + 1].name.lower():
                    students[j], students[j + 1] = students[j + 1], students[j]
                    swapped = True
            if not swapped:
                break
        return students

    def shell_sort_by_id(self, students: List[Student]) -> List[Student]:
        # Shell Sort: O(n^(3/2)) average
        n = len(students)
        gap = n // 2
        while gap > 0:
            for i in range(gap, n):
                temp = students[i]
                j = i
                while j >= gap and students[j - gap].student_id > temp.student_id:
                    students[j] = students[j - gap]
                    j -= gap
                students[j] = temp
            gap //= 2
        return students


manager = StudentManager()


def load_students() -> List[Student]:
    return manager.load_data()


def save_students(students: List[Student]) -> None:
    manager.save_data(students)


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get("logged_in"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped_view


@app.route("/", methods=["GET", "POST"])
def login() -> str:
    if session.get("logged_in"):
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "").strip()

        if username == VALID_USERNAME and password == VALID_PASSWORD:
            session["logged_in"] = True
            flash("Login berhasil.", "success")
            return redirect(url_for("dashboard"))

        flash("Username atau password salah.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout() -> str:
    session.clear()
    flash("Anda telah logout.", "success")
    return redirect(url_for("login"))


@app.route("/dashboard", methods=["GET"])
@login_required
def dashboard() -> str:
    students = load_students()
    search_query = request.args.get("search", "").strip()
    search_type = request.args.get("search_type", "name")
    sort_type = request.args.get("sort_type", "id")
    sorted_students = students

    if search_query:
        if search_type == "id":
            result = manager.find_by_id(students, search_query)
            sorted_students = [result] if result else []
        elif search_type == "email":
            result = manager.sequential_search_by_email(students, search_query)
            sorted_students = [result] if result else []
        else:
            sorted_students = manager.linear_search_by_name(students, search_query)

    if sort_type == "id_insertion":
        sorted_students = manager.sort_by_id_insertion(sorted_students)
    elif sort_type == "name_merge":
        sorted_students = manager.sort_by_name_merge(sorted_students)
    elif sort_type == "name_bubble":
        sorted_students = manager.bubble_sort_by_name(sorted_students)
    elif sort_type == "id_shell":
        sorted_students = manager.shell_sort_by_id(sorted_students)

    return render_template(
        "index.html",
        students=sorted_students,
        search_query=search_query,
        search_type=search_type,
        sort_type=sort_type,
    )


@app.route("/add", methods=["GET"])
@login_required
def add_form() -> str:
    return render_template("add.html")


@app.route("/add", methods=["POST"])
@login_required
def add_student() -> str:
    student_id = request.form.get("student_id", "").strip().upper()
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()
    major = request.form.get("major", "").strip()
    students = load_students()

    try:
        manager.validate_student(student_id, name, email, major)
        if manager.find_by_id(students, student_id):
            raise ValidationError("NIM sudah ada dalam data.")

        students.append(Student(student_id, name, email, major))
        save_students(students)
        flash("Mahasiswa berhasil ditambahkan.", "success")
    except ValidationError as error:
        flash(str(error), "error")

    return redirect(url_for("dashboard"))


@app.route("/edit/<student_id>", methods=["GET", "POST"])
@login_required
def edit_student(student_id: str) -> str:
    students = load_students()
    student = manager.find_by_id(students, student_id)

    if not student:
        flash("Mahasiswa tidak ditemukan.", "error")
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        major = request.form.get("major", "").strip()

        try:
            manager.validate_student(student_id, name, email, major)
            student.name = name
            student.email = email
            student.major = major
            save_students(students)
            flash("Data mahasiswa berhasil diubah.", "success")
            return redirect(url_for("dashboard"))
        except ValidationError as error:
            flash(str(error), "error")

    return render_template("index.html", students=students, edit_student=student)


@app.route("/delete/<student_id>", methods=["GET"])
@login_required
def delete_student(student_id: str) -> str:
    students = load_students()
    student = manager.find_by_id(students, student_id)

    if not student:
        flash("Mahasiswa tidak ditemukan.", "error")
    else:
        students = [item for item in students if item.student_id != student_id]
        save_students(students)
        flash("Mahasiswa berhasil dihapus.", "success")

    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump([], file)
    app.run(debug=True, port=5000)
