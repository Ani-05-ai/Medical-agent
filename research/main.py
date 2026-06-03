import os
import certifi
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS
from langchain_groq import ChatGroq
from langchain_community.tools.tavily_search import TavilySearchResults
 
os.environ["SSL_CERT_FILE"] = certifi.where()
load_dotenv()
 
app = Flask(__name__)
CORS(app)
 
# max_results=1 saves tokens vs 2
search_tool = TavilySearchResults(max_results=1)
 
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    temperature=0,
    api_key=os.getenv("GROQ_API_KEY"),
    max_tokens=512  # cap output tokens
)
 
@app.route("/", methods=["GET"])
def health_check():
    return jsonify({"status": "ok"})
 
 
@app.route("/ask", methods=["POST"])
def ask():
    data = request.get_json()
    query = data.get("query", "")
    if not query:
        return jsonify({"error": "No query provided"}), 400
    try:
        # Direct search + LLM summarize - no ReAct agent overhead
        results = search_tool.invoke(query)
        context = results[0]["content"] if results else "No results found."
        summary = llm.invoke(
            f"Summarize this in 3-4 sentences for a patient asking about '{query}':\n{context[:800]}"
        )
        return jsonify({"output": summary.content})
    except Exception as e:
        return jsonify({"error": str(e)}), 500
 
 
@app.route("/draft-email", methods=["POST"])
def draft_email():
    data = request.get_json()
    doctor = data.get("doctor", "")
    patient = data.get("patient", "")
    disease = data.get("disease", "")
    date = data.get("date", "")
    time = data.get("time", "")
    if not all([doctor, patient, disease, date, time]):
        return jsonify({"error": "All fields required"}), 400
 
    # No LLM needed - pure template, zero tokens used
    email = f"""Subject: Appointment Request – {disease} Consultation
 
Dear Dr. {doctor},
 
My name is {patient} and I would like to request an appointment regarding {disease}.
 
My preferred date and time is {date} at {time}.
 
Please let me know if this works for you or suggest an alternative.
 
Thank you,
{patient}"""
    return jsonify({"output": email})
 
 
if __name__ == "__main__":
    app.run(debug=True, port=5000)