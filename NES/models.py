from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id    = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)  

    posts = db.relationship(
        'Post',
        back_populates='user',
        lazy=True,
        cascade="all, delete-orphan"
    )

    def save(self):
        db.session.add(self)
        db.session.commit()
        return self

    def set_password(self, password):
        self.password = generate_password_hash(password)
        return self

    def check_password(self, password):
        return check_password_hash(self.password, password)

    @classmethod
    def get_by_email(cls, email):
        return db.session.query(cls).filter(cls.email == email).first()


    def __repr__(self):
        return f'<User {self.id} {self.email!r}>'


class Post(db.Model):
    __tablename__ = 'stories'
    id      = db.Column(db.Integer, primary_key=True)
    created = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    title   = db.Column(db.String(200), nullable=False)
    body    = db.Column(db.Text, nullable=False)
    author  = db.Column(db.String(100))
    user_id = db.Column(
                db.Integer,
                # the FK name is needed for SQLite migrations to work
                # see PowerPoint for more details
                db.ForeignKey('users.id', name='fk_stories_user_id'),
                nullable=False
            )
    user    = db.relationship('User', back_populates='posts')

    def save(self):
        if self.user and not self.author:
            self.author = self.user.email.split("@")[0]  # first part of email
        db.session.add(self)
        db.session.commit()
        return self

    def __repr__(self):
        return f'<Post {self.id} {self.title!r}>'

class Comment(db.Model):
    __tablename__ = "comments"

    id = db.Column(db.Integer, primary_key=True)
    body = db.Column(db.Text, nullable=False)
    created = db.Column(db.DateTime, default=datetime.utcnow)

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    post_id = db.Column(db.Integer, db.ForeignKey("stories.id"), nullable=False)
    parent_id = db.Column(db.Integer, db.ForeignKey("comments.id"), nullable=True)

    user = db.relationship("User", backref="comments")
    post = db.relationship("Post", backref="comments")

    replies = db.relationship(
        "Comment",
        backref=db.backref("parent", remote_side=[id]),
        cascade="all, delete-orphan"
    )
