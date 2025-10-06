from flask import Flask, render_template, redirect, url_for, request, session, jsonify,flash
import sqlite3
from datetime import datetime
import json 


# 🔷 Step 1: Create the Flask app
app = Flask(__name__)

# 🔐 Session secret key to securely store user info temporarily
app.secret_key = 'civic_voice_ADMIN2025'  # Replace this with something unique in production

DATABASE = 'civic_voice.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

def generate_user_id():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT User_id FROM User_details ORDER BY User_id DESC LIMIT 1")
    last_user = cur.fetchone()
    conn.close()
    if last_user:
        last_id = last_user["User_id"]
        last_num = int(last_id.split('-')[-1])
        new_num = last_num + 1
    else:
        new_num = 1
    return f"civic-voice-user-{new_num:03d}"
def generate_complaint_id():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT Complaint_id FROM Complaints ORDER BY Complaint_id DESC LIMIT 1")
    last = cur.fetchone()
    conn.close()
    if last:
        last_num = int(last["Complaint_id"].split('_')[-1])
        return f"civic_complaint_{last_num + 1:03d}"
    return "civic_complaint_001"

def generate_demand_id():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT Demand_id FROM Demands ORDER BY Demand_id DESC LIMIT 1")
    last = cur.fetchone()
    conn.close()
    if last:
        last_num = int(last["Demand_id"].split('_')[-1])
        return f"civic_demand_{last_num + 1:03d}"
    return "civic_demand_001"

def generate_feedback_id():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT Feedback_id FROM Feedback ORDER BY Feedback_id DESC LIMIT 1")
    last = cur.fetchone()
    conn.close()
    if last:
        last_num = int(last["Feedback_id"].split('_')[-1])
        return f"civic_feedback_{last_num + 1:03d}"
    return "civic_feedback_001"  


# 🔷 Step 2: Splash screen
@app.route('/', methods=['GET'])
def splash():
    return render_template('splash.html')  # Redirects automatically to /index

# 🔷 Step 3: Main home/index page
@app.route('/index', methods=['GET'])
def index():
    return render_template('index.html')  # Has "Raise Your Voice" button


# 🔷 Step 4: Role Selection Page
@app.route('/role_selection', methods=['GET', 'POST'])
def role_selection():
    next_step = request.args.get('next', 'register')

    if request.method == 'POST':
        role = request.form['role']  # get selected role

        if role == 'admin':
            if next_step == 'login':
                return redirect(url_for('admin_login'))
            else:
                return redirect(url_for('admin_register'))
        else:
            # still go to terms for public users
            return redirect(url_for('terms', next=next_step))

    return render_template('role_selection.html', next_step=next_step)



 # 🔷 Step 5: Terms and Conditions

@app.route('/terms', methods=['GET', 'POST'])
def terms():
    next_step = request.args.get('next', 'register')

    if request.method == 'POST':
        # Check if user agreed (optional)
        if next_step == 'login':
            return redirect(url_for('user_login'))
        else:
            return redirect(url_for('user_register'))

    return render_template('terms.html', next_step=next_step)


# 🔷 Step 6: User Info form page

