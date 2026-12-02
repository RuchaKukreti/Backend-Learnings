from sqlalchemy import text

from app.database import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))

        print("Database connected successfully!")
        print("Test result:", result.scalar())

        database = connection.execute(
            text("SELECT DATABASE()")
        )
        print("Connected database:", database.scalar())

except Exception as error:
    print("Database connection failed!")
    print(error)

finally:
    engine.dispose()