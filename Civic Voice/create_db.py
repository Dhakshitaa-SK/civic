import sqlite3

# Connect to SQLite (creates DB if it does not exist)
conn = sqlite3.connect("civic_voice.db")
cursor = conn.cursor()

# Enable foreign key constraints
cursor.execute("PRAGMA foreign_keys = ON;")

# 1. Admin_details
cursor.execute("""
CREATE TABLE IF NOT EXISTS Admin_details (
    Admin_id TEXT PRIMARY KEY,
    Username TEXT NOT NULL UNIQUE,
    Password TEXT NOT NULL CHECK(LENGTH(Password) >= 8),
    Locality TEXT NOT NULL
);
""")

# 2. User_details
cursor.execute("""
CREATE TABLE IF NOT EXISTS User_details (
    User_id TEXT PRIMARY KEY,
    Username TEXT NOT NULL UNIQUE,
    Email TEXT NOT NULL UNIQUE,
    Mobile INTEGER NOT NULL CHECK(LENGTH(Mobile) = 10),
    Door_no TEXT NOT NULL,
    Locality TEXT NOT NULL,
    Taluk TEXT NOT NULL,
    Pincode INTEGER NOT NULL CHECK(LENGTH(Pincode) = 6)
);
""")

# 3. Complaints
cursor.execute("""
CREATE TABLE IF NOT EXISTS Complaints (
    Complaint_id TEXT PRIMARY KEY,
    User_id TEXT NOT NULL,
    Category TEXT NOT NULL,
    Subject TEXT NOT NULL,
    Body TEXT NOT NULL,
    Date_submitted TEXT NOT NULL DEFAULT (DATE('now')),
    Locality TEXT NOT NULL,
    FOREIGN KEY (User_id) REFERENCES User_details(User_id)
);
""")

# 4. Demands
cursor.execute("""
CREATE TABLE IF NOT EXISTS Demands (
    Demand_id TEXT PRIMARY KEY,
    User_id TEXT NOT NULL,
    Category TEXT NOT NULL,
    Subject TEXT NOT NULL,
    Body TEXT NOT NULL,
    Date_submitted TEXT NOT NULL DEFAULT (DATE('now')),
    Locality TEXT NOT NULL,
    FOREIGN KEY (User_id) REFERENCES User_details(User_id)
);
""")

# 5. Feedback
cursor.execute("""
CREATE TABLE IF NOT EXISTS Feedback (
    Feedback_id TEXT PRIMARY KEY,
    User_id TEXT NOT NULL,
    Feedback_type TEXT NOT NULL,
    Message TEXT NOT NULL,
    Rating INTEGER CHECK(Rating >= 1 AND Rating <= 5),
    Date_submitted TEXT NOT NULL DEFAULT (DATE('now')),
    Locality TEXT NOT NULL,
    FOREIGN KEY (User_id) REFERENCES User_details(User_id)
);
""")

# 6. Letter_progress
cursor.execute("""
CREATE TABLE IF NOT EXISTS Letter_progress (
    File_id INTEGER PRIMARY KEY AUTOINCREMENT,
    Letter_id TEXT NOT NULL,
    Letter_type TEXT NOT NULL CHECK(Letter_type IN ('Complaint', 'Demand')),
    Admin_id TEXT NOT NULL,
    Status TEXT NOT NULL,
    Updated_on TEXT NOT NULL DEFAULT (DATE('now')),
    Remarks TEXT,
    FOREIGN KEY (Admin_id) REFERENCES Admin_details(Admin_id)
);
""")

# 7. Rights
cursor.execute("""
CREATE TABLE IF NOT EXISTS Rights (
    Right_id INTEGER PRIMARY KEY AUTOINCREMENT,
    Article TEXT NOT NULL,
    Right_title TEXT NOT NULL,
    Explain_Eng TEXT NOT NULL,
    Explain_Tam TEXT NOT NULL
);
""")

# Commit and close
conn.commit()
conn.close()

print("✅ civic_voice.db created successfully with all 7 tables!")



# Open a new, separate connection to insert the data
print("\nConnecting again to insert rights data...")
conn_insert = sqlite3.connect("civic_voice.db")
cursor_insert = conn_insert.cursor()

