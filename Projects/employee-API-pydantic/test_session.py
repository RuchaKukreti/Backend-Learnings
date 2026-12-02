from sqlalchemy import text

from app.database import SessionLocal

db = SessionLocal()

try:
    result = db.execute(
        text("SELECT * FROM employees")
    )

    employees = result.fetchall()

    for employee in employees:
        print(employee)

finally:
    db.close()