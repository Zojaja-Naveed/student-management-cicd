
from flask import Flask, render_template, request, redirect, url_for, flash
from mysql.connector import IntegrityError

from database import get_db_connection, initialize_database

app = Flask(__name__)
app.secret_key = "student-management-secret-key"

initialize_database()


@app.route("/")
def index():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM students ORDER BY id DESC")
        students = cursor.fetchall()
    finally:
        cursor.close()
        connection.close()

    return render_template("index.html", students=students)


@app.route("/add", methods=["GET", "POST"])
def add_student():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip()
        department = request.form["department"].strip()

        if not name or not email or not department:
            flash("All fields are required!", "error")
            return redirect(url_for("add_student"))

        connection = get_db_connection()
        cursor = connection.cursor()

        try:
            cursor.execute(
                "INSERT INTO students (name, email, department) "
                "VALUES (%s, %s, %s)",
                (name, email, department),
            )
            connection.commit()
            flash("Student added successfully!", "success")

        except IntegrityError:
            connection.rollback()
            flash("This email is already registered!", "error")

        finally:
            cursor.close()
            connection.close()

        return redirect(url_for("index"))

    return render_template("add_student.html")


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM students WHERE id = %s",
            (student_id,),
        )
        student = cursor.fetchone()

        if not student:
            return "Student not found", 404

        if request.method == "POST":
            name = request.form["name"].strip()
            email = request.form["email"].strip()
            department = request.form["department"].strip()

            if not name or not email or not department:
                flash("All fields are required!", "error")
                return redirect(
                    url_for("edit_student", student_id=student_id)
                )

            try:
                cursor.execute(
                    "UPDATE students SET name=%s, email=%s, "
                    "department=%s WHERE id=%s",
                    (name, email, department, student_id),
                )
                connection.commit()
                flash("Student updated successfully!", "success")

            except IntegrityError:
                connection.rollback()
                flash("This email is already registered!", "error")

            return redirect(url_for("index"))

    finally:
        cursor.close()
        connection.close()

    return render_template("add_student.html", student=student)


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    connection = get_db_connection()
    cursor = connection.cursor()

    try:
        cursor.execute(
            "DELETE FROM students WHERE id = %s",
            (student_id,),
        )
        connection.commit()
    finally:
        cursor.close()
        connection.close()

    flash("Student deleted successfully!", "success")
    return redirect(url_for("index"))
