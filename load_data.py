import json
from db import get_connection

conn = get_connection()
cursor = conn.cursor()

with open(r"C:\Users\selva\Downloads\US_recipes_null.json", "r", encoding="utf-8") as file:
    data = json.load(file)

for key, recipe in data.items():   
    title = recipe.get("title")
    cuisine = recipe.get("cuisine")
    rating = recipe.get("rating")
    prep_time = recipe.get("prep_time")
    cook_time = recipe.get("cook_time")
    total_time = recipe.get("total_time")
    description = recipe.get("description")
    serves=recipe.get("serves")

    query = """
        INSERT INTO recipes
        (title, cuisine, rating, prep_time, cook_time, total_time, description,serves)
        VALUES (%s, %s, %s, %s, %s, %s, %s,%s)
    """

    values = (title, cuisine, rating, prep_time, cook_time, total_time, description,serves)

    cursor.execute(query, values)

conn.commit()
cursor.close()
conn.close()

print("JSON data inserted successfully!")