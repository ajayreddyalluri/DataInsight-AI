
import duckdb

connection = duckdb.connect(":memory:")

connection.execute("""
    CREATE TABLE air_quality (
        city VARCHAR,
        pm25 FLOAT
    )
""")

connection.execute("""
    INSERT INTO air_quality VALUES
    ('Hyderabad', 45.5),
    ('Delhi', 120.3),
    ('Mumbai', 65.8)
""")

result = connection.execute("""
    SELECT city, pm25
    FROM air_quality
    ORDER BY pm25 DESC
""").fetchall()

for row in result:
    print(row)

connection.close()
