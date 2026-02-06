
from flask import Blueprint, flash, g, redirect, render_template, request, url_for
from werkzeug.exceptions import abort
from urllib.parse import urlparse
from .models import Post, Comment, db


bp = Blueprint('stories', __name__)

@bp.route('/')
def index():

    posts = (
        Post.query
        .order_by(Post.created.desc())
        .limit(10)
        .all()
    )

    return render_template('stories/index.html', posts=posts, user=None)


@bp.route('/post/<int:id>')
def post(id):
    post = Post.query.get_or_404(id)  # current post

    # Default to None
    prev_post = None
    next_post = None

    # Check for previous post (lower ID)
    prev_post = Post.query.filter(Post.id < post.id).order_by(Post.id.desc()).first()
    
    # Check for next post (higher ID)
    next_post = Post.query.filter(Post.id > post.id).order_by(Post.id.asc()).first()

    return render_template(
        "stories/stories.html",
        post=post,
        prev_post=prev_post,
        next_post=next_post
    )


@bp.route("/new", methods=["GET", "POST"])
def new_story():
    if g.user is None:
        flash("You must be logged in to post.")
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        title   = request.form.get("title")
        content = request.form.get("content")

        if title and content:
            post = Post(title=title, body=content)
            post.user = g.user
            post.save()
            return redirect(url_for("stories.post", id=post.id))
    

    return render_template("stories/form.html")

@bp.route("/post/<int:post_id>/comment", methods=["POST"])
def add_comment(post_id):
    # Must be logged in
    if g.user is None:
        flash("You must be logged in to comment.")
        return redirect(url_for("auth.login"))

    # Make sure the post exists
    post = Post.query.get_or_404(post_id)

    body = request.form.get("body", "").strip()
    parent_id = request.form.get("parent_id")

    if not body:
        flash("Comment cannot be empty.")
        return redirect(url_for("stories.post", id=post_id))

    # Validate parent comment (if replying)
    parent = None
    if parent_id:
        parent = Comment.query.get(parent_id)
        if parent is None or parent.post_id != post_id:
            abort(400)

    comment = Comment(
        body=body,
        user=g.user,
        post=post,
        parent=parent
    )

    db.session.add(comment)
    db.session.commit()

    return redirect(url_for("stories.post", id=post_id))
