import os
from groq import Groq
from dotenv import load_dotenv

# .env file se API keys load karne ke liye
load_dotenv()

# Groq Console se hasil ki gayi API key
api_key = os.getenv("GROQ_API_KEY")

# Groq Client initialize karein
client = Groq(api_key=api_key)

def screen_candidate(resume_text, requirements):
    """
    Resume ko job requirements ke sath match karne ke liye screening logic.
    """
    try:
        # Llama 3.1 8B model free tier mein behtareen aur fast hai
        model_id = "llama-3.1-8b-instant"
        
        chat_completion = client.chat.completions.create(
            messages=[
                {
                    "role": "system", 
                    # Naya prompt jo zyada smart feedback dega
                    "content": """
                    You are a professional HR recruiter. Analyze the resume against requirements.
                    Always provide the response in this EXACT block format:

                    STATUS: [QUALIFIED/DISQUALIFIED]
                    SCORE: [0-100]
                    STRENGTHS: [List 2-3 matched skills, comma separated]
                    MISSING: [List missing skills, comma separated]
                    REASON: [Short 1-line explanation]
                    """
                },
                {
                    "role": "user", 
                    "content": f"Job Requirements: {requirements}\n\nCandidate Resume: {resume_text}"
                }
            ],
            model=model_id,
            temperature=0.0  # Accuracy ke liye temperature zero rakha hai
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Screening Error: {str(e)}"

def generate_interview_questions(resume_text, job_reqs):
    # Naya prompt jo personalized sawal banayega
    try:
        model_id = "llama-3.1-8b-instant"
        prompt = f"""
        You are an Expert Technical Interviewer. Generate exactly 4 interview questions:
        1. Introduction: Ask for an intro based on their specific experience in this resume: {resume_text}
        2. Tech 1: A question about a skill they claimed in the resume that matches these Job Reqs: {job_reqs}
        3. Tech 2: A scenario-based question using these Job Reqs: {job_reqs}
        4. Behavioral: Ask 'Why do you want to join us for this specific role?'
        
        Format: Return ONLY a numbered list of questions.
        """
        
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a professional technical interviewer."},
                {"role": "user", "content": prompt}
            ],
            model=model_id,
            temperature=0.7 # Thori variability ke liye
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Interview Logic Error: {str(e)}"
    
def generate_honesty_report(resume_text, interview_answers):
    """
    Resume claims aur interview answers ka comparison karke honesty report generate karna.
    """
    try:
        model_id = "llama-3.1-8b-instant"
        prompt = f"""
        Compare the candidate's Resume with their Interview Answers. 
        Focus on identifying inconsistencies (e.g., claiming expert Python in resume but giving vague answers in interview).
        
        Format your response EXACTLY like this:
        
        CONSISTENCY_SCORE: [0-100]%
        KEY_OBSERVATIONS: [List 2 points about their honesty or technical depth]
        FINAL_VERDICT: [Hired/Rejected based on truthfulness]
        REASON: [Short explanation of why you reached this verdict]

        Resume Text: {resume_text}
        Interview Answers: {interview_answers}
        """
        
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": "You are a professional HR auditor and honesty investigator."},
                {"role": "user", "content": prompt}
            ],
            model=model_id,
            temperature=0.3 # Consistency ke liye low temperature
        )
        return chat_completion.choices[0].message.content
    except Exception as e:
        return f"Honesty Report Error: {str(e)}"