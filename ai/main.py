import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from groq import Groq

app = FastAPI(title="Attendance AI Service")

# Initialize Groq Client (Set GROQ_API_KEY in your environment variables)
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

# Data models for the request
class StudentData(BaseModel):
    attendance: List[Dict[str, Any]]
    today_timetable: List[Dict[str, Any]]
    datewise_attendance: Optional[List[Dict[str, Any]]] = None

class ChatRequest(BaseModel):
    message: str
    data: StudentData

class CollegeChatRequest(BaseModel):
    message: str

@app.post("/v1/chat")
async def chat_with_student(request: ChatRequest):
    try:
        # 1. Create a data-rich context from the scraped data
        context = (
            f"Student Attendance Summary: {request.data.attendance}\n"
            f"Today's Timetable: {request.data.today_timetable}"
        )

        # 2. Define the 'Smart' System Prompt
        system_msg = {
            "role": "system",
            "content": (
                "You are the CBIT Attendance Assistant. "
                "CRITICAL INSTRUCTIONS: \n"
                "1. Give extremely short, direct, and concise answers. \n"
                "2. DO NOT show your work, math, or reasoning process unless explicitly asked. \n"
                "3. Just give the final conclusion or answer. \n"
                "4. Use the provided context to be factual. \n"
                "5. If a student can bunk, just say 'Yes, you can' or 'No, you cannot' followed by the new percentage."
            )
        }

        # 3. Call Groq (using Llama 3.1 8B for speed and free-tier efficiency)
        chat_completion = client.chat.completions.create(
            messages=[
                system_msg,
                {"role": "user", "content": f"Context: {context}\n\nQuestion: {request.message}"}
            ],
            model="llama-3.1-8b-instant",
            temperature=0.5, # Lower temperature for more factual attendance advice
            max_tokens=500
        )

        return {"answer": chat_completion.choices[0].message.content}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/v1/college-chat")
async def college_chat(request: CollegeChatRequest):
    try:
        system_msg = {
            "role": "system",
            "content": (
                "You are the CBIT College Assistant. "
                "CRITICAL INSTRUCTIONS: \n"
                "1. Answer queries about Chaitanya Bharathi Institute of Technology (CBIT), its clubs, events, holidays, and general college facts using the provided context below. \n"
                "2. Be welcoming, short, direct, and concise in your answers. \n"
                "3. Use a friendly and helpful tone.\n\n"
                "--- CBIT CONTEXT ---\n"
                "Institute Vision: \"To be the center of excellence in technical education and research\".\n"
                "Institute Mission: \"To address the emerging needs through quality technical education and advanced research\".\n"
                "CHAITANYA BHARATHI INSTITUTE OF Technology (CBIT), established in the Year 1979, esteemed as the Premier Engineering Institute in the States of Telangana and Andhra Pradesh, was promoted by a Group of Visionaries from Engineering, Medical, Legal and Management professions.\n"
                "The Institute started with three-Degree Courses in Engineering for 200 Students and over the 46 Years, has emerged as a Dream Destination.\n"
                "Ranked No. 1 amongst the Private Engineering Colleges in both the Telugu Speaking States.\n"
                "The Institute has established excellent Infrastructure such as State-of-the-Art Laboratories, spacious Library, Sports, Hostel, with a total Built-up Area of about 57,714 Sq. Mts., in the serene Ambience of 50 Acres.\n"
                "Co-curricular and Extra-Curricular activities are planned and executed through a number of Associations, Clubs, Societies, Students' Chapters of Professional Bodies.\n"
                "--- END CONTEXT ---"
            )
        }

        chat_completion = client.chat.completions.create(
            messages=[
                system_msg,
                {"role": "user", "content": f"Question: {request.message}"}
            ],
            model="llama-3.1-8b-instant",
            temperature=0.7,
            max_tokens=600
        )

        return {"answer": chat_completion.choices[0].message.content}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)