@app.route('/user_register', methods=['GET', 'POST'])
def user_register():
    user_id = None
    if request.method == 'POST':
        # Get form fields
        username = request.form['username']
        email = request.form['email']
        mobile = request.form['mobile']
        door_no = request.form['door_no']
        locality = request.form['locality']
        taluk = request.form['taluk']
        pincode = request.form['pincode']

        conn = get_db_connection()
        cur = conn.cursor()

        # Check if email or mobile already registered
        cur.execute("SELECT * FROM User_details WHERE Email = ? OR Mobile = ?", (email, mobile))
        existing_user = cur.fetchone()
        if existing_user:
            flash("You've already registered! Please log in.", "error")
            conn.close()
            return redirect(url_for('user_login'))

        new_user_id = generate_user_id()

        try:
            cur.execute(
                """INSERT INTO User_details 
                   (User_id, Username, Email, Mobile, Door_no, Locality, Taluk, Pincode) 
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                (new_user_id, username, email, mobile, door_no, locality, taluk, pincode)
            )
            conn.commit()
            conn.close()
            user_id = new_user_id
            flash(f"Registration successful! Your User ID is {new_user_id}", "success")
            return render_template('registration_success.html', user_id=new_user_id)

        except sqlite3.IntegrityError:
            flash("Registration error occurred. Please try again.", "error")
            conn.close()

    return render_template('user_register.html', user_id=user_id)


@app.route('/user_login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        user_id = request.form['user_id']
        username = request.form['username']
        email = request.form['email']
        phone = request.form['phone']
        locality = request.form['locality']

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM User_details WHERE User_id = ? AND Username = ? AND Email = ? AND Mobile = ? AND Locality = ?",
            (user_id, username, email, phone, locality)
        ).fetchone()
        conn.close()

        if user:
            session['user_id'] = user['User_id']
            # REMOVED: flash("Login successful!", "success")
            return redirect(url_for('letter'))
        else:
            flash("Login failed: Details did not match.", "error")
            return redirect(url_for('user_login'))

    return render_template('user_login.html')
# 🔷 Step 7: Admin Info form page

def generate_admin_id():
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT Admin_id FROM Admin_details ORDER BY Admin_id DESC LIMIT 1")
    last_admin = cur.fetchone()
    conn.close()
    if last_admin:
        last_id = last_admin["Admin_id"]
        last_num = int(last_id.split('-')[-1])
        new_num = last_num + 1
    else:
        new_num = 1
    return f"civic-voice-admin-{new_num:03d}"


@app.route('/admin_register', methods=['GET', 'POST'])
def admin_register():
    if request.method == 'POST':
        password = request.form['password']
        username = request.form['username']
        locality = request.form['locality']
        secret_code = request.form['secret_code']

        if secret_code != "civic_voice_ADMIN2025":
            flash("Invalid secret code. Registration denied.", "error")
            return redirect(url_for('admin_register'))

        # 1. NEW: Added password length validation
        if len(password) < 8:
            flash("Password must be at least 8 characters long.", "error")
            return redirect(url_for('admin_register'))

        conn = get_db_connection()
        existing_admin = conn.execute("SELECT * FROM Admin_details WHERE Username = ? ", (username,)).fetchone()
        
        if existing_admin:
            flash("This username is already taken. Please try another.", "error")
            conn.close()
            return redirect(url_for('admin_register'))

        new_admin_id = generate_admin_id()
        try:
            conn.execute(
                "INSERT INTO Admin_details (Admin_id, Username, Password, Locality) VALUES (?, ?, ?, ?)",
                (new_admin_id, username, password, locality)
            )
            conn.commit()
            flash(f"Admin '{username}' registered successfully!", "success")

            # 2. NEW: Automatically log in the new admin
            session['admin_id'] = new_admin_id
            session['admin_locality'] = locality
            
            # 3. NEW: Redirect directly to the dashboard
            return redirect(url_for('admin_dashboard'))

        except sqlite3.IntegrityError as e:
            flash(f"A database error occurred: {e}", "error")
            return redirect(url_for('admin_register'))
        finally:
            conn.close()
            
    return render_template('admin_register.html')

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        admin_id = request.form['admin_id']
        username = request.form['username']
        password = request.form['password']
        locality = request.form['locality']

        conn = get_db_connection()
        admin = conn.execute(
            "SELECT * FROM Admin_details WHERE Admin_id = ? AND Username = ? AND Password = ? AND Locality = ?",
            (admin_id, username, password, locality)
        ).fetchone()
        conn.close()

        if admin:
            session['admin_id'] = admin['Admin_id']
            session['admin_locality'] = admin['Locality']
            # REMOVED: flash("Admin login successful!", "success")
            return redirect(url_for('admin_dashboard'))
        else:
            flash("Login failed: Details did not match.", "error")
            return redirect(url_for('admin_login'))

    return render_template('admin_login.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))

    locality = session.get('admin_locality')
    conn = get_db_connection()

    # --- This logic remains the same ---
    all_letters_with_status = conn.execute("""
        SELECT COALESCE(lp.Status, 'Pending') as Status
        FROM (
            SELECT Complaint_id as Letter_id, Locality FROM Complaints UNION ALL
            SELECT Demand_id as Letter_id, Locality FROM Demands
        ) AS L
        LEFT JOIN (
            SELECT Letter_id, Status, ROW_NUMBER() OVER(PARTITION BY Letter_id ORDER BY File_id DESC) as rn
            FROM Letter_progress
        ) AS lp ON L.Letter_id = lp.Letter_id AND lp.rn = 1
        WHERE L.Locality = ?
    """, (locality,)).fetchall()

    status_counts = {'Pending': 0, 'In Progress': 0, 'Resolved': 0}
    for letter in all_letters_with_status:
        if letter['Status'] in status_counts:
            status_counts[letter['Status']] += 1
    
    complaints_count = conn.execute("SELECT COUNT(*) FROM Complaints WHERE Locality = ?", (locality,)).fetchone()[0]
    demands_count = conn.execute("SELECT COUNT(*) FROM Demands WHERE Locality = ?", (locality,)).fetchone()[0]
    feedback_stats = conn.execute("SELECT COUNT(*) as count, AVG(Rating) as avg_rating FROM Feedback WHERE Locality = ?", (locality,)).fetchone()
    
    feedback_count = feedback_stats['count'] if feedback_stats else 0
    avg_rating = feedback_stats['avg_rating'] if feedback_stats and feedback_stats['avg_rating'] else 0
    
    conn.close()

    # --- MODIFICATION IS HERE ---
    chart_data = {
        'status_distribution': {
            'labels': list(status_counts.keys()),
            'data': list(status_counts.values()),
        },
        'type_distribution': {
            # Add 'Feedback' to the labels
            'labels': ['Complaints', 'Demands', 'Feedback'],
            # Add feedback_count to the data
            'data': [complaints_count, demands_count, feedback_count],
        }
    }
    
    return render_template('admin_dashboard.html', 
                           locality=locality,
                           complaints_count=complaints_count,
                           demands_count=demands_count,
                           feedback_count=feedback_count,
                           avg_rating=round(avg_rating, 1),
                           chart_data_json=json.dumps(chart_data))

@app.route('/admin_detailed_view')
def admin_detailed_view():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    
    locality = session.get('admin_locality')

    # --- 1. Get filter and sort options from URL ---
    # Set default values if they are not provided
    sort_order = request.args.get('sort', 'desc')
    filter_type = request.args.get('type', 'all')
    filter_status = request.args.get('status', 'all')
    
    conn = get_db_connection()

    # --- 2. Build the query dynamically ---
    base_query = """
        SELECT 
            L.Letter_id, L.Type, L.Subject, L.Date_submitted, u.Username,
            COALESCE(lp.Status, 'Pending') as Status,
            DATE(lp.Updated_on) as Updated_on
        FROM (
            SELECT Complaint_id as Letter_id, 'Complaint' as Type, Subject, Date_submitted, User_id, Locality FROM Complaints
            UNION ALL
            SELECT Demand_id as Letter_id, 'Demand' as Type, Subject, Date_submitted, User_id, Locality FROM Demands
        ) AS L
        JOIN User_details u ON L.User_id = u.User_id
        LEFT JOIN (
            SELECT 
                Letter_id, Status, Updated_on,
                ROW_NUMBER() OVER(PARTITION BY Letter_id ORDER BY File_id DESC) as rn
            FROM Letter_progress
        ) AS lp ON L.Letter_id = lp.Letter_id AND lp.rn = 1
    """

    # Start with the mandatory locality filter
    conditions = ["L.Locality = ?"]
    params = [locality]

    # Add optional filters based on user selection
    if filter_type != 'all':
        conditions.append("L.Type = ?")
        params.append(filter_type)
    
    if filter_status != 'all':
        conditions.append("COALESCE(lp.Status, 'Pending') = ?")
        params.append(filter_status)

    # Combine all conditions into the final query
    if conditions:
        base_query += " WHERE " + " AND ".join(conditions)

    # Add the sorting order
    if sort_order == 'asc':
        base_query += " ORDER BY L.Date_submitted ASC"
    else:
        base_query += " ORDER BY L.Date_submitted DESC"

    # --- 3. Execute the final query ---
    all_letters = conn.execute(base_query, tuple(params)).fetchall()
    conn.close()

    # --- 4. Pass filter values to the template ---
    # This helps keep the dropdowns on their selected values
    return render_template('admin_detailed_view.html', 
                           letters=all_letters, 
                           locality=locality,
                           current_sort=sort_order,
                           current_type=filter_type,
                           current_status=filter_status)

@app.route('/update_letter_status', methods=['POST'])
def update_letter_status():
    if 'admin_id' not in session:
        return jsonify({"success": False, "message": "Unauthorized"}), 403

    admin_id = session['admin_id']
    letter_id = request.form.get('letter_id')
    letter_type = request.form.get('letter_type')
    status = request.form.get('status')
    remarks = request.form.get('remarks')

    conn = get_db_connection()
    # This must use DATETIME('now') to include the time
    conn.execute("""
        INSERT INTO Letter_progress (Letter_id, Letter_type, Admin_id, Status, Remarks, Updated_on)
        VALUES (?, ?, ?, ?, ?, DATETIME('now'))
    """, (letter_id, letter_type, admin_id, status, remarks))
    conn.commit()
    conn.close()
    
    flash(f"Status for {letter_id} updated to '{status}'", "success")
    return redirect(url_for('admin_detailed_view'))

@app.route('/admin_feedback')
def admin_feedback():
    if 'admin_id' not in session:
        return redirect(url_for('admin_login'))
    
    locality = session.get('admin_locality')
    conn = get_db_connection()

    all_feedback = conn.execute("""
        SELECT f.Date_submitted, f.Feedback_type, f.Rating, f.Message, u.Username
        FROM Feedback f JOIN User_details u ON f.User_id = u.User_id
        WHERE f.Locality = ?
        ORDER BY f.Date_submitted DESC
    """, (locality,)).fetchall()

    conn.close()

    return render_template('admin_feedback.html', feedbacks=all_feedback, locality=locality)

# 🔷 Step 8: Letter Type Selection Page (with tabs)


@app.route("/letter")
def letter():
    user_id = session.get("user_id")
    if not user_id:
        flash("Please log in to view your letters.", "error")
        return redirect(url_for('user_login'))

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM User_details WHERE User_id = ?", (user_id,)).fetchone()
    
    # We no longer need to get 'authorities' here, the context processor does it.
    
    complaints = conn.execute("""
        SELECT c.*, u.Username, COALESCE(lp.Status, 'Pending') as Status
        FROM Complaints c JOIN User_details u ON c.User_id = u.User_id
        LEFT JOIN (
            SELECT Letter_id, Status, ROW_NUMBER() OVER(PARTITION BY Letter_id ORDER BY File_id DESC) as rn
            FROM Letter_progress
        ) AS lp ON c.Complaint_id = lp.Letter_id AND lp.rn = 1
        WHERE c.User_id = ?
    """, (user_id,)).fetchall()

    demands = conn.execute("""
        SELECT d.*, u.Username, COALESCE(lp.Status, 'Pending') as Status
        FROM Demands d JOIN User_details u ON d.User_id = u.User_id
        LEFT JOIN (
            SELECT Letter_id, Status, ROW_NUMBER() OVER(PARTITION BY Letter_id ORDER BY File_id DESC) as rn
            FROM Letter_progress
        ) AS lp ON d.Demand_id = lp.Letter_id AND lp.rn = 1
        WHERE d.User_id = ?
    """, (user_id,)).fetchall()

    feedbacks = conn.execute("SELECT * FROM Feedback WHERE User_id = ?", (user_id,)).fetchall()
    conn.close()

    return render_template("letter.html",
                           user=user,
                           complaints=complaints,
                           demands=demands,
                           feedbacks=feedbacks,
                           complaints_count=len(complaints),
                           demands_count=len(demands))


@app.route("/get_letter/<string:type>/<string:id>")
def get_letter(type, id):
    conn = get_db_connection()
    cur = conn.cursor()

    letter = None

    if type == "complaint":
        cur.execute("""
            SELECT c.*, u.Username, u.Email, u.Mobile, u.Door_no, u.Locality, u.Taluk, u.Pincode
            FROM Complaints c
            JOIN User_details u ON c.User_id = u.User_id
            WHERE c.Complaint_id = ?
        """, (id,))
        letter = cur.fetchone()

    elif type == "demand":
        cur.execute("""
            SELECT d.*, u.Username, u.Email, u.Mobile, u.Door_no, u.Locality, u.Taluk, u.Pincode
            FROM Demands d
            JOIN User_details u ON d.User_id = u.User_id
            WHERE d.Demand_id = ?
        """, (id,))
        letter = cur.fetchone()

    elif type == "feedback":
        cur.execute("""
            SELECT f.Feedback_id AS Letter_id, f.User_id, f.Feedback_type AS Category,
                   f.Message AS Body, f.Rating, f.Date_submitted, f.Locality,
                   u.Username, u.Email, u.Mobile, u.Door_no, u.Taluk, u.Pincode
            FROM Feedback f
            JOIN User_details u ON f.User_id = u.User_id
            WHERE f.Feedback_id = ?
        """, (id,))
        letter = cur.fetchone()

    conn.close()

    if letter:
        letter_dict = dict(letter)
        return jsonify({
        "success": True,
        "letter": {
            "from_name": letter_dict.get("Username", "Citizen"),
            "from_email": letter_dict.get("Email", ""),       # ✅ Added
            "from_mobile": letter_dict.get("Mobile", ""),    # ✅ Added
            "from_address": f"{letter_dict.get('Door_no','')}, {letter_dict.get('Locality','')}, {letter_dict.get('Taluk','')} - {letter_dict.get('Pincode','')}",
            "to": "Municipal/Panchayat Authority",
            "subject": letter_dict.get("Subject", letter_dict.get("Category", "Feedback")),
            "body": letter_dict.get("Body", ""),
            "feedback_type": letter_dict.get("Category", "") if type == "feedback" else "",
            "date": letter_dict.get("Date_submitted", "")
        }
    })

    return jsonify({"success": False})


@app.route('/submit_letter', methods=['POST'])
def submit_letter():
    if 'user_id' not in session:
        return jsonify({"success": False, "message": "You must log in first."}), 403

    # ✅ Handle both JSON (from fetch) and normal form POST
    if request.is_json:
        data = request.get_json()
    else:
        data = request.form.to_dict()

    user_id = session['user_id']
    # 🔑 accept both "type" and "letter_type"
    letter_type = data.get('letter_type', data.get('type', '')).lower()

    # Common fields
    category = data.get('category', '')
    subject = data.get('subject', '')
    body = data.get('body', '')
    locality = data.get('issue_locality', data.get('locality', ''))

    # Feedback-specific fields
    message = data.get('message', body)   # fallback to body if message missing
    rating = data.get('rating', None)
    feedback_type = data.get('feedback_type', '')

    conn = get_db_connection()
    cur = conn.cursor()

    try:
        if letter_type == "complaint":
            complaint_id = generate_complaint_id()
            cur.execute(
                """INSERT INTO Complaints 
                   (Complaint_id, User_id, Category, Subject, Body, Date_submitted, Locality)
                   VALUES (?, ?, ?, ?, ?, DATE('now'), ?)""",
                (complaint_id, user_id, category, subject, body, locality)
            )
            conn.commit()
            return jsonify({"success": True, "message": "Complaint submitted successfully!", "id": complaint_id})

        elif letter_type == "demand":
            demand_id = generate_demand_id()
            cur.execute(
                """INSERT INTO Demands 
                   (Demand_id, User_id, Category, Subject, Body, Date_submitted, Locality)
                   VALUES (?, ?, ?, ?, ?, DATE('now'), ?)""",
                (demand_id, user_id, category, subject, body, locality)
            )
            conn.commit()
            return jsonify({"success": True, "message": "Demand submitted successfully!", "id": demand_id})

        elif letter_type == "feedback":
            feedback_id = generate_feedback_id()
            cur.execute(
                """INSERT INTO Feedback 
                   (Feedback_id, User_id, Feedback_type, Message, Rating, Date_submitted, Locality)
                   VALUES (?, ?, ?, ?, ?, DATE('now'), ?)""",
                (feedback_id, user_id, feedback_type, message, rating, locality)
            )
            conn.commit()
            return jsonify({"success": True, "message": "Feedback submitted successfully!", "id": feedback_id})

        else:
            return jsonify({"success": False, "message": f"Invalid letter type: {letter_type}"}), 400

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500

    finally:
        conn.close()

@app.route('/submit_feedback', methods=['POST'])
def submit_feedback():
    if 'user_id' not in session:
        return jsonify({"success": False, "message": "You must log in first."}), 403

    data = request.get_json()
    user_id = session['user_id']
    
    # Get all form data, including the new fields
    message = data.get("message", "")
    rating = data.get("rating")
    feedback_type = data.get("feedback_type")  # <-- NEW: Get feedback type
    locality = data.get("locality")          # <-- NEW: Get locality

    # Basic validation
    if not all([message, rating, feedback_type, locality]):
        return jsonify({"success": False, "message": "Please fill all fields."}), 400

    conn = get_db_connection()
    feedback_id = generate_feedback_id()
    try:
        # NEW: Update INSERT statement with the new fields
        conn.execute(
            """INSERT INTO Feedback 
               (Feedback_id, User_id, Feedback_type, Message, Rating, Date_submitted, Locality)
               VALUES (?, ?, ?, ?, ?, DATE('now'), ?)""",
            (feedback_id, user_id, feedback_type, message, rating, locality)
        )
        conn.commit()
        return jsonify({"success": True, "message": "Thank you for your feedback!"})
    except Exception as e:
        conn.rollback()
        return jsonify({"success": False, "message": str(e)}), 500
    finally:
        conn.close()

        
                
@app.route("/view_letters")
def view_letters():
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("login"))

    conn = get_db_connection()

    complaints = conn.execute(
        "SELECT * FROM Complaints WHERE User_id = ?", (user_id,)
    ).fetchall()

    demands = conn.execute(
        "SELECT * FROM Demands WHERE User_id = ?", (user_id,)
    ).fetchall()

    feedbacks = conn.execute(
        "SELECT * FROM Feedback WHERE User_id = ?", (user_id,)
    ).fetchall()

    conn.close()

    return render_template(
        "view_letters.html",
        complaints=complaints,
        demands=demands,
        feedbacks=feedbacks
    )
# In app.py, replace your get_rights function with this new version

@app.route('/get_rights')
def get_rights():
    conn = get_db_connection()
    rights_query = conn.execute("SELECT Right_id, Article, Right_title, Explain_Eng, Explain_Tam FROM Rights ORDER BY Right_id").fetchall()
    conn.close()
    
    rights_list = [dict(row) for row in rights_query]

    # --- EXPANDED LOGIC TO ADD CATEGORY ---
    # This mapping now includes all 12 rights.
    applicability_mapping = {
        1: 'All',          # Right to Information
        2: 'Panchayat',    # Power of the Gram Sabha
        3: 'Municipal',    # Power of Ward Committees
        4: 'All',          # Right to Time-Bound Services
        5: 'All',          # Right to a Healthy Environment
        6: 'All',          # Right to Waste Segregation
        7: 'Municipal',    # Right to Safe Construction
        8: 'Panchayat',    # Panchayat's Role in Social Justice
        9: 'Municipal',    # Rights of Street Vendors
        10: 'All',         # Right to Education
        11: 'All',         # Right to Accessibility
        12: 'All'          # Right to Food Security
    }

    # Add the 'Applicable_To' key to each right dictionary before sending it
    for right in rights_list:
        right_id = right['Right_id']
        right['Applicable_To'] = applicability_mapping.get(right_id, 'All')

    return jsonify(rights_list)

# 🔷 Run the app
if __name__ == '__main__':
    app.run(debug=True)
