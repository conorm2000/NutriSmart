from flask import Flask, render_template, request, redirect, session, url_for
import json
import os

from nutrition_data import foods


app = Flask(__name__)

app.secret_key = "nutrismart_secret_key"


USER_FILE = "database/users.json"



# ==========================
# USER DATABASE
# ==========================


def load_users():

    if not os.path.exists(USER_FILE):

        return []

    with open(USER_FILE, "r", encoding="utf-8") as file:

        return json.load(file)



def save_users(users):

    os.makedirs("database", exist_ok=True)

    with open(USER_FILE, "w", encoding="utf-8") as file:

        json.dump(
            users,
            file,
            indent=4
        )



def get_user(username):

    users = load_users()

    for user in users:

        if user["username"] == username:

            return user

    return None





# ==========================
# HEALTH SCORE SYSTEM
# ==========================


def calculate_health_score(food):

    score = 50

    protein = food.get("protein", 0)
    fiber = food.get("fiber", 0)
    fat = food.get("fat", 0)
    calories = food.get("calories", 0)


    if protein >= 20:
        score += 15


    if fiber >= 5:
        score += 10


    if fat <= 10:
        score += 10


    if calories <= 300:
        score += 10


    if score > 100:
        score = 100


    return score


# ==========================
# FOOD DATABASE
# ==========================


def lookup_nutrition(food):

    food = food.lower().strip()


    result = foods.get(food)


    if result:

        result["score"] = calculate_health_score(result)


        return result



    return {

        "name": food.title(),

        "category": "Unknown",

        "image": "/static/images/default_food.jpg",

        "calories": 0,

        "protein": 0,

        "carbs": 0,

        "fat": 0,

        "fiber": 0,

        "sugar": 0,

        "sodium": 0,

        "score": 0,

        "benefits": [
            "Food information not available yet."
        ],

        "tip":
        "Try another food."
    }



# ==========================
# HOME
# ==========================


@app.route("/", methods=["GET","POST"])
def home():


    if request.method == "POST":


        food = request.form["food"]


        return redirect(

            url_for(

                "result",

                food=food

            )

        )



    return render_template("index.html")







# ==========================
# RESULTS
# ==========================


@app.route("/result/<food>")
def result(food):


    nutrition = lookup_nutrition(food)



    return render_template(

        "result.html",

        nutrition=nutrition,

        food=food

    )

    # ==========================
# HEALTHY ALTERNATIVE
# ==========================


@app.route("/alternative/<food>")
def alternative(food):


    alternatives = {


        "pizza": {


            "original":"Pizza",


            "alternative":"Chicken Vegetable Flatbread",


            "score":"9/10",


            "improvements":[

                "Higher protein",

                "More vegetables",

                "Lower saturated fat",

                "Better portion control"

            ],


            "ingredients":[

                "Whole wheat flatbread",

                "Grilled chicken",

                "Spinach",

                "Tomatoes",

                "Light mozzarella cheese"

            ],


            "instructions":[

                "Add chicken and vegetables to flatbread",

                "Sprinkle light cheese",

                "Bake for 10-12 minutes"

            ]

        },





        "chicken": {


            "original":"Chicken Breast",


            "alternative":"Mediterranean Chicken Bowl",


            "score":"10/10",


            "improvements":[

                "More fiber",

                "Balanced carbohydrates",

                "Added healthy fats"

            ],


            "ingredients":[

                "Grilled chicken",

                "Brown rice",

                "Avocado",

                "Vegetables",

                "Greek yogurt sauce"

            ],


            "instructions":[

                "Cook brown rice",

                "Grill chicken",

                "Combine ingredients in bowl"

            ]

        },





        "banana": {


            "original":"Banana",


            "alternative":"Protein Banana Smoothie",


            "score":"9/10",


            "improvements":[

                "Higher protein",

                "Better recovery meal",

                "More balanced nutrition"

            ],


            "ingredients":[

                "Banana",

                "Greek yogurt",

                "Protein powder",

                "Almond milk"

            ],


            "instructions":[

                "Blend all ingredients",

                "Serve chilled"

            ]

        }

    }



    result = alternatives.get(food.lower())



    if not result:


        result = {


            "original":food.title(),


            "alternative":"Balanced NutriSmart Meal",


            "score":"8/10",


            "improvements":[

                "More balanced nutrients"

            ],


            "ingredients":[

                "Protein",

                "Vegetables",

                "Healthy carbohydrates"

            ],


            "instructions":[

                "Combine ingredients",

                "Prepare using healthy cooking methods"

            ]

        }



    return render_template(

        "alternative.html",

        alternative=result

    )






