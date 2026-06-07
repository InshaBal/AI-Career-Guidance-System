import ml_engine

def test_nlp_parser():
    mock_resume = """
    Insha
    Email: Insha@example.com
    Phone: +91 9876543210
    LinkedIn: linkedin.com/in/sumit
    GitHub: github.com/sumit-dev
    
    Education:
    Bachelor of Technology in Computer Science (2022-2026)
    XYZ Institute of Technology
    
    Experience:
    Software Engineering Intern at ABC Technologies
    - Developed scalable APIs using Python and FastAPI
    - Managed relational database with MySQL
    
    Projects:
    E-commerce Backend Service: Built clean web APIs and handled transactions.
    
    Skills:
    Python, SQL, JavaScript, React, Git, GitHub, DSA, Algorithms, HTML, CSS
    
    Certifications:
    AWS Certified Cloud Practitioner
    """
    
    print("--- RUNNING ML ENGINE UNIT TESTS ---")
    
    # 1. Test parsing
    profile = ml_engine.heuristics_parse(mock_resume)
    print("\n1. Parsed Profile:")
    print(f"   Name: {profile['name']}")
    print(f"   Email: {profile['email']}")
    print(f"   Phone: {profile['phone']}")
    print(f"   LinkedIn: {profile['linkedin']}")
    print(f"   GitHub: {profile['github']}")
    print(f"   Skills: {profile['skills']}")
    print(f"   Projects: {profile['projects']}")
    print(f"   Certifications: {profile['certifications']}")
    
    # Simple Heuristic Asserts
    assert "Insha" in profile['name'], f"Name parsing failed: {profile['name']}"
    assert "Python" in profile['skills'], "Python skill extraction failed"
    assert "SQL" in profile['skills'], "SQL skill extraction failed"
    assert len(profile['projects']) > 0, "Projects extraction failed"
    
    # 2. Test ATS Calculation
    ats, breakdown = ml_engine.calculate_ats_score(profile, mock_resume)
    print(f"\n2. ATS Score: {ats}/100")
    print(f"   Breakdown: {breakdown}")
    assert ats > 40, "ATS score calculation output invalid"
    
    # 3. Test Career Readiness
    career = "Software Engineering"
    readiness = ml_engine.calculate_career_readiness(profile, mock_resume, career)
    print(f"\n3. Career Readiness for '{career}': {readiness['readiness_score']}%")
    print(f"   Breakdown: {readiness}")
    
    # 4. Test Skill Gap
    gap = ml_engine.compute_skill_gap(profile['skills'], career)
    print(f"\n4. Skill Gap for '{career}':")
    print(f"   Matching: {gap['matching']}")
    print(f"   Missing: {gap['missing']}")
    print(f"   Match Rate: {gap['percentage']}%")
    
    # 5. Test Roadmap
    roadmap = ml_engine.generate_personalized_roadmap(profile['skills'], career)
    print(f"\n5. Customized Learning Steps (Phase 1):")
    print(f"   Title: {roadmap[0]['title']}")
    print(f"   Topic: {roadmap[0]['topic']}")
    print(f"   Status: {roadmap[0]['status']}")
    
    # 6. Chatbot reply simulation
    reply = ml_engine.local_chat_response("What skills are missing for software engineering?", profile, career)
    print(f"\n6. Local Chatbot Reply Simulator:")
    print(f"   User: 'What skills are missing for software engineering?'")
    print(f"   Reply: {reply}")
    
    # 7. Job Match Percentage test
    job_matches = ml_engine.calculate_job_matches(profile['skills'], career)
    print(f"\n7. Job Match Percentage:")
    for j in job_matches:
        print(f"   Role: {j['title']} -> {j['match_percentage']}% Match (Missing: {j['missing_skills']})")
    assert len(job_matches) > 0, "Job matches calculation returned empty list"
    assert job_matches[0]['match_percentage'] > 30, "Job matches percent calculation invalid"

    # 8. Mock Interview Evaluation test
    role = "Software Developer"
    questions = ml_engine.get_interview_questions(role)
    mock_answers = [
        "Object oriented programming is a paradigm with classes and objects based on inheritance, polymorphism, encapsulation, and abstraction.",
        "A stack is LIFO using push and pop. A queue is FIFO using enqueue and dequeue.",
        "A schema contains tables linked by foreign keys, which enforce relational database constraint keys."
    ]
    evaluation = ml_engine.evaluate_interview_answers(role, questions, mock_answers)
    print(f"\n8. Mock Interview Evaluation:")
    print(f"   Overall Score: {evaluation['overall_score']}%")
    print(f"   Tech Score: {evaluation['technical_score']}%")
    print(f"   Suggestions: {evaluation['suggestions']}")
    assert evaluation['overall_score'] > 60, "Interview evaluation logic incorrect"

    # 9. CSV Sync test
    ml_engine.sync_user_to_csv(
        "insha_test", 
        "insha@example.com", 
        career, 
        ats, 
        readiness['readiness_score'], 
        profile['skills'], 
        gap, 
        {"role": role, "overall_score": evaluation['overall_score']}
    )
    import os
    assert os.path.exists("user_records.csv"), "user_records.csv failed to sync/write"
    print("\n9. CSV Sync Verification: user_records.csv exists and is populated!")
    
    print("\n[SUCCESS] All local ML engine checks passed successfully!")

if __name__ == "__main__":
    test_nlp_parser()
