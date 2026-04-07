Overview

This project is an AI-powered Insurance Policy Comparison System that allows users to upload two insurance documents and intelligently compare them using Retrieval-Augmented Generation (RAG).

It extracts key insights, highlights differences, analyzes risks, and generates a structured comparison report.

🎯 Key Features
📄 Upload and process multiple insurance documents (PDF/DOC)
🔍 Intelligent comparison using RAG pipeline
🧠 Semantic understanding of policy clauses
⚖️ Side-by-side difference analysis
📊 Visualization of key metrics and risks
📥 Downloadable comparison report
🌐 Web-based interface (React + FastAPI)

🏗️ Architecture
Frontend (React)
        ↓
FastAPI Backend (API Layer)
        ↓
RAG Pipeline (LangChain)
        ↓
Embeddings + Vector Store (FAISS/Chroma)
        ↓
LLM (OpenAI / HuggingFace)

⚙️ Tech Stack
💻 Frontend
React.js
Axios
Chart.js / Recharts
🧠 Backend
FastAPI
Uvicorn
🤖 AI / ML
LangChain
OpenAI API / HuggingFace
FAISS / ChromaDB
🛠️ Other Tools
Python
Docker (optional)
Render / Cloud Deployment

🔄 Workflow
User uploads two insurance documents
Backend extracts and preprocesses text
Documents are converted into embeddings
Stored in vector database
RAG pipeline retrieves relevant sections
LLM generates comparison insights
Results displayed with charts + report

📦 Installation
1. Clone the repository
git clone https://github.com/your-username/insurance-policy-comparison.git
cd insurance-policy-comparison
2. Backend Setup
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt
3. Set Environment Variables

Create .env file:

OPENAI_API_KEY=your_api_key
4. Run Backend
uvicorn src.api.server:app --host 0.0.0.0 --port 8000
5. Frontend Setup
cd frontend
npm install
npm start
🧪 Example API Endpoints
Upload Documents->POST /upload->Compare Policies->POST /compare->Get Report->GET /report

📊 Output
Clause comparison
Coverage differences
Risk scoring
Visual charts
Downloadable summary report

⚠️ Challenges Faced
Handling large document processing efficiently
Reducing memory usage for deployment
Ensuring accurate semantic comparison
Managing vector database performance

🚀 Future Improvements
Multi-document comparison
Real-time chat-based policy analysis
Improved risk scoring using ML models
Deployment with scalable microservices
Support for more document formats

💡 Use Cases
Insurance advisors
Policy buyers
Financial analysts
Risk assessment teams

👨‍💻 Author

DASA VIKASH R
M.Tech Software Engineering

⭐ Why This Project Matters

This project demonstrates:

Real-world AI + Full Stack integration
Practical use of RAG systems
Scalable backend design
Strong problem-solving in document intelligence
