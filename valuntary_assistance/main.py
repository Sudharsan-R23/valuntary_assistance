from flask import Flask, render_template, Response, flash, redirect, request, session, abort, url_for, jsonify
import mysql
import os
import base64
import io
import math
import mysql.connector
import hashlib
from datetime import datetime
import calendar
import random
from random import randint
from urllib.request import urlopen
import webbrowser
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from werkzeug.utils import secure_filename
from PIL import Image
import urllib.request
import urllib.parse

# Function to create a new MySQL connection
def get_db_connection():
    return mysql.connector.connect(
        
        host="localhost",
        user="root",
        password="",
        charset="utf8",
        database="valunteer_assistance",
        autocommit=True
    )

app = Flask(__name__)
app.secret_key = 'abcdef'

UPLOAD_FOLDER = 'static/uploads'  # Set the upload directory
os.makedirs(UPLOAD_FOLDER, exist_ok=True)  # Create folder if not exists
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return render_template('index.html')

# Admin Login Route
@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    msg = ""
    if request.method == 'POST':
        uname = request.form.get('uname')
        pwd = request.form.get('pass')

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM admin WHERE username = %s AND password = %s', (uname, pwd))
        account = cursor.fetchone()
        
        cursor.close()
        conn.close()

        if account:
            session['uname'] = uname
            return redirect(url_for('admin_home'))
        else:
            msg = 'Incorrect username/password!'
    
    return render_template('admin_login.html', msg=msg)


@app.route('/v_login', methods=['GET', 'POST'])
def v_login():
    msg = ""
    #act = request.args.get("act")

    if request.method == 'POST':
        formname = request.form.get('form_name')

        if formname == "login":
            uname = request.form['uname']
            pwd = request.form['pass']

            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM val_register WHERE username = %s AND password = %s AND status = 1', (uname, pwd))
            account = cursor.fetchone()
            
            cursor.close()
            conn.close()

            if account:
                session['user_id'] = account[0]
                session['username'] = account[7]
                return redirect(url_for('v_home'))
            else:
                msg = 'Incorrect username/password! or access not provided'

        else:  # Registering a new volunteer
            name = request.form.get('name')
            mobile = request.form.get('mobile')
            email = request.form.get('email')
            gender = request.form.get('gender')
            address = request.form.get('address')
            city = request.form.get('city')
            uname = request.form.get('username')
            pass1 = request.form.get('pass')

            photo = request.files.get('photo')  # Use .get() to avoid KeyError
            service = request.form.get('service')

            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            conn = get_db_connection()
            cursor = conn.cursor()
        
            cursor.execute("SELECT count(*) FROM val_register WHERE username=%s", (uname,))
            cnt = cursor.fetchone()[0]

            if cnt == 0:
                cursor.execute("SELECT max(id)+1 FROM val_register")
                maxid = cursor.fetchone()[0]
                if maxid is None:
                    maxid = 1

                # Save photo
                photo_filename = None
                if photo:
                    photo_filename = f"photo_{maxid}_{photo.filename}"
                    photo.save(os.path.join(app.config['UPLOAD_FOLDER'], photo_filename))


                # Store only the filename in the database
                sql = """INSERT INTO val_register 
                         (id, name, email, phone, gender, address, city, username, password, created_at, photo_path, service) 
                         VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"""
                val = (maxid, name, email, mobile, gender, address, city, uname, pass1, now, photo_filename, service)
                cursor.execute(sql, val)
                conn.commit()

                cursor.close()
                conn.close()

                return redirect(url_for('v_login', act='1'))
            else:
                msg = 'Already Exist'
    
    return render_template('v_login.html', msg=msg)

