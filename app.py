import os
from decimal import Decimal, InvalidOperation

import mysql.connector
from flask import Flask, flash, redirect, render_template, request, url_for

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "change-this-before-deploying")


def get_db():
    """Open a connection to the AWS RDS MySQL database."""
    return mysql.connector.connect(
        host=os.environ["DB_HOST"],
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        database=os.environ["DB_NAME"],
        connection_timeout=5,
    )


def initialize_db():
    """Create the table if it does not already exist."""
    connection = get_db()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS employees (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                role VARCHAR(100) NOT NULL,
                salary DECIMAL(10, 2) NOT NULL
            )
            """
        )
        connection.commit()
        cursor.close()
    finally:
        connection.close()


@app.route("/health")
def health():
    """Simple app + database health check."""
    connection = get_db()
    try:
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        return {"status": "ok", "database": "connected"}, 200
    finally:
        connection.close()


@app.route("/")
def index():
    connection = get_db()
    try:
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT id, name, role, salary FROM employees ORDER BY id DESC")
        employees = cursor.fetchall()
        cursor.close()
    finally:
        connection.close()
    return render_template("index.html", employees=employees)


@app.route("/employees", methods=["POST"])
def add_employee():
    name = request.form.get("name", "").strip()
    role = request.form.get("role", "").strip()
    salary_text = request.form.get("salary", "").strip()

    if not name or not role:
        flash("Name and role are required.", "error")
        return redirect(url_for("index"))

    try:
        salary = Decimal(salary_text)
        if salary < 0 or salary > Decimal("99999999.99"):
            raise InvalidOperation
    except (InvalidOperation, ValueError):
        flash("Enter a valid non-negative salary.", "error")
        return redirect(url_for("index"))

    connection = get_db()
    try:
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO employees (name, role, salary) VALUES (%s, %s, %s)",
            (name, role, salary),
        )
        connection.commit()
        cursor.close()
    finally:
        connection.close()

    flash("Employee added.", "success")
    return redirect(url_for("index"))


@app.route("/employees/<int:employee_id>/delete", methods=["POST"])
def delete_employee(employee_id):
    connection = get_db()
    try:
        cursor = connection.cursor()
        cursor.execute("DELETE FROM employees WHERE id = %s", (employee_id,))
        connection.commit()
        cursor.close()
    finally:
        connection.close()
    flash("Employee deleted.", "success")
    return redirect(url_for("index"))


@app.route("/employees/<int:employee_id>/edit", methods=["GET", "POST"])
def edit_employee(employee_id):
    connection = get_db()
    try:
        cursor = connection.cursor(dictionary=True)
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            role = request.form.get("role", "").strip()
            salary_text = request.form.get("salary", "").strip()
            try:
                salary = Decimal(salary_text)
                if not name or not role or salary < 0 or salary > Decimal("99999999.99"):
                    raise InvalidOperation
            except (InvalidOperation, ValueError):
                flash("Enter a name, role and valid non-negative salary.", "error")
                cursor.execute("SELECT * FROM employees WHERE id = %s", (employee_id,))
                employee = cursor.fetchone()
                if not employee:
                    flash("Employee not found.", "error")
                    return redirect(url_for("index"))
                return render_template("edit.html", employee=employee)

            cursor.execute(
                "UPDATE employees SET name=%s, role=%s, salary=%s WHERE id=%s",
                (name, role, salary, employee_id),
            )
            connection.commit()
            flash("Employee updated.", "success")
            return redirect(url_for("index"))

        cursor.execute("SELECT * FROM employees WHERE id = %s", (employee_id,))
        employee = cursor.fetchone()
        cursor.close()
    finally:
        connection.close()

    if not employee:
        flash("Employee not found.", "error")
        return redirect(url_for("index"))
    return render_template("edit.html", employee=employee)


if __name__ == "__main__":
    # For this learning project, create the table automatically at startup.
    initialize_db()
    app.run(host="0.0.0.0", port=5000)
