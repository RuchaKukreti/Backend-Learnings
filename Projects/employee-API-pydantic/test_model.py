from app.models.employee import Employee

print("Table name:", Employee.__tablename__)
print("Columns:", list(Employee.__table__.columns.keys()))