@app.route('/v_home', methods=['GET', 'POST'])
def v_home():
    conn = get_db_connection()
    
    if 'username' in session and 'user_id' in session:
        user_id = session['user_id']  # Get the logged-in user ID
        user_name = session['username']
        
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM val_register WHERE id = %s AND username = %s", (user_id, user_name))
        volunteer_data = cursor.fetchone()  # Fetch data from database
        return render_template('v_home.html', recipient=volunteer_data)  # Pass data to template
    else:
        return redirect(url_for('v_login'))  # Redirect to login if not authenticated

'''
@app.route('/r_request', methods=['GET', 'POST'])
def r_request():
    if 'user_id' not in session or 'username' not in session:
        return redirect(url_for('r_login'))

    username = session['username']
    print(f"Logged-in Volunteer: {username}")

    conn = get_db_connection()
    cursor = conn.cursor()

    # Fetch recipient requests assigned to the volunteer
    cursor.execute("""
        SELECT 
            b.id AS booking_id,
            r.id AS recipient_id,
            r.name AS recipient_name,
            r.address AS recipient_address,
            r.phone AS recipient_phone,
            r.city AS recipient_city,
            b.task,
            b.service,
            b.status,
            b.created_at
        FROM booking b
        JOIN recp_register r ON b.user_id = r.id
        JOIN val_register v ON b.volunteer_id = v.id
        WHERE v.username = %s
        ORDER BY b.created_at DESC
    """, (username,))

    # Convert to dictionary manually if needed
    columns = [col[0] for col in cursor.description]
    tasks = [dict(zip(columns, row)) for row in cursor.fetchall()]

    print(f"Fetched tasks: {tasks}")  # Debugging

    cursor.close()
    conn.close()

    return render_template('r_request.html', tasks=tasks)

'''
@app.route('/r_request', methods=['GET', 'POST'])
def r_request():
    # Ensure user is logged in
    if 'user_id' not in session or 'username' not in session:
        return redirect(url_for('r_login'))

    username = session['username']
    print(f"Logged-in Volunteer: {username}")

    conn = get_db_connection()
    cursor = conn.cursor()

    # Fetch tasks assigned to the logged-in volunteer
    cursor.execute("""
        SELECT 
            b.id AS booking_id,
            r.id AS recipient_id,
            r.name AS recipient_name,
            r.address AS recipient_address,
            r.phone AS recipient_phone,
            r.city AS recipient_city,
            b.task,
            b.service,
            b.status,
            b.created_at
        FROM booking b
        JOIN recp_register r ON b.user_id = r.id
        JOIN val_register v ON b.volunteer_id = v.id
        WHERE v.username = %s AND b.status != 'completed'
        ORDER BY b.created_at DESC
    """, (username,))

    tasks = cursor.fetchall()
    print(f"Fetched tasks: {tasks}")

    cursor.close()
    conn.close()

    return render_template('r_request.html', tasks=tasks)


@app.route('/update_status/<int:id>', methods=['POST'])
def update_status(id):
    if 'user_id' not in session or 'username' not in session:
        return redirect(url_for('r_login'))

    status = request.form.get('status')  # Get the status (either accepted or rejected)

    conn = get_db_connection()
    cursor = conn.cursor()

    if status == "accepted":
        cursor.execute("UPDATE booking SET status = 'accepted' WHERE id = %s", (id,))
    elif status == "rejected":
        cursor.execute("UPDATE booking SET status = 'rejected' WHERE id = %s", (id,))

    conn.commit()
    cursor.close()
    conn.close()

    return redirect(url_for('r_request'))  # Redirect back to the tasks page


    
