# backend/seed_data.py
from pymongo import MongoClient
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
from bson.objectid import ObjectId
import random

# ------------------ CONFIG ------------------
MONGO_URI = "mongodb://localhost:27017/"
DB_NAME = "interview_db"

client = MongoClient(MONGO_URI)
db = client[DB_NAME]

# Clear old data
db.users.delete_many({})
db.jobs.delete_many({})
db.applications.delete_many({})
db.interviews.delete_many({})
db.analysis_results.delete_many({})

print("🧹 Old data cleared")

# ------------------ USERS ------------------
recruiters = [
    {
        "name": "Amit Sharma",
        "email": "amit.hr@techwave.com",
        "password_hash": generate_password_hash("password123"),
        "role": "recruiter",
        "company_name": "TechWave Solutions",
        "designation": "Senior HR Manager",
        "created_at": datetime.utcnow()
    },
    {
        "name": "Neha Verma",
        "email": "neha@innovix.ai",
        "password_hash": generate_password_hash("password123"),
        "role": "recruiter",
        "company_name": "Innovix AI",
        "designation": "Talent Lead",
        "created_at": datetime.utcnow()
    }
]

recruiter_ids = db.users.insert_many(recruiters).inserted_ids
print("👨‍💼 Recruiters added")

candidates = [
    {
        "name": "Rahul Patil",
        "email": "rahul@gmail.com",
        "password_hash": generate_password_hash("password123"),
        "role": "candidate",
        "skills": ["Python", "Machine Learning", "Flask"],
        "experience": 2,
        "created_at": datetime.utcnow()
    },
    {
        "name": "Sneha Kulkarni",
        "email": "sneha@gmail.com",
        "password_hash": generate_password_hash("password123"),
        "role": "candidate",
        "skills": ["React", "JavaScript", "CSS"],
        "experience": 1,
        "created_at": datetime.utcnow()
    },
    {
        "name": "Arjun Mehta",
        "email": "arjun@gmail.com",
        "password_hash": generate_password_hash("password123"),
        "role": "candidate",
        "skills": ["SQL", "Python", "Pandas"],
        "experience": 3,
        "created_at": datetime.utcnow()
    }
]

candidate_ids = db.users.insert_many(candidates).inserted_ids
print("👨‍🎓 Candidates added")

# ------------------ JOBS ------------------
jobs = [
    {
        "title": "Machine Learning Engineer",
        "description": "Build AI models for real-world applications.",
        "requirements": ["Python", "Machine Learning", "NLP", "TensorFlow"],
        "recruiter_id": recruiter_ids[0],
        "created_at": datetime.utcnow()
    },
    {
        "title": "Frontend Developer",
        "description": "Develop responsive UI using React.",
        "requirements": ["React", "JavaScript", "HTML", "CSS"],
        "recruiter_id": recruiter_ids[1],
        "created_at": datetime.utcnow()
    },
    {
        "title": "Data Analyst",
        "description": "Analyze datasets and generate insights.",
        "requirements": ["Python", "SQL", "Pandas", "Excel"],
        "recruiter_id": recruiter_ids[0],
        "created_at": datetime.utcnow()
    }
]

job_ids = db.jobs.insert_many(jobs).inserted_ids
print("💼 Jobs added")

# ------------------ APPLICATIONS ------------------
applications = []
for candidate_id in candidate_ids:
    for job_id in random.sample(job_ids, 2):
        applications.append({
            "candidate_id": candidate_id,
            "job_id": job_id,
            "status": random.choice(["pending", "selected", "rejected"]),
            "resume_match": {
                "similarity_score": random.randint(60, 95),
                "matched_keywords": ["Python", "Machine Learning"]
            },
            "applied_at": datetime.utcnow()
        })

app_ids = db.applications.insert_many(applications).inserted_ids
print("📄 Applications added")

# ------------------ INTERVIEWS ------------------
interviews = []
for app in applications[:4]:
    interviews.append({
        "job_id": app["job_id"],
        "candidate_id": app["candidate_id"],
        "recruiter_id": random.choice(recruiter_ids),
        "scheduled_at": datetime.utcnow() + timedelta(days=random.randint(1, 5)),
        "status": random.choice(["scheduled", "completed"]),
        "created_at": datetime.utcnow()
    })

interview_ids = db.interviews.insert_many(interviews).inserted_ids
print("🎥 Interviews scheduled")

# ------------------ ANALYSIS RESULTS ------------------
analysis_results = []
for interview_id in interview_ids:
    analysis_results.append({
        "interview_id": interview_id,
        "candidate_id": random.choice(candidate_ids),
        "emotion_score": random.randint(65, 90),
        "speech_score": random.randint(60, 85),
        "sentiment_score": random.randint(70, 95),
        "resume_match": {
            "similarity_score": random.randint(65, 95),
            "matched_keywords": ["Python", "ML"]
        },
        "created_at": datetime.utcnow()
    })

db.analysis_results.insert_many(analysis_results)
print("📊 Analysis results added")

print("\n✅ DATABASE SEEDED SUCCESSFULLY")
