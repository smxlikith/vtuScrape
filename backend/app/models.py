import enum
from datetime import datetime

from app.extensions import db


class ResultStatus(enum.Enum):
    PASS = "P"
    FAIL = "F"
    ABSENT = "A"
    WITHHELD = "W"


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(200), unique=True, nullable=False)
    name = db.Column(db.String(150), nullable=False)
    password_hash = db.Column(db.String(255))
    oauth_provider = db.Column(db.String(50))
    oauth_subject = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('oauth_provider', 'oauth_subject'),
    )

    tasks = db.relationship('Task', backref='user', cascade='all, delete-orphan')
    batches = db.relationship('Batch', backref='user', cascade='all, delete-orphan')
    students = db.relationship('Student', backref='user', cascade='all, delete-orphan')
    subjects = db.relationship('Subject', backref='user', cascade='all, delete-orphan')
    results = db.relationship('Result', backref='user', cascade='all, delete-orphan')
    sgpas = db.relationship('SGPA', backref='user', cascade='all, delete-orphan')
    cgpas = db.relationship('CGPA', backref='user', cascade='all, delete-orphan')


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    batch_id = db.Column(db.Integer, db.ForeignKey('batch.id'), nullable=False)
    branch = db.Column(db.String, nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pending')
    progress = db.Column(db.Integer, nullable=False, default=0)
    total = db.Column(db.Integer, nullable=False, default=0)
    error = db.Column(db.JSON)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    uncredited_subjects = db.Column(db.JSON)

    batch = db.relationship('Batch', backref='tasks')

    def __repr__(self):
        return f"id: {self.id}, semester: {self.semester}, status: {self.status}, progress: {self.progress}, total: {self.total}, error: {self.error}"


class Batch(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    batch_year = db.Column(db.Integer, nullable=False)
    scheme_year = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'batch_year', 'scheme_year'),
    )


class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    usn = db.Column(db.String(20), nullable=False)
    name = db.Column(db.String(150), nullable=False)
    branch = db.Column(db.String(150), nullable=False)
    batch_id = db.Column(db.Integer, db.ForeignKey('batch.id'))
    batch = db.relationship('Batch', backref='students')
    results = db.relationship('Result', backref='student')
    sgpas = db.relationship('SGPA', backref='student', order_by='SGPA.semester')
    cgpa = db.relationship('CGPA', backref='student', uselist=False)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'usn'),
    )


class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    subject_code = db.Column(db.String(20), nullable=False)
    subject_name = db.Column(db.String(200), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    credits = db.Column(db.Integer)
    scheme_year = db.Column(db.Integer, nullable=False)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'subject_code', 'scheme_year'),
    )


class SGPA(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    sgpa = db.Column(db.Float, nullable=False)
    total_credits = db.Column(db.Integer, nullable=False)
    calculated_at = db.Column(db.DateTime, nullable=False)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'student_id', 'semester'),
    )


class CGPA(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    cgpa = db.Column(db.Float, nullable=False)
    total_credits = db.Column(db.Integer, nullable=False)
    calculated_at = db.Column(db.DateTime, nullable=False)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'student_id'),
    )


class Result(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('student.id'))
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'))
    subject = db.relationship('Subject')
    internal_marks = db.Column(db.Integer, nullable=False)
    external_marks = db.Column(db.Integer, nullable=False)
    total_marks = db.Column(db.Integer, nullable=False)
    result_status = db.Column(db.Enum(ResultStatus), nullable=False)
    result_date = db.Column(db.DateTime, nullable=False)
    raw_html_path = db.Column(db.String(500))

    __table_args__ = (
        db.UniqueConstraint('user_id', 'student_id', 'subject_id', 'result_date'),
    )