# ==========================
# REGISTER
# ==========================


@app.route("/register", methods=["GET","POST"])
def register():


    if request.method == "POST":


        users = load_users()


        users.append({


            "username":request.form["username"],

            "email":request.form["email"],

            "password":request.form["password"],

            "bio":"Food lover",

            "profile_image":"/static/images/default_profile.png",

            "posts":[]

        })


        save_users(users)


        return redirect("/login")



    return render_template("register.html")







# ==========================
# LOGIN
# ==========================


@app.route("/login", methods=["GET","POST"])
def login():


    if request.method == "POST":


        user=get_user(

            request.form["username"]

        )



        if user and user["password"] == request.form["password"]:


            session["username"]=user["username"]


            return redirect("/profile")



        return "Invalid login"



    return render_template("login.html")







# ==========================
# PROFILE
# ==========================


@app.route("/profile")
def profile():


    if "username" not in session:

        return redirect("/login")



    user=get_user(

        session["username"]

    )



    return render_template(

        "profile.html",

        user=user

    )







# ==========================
# LOGOUT
# ==========================


@app.route("/logout")
def logout():


    session.pop(

        "username",

        None

    )


    return redirect("/")






# ==========================
# FOOD CATEGORIES
# ==========================


@app.route("/categories")
def categories():

    categories = {}


    for key, food in foods.items():

        category = food.get("category", "Other")


        if category not in categories:

            categories[category] = []


        categories[category].append(key)



    return render_template(

        "categories.html",

        categories=categories

    )
# ==========================
# BMI CALCULATOR
# ==========================

@app.route("/bmi", methods=["GET", "POST"])
def bmi():

    bmi = None
    category = ""
    advice = ""

    if request.method == "POST":

        try:

            feet = float(request.form["feet"])
            inches = float(request.form["inches"])
            weight = float(request.form["weight"])


            # Convert height into total inches
            total_inches = (feet * 12) + inches


            # BMI calculation (US formula)
            bmi = round(
                (weight / (total_inches * total_inches)) * 703,
                1
            )


            if bmi < 18.5:

                category = "Underweight"

                advice = (
                    "Consider adding more nutrient-rich foods "
                    "and increasing healthy calorie intake."
                )


            elif bmi < 25:

                category = "Healthy Weight"

                advice = (
                    "Great job! Continue maintaining a balanced "
                    "diet and regular exercise."
                )


            elif bmi < 30:

                category = "Overweight"

                advice = (
                    "Increasing physical activity and choosing "
                    "balanced meals can improve your health."
                )


            else:

                category = "Obese"

                advice = (
                    "Consider creating a structured health plan "
                    "with professional guidance."
                )


        except Exception as e:

            print(e)

            bmi = None



    return render_template(
        "bmi.html",
        bmi=bmi,
        category=category,
        advice=advice
    )
# ==========================
# DAILY CALORIE CALCULATOR
# ==========================

@app.route("/calories", methods=["GET", "POST"])
def calories():

    results = None

    if request.method == "POST":

        try:

            age = int(request.form["age"])
            gender = request.form["gender"]

            feet = float(request.form["feet"])
            inches = float(request.form["inches"])

            weight_lbs = float(request.form["weight"])

            activity = float(request.form["activity"])


            # Convert to metric
            height_cm = ((feet * 12) + inches) * 2.54
            weight_kg = weight_lbs * 0.453592


            # Mifflin-St Jeor Equation
            if gender == "male":
                bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
            else:
                bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161


            maintain = round(bmr * activity)
            lose = round(maintain - 500)
            gain = round(maintain + 500)

            results = {
                "bmr": round(bmr),
                "maintain": maintain,
                "lose": lose,
                "gain": gain
            }

        except Exception as e:
            print(e)

    return render_template(
        "calories.html",
        results=results
    )
if __name__ == "__main__":


    app.run(debug=True)