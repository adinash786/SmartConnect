from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class Mosque(db.Model):
    __tablename__ = "mosque"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200))
    city = db.Column(db.String(100))
    postcode = db.Column(db.String(20))
    email = db.Column(db.String(100))
    phone = db.Column(db.String(30))


class Admin(UserMixin, db.Model):
    __tablename__ = "admin"
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), default="mosque")  # "super" or "mosque"
    mosque_id = db.Column(db.Integer, db.ForeignKey("mosque.id"), nullable=True)


class PrayerTime(db.Model):
    __tablename__ = "prayer_time"
    id = db.Column(db.Integer, primary_key=True)
    mosque_id = db.Column(db.Integer, db.ForeignKey("mosque.id"), nullable=False)
    date = db.Column(db.Date)
    fajr = db.Column(db.String(10))
    dhuhr = db.Column(db.String(10))
    asr = db.Column(db.String(10))
    maghrib = db.Column(db.String(10))
    isha = db.Column(db.String(10))


class Event(db.Model):
    __tablename__ = "event"
    id = db.Column(db.Integer, primary_key=True)
    mosque_id = db.Column(db.Integer, db.ForeignKey("mosque.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    event_date = db.Column(db.Date)
    event_time = db.Column(db.Time)
    duration_minutes = db.Column(db.Integer, default=60)


class Announcement(db.Model):
    __tablename__ = "announcement"
    id = db.Column(db.Integer, primary_key=True)
    mosque_id = db.Column(db.Integer, db.ForeignKey("mosque.id"), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text)
    # expires_at: datetime after which it auto-disappears
    expires_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=db.func.now())
