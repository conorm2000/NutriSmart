from flask import Flask, render_template, request

from nutrition_data import foods


app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        food = request.form["food"].lower().strip()


        nutrition = foods.get(food)


        if nutrition:

            return render_template(
                "result.html",
                nutrition=nutrition
            )


        else:

            return render_template(
                "result.html",
                nutrition={
                    "name": "Food Not Found",
                    "category": "Unknown",
                    "image": "",
                    "calories": "N/A",
                    "protein": "N/A",
                    "carbs": "N/A",
                    "fat": "N/A",
                    "fiber": "N/A",
                    "health": "❓",
                    "benefits": [
                        "Try another food"
                    ],
                    "tip": "Add more foods to the database.",
                    "prep": {
                        "prep_time": "N/A",
                        "cook_time": "N/A",
                        "difficulty": "N/A",
                        "servings": "N/A"
                    },
                    "ingredients": [],
                    "instructions": [],
                    "alternatives": [],
                    "recommended": []
                }
            )


    return render_template("index.html")





if __name__ == "__main__":

    app.run(debug=True)