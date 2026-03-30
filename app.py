from flask import Flask,render_template,request,redirect
from flask_sqlalchemy import SQLAlchemy
import requests
app = Flask(__name__)

# Database configuration
app.config['SQLALCHEMY_DATABASE_URI']='sqlite:///users.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Ye Flask app ko database se connect karna
db = SQLAlchemy(app)

# database table create
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100))
    email = db.Column(db.String(100),unique=True)
    password = db.Column(db.String(100))

# database create 
with app.app_context():
    db.create_all()


@app.route("/")
def login():
    return render_template("login.html")

@app.route("/register")
def register():
    return render_template("register.html")

# registration ka data store krenge
@app.route("/register_user",methods=["POST"])
def register_user():
    username = request.form["username"]
    email = request.form["email"]
    password = request.form["password"]

    user = User(username=username, email=email, password=password)

    db.session.add(user)
    db.session.commit() 
    return render_template("login.html", message="Registration Successful")

# login check
@app.route("/login_check",methods=["POST"])
def login_check():
    username = request.form.get("username")
    email = request.form.get("email") 
    password = request.form.get("password") 
    user = User.query.filter_by(username=username, password=password).first() 
    if user:
         return redirect("/dashboard")
    else: 
        return render_template("invalid.html")

# dashboard
API_KEY = "dcffbcb0ee4cbab51fdceea52e91a29c"

@app.route("/dashboard", methods=["GET","POST"])
def index():

    weather = None
    error = None

    if request.method == "POST":

        city = request.form["city"]

        url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

        response = requests.get(url)
        data = response.json()

        if data["cod"] == 200:

            weather = {
                "temperature": data['main']['temp'],
                "city": city,
                "description": data['weather'][0]['description'],
                "icon": data['weather'][0]['icon']
            }
        else:
            error = "City not found!"

    return render_template("dashboard.html", weather=weather, error=error)

if __name__ == "__main__": 
    app.run(debug=True)