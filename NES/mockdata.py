import random
from datetime import datetime, timedelta
from .models import Post, User

def seed_db(db):
    # Clear existing data
    db.session.query(Post).delete()
    db.session.query(User).delete()
    db.session.commit()

    # Create users
    users = []
    for uname in ("alice", "bob", "charlie"):
        u = User(email=f"{uname}@example.com")
        u.set_password("password123")  # default password
        db.session.add(u)
        users.append(u)
    db.session.flush()  # assign IDs

    sample_posts = [
        {"title": "Old Lady", "body": "There once was an old lady who lived in a shoe."},
        {"title": "Batman Beyond", "body": "Terry McGuinnes breaks into Wayne Manor."},
        {"title": "Supply chain attacks", "body": "Attackers compromised open source dependencies."},
        {"title": "AI phishing campaigns", "body": "AI-generated phishing emails are rising."},
        {"title": "IoT security", "body": "Smart home devices often ship with weak credentials."},
        {"title": "Cloud misconfig breach", "body": "Misconfigured cloud provider exposed records."},
        {"title": "Encryption flaw", "body": "Bug in encryption library allows decryption."},
        {"title": "APT targets infrastructure", "body": "Threat group observed targeting power grids."},
        {"title": "Insider data theft", "body": "Insider threats caused major breaches."},
        {"title": "Quantum cryptography threat", "body": "Quantum attacks may threaten classical crypto."},
        {"title": "Biometric spoofing", "body": "Fingerprint and face recognition can be fooled."},
        {"title": "Data privacy laws", "body": "New laws impose stricter penalties for breaches."},
    ]

    # Create posts
    for p in sample_posts:
        days_ago = random.randint(0, 180)
        created_dt = datetime.utcnow() - timedelta(days=days_ago)
        a = Post(title=p["title"], body=p["body"], created=created_dt)
        a.user = random.choice(users)
        a.author = a.user.email
        db.session.add(a)

    db.session.commit()
    print(f"Seeded {len(users)} users and {len(sample_posts)} posts.")
