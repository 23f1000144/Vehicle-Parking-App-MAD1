# 🅿️ Parking Management Web Application

A Flask-based web application that allows users to search, book, and manage parking spots in various parking lots. Admins can manage lots and view summarized statistics of spot usage and revenue.

## 🚀 Features

### User Features
- 🔍 **Search Parking Lots** by location, pincode, or address
- ✅ **Book Available Parking Spots**
- 📝 **View and Edit Profile**
- 📊 **Usage Summary Dashboard** with charts
- 🚗 **Release Booked Spot** with dynamic cost calculation
- 🔒 **Vehicle Number Management** for occupied spots

### Admin Features
- 👤 **Delete User** (if no active reservations)
- 📈 **Admin Summary**: Overview of slot availability and revenue per lot
- 📋 **View Occupied Slot Details**

## 🛠️ Tech Stack

- **Backend**: Python, Flask, SQLAlchemy
- **Frontend**: HTML, CSS, Jinja2
- **Database**: SQLite (can be configured for PostgreSQL/MySQL)
- **Visualization**: Chart.js (for summaries)
- **Other**: Flask-Login, Flask-Flash

## 📂 Folder Structure

├── app.py
├── templates/
│ ├── user_home.html
│ ├── admin_summary.html
│ ├── confirm_booking.html
│ ├── user_profile.html
│ ├── ...
├── static/
│ └── styles.css
├── models.py
├── requirements.txt
└── README.md


## 🔧 Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/parking-management-app.git

cd parking-management-app

2. Create a virtual environment (optional but recommended)

bash
Copy code
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

3. Install dependencies

bash
Copy code
pip install -r requirements.txt

4. Initialize the database
Make sure app.py includes:

python

Copy code
with app.app_context():
    db.create_all()
    create_admin()
Run the app once to initialize the DB.

5. Start the application

bash
Copy code
python app.py
Visit http://127.0.0.1:5000 in your browser.

✅ Default Admin Credentials
These are created during database setup:

Username: admin

Password: adminpassword

You should update these credentials after the first login for security.

📌 Notes

Session Management: User sessions are tracked using Flask's session object.

Search supports fuzzy matching using ilike for flexible querying.

Cost Calculation: Parking cost is dynamically calculated on release using duration × price/hour.

🧪 Test Cases

Delete a user with and without active reservations

Book and release a spot, verify correct cost calculation

Attempt booking when no spots are available

Validate vehicle number editing

Access all summary pages (user and admin)
