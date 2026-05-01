from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware # NEW: Import CORS
from sqlalchemy.orm import Session
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
import os
from dotenv import load_dotenv
import models
from database import engine, get_db
from pydantic import BaseModel

load_dotenv()

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# --- NEW: Configure CORS ---
# This tells the backend: "It is safe to accept requests from our React frontend"
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# ---------------------------

SCENARIO = """
Calculate the total monthly cloud infrastructure cost based on this pricing:
- Compute Instance: $40 per instance/month
- Managed Database: $120 per DB/month
- Object Storage: $0.05 per GB/month

Architecture requirements:
We need 4 Compute instances for our web servers.
We need 2 Managed Databases for high availability.
We are storing 500 GB of user data.

What is the total monthly cost? Provide only the final number.
"""

class BenchmarkRequest(BaseModel):
    model_name: str
# --------------------------------------------------

@app.post("/run-benchmark")
async def trigger_benchmark(request: BenchmarkRequest, db: Session = Depends(get_db)): # UPDATED
    
    # We now use the model name sent from the frontend!
    llm = ChatGroq(model=request.model_name, temperature=0) 
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert cloud architect and mathematician. Provide direct, accurate answers without extra explanation."),
        ("user", "{scenario}")
    ])

    chain = prompt | llm
    
    response = chain.invoke({"scenario": SCENARIO})
    ai_answer = response.content.strip()
    
    expected_answer = "425" # FIXED: Back to the correct answer
    is_pass = expected_answer in ai_answer

    new_result = models.EvaluationResult(
        agent_model=request.model_name, # UPDATED
        is_pass=is_pass,
        ai_answer=ai_answer
    )
    db.add(new_result)
    db.commit()
    db.refresh(new_result)

    return {
        "status": "success",
        "id": new_result.id,
        "model": new_result.agent_model,
        "is_pass": new_result.is_pass,
        "ai_answer": new_result.ai_answer
    }

# --- NEW: Endpoint to fetch leaderboard history ---
@app.get("/results")
def get_results(db: Session = Depends(get_db)):
    # Change both mentions here to EvaluationResult
    results = db.query(models.EvaluationResult).order_by(models.EvaluationResult.id.desc()).all()
    return results
# --------------------------------------------------

@app.get("/")
def read_root():
    return {"message": "AI Evaluation Server is Live"}