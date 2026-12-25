# Ava – AI E-commerce Customer Support Agent

Ava is an AI-powered e-commerce customer support assistant designed to help customers resolve common order-related queries through natural conversations.

## Features

- Customer authentication using JWT.
- AI-powered customer support chat.
- Customer-specific order tracking.
- Order cancellation with customer confirmation.
- Return requests with customer confirmation.
- Simulated refund initiation.
- Refund amount and status tracking.
- React-based frontend connected to a FastAPI backend.

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, Vite, JavaScript, CSS |
| Backend | Python, FastAPI |
| AI | Groq API, LLM tool calling |
| Authentication | JWT |
| Data Storage | JSON files |

## Architecture

Customer → React Frontend → FastAPI Backend → AI Agent → Groq LLM → Business Tools → JSON Data

## Project Structure

```text
AI-Ecommerce-Agent/
├── app/
│   ├── agent.py
│   ├── auth.py
│   ├── database.py
│   ├── llm.py
│   └── main.py
├── data/
│   ├── customers.json
│   ├── orders.json
│   ├── products.json
│   └── refunds.json
├── frontend/
│   └── src/
├── requirements.txt
└── README.md
```

## Run Locally

### Backend Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Create a `.env` file in the root directory:

```env
GROQ_API_KEY=your_groq_api_key
```

Start the backend:

```bash
uvicorn app.main:app --reload
```

API documentation: http://127.0.0.1:8000/docs

### Frontend Setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Open the local URL provided by Vite.

## Current Limitations

- Uses sample customer, product, order and refund data.
- Refunds are simulated; no real payment gateway is connected.
- Uses JSON files instead of a production database.
- The application is currently a local prototype, not production-deployed.
- Voice support and human-agent handoff are planned improvements.

## Future Improvements

- Voice-based customer support.
- Persistent database integration.
- Human-agent handoff.
- Automated agent evaluation.
- Improved security and deployment.

## Project Status

Working MVP with React frontend, FastAPI backend and AI-powered customer support workflows.