# The multi-line string with all the SQL commands to insert data
sql_insert_script = """
DELETE FROM Rights;
VACUUM;

-- Right_id: 1
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('RTI Act, 2005', 'Right to Information', 'Request information from any public authority, like your local body, and get a reply within 30 days. Use it to ask for budgets, project details, or reports.', 'தகவல் அறியும் உரிமைச் சட்டத்தின் கீழ், உங்கள் உள்ளாட்சி அமைப்பிடமிருந்து தகவல்களைக் கோரலாம், 30 நாட்களுக்குள் பதில் பெறலாம். நிதிநிலை அறிக்கைகள், திட்ட விவரங்கள் அல்லது அறிக்கைகளைக் கேட்க இதைப் பயன்படுத்தவும்.');

-- Right_id: 2
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('73rd Amendment', 'Power of the Gram Sabha', 'The Gram Sabha (village assembly) has the power to approve plans and budgets, identify beneficiaries for government schemes, and conduct social audits of works.', 'கிராம சபை (ஊரவைக் கூட்டம்) திட்டங்கள் மற்றும் நிதிநிலை அறிக்கைகளை அங்கீகரிக்கவும், அரசாங்கத் திட்டங்களுக்கான பயனாளிகளை அடையாளம் காணவும், பணிகளின் சமூகத் தணிக்கை செய்யவும் அதிகாரம் கொண்டது.');

-- Right_id: 3
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('74th Amendment', 'Power of Ward Committees', 'In larger cities, Ward Committees and Area Sabhas are empowered to participate in the development of ward plans and review the functioning of civic services.', 'பெரிய நகரங்களில், வார்டு குழுக்கள் மற்றும் பகுதி சபைகள், வார்டு திட்டங்களின் மேம்பாட்டில் பங்கேற்கவும், குடிமைச் சேவைகளின் செயல்பாட்டை ஆய்வு செய்யவும் அதிகாரம் பெற்றுள்ளன.');

-- Right_id: 4
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('Public Services Acts', 'Right to Time-Bound Services', 'Guarantees that essential public services (like water connection, birth certificates, waste disposal) are provided within a specific timeframe.', 'அத்தியாவசிய பொதுச் சேவைகள் (குடிநீர் இணைப்பு, பிறப்புச் சான்றிதழ்கள், கழிவு மேலாண்மை போன்றவை) ஒரு குறிப்பிட்ட காலக்கெடுவுக்குள் வழங்கப்படும் என்பதை உறுதி செய்கிறது.');

-- Right_id: 5
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('Article 21', 'Right to a Healthy Environment', 'The ''Right to Life'' includes the right to a clean environment. This is a strong basis for complaints about pollution or improper waste management.', '''வாழ்வதற்கான உரிமை'' தூய்மையான சுற்றுச்சூழலுக்கான உரிமையையும் உள்ளடக்கியது. மாசுபாடு அல்லது முறையற்ற கழிவு மேலாண்மை பற்றிய புகார்களுக்கு இது ஒரு வலுவான அடிப்படையாகும்.');

-- Right_id: 6
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('Solid Waste Mgmt. Rules, 2016', 'Right to Waste Segregation', 'Mandates that local bodies must provide for segregation of waste. Citizens also have the right to proper collection and disposal services.', 'உள்ளாட்சி அமைப்புகள் குப்பைகளைப் பிரித்து சேகரிக்க வழிவகை செய்ய வேண்டும். குடிமக்களுக்கு முறையான சேகரிப்பு மற்றும் அகற்றும் சேவைகளைப் பெறும் உரிமையும் உள்ளது.');

-- Right_id: 7
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('Model Building Bye-laws', 'Right to Safe Construction', 'Municipalities enforce building codes that ensure structural safety, fire safety, and proper ventilation for all new constructions.', 'நகராட்சிகள் கட்டட விதிகளை அமல்படுத்துகின்றன, அவை அனைத்து புதிய கட்டுமானங்களுக்கும் கட்டமைப்பு பாதுகாப்பு, தீ பாதுகாப்பு மற்றும் முறையான காற்றோட்டத்தை உறுதி செய்கின்றன.');

-- Right_id: 8
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('73rd Amendment - Sch 11', 'Panchayat''s Role in Social Justice', 'Panchayats are responsible for the welfare of weaker sections, including women and children, and managing the public distribution system (Ration).', 'பெண்கள் மற்றும் குழந்தைகள் உட்பட நலிந்த பிரிவினரின் நலன் மற்றும் பொது விநியோக முறையை (ரேஷன்) நிர்வகிப்பது பஞ்சாயத்துகளின் பொறுப்பாகும்.');

-- Right_id: 9
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('Street Vendors Act, 2014', 'Rights of Street Vendors', 'Municipalities must form Town Vending Committees and survey all vendors. No vendor can be evicted until the survey is done and a certificate is issued.', 'நகராட்சிகள் நகர விற்பனைக் குழுக்களை உருவாக்கி அனைத்து விற்பனையாளர்களையும் கணக்கெடுக்க வேண்டும். கணக்கெடுப்பு முடிந்து சான்றிதழ் வழங்கப்படும் வரை எந்த விற்பனையாளரையும் வெளியேற்ற முடியாது.');

-- Right_id: 10
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('Article 21A', 'Right to Education', 'Local authorities have a duty to ensure admission, attendance, and completion of elementary education for all children aged 6 to 14.', '6 முதல் 14 வயதுக்குட்பட்ட அனைத்து குழந்தைகளுக்கும் ஆரம்பக் கல்வியை உறுதி செய்வது உள்ளாட்சி அமைப்புகளின் கடமையாகும்.');

-- Right_id: 11
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('Persons with Disabilities Act', 'Right to Accessibility', 'Local bodies must ensure that public spaces, government buildings, and transport are made accessible for persons with disabilities.', 'பொது இடங்கள், அரசாங்க கட்டிடங்கள் மற்றும் போக்குவரத்து ஆகியவை மாற்றுத்திறனாளிகளுக்கு அணுகக்கூடியதாக இருப்பதை உள்ளாட்சி அமைப்புகள் உறுதி செய்ய வேண்டும்.');

-- Right_id: 12
INSERT INTO Rights (Article, Right_title, Explain_Eng, Explain_Tam) VALUES
('National Food Security Act, 2013', 'Right to Food Security', 'Local authorities have a key role in monitoring ration shops (PDS) and ensuring that eligible households receive their food grain entitlements.', 'ரேஷன் கடைகளை (PDS) கண்காணிப்பதிலும், தகுதியுள்ள குடும்பங்கள் தங்களது உணவு தானியங்களைப் பெறுவதை உறுதி செய்வதிலும் உள்ளாட்சி அமைப்புகளுக்கு முக்கிய பங்கு உண்டு.');
"""

# Use executescript() to run all the commands
cursor_insert.executescript(sql_insert_script)

# Commit and close the second connection
conn_insert.commit()
conn_insert.close()

print("✅ Rights data inserted successfully!")