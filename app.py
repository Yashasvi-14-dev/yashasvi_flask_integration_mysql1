
from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector
from mysql.connector import Error

db_config={
    'host':"localhost",
    'user':"root",       
    'password':"root",       
    'database':"flask_app"
}

def get_db_connection():
    try:
        connection=mysql.connector.connect(**db_config)
        if connection.is_connected():
            return connection
    except Error as e:
        print(f"Error connecting to MySQL:{e}")
        return None

app = Flask(__name__)
app.secret_key = "your_secret_key"


@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        connection=get_db_connection()
        cursor=connection.cursor()

        cursor.execute("SELECT * FROM users WHERE username=%s", (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            flash("User already exists! Please login.", "error")
            return redirect(url_for('login'))

        cursor.execute("INSERT INTO users (username, email, password) "\
                       "VALUES (%s, %s, %s)",(username, email, password))
        connection.commit()

        flash("Registration successful! Please login.", "success")
        return redirect(url_for('login'))

    return render_template('register.html')
    cursor.close()
    connection.close()
 

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        connection=get_db_connection()
        cursor=connection.cursor(dictionary=True)

        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()

        if user:
            session['username'] = user['username']
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid credentials!", "error")

    return render_template('login.html')
    cursor.close()
    connection.close()


@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('login'))
    return render_template("dashboard.html", username=session['username'])

    
@app.route('/about')
def about():
    return "<h2 style='text-align:center;'>About Page</h2>"

@app.route('/settings')
def settings():
    return "<h2 style='text-align:center;'>Settings Page</h2>"

@app.route('/employee_list')
def employee_list():
    if 'username' not in session:
        return redirect(url_for('login'))

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)
    cursor.execute("SELECT * FROM employees")
    employees = cursor.fetchall()
    cursor.close()
    connection.close()

    return render_template("employee_list.html", employees=employees)

@app.route('/add_employee', methods=['GET', 'POST'])
def add_employee():
    if 'username' not in session:
        return redirect(url_for('login'))

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email'] 
        department = request.form['department']
        salary = request.form['salary']

        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("INSERT INTO employees (name, email, department, salary) VALUES (%s, %s, %s, %s)",
                       (name, email, department, salary))
        connection.commit()
        cursor.close()
        connection.close()

        flash("Employee added successfully!", "success")
        return redirect(url_for('dashboard'))

    return render_template('add_employee.html')


@app.route('/logout')
def logout():
    session.pop('username', None)
    flash("Logged out successfully!", "success")
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)