# Recipient Login & Registration Route
@app.route('/r_login', methods=['GET', 'POST'])
def r_login():
    msg = ""
    
    if request.method == 'POST':
        formname = request.form.get('form_name')

        if formname == "login":
            uname = request.form['uname']
            pwd = request.form['pass']

            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM recp_register WHERE username = %s AND password = %s', (uname, pwd))
            account = cursor.fetchone()
            
            cursor.close()
            conn.close()

            if account:
                session['username'] = account[7]
                session['user_id'] = account[0]
                return redirect(url_for('r_home'))
            else:
                msg = 'Incorrect username or password!'

        else:  # Registering a new recipient
            name = request.form.get('name')
            mobile = request.form.get('mobile')
            email = request.form.get('email')
            gender = request.form.get('gender')
            address = request.form.get('address')
            city = request.form.get('city')
            uname = request.form.get('username')
            pass1 = request.form.get('pass')

            now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT count(*) FROM recp_register WHERE username=%s", (uname,))
            cnt = cursor.fetchone()[0]

            if cnt == 0:
                cursor.execute("SELECT max(id)+1 FROM recp_register")
                maxid = cursor.fetchone()[0]
                if maxid is None:
                    maxid = 1

                sql = "INSERT INTO recp_register(id, name, email, phone, gender, address, city, username, password, created_at) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)"
                val = (maxid, name, email, mobile, gender, address, city, uname, pass1, now)
                cursor.execute(sql, val)
                conn.commit()

                cursor.close()
                conn.close()

                return redirect(url_for('r_login'))
            else:
                msg = 'Already Exist'
    
    return render_template('r_login.html', msg=msg)

def fetch_recipient(username):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM recp_register WHERE username=%s", (username,))
    recipient = cursor.fetchone()
    conn.close()
    return recipient

@app.route('/r_home', methods=['POST', 'GET'])
def r_home():
    
    if "username" in session and 'user_id' in session:
        recipient = fetch_recipient(session["username"])
        if recipient:
            recipient_id = recipient[0]  # assuming the recipient's id is at index 0
            conn = get_db_connection()
            cursor = conn.cursor()
            # Fetch accepted tasks for this recipient
            cursor.execute("""
                    SELECT b.id, b.task, b.service, b.created_at, v.name AS volunteer_name
                    FROM booking b
                    LEFT JOIN val_register v ON b.volunteer_id = v.id
                    WHERE b.user_id = %s AND b.status = 'accepted'
                    ORDER BY b.created_at DESC
                """, (recipient_id,))
            accepted_tasks = cursor.fetchall()
            cursor.close()
            conn.close()
            return render_template("r_home.html", recipient=recipient, accepted_tasks=accepted_tasks)
    return redirect(url_for("r_login"))

'''
@app.route("/logout")
def logout():
    session.pop("username", None)
    return redirect(url_for("r_login"))
'''
@app.route('/view', methods=['GET'])
def view():
    # Check if the recipient is logged in (assuming 'user_id' is stored in session)
    if 'user_id' not in session:
        return redirect(url_for('r_login'))  # Redirect to login if not authenticated
    
    recipient_id = session['user_id']
    
    # Connect to the database and fetch accepted tasks for this recipient
    conn = get_db_connection()
    cursor = conn.cursor()
    
    query = """
        SELECT b.id, b.task, b.service, b.created_at, b.status, v.name AS volunteer_name
        FROM booking b
        LEFT JOIN val_register v ON b.volunteer_id = v.id
        WHERE b.user_id = %s
        ORDER BY b.created_at DESC
    """
    cursor.execute(query, (recipient_id,))
    accepted_tasks = cursor.fetchall()
    print("accepted_tasks",accepted_tasks)
    
    cursor.close()
    conn.close()
    
    # Render the view.html template and pass accepted_tasks to it
    return render_template('view.html', accepted_tasks=accepted_tasks)

# Admin Home: Approve & Delete Users
@app.route('/admin_home', methods=['POST','GET'])
def admin_home():
    act = request.args.get("act")
    pid = request.args.get("pid")

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM val_register")
    data = cursor.fetchall()

    if act == "ok" and pid:
        cursor.execute("UPDATE val_register SET status = 1 WHERE id = %s", (pid,))
        conn.commit()
        flash("User approved successfully!", "success")

    elif act == "delete" and pid:
        cursor.execute("DELETE FROM val_register WHERE id = %s", (pid,))
        conn.commit()
        flash("User deleted successfully!", "danger")

    cursor.close()
    conn.close()

    return render_template('admin_home.html', data=data)

