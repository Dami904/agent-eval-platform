import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

# Load the API keys from the .env file
load_dotenv()

# 1. Define the Benchmark Task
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

def run_benchmark():
    print("Initializing Groq (Llama 3) Agent...")
    
    # 2. Initialize the AI Model (Using Groq's blazing fast Llama 3 8B)
    llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)

    # 3. Create the instructions for the agent
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert cloud architect and mathematician. Provide direct, accurate answers without extra explanation."),
        ("user", "{scenario}")
    ])

    # Combine prompt and model into a chain
    chain = prompt | llm

    print("Running benchmark... waiting for AI to calculate...")
    
    # 4. Execute the agent
    response = chain.invoke({"scenario": SCENARIO})
    ai_answer = response.content.strip()

    # 5. The Evaluator (Grading the AI)
    # Correct calculation: (4 * 40) + (2 * 120) + (500 * 0.05) = 160 + 240 + 25 = 425
    expected_answer = "425" 

    print("\n--- Benchmark Results ---")
    print(f"AI Answer: ${ai_answer}")
    print(f"Expected Answer: ${expected_answer}")

    if expected_answer in ai_answer:
        print("Final Grade: PASS ✅")
    else:
        print("Final Grade: FAIL ❌")

if __name__ == "__main__":
    run_benchmark()