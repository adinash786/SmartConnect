from flask import Flask, render_template_string, redirect, request, jsonify, url_for
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, date, timedelta
from models import db, Mosque, Admin, PrayerTime, Event, Announcement
import os

app = Flask(__name__)
app.config["SECRET_KEY"] = "supersecretkey123"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(os.path.dirname(os.path.abspath(__file__)), "database.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return Admin.query.get(int(user_id))

with app.app_context():
    db.create_all()
    if not Admin.query.filter_by(username="admin").first():
        db.session.add(Admin(username="admin", password=generate_password_hash("admin"), role="super"))
    if not Admin.query.filter_by(username="alnoor").first():
        db.session.add(Admin(username="alnoor", password=generate_password_hash("alnoor123"), role="mosque", mosque_id=1))
    if not Admin.query.filter_by(username="albirr").first():
        db.session.add(Admin(username="albirr", password=generate_password_hash("albirr123"), role="mosque", mosque_id=2))
    if not Admin.query.filter_by(username="farooq").first():
        db.session.add(Admin(username="farooq", password=generate_password_hash("farooq123"), role="mosque", mosque_id=3))
    if Mosque.query.count() == 0:
        for m in [
            Mosque(name="Al Noor Masjid", address="1 Jinnah Road", city="Redditch", postcode="B98 7ER", phone="01527 402857", email=""),
            Mosque(name="Al Birr Masjid", address="1 Smallwood Street", city="Redditch", postcode="B98 7AZ", phone="01527 584410", email=""),
            Mosque(name="Farooq Masjid and Academy", address="140 Mount Pleasant", city="Redditch", postcode="B97 4JH", phone="07955 824108", email=""),
        ]:
            db.session.add(m)
    if PrayerTime.query.count() == 0:
        db.session.add(PrayerTime(mosque_id=1, date=date.today(), fajr="05:12", dhuhr="12:35", asr="15:48", maghrib="18:22", isha="20:10"))
        db.session.add(PrayerTime(mosque_id=2, date=date.today(), fajr="05:15", dhuhr="12:37", asr="15:50", maghrib="18:24", isha="20:12"))
        db.session.add(PrayerTime(mosque_id=3, date=date.today(), fajr="05:10", dhuhr="12:33", asr="15:46", maghrib="18:20", isha="20:08"))
    if Event.query.count() == 0:
        # Al Noor Masjid events
        db.session.add(Event(mosque_id=1, title="Ramadan Taraweeh", description="Taraweeh prayers every night during Ramadan. All welcome.", event_date=date(2026, 3, 1), event_time=datetime.strptime("19:30", "%H:%M").time(), duration_minutes=120))
        db.session.add(Event(mosque_id=1, title="Eid ul-Fitr Salah", description="Eid Salah subject to moon sighting. Arrive 15 mins early.", event_date=date(2026, 3, 18), event_time=datetime.strptime("08:00", "%H:%M").time(), duration_minutes=60))
        # Al Birr Masjid events
        db.session.add(Event(mosque_id=2, title="Islamic Studies Class", description="Weekly Islamic studies for all ages. Sisters welcome.", event_date=date(2026, 3, 5), event_time=datetime.strptime("18:00", "%H:%M").time(), duration_minutes=90))
        db.session.add(Event(mosque_id=2, title="Youth Football Tournament", description="Annual youth tournament. Register with the imam.", event_date=date(2026, 3, 22), event_time=datetime.strptime("10:00", "%H:%M").time(), duration_minutes=180))
        # Farooq Masjid events
        db.session.add(Event(mosque_id=3, title="Quran Recitation Competition", description="Open to all ages. Register by 10th March.", event_date=date(2026, 3, 15), event_time=datetime.strptime("14:00", "%H:%M").time(), duration_minutes=150))
        db.session.add(Event(mosque_id=3, title="Community Iftar", description="Open community Iftar dinner. Please bring a dish to share.", event_date=date(2026, 3, 10), event_time=datetime.strptime("18:30", "%H:%M").time(), duration_minutes=120))
    if Announcement.query.count() == 0:
        # Al Noor Masjid announcements
        db.session.add(Announcement(mosque_id=1, title="Ramadan Mubarak!", message="Ramadan starts this week. Taraweeh after Isha every night. All brothers and sisters are welcome.", expires_at=datetime(2026, 4, 1)))
        db.session.add(Announcement(mosque_id=1, title="Friday Khutbah", message="This Friday Khutbah will be delivered in English. Doors open at 12:30 PM. Jumu'ah begins at 1:00 PM.", expires_at=datetime(2026, 12, 31)))
        # Al Birr Masjid announcements
        db.session.add(Announcement(mosque_id=2, title="New Wudu Facilities", message="Alhamdulillah, our new wudu facilities are now open. JazakAllah Khair to all donors who made this possible.", expires_at=datetime(2026, 12, 31)))
        db.session.add(Announcement(mosque_id=2, title="Sisters Halaqa", message="New sisters-only halaqa starting this Saturday after Asr. All welcome. Tea and refreshments provided.", expires_at=datetime(2026, 6, 1)))
        # Farooq Masjid announcements
        db.session.add(Announcement(mosque_id=3, title="Madrassa Registration Open", message="Registration for the new academic year is now open. Age 5-16. Contact the office for details and fees.", expires_at=datetime(2026, 9, 1)))
        db.session.add(Announcement(mosque_id=3, title="Fundraising Appeal", message="We are raising funds for the new extension. Please donate generously. Target: £50,000. Raised so far: £32,000.", expires_at=datetime(2026, 12, 31)))
    db.session.commit()

BASE_STYLE = """
<style>
*{margin:0;padding:0;box-sizing:border-box;}
body{font-family:Arial,sans-serif;background:#f5f5f5;}
.navbar{background:#1B5E20;color:white;padding:16px 24px;display:flex;justify-content:space-between;align-items:center;}
.navbar h1{font-size:20px;}
.navbar a{color:#A5D6A7;text-decoration:none;font-size:14px;}
.navbar a:hover{color:white;}
.container{max-width:960px;margin:30px auto;padding:0 16px;}
.card{background:white;border-radius:12px;padding:24px;margin-bottom:24px;box-shadow:0 2px 8px rgba(0,0,0,0.08);}
h2{color:#1B5E20;margin-bottom:16px;font-size:18px;}
h3{color:#2E7D32;margin-bottom:12px;font-size:16px;}
label{display:block;color:#333;font-size:13px;margin-bottom:5px;font-weight:bold;}
input,textarea,select{width:100%;padding:10px;border:1px solid #ccc;border-radius:6px;font-size:14px;margin-bottom:12px;}
input:focus,textarea:focus{outline:none;border-color:#2E7D32;}
.btn{display:inline-block;padding:10px 20px;background:#1B5E20;color:white;border-radius:8px;text-decoration:none;font-size:14px;border:none;cursor:pointer;margin-right:8px;margin-top:4px;}
.btn:hover{background:#2E7D32;}
.btn-red{background:#c62828;}.btn-red:hover{background:#b71c1c;}
.btn-blue{background:#1565C0;}.btn-blue:hover{background:#1976D2;}
table{width:100%;border-collapse:collapse;}
th,td{padding:12px;text-align:left;border-bottom:1px solid #eee;font-size:14px;}
th{background:#E8F5E9;color:#1B5E20;font-weight:bold;}
tr:hover{background:#f9f9f9;}
.prayer-grid{display:grid;grid-template-columns:repeat(5,1fr);gap:12px;margin-top:8px;}
.prayer-item{background:#E8F5E9;border-radius:8px;padding:12px;text-align:center;}
.prayer-name{font-size:12px;color:#555;}
.prayer-time{font-size:20px;font-weight:bold;color:#1B5E20;margin-top:4px;}
.badge{display:inline-block;font-size:11px;padding:3px 8px;border-radius:10px;margin-left:6px;}
.badge-orange{background:#fff3e0;color:#e65100;}
.badge-green{background:#E8F5E9;color:#1B5E20;}
.no-data{color:#999;font-size:14px;padding:12px 0;}
.info-row{display:flex;gap:8px;margin-bottom:8px;font-size:14px;}
.info-label{font-weight:bold;color:#333;min-width:80px;}
.info-val{color:#555;}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:16px;}
@media(max-width:600px){.grid2{grid-template-columns:1fr;}.prayer-grid{grid-template-columns:repeat(3,1fr);}}
</style>
"""

LOGIN_HTML = BASE_STYLE + """
<style>
body{background:linear-gradient(135deg,#1B5E20,#388E3C);min-height:100vh;display:flex;align-items:center;justify-content:center;}
.login-box{background:white;padding:40px;border-radius:16px;box-shadow:0 8px 32px rgba(0,0,0,0.2);width:100%;max-width:400px;}
.logo{text-align:center;margin-bottom:28px;}
.logo h1{color:#1B5E20;font-size:26px;}
.logo p{color:#666;font-size:14px;margin-top:6px;}
.error{color:#c62828;font-size:13px;background:#ffebee;padding:10px;border-radius:6px;margin-bottom:16px;text-align:center;}
.btn{width:100%;padding:14px;font-size:16px;border-radius:8px;}
</style>
<div class="login-box">
  <div class="logo">
    <h1>🕌 Redditch Mosques</h1>
    <p>Admin Portal</p>
  </div>
  {% if error %}<div class="error">{{ error }}</div>{% endif %}
  <form method="POST">
    <label>Username</label>
    <input type="text" name="username" placeholder="Enter username" required autofocus>
    <label>Password</label>
    <input type="password" name="password" placeholder="Enter password" required>
    <button type="submit" class="btn">Login</button>
  </form>
</div>
"""

SUPER_DASH_HTML = BASE_STYLE + """
<div class="navbar">
  <h1>🕌 Super Admin Dashboard</h1>
  <a href="/logout">Logout</a>
</div>
<div class="container">

  <div class="card">
    <h2>➕ Add New Mosque</h2>
    <form method="POST" action="/create_mosque">
      <div class="grid2">
        <div><label>Mosque Name</label><input name="name" placeholder="e.g. Al Noor Masjid" required></div>
        <div><label>Address</label><input name="address" placeholder="e.g. 1 Jinnah Road"></div>
        <div><label>City</label><input name="city" placeholder="Redditch"></div>
        <div><label>Postcode</label><input name="postcode" placeholder="B98 7ER"></div>
        <div><label>Phone</label><input name="phone" placeholder="01527 000000"></div>
        <div><label>Email</label><input name="email" placeholder="info@mosque.com"></div>
      </div>
      <button type="submit" class="btn">Add Mosque</button>
    </form>
  </div>

  <div class="card">
    <h2>🕌 Mosques ({{ mosques|length }})</h2>
    {% if mosques %}
    <table>
      <tr><th>Name</th><th>Address</th><th>Phone</th><th>Action</th></tr>
      {% for m in mosques %}
      <tr>
        <td><a href="/mosque/{{ m.id }}" style="color:#1B5E20;font-weight:bold;text-decoration:none;">🕌 {{ m.name }}</a></td>
        <td>{{ m.address }}, {{ m.city }}</td>
        <td>{{ m.phone or '-' }}</td>
        <td>
          <a href="/mosque/{{ m.id }}" class="btn btn-blue">View Details</a>
          <a href="/delete_mosque/{{ m.id }}" class="btn btn-red" onclick="return confirm('Delete {{ m.name }}?')">Delete</a>
        </td>
      </tr>
      {% endfor %}
    </table>
    {% else %}<p class="no-data">No mosques yet.</p>{% endif %}
  </div>

  <div class="card">
    <h2>👤 Create Mosque Admin</h2>
    <form method="POST" action="/create_admin">
      <div class="grid2">
        <div><label>Username</label><input name="username" placeholder="mosque_admin" required></div>
        <div><label>Password</label><input type="password" name="password" placeholder="Password" required></div>
      </div>
      <label>Assign to Mosque</label>
      <select name="mosque_id">
        {% for m in mosques %}<option value="{{ m.id }}">{{ m.name }}</option>{% endfor %}
      </select>
      <button type="submit" class="btn">Create Admin</button>
    </form>
  </div>

  {% if admins %}
  <div class="card">
    <h2>👥 Mosque Admins</h2>
    <table>
      <tr><th>Username</th><th>Mosque</th><th>Action</th></tr>
      {% for a in admins %}
      <tr>
        <td>{{ a.username }}</td>
        <td>{% for m in mosques %}{% if m.id == a.mosque_id %}{{ m.name }}{% endif %}{% endfor %}</td>
        <td><a href="/delete_admin/{{ a.id }}" class="btn btn-red" onclick="return confirm('Delete admin?')">Delete</a></td>
      </tr>
      {% endfor %}
    </table>
  </div>
  {% endif %}

</div>
"""

DASHBOARD_HTML = BASE_STYLE + """
<div class="navbar">
  <h1>🕌 {{ mosque.name }}</h1>
  <a href="/logout">Logout</a>
</div>
<div class="container">

  <div class="card">
    <h2>ℹ️ Mosque Info</h2>
    <div class="info-row"><span class="info-label">Name:</span><span class="info-val">{{ mosque.name }}</span></div>
    <div class="info-row"><span class="info-label">Address:</span><span class="info-val">{{ mosque.address }}, {{ mosque.city }}</span></div>
    <div class="info-row"><span class="info-label">Phone:</span><span class="info-val">{{ mosque.phone or 'Not set' }}</span></div>
  </div>

  <div class="card">
    <h2>🕐 Prayer Times</h2>
    {% if prayer %}
    <div class="prayer-grid">
      <div class="prayer-item"><div class="prayer-name">Fajr</div><div class="prayer-time">{{ prayer.fajr }}</div></div>
      <div class="prayer-item"><div class="prayer-name">Dhuhr</div><div class="prayer-time">{{ prayer.dhuhr }}</div></div>
      <div class="prayer-item"><div class="prayer-name">Asr</div><div class="prayer-time">{{ prayer.asr }}</div></div>
      <div class="prayer-item"><div class="prayer-name">Maghrib</div><div class="prayer-time">{{ prayer.maghrib }}</div></div>
      <div class="prayer-item"><div class="prayer-name">Isha</div><div class="prayer-time">{{ prayer.isha }}</div></div>
    </div>
    {% else %}<p class="no-data">No prayer times set yet.</p>{% endif %}
    <br><a href="/add_prayer" class="btn">Update Prayer Times</a>
  </div>

  <div class="card">
    <h2>📢 Announcements ({{ announcements|length }})</h2>
    {% if announcements %}
    <table>
      <tr><th>Title</th><th>Message</th><th>Expires</th><th>Action</th></tr>
      {% for a in announcements %}
      <tr>
        <td><strong>{{ a.title }}</strong></td>
        <td>{{ (a.message or '')[:60] }}{% if a.message and a.message|length > 60 %}...{% endif %}</td>
        <td>{% if a.expires_at %}<span class="badge badge-orange">⏰ {{ a.expires_at.strftime('%d %b %Y') }}</span>{% else %}<span class="badge badge-green">No expiry</span>{% endif %}</td>
        <td><a href="/delete_announcement/{{ a.id }}" class="btn btn-red" onclick="return confirm('Delete?')">Delete</a></td>
      </tr>
      {% endfor %}
    </table>
    {% else %}<p class="no-data">No announcements yet.</p>{% endif %}
    <br><a href="/add_announcement" class="btn">+ Add Announcement</a>
  </div>

  <div class="card">
    <h2>📅 Events ({{ events|length }})</h2>
    {% if events %}
    <table>
      <tr><th>Title</th><th>Date</th><th>Time</th><th>Duration</th><th>Action</th></tr>
      {% for e in events %}
      <tr>
        <td><strong>{{ e.title }}</strong></td>
        <td>{{ e.event_date }}</td>
        <td>{{ e.event_time }}</td>
        <td>{{ e.duration_minutes }} mins</td>
        <td><a href="/delete_event/{{ e.id }}" class="btn btn-red" onclick="return confirm('Delete?')">Delete</a></td>
      </tr>
      {% endfor %}
    </table>
    {% else %}<p class="no-data">No events yet.</p>{% endif %}
    <br><a href="/add_event" class="btn">+ Add Event</a>
  </div>

</div>
"""

ADD_EVENT_HTML = BASE_STYLE + """
<div class="navbar"><h1>📅 Add Event</h1><a href="/dashboard">Back to Dashboard</a></div>
<div class="container"><div class="card">
  <h2>Add New Event</h2>
  <form method="POST">
    <label>Event Title</label><input name="title" placeholder="e.g. Eid Prayer" required>
    <label>Description</label><textarea name="description" rows="3" placeholder="Event details..."></textarea>
    <div class="grid2">
      <div><label>Date</label><input type="date" name="date" required></div>
      <div><label>Time</label><input type="time" name="time" required></div>
    </div>
    <label>Duration (minutes)</label><input type="number" name="duration" value="60" min="1" required>
    <button type="submit" class="btn">Save Event</button>
    <a href="/dashboard" class="btn" style="background:#666;">Cancel</a>
  </form>
</div></div>
"""

ADD_PRAYER_HTML = BASE_STYLE + """
<div class="navbar"><h1>🕐 Update Prayer Times</h1><a href="/dashboard">Back to Dashboard</a></div>
<div class="container"><div class="card">
  <h2>Update Prayer Times</h2>
  <form method="POST">
    <div class="grid2">
      <div><label>Fajr</label><input type="time" name="fajr" required></div>
      <div><label>Dhuhr</label><input type="time" name="dhuhr" required></div>
      <div><label>Asr</label><input type="time" name="asr" required></div>
      <div><label>Maghrib</label><input type="time" name="maghrib" required></div>
      <div><label>Isha</label><input type="time" name="isha" required></div>
    </div>
    <button type="submit" class="btn">Save Prayer Times</button>
    <a href="/dashboard" class="btn" style="background:#666;">Cancel</a>
  </form>
</div></div>
"""

ADD_ANN_HTML = BASE_STYLE + """
<div class="navbar"><h1>📢 Add Announcement</h1><a href="/dashboard">Back to Dashboard</a></div>
<div class="container"><div class="card">
  <h2>Post New Announcement</h2>
  <form method="POST">
    <label>Title</label><input name="title" placeholder="e.g. Friday Khutbah Reminder" required>
    <label>Message</label><textarea name="message" rows="4" placeholder="Write your announcement..." required></textarea>
    <label>Auto-expire at (optional)</label>
    <input type="datetime-local" name="expires_at">
    <p style="color:#888;font-size:12px;margin-top:-8px;margin-bottom:12px;">Leave blank to keep permanently. Set a date/time to auto-remove it from the app.</p>
    <button type="submit" class="btn">Post Announcement</button>
    <a href="/dashboard" class="btn" style="background:#666;">Cancel</a>
  </form>
</div></div>
"""


MOSQUE_DETAIL_HTML = BASE_STYLE + """
<div class="navbar">
  <h1>🕌 {{ mosque.name }}</h1>
  <a href="/dashboard">← Back to Dashboard</a>
</div>
<div class="container">

  <!-- Mosque Info Card -->
  <div class="card">
    <h2>ℹ️ Mosque Details</h2>
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:16px;">
      <div>
        <div class="info-row"><span class="info-label">Name:</span><span class="info-val"><strong>{{ mosque.name }}</strong></span></div>
        <div class="info-row"><span class="info-label">Address:</span><span class="info-val">{{ mosque.address }}</span></div>
        <div class="info-row"><span class="info-label">City:</span><span class="info-val">{{ mosque.city }}</span></div>
        <div class="info-row"><span class="info-label">Postcode:</span><span class="info-val">{{ mosque.postcode or 'Not set' }}</span></div>
      </div>
      <div>
        <div class="info-row"><span class="info-label">Phone:</span><span class="info-val">{% if mosque.phone %}<a href="tel:{{ mosque.phone }}" style="color:#1B5E20;">{{ mosque.phone }}</a>{% else %}Not set{% endif %}</span></div>
        <div class="info-row"><span class="info-label">Email:</span><span class="info-val">{% if mosque.email %}<a href="mailto:{{ mosque.email }}" style="color:#1B5E20;">{{ mosque.email }}</a>{% else %}Not set{% endif %}</span></div>
      </div>
    </div>
  </div>

  <!-- Prayer Times -->
  <div class="card">
    <h2>🕐 Prayer Times</h2>
    {% if prayer %}
    <div class="prayer-grid">
      <div class="prayer-item"><div class="prayer-name">Fajr</div><div class="prayer-time">{{ prayer.fajr or '--' }}</div></div>
      <div class="prayer-item"><div class="prayer-name">Dhuhr</div><div class="prayer-time">{{ prayer.dhuhr or '--' }}</div></div>
      <div class="prayer-item"><div class="prayer-name">Asr</div><div class="prayer-time">{{ prayer.asr or '--' }}</div></div>
      <div class="prayer-item"><div class="prayer-name">Maghrib</div><div class="prayer-time">{{ prayer.maghrib or '--' }}</div></div>
      <div class="prayer-item"><div class="prayer-name">Isha</div><div class="prayer-time">{{ prayer.isha or '--' }}</div></div>
    </div>
    <p style="color:#888;font-size:12px;margin-top:12px;">Last updated: {{ prayer.date }}</p>
    {% else %}
    <p class="no-data">No prayer times set for this mosque yet.</p>
    {% endif %}
  </div>

  <!-- Announcements -->
  <div class="card">
    <h2>📢 Announcements ({{ announcements|length }})</h2>
    {% if announcements %}
    <table>
      <tr><th>Title</th><th>Message</th><th>Posted</th><th>Expires</th></tr>
      {% for a in announcements %}
      <tr>
        <td><strong>{{ a.title }}</strong></td>
        <td>{{ (a.message or '')[:80] }}{% if a.message and a.message|length > 80 %}...{% endif %}</td>
        <td style="color:#888;font-size:12px;">{{ a.created_at.strftime('%d %b %Y') if a.created_at else '-' }}</td>
        <td>
          {% if a.expires_at %}
            <span class="badge badge-orange">⏰ {{ a.expires_at.strftime('%d %b %Y %H:%M') }}</span>
          {% else %}
            <span class="badge badge-green">No expiry</span>
          {% endif %}
        </td>
      </tr>
      {% endfor %}
    </table>
    {% else %}
    <p class="no-data">No announcements for this mosque.</p>
    {% endif %}
  </div>

  <!-- Events -->
  <div class="card">
    <h2>📅 Events ({{ events|length }})</h2>
    {% if events %}
    <table>
      <tr><th>Title</th><th>Description</th><th>Date</th><th>Time</th><th>Duration</th></tr>
      {% for e in events %}
      <tr>
        <td><strong>{{ e.title }}</strong></td>
        <td style="color:#555;font-size:13px;">{{ (e.description or '')[:60] }}{% if e.description and e.description|length > 60 %}...{% endif %}</td>
        <td>{{ e.event_date.strftime('%d %b %Y') if e.event_date else '-' }}</td>
        <td>{{ e.event_time.strftime('%H:%M') if e.event_time else '-' }}</td>
        <td>{{ e.duration_minutes }} mins</td>
      </tr>
      {% endfor %}
    </table>
    {% else %}
    <p class="no-data">No events for this mosque.</p>
    {% endif %}
  </div>

  <!-- Admins -->
  <div class="card">
    <h2>👤 Mosque Admins ({{ admins|length }})</h2>
    {% if admins %}
    <table>
      <tr><th>Username</th><th>Role</th></tr>
      {% for a in admins %}
      <tr>
        <td>{{ a.username }}</td>
        <td><span class="badge badge-green">Mosque Admin</span></td>
      </tr>
      {% endfor %}
    </table>
    {% else %}
    <p class="no-data">No admins assigned to this mosque yet.</p>
    {% endif %}
  </div>

</div>
"""


# ── ROUTES ───────────────────────────────────────────────────

@app.route("/", methods=["GET", "POST"])
def login():
    error = None
    if request.method == "POST":
        user = Admin.query.filter_by(username=request.form.get("username")).first()
        if user and check_password_hash(user.password, request.form.get("password")):
            login_user(user)
            return redirect(url_for("dashboard"))
        error = "Invalid username or password"
    return render_template_string(LOGIN_HTML, error=error)

@app.route("/dashboard")
@login_required
def dashboard():
    if current_user.role == "super":
        mosques = Mosque.query.all()
        admins = Admin.query.filter(Admin.role != "super").all()
        return render_template_string(SUPER_DASH_HTML, mosques=mosques, admins=admins)
    mosque = Mosque.query.get_or_404(current_user.mosque_id)
    prayer = PrayerTime.query.filter_by(mosque_id=current_user.mosque_id).first()
    events = Event.query.filter_by(mosque_id=current_user.mosque_id).order_by(Event.event_date).all()
    announcements = Announcement.query.filter_by(mosque_id=current_user.mosque_id).order_by(Announcement.created_at.desc()).all()
    return render_template_string(DASHBOARD_HTML, mosque=mosque, prayer=prayer, events=events, announcements=announcements)


@app.route("/mosque/<int:mosque_id>")
@login_required
def mosque_detail(mosque_id):
    if current_user.role != "super": return "Unauthorized", 403
    mosque = Mosque.query.get_or_404(mosque_id)
    prayer = PrayerTime.query.filter_by(mosque_id=mosque_id).first()
    events = Event.query.filter_by(mosque_id=mosque_id).order_by(Event.event_date).all()
    announcements = Announcement.query.filter_by(mosque_id=mosque_id).order_by(Announcement.created_at.desc()).all()
    admins = Admin.query.filter_by(mosque_id=mosque_id).all()
    return render_template_string(MOSQUE_DETAIL_HTML,
        mosque=mosque, prayer=prayer, events=events,
        announcements=announcements, admins=admins)

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

@app.route("/create_mosque", methods=["POST"])
@login_required
def create_mosque():
    if current_user.role != "super": return "Unauthorized", 403
    db.session.add(Mosque(name=request.form.get("name"), address=request.form.get("address"),
        city=request.form.get("city"), postcode=request.form.get("postcode"),
        email=request.form.get("email", ""), phone=request.form.get("phone")))
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/create_admin", methods=["POST"])
@login_required
def create_admin():
    if current_user.role != "super": return "Unauthorized", 403
    db.session.add(Admin(username=request.form.get("username"),
        password=generate_password_hash(request.form.get("password")),
        role="mosque", mosque_id=int(request.form.get("mosque_id"))))
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/delete_mosque/<int:mosque_id>")
@login_required
def delete_mosque(mosque_id):
    if current_user.role != "super": return "Unauthorized", 403
    Admin.query.filter_by(mosque_id=mosque_id).delete()
    Event.query.filter_by(mosque_id=mosque_id).delete()
    Announcement.query.filter_by(mosque_id=mosque_id).delete()
    PrayerTime.query.filter_by(mosque_id=mosque_id).delete()
    db.session.delete(Mosque.query.get_or_404(mosque_id))
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/delete_admin/<int:admin_id>")
@login_required
def delete_admin(admin_id):
    if current_user.role != "super": return "Unauthorized", 403
    admin = Admin.query.get_or_404(admin_id)
    if admin.role == "super": return "Cannot delete super admin", 400
    db.session.delete(admin)
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/add_event", methods=["GET", "POST"])
@login_required
def add_event():
    if current_user.role != "mosque": return "Unauthorized", 403
    if request.method == "POST":
        db.session.add(Event(mosque_id=current_user.mosque_id,
            title=request.form.get("title"), description=request.form.get("description"),
            event_date=datetime.strptime(request.form.get("date"), "%Y-%m-%d").date(),
            event_time=datetime.strptime(request.form.get("time"), "%H:%M").time(),
            duration_minutes=int(request.form.get("duration"))))
        db.session.commit()
        return redirect(url_for("dashboard"))
    return render_template_string(ADD_EVENT_HTML)

@app.route("/delete_event/<int:event_id>")
@login_required
def delete_event(event_id):
    if current_user.role != "mosque": return "Unauthorized", 403
    event = Event.query.get_or_404(event_id)
    if event.mosque_id != current_user.mosque_id: return "Unauthorized", 403
    db.session.delete(event)
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/add_announcement", methods=["GET", "POST"])
@login_required
def add_announcement():
    if current_user.role != "mosque": return "Unauthorized", 403
    if request.method == "POST":
        expires_str = request.form.get("expires_at")
        expires_dt = datetime.strptime(expires_str, "%Y-%m-%dT%H:%M") if expires_str else None
        db.session.add(Announcement(mosque_id=current_user.mosque_id,
            title=request.form.get("title"), message=request.form.get("message"),
            expires_at=expires_dt))
        db.session.commit()
        return redirect(url_for("dashboard"))
    return render_template_string(ADD_ANN_HTML)

@app.route("/delete_announcement/<int:ann_id>")
@login_required
def delete_announcement(ann_id):
    if current_user.role != "mosque": return "Unauthorized", 403
    ann = Announcement.query.get_or_404(ann_id)
    if ann.mosque_id != current_user.mosque_id: return "Unauthorized", 403
    db.session.delete(ann)
    db.session.commit()
    return redirect(url_for("dashboard"))

@app.route("/add_prayer", methods=["GET", "POST"])
@login_required
def add_prayer():
    if current_user.role != "mosque": return "Unauthorized", 403
    if request.method == "POST":
        existing = PrayerTime.query.filter_by(mosque_id=current_user.mosque_id).first()
        if existing:
            existing.fajr = request.form.get("fajr")
            existing.dhuhr = request.form.get("dhuhr")
            existing.asr = request.form.get("asr")
            existing.maghrib = request.form.get("maghrib")
            existing.isha = request.form.get("isha")
            existing.date = date.today()
        else:
            db.session.add(PrayerTime(mosque_id=current_user.mosque_id,
                fajr=request.form.get("fajr"), dhuhr=request.form.get("dhuhr"),
                asr=request.form.get("asr"), maghrib=request.form.get("maghrib"),
                isha=request.form.get("isha"), date=date.today()))
        db.session.commit()
        return redirect(url_for("dashboard"))
    return render_template_string(ADD_PRAYER_HTML)

# ── API ───────────────────────────────────────────────────────


@app.route("/api/announcements/new/<int:mosque_id>/<int:since_id>")
def api_new_announcements(mosque_id, since_id):
    """Returns only announcements newer than since_id - used for push notification polling"""
    now = datetime.now()
    anns = Announcement.query.filter(
        Announcement.mosque_id == mosque_id,
        Announcement.id > since_id
    ).all()
    active = [a for a in anns if not a.expires_at or a.expires_at > now]
    return jsonify([{
        "id": a.id,
        "title": a.title,
        "message": a.message,
        "expires_at": str(a.expires_at) if a.expires_at else None,
        "created_at": str(a.created_at)
    } for a in active])

@app.route("/api/events/new/<int:mosque_id>/<int:since_id>")
def api_new_events(mosque_id, since_id):
    """Returns only events newer than since_id - used for push notification polling"""
    now = datetime.now()
    events = Event.query.filter(
        Event.mosque_id == mosque_id,
        Event.id > since_id
    ).all()
    active = [e for e in events if datetime.combine(e.event_date, e.event_time) > now]
    return jsonify([{
        "id": e.id,
        "title": e.title,
        "description": e.description,
        "date": str(e.event_date),
        "time": str(e.event_time)
    } for e in active])

@app.route("/api/mosques")
def api_mosques():
    return jsonify([{"id": m.id, "name": m.name,
        "address": m.address + ", " + m.city if m.city else m.address,
        "phone": m.phone or ""} for m in Mosque.query.all()])

@app.route("/api/announcements/<int:mosque_id>")
def api_announcements(mosque_id):
    now = datetime.now()
    anns = Announcement.query.filter_by(mosque_id=mosque_id).all()
    active = [a for a in anns if not a.expires_at or a.expires_at > now]
    if not active:
        return jsonify([{"id": 0, "title": "Welcome to Redditch Mosques", "message": "Stay updated with announcements from your local mosque.", "expires_at": None, "created_at": None}])
    return jsonify([{"id": a.id, "title": a.title, "message": a.message,
        "expires_at": a.expires_at.strftime("%Y-%m-%d %H:%M") if a.expires_at else None,
        "created_at": a.created_at.strftime("%Y-%m-%d %H:%M") if a.created_at else None} for a in active])

@app.route("/api/events/<int:mosque_id>")
def api_events(mosque_id):
    now = datetime.now()
    events = Event.query.filter_by(mosque_id=mosque_id).order_by(Event.event_date).all()
    active = [e for e in events if not e.event_date or not e.event_time or
              datetime.combine(e.event_date, e.event_time) + timedelta(minutes=e.duration_minutes or 60) > now]
    if not active:
        return jsonify([{"title": "No upcoming events", "description": "Check back soon.", "date": "", "time": "", "expires_at": None}])
    return jsonify([{"title": e.title, "description": e.description,
        "date": e.event_date.strftime("%d %B %Y") if e.event_date else "",
        "time": e.event_time.strftime("%H:%M") if e.event_time else "",
        "expires_at": (datetime.combine(e.event_date, e.event_time) + timedelta(minutes=e.duration_minutes or 60)).strftime("%Y-%m-%d %H:%M") if e.event_date else None
    } for e in active])

@app.route("/api/prayers/<int:mosque_id>")
def api_prayers(mosque_id):
    return jsonify([{"date": p.date.strftime("%Y-%m-%d") if p.date else None,
        "fajr": p.fajr, "dhuhr": p.dhuhr, "asr": p.asr, "maghrib": p.maghrib, "isha": p.isha}
        for p in PrayerTime.query.filter_by(mosque_id=mosque_id).all()])

@app.route("/api/contacts")
def api_contacts():
    return jsonify([
        {"title": "Police", "number": "999", "description": "Emergency"},
        {"title": "NHS", "number": "111", "description": "Medical advice"},
        {"title": "Al Noor Masjid", "number": "01527 402857", "description": "Mosque contact"},
        {"title": "Al Birr Masjid", "number": "01527 584410", "description": "Mosque contact"},
        {"title": "Farooq Masjid", "number": "07955 824108", "description": "Mosque contact"},
    ])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