@app.route('/book', methods=['POST','GET'])
def book():

    if 'user_id' not in session:
        return "Session user_id is missing! Please log in again.", 403

    user_id = session['user_id']
    print("login_user id",user_id)
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM val_register WHERE status=1")
    data = cursor.fetchall()
    conn.close()
    
    return render_template('book.html',data=data)




@app.route('/book_volunteer', methods=['POST'])
def book_volunteer():
    if 'user_id' not in session:
        return jsonify({"message": "Please log in to book a volunteer."}), 403
    data = request.json
    user_id = session['user_id']  # Get logged-in user ID
    volunteer_id = data.get("volunteer_id")
    volunteer_name = data.get("volunteer_username")
    service = data.get("service")
    task = data.get("task")
    print("vol_name",volunteer_name)
    if not volunteer_id or not service:
        return jsonify({"message": "Invalid request. Volunteer or service missing."}), 400
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO booking (user_id, volunteer_id, valunteer_name, service, task, status)
            VALUES (%s, %s, %s, %s, %s, 'pending')
        """, (user_id, volunteer_id, volunteer_name, service, task))
        conn.commit()
        cursor.close()
        conn.close()
        return jsonify({"message": "Booking successful!"})
    except Exception as e:
        return jsonify({"message": "Error booking volunteer.", "error": str(e)}), 500
'''
@app.route('/add_review/<int:booking_id>', methods=['GET', 'POST'])
def add_review(booking_id):
    # Make sure the recipient is logged in (adjust as per your authentication logic)
    if 'user_id' not in session or 'username' not in session:
        return redirect(url_for('r_login'))

    if request.method == 'POST':
        review_text = request.form.get('review')
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            # Insert the review into the reviews table
            cursor.execute("""
                INSERT INTO reviews (booking_id, review_text, created_at)
                VALUES (%s, %s, %s)
            """, (booking_id, review_text, now))
            # Optionally update booking status to 'reviewed'
            cursor.execute("UPDATE booking SET status = 'reviewed' WHERE id = %s", (booking_id,))
            conn.commit()
            flash("Review submitted successfully!", "success")
            return redirect(url_for('view'))  # Redirect to the page where accepted tasks are shown
        except Exception as e:
            conn.rollback()
            flash("Error submitting review: " + str(e), "danger")
        finally:
            cursor.close()
            conn.close()
    return render_template('view.html', booking_id=booking_id)
'''
@app.route('/complete_task', methods=['POST'])
def complete_task():
    # Ensure the user is logged in by checking session data
    if 'user_id' not in session or 'username' not in session:
        return redirect(url_for('r_login'))

    # Get task_id from the request body
    task_data = request.get_json()
    task_id = task_data.get('task_id')

    if not task_id:
        return jsonify({'success': False, 'error': 'Task ID is required'})

    # Update the task status to "completed"
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE booking SET status = 'completed' WHERE id = %s", (task_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return jsonify({'success': True})

@app.route('/accept_task/<int:booking_id>', methods=['POST'])
def accept_task(booking_id):
    if 'user_id' not in session or 'username' not in session:
        return redirect(url_for('r_login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE booking SET status = 'accepted' WHERE id = %s", (booking_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return redirect(url_for('r_request'))  # Redirect back to the task list page

@app.route('/reject_task/<int:booking_id>', methods=['POST'])
def reject_task(booking_id):
    if 'user_id' not in session or 'username' not in session:
        return redirect(url_for('r_login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE booking SET status = 'rejected' WHERE id = %s", (booking_id,))
    conn.commit()

    cursor.close()
    conn.close()

    return redirect(url_for('r_request'))  # Redirect back to the task list page

@app.route('/mark_completed/<int:id>', methods=['POST'])
def mark_completed(id):
    # Check if the user is logged in
    if 'user_id' not in session:
        return redirect(url_for('r_login'))

    conn = get_db_connection()
    cursor = conn.cursor()

    # Update the task status to 'completed'
    cursor.execute("UPDATE booking SET status = 'completed' WHERE id = %s", (id,))
    conn.commit()

    cursor.close()
    conn.close()

    flash("Task marked as completed!", "success")
    return redirect(url_for('view'))

def get_task_by_id(task_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Fetch the volunteer's details for the given task
    query = """
        SELECT t.id, v.name AS volunteer_name, v.photo AS volunteer_photo
        FROM tasks t
        JOIN volunteers v ON t.volunteer_id = v.id
        WHERE t.id = %s
    """
    cursor.execute(query, (task_id,))
    task = cursor.fetchone()
    
    conn.close()
    
    return task 

@app.route('/add_review/<int:id>', methods=['GET', 'POST'])
def add_review(id):
    # Connect to the database
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch task details including volunteer info
    query = """
    SELECT b.id, b.task, b.service, b.status, v.id AS volunteer_id, v.name AS volunteer_name, v.photo_path AS volunteer_photo
    FROM booking b
    JOIN val_register v ON b.volunteer_id = v.id
    WHERE b.id = %s
    """
    cursor.execute(query, (id,))
    task = cursor.fetchone()

    if request.method == 'POST':
        rating = request.form['rating']
        comments = request.form['comments']

        # Insert review into database
        insert_query = "INSERT INTO reviews (task_id, recipient_id, volunteer_id, rating, comments) VALUES (%s, %s, %s, %s, %s)"
        cursor.execute(insert_query, (id, session['user_id'], task['volunteer_id'], rating, comments))

        conn.commit()
        
        flash("Review submitted successfully!", "success")
        return redirect(url_for('view'))  # Redirect back to view page

    cursor.close()
    conn.close()

    # Pass the volunteer's name and photo to the template along with task data
    return render_template('add_review.html', task=task, volunteer_name=task['volunteer_name'], volunteer_photo=task['volunteer_photo'])


@app.route('/review')
def review():
    # Get volunteer ID from the query parameter
    volunteer_id = request.args.get('volunteer_id')

    if not volunteer_id:
        return "Volunteer ID is required!", 400  # Handle missing ID case

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT r.id, r.rating, r.comments, r.created_at, 
               recp.name AS recipient_name, val.name AS volunteer_name
        FROM reviews r
        JOIN recp_register recp ON r.recipient_id = recp.id
        JOIN val_register val ON r.volunteer_id = val.id
        WHERE r.volunteer_id = %s  -- Filter only selected volunteer's reviews
        ORDER BY r.created_at DESC
    """
    
    cursor.execute(query, (int(volunteer_id),))  # Convert volunteer_id to integer if needed
    reviews = cursor.fetchall()
    
    cursor.close()
    conn.close()

    return render_template('review.html', reviews=reviews)

@app.route('/view_review')
def view_review():
    # Get volunteer ID from the query parameter
    volunteer_id = request.args.get('volunteer_id')

    if not volunteer_id:
        return "Volunteer ID is required!", 400  # Handle missing ID case

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT r.id, r.rating, r.comments, r.created_at, 
               recp.name AS recipient_name, val.name AS volunteer_name
        FROM reviews r
        JOIN recp_register recp ON r.recipient_id = recp.id
        JOIN val_register val ON r.volunteer_id = val.id
        WHERE r.volunteer_id = %s  -- Filter only selected volunteer's reviews
        ORDER BY r.created_at DESC
    """
    
    cursor.execute(query, (int(volunteer_id),))  # Convert volunteer_id to integer if needed
    reviews = cursor.fetchall()
    
    cursor.close()
    conn.close()

    return render_template('view_review.html', reviews=reviews)

# Run the Flask app
if __name__ == '__main__':
    app.run(debug=True)


