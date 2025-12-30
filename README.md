# Pharmacy AI Agent

An AI agent that works as a pharmacist assistant in a pharmacy. 
The agent helps customers through chat by answering questions about medications, checking stock availability, and managing prescriptions. 
When needed, it will refer customers to see a doctor.

---

## Features
 
What the agent can do:
- Search for medications by name (Hebrew or English)
- Check stock availability and quantity
- Check if a medication requires a prescription
- Look up customer prescriptions and expiration dates
- Find medications based on symptoms
- Communicate in Hebrew and English
- Refer customers to doctors when appropriate

---

## Architecture

The project has 3 main parts:
- **data** - Contains the database (JSON file) with medications and customer information
- **frontend** - The user interface (HTML/CSS/JS)
- **app** - The main application code that handles the agent logic

### Components

**agent.py** -Manages the conversation with OpenAI, handles streaming responses, and keeps track of conversation history.

**database.py** - Handles all database operations. Reads from the JSON file and provides functions to search medications, check stock, find users, etc.

**tools.py** - Defines the 5 tools that the agent can use. Each tool has a name, description, and parameters so GPT knows what tools are available.

**prompts.py** - Contains the system prompt - basically the instructions that tell the agent how to behave and what rules to follow.

**main.py** - The FastAPI server. Receives requests from the browser, sends them to the agent, and streams back the responses.

---

## Tools

### 1. get_medication_by_name
Searches for a medication by name in the database (works with Hebrew or English names).
- Input: medication name (string)
- Output: medication details if found, error message if not found

### 2. check_stock
Checks if we have a medication in stock.
- Input: medication ID
- Output: availability status and quantity if found, error message if not

### 3. check_prescription_required
Checks if a medication needs a prescription.
- Input: medication ID
- Output: yes/no (boolean)

### 4. search_medications_by_symptom
Finds medications that might help with a specific symptom.
- Input: symptom description (like "headache" or "fever")
- Output: list of relevant medications, or a message if nothing matches

### 5. get_user_prescriptions
Gets all prescriptions for a customer using their phone number.
- Input: phone number
- Output: customer info and their prescriptions, or error if user not found

---

## Multi-Step Flows

### Flow 1: Basic Medication Inquiry
**Example:** Customer asks "Do you have Nurofen?":
1. Agent calls get_medication_by_name("Nurofen")
2. If found, calls check_stock to see how many we have
3. Calls check_prescription_required to see if they need a prescription
4. Gives customer all the info - what it is, how much we have, whether they need a prescription

### Flow 2: Symptom-Based Search
**Example:** "I have a headache":
1. Agent calls search_medications_by_symptom("headache")
2. Shows the options (Acamol, Nurofen, etc.)
3. Important: warns that this isn't medical advice and recommends seeing a doctor
4. If customer picks one, checks stock and prescription requirements

### Flow 3: Checking Prescriptions
**Example:** Customer gives their phone number to check prescriptions:
1. Agent calls get_user_prescriptions with the phone number
2. Finds the customer in the system
3. Shows all their active prescriptions
4. Checks expiration dates
5. Warns if any prescriptions are expiring soon or already expired

---

## Installation

### What you need
- Python 3.11 or higher
- An OpenAI API key

### How to run it

1. Clone this repo
```bash
git clone <repo-url>
cd pharmacy-ai-agent
```

2. Install the requirements
```bash
pip install -r requirements.txt
```

3. Create a .env file with your API key
```bash
OPENAI_API_KEY=your_api_key_here
```

4. Start the server
```bash
python -m app.main
```

5. Open your browser and go to http://localhost:8000

---

## Docker

If you want to use Docker:

Build the image:
```bash
docker build -t pharmacy-agent .
```

Run it:
```bash
docker run -p 8000:8000 --env-file .env pharmacy-agent
```

---

## Project Structure
```
pharmacy-ai-agent/
├── app/
│   ├── agent.py          # Main agent logic and conversation management
│   ├── database.py       # Database access layer
│   ├── tools.py          # Tool definitions for OpenAI
│   ├── prompts.py        # System prompt and agent instructions
│   └── main.py           # FastAPI server
├── data/
│   └── pharmacy_data.json  # Database with 5 medications and 10 users
├── frontend/
│   └── index.html        # User interface
├── screenshots/          # Conversation screenshots
│   ├── flow1_medication_inquiry_hebrew.png
│   ├── flow2_symptom_search_english.png
│   └── flow3_prescription_check_hebrew.png
├── .env                  # API key
├── .env.example         # Example environment variables
├── .gitignore           # Git ignore rules
├── .dockerignore        # Docker ignore rules
├── Dockerfile           # Docker configuration
├── requirements.txt     # Python dependencies
├── evaluation_plan.md   # Agent evaluation plan
└── README.md           # This file
```

---

## Safety Policy

The agent has strict rules to keep customers safe:

- It ONLY gives factual information about medications (like ingredients, dosage, whether you need a prescription)
- It does NOT give medical advice or diagnose anything
- If someone asks "What should I take for X?" or "Do I have Y?", the agent tells them to see a doctor
- The system prompt enforces these rules

Basically, the agent is an information assistant, not a doctor.

---

## Technologies

- **Python 3.11** - Main programming language
- **FastAPI** - Web framework for the API. Chose this because it supports async and streaming really well
- **OpenAI API (GPT-5)** - Powers the agent's intelligence
- **Uvicorn** - Runs the FastAPI server
- **python-dotenv** - Loads the API key from .env file
- **Vanilla HTML/CSS/JS** - For the frontend (kept it simple, no React/Vue)

---

## Limitations

Things I would improve in a real production system:

- The database is just a JSON file - would use PostgreSQL in production
- No user authentication - anyone can access it
- Conversation history disappears when you restart the server
- Only 5 medications in the database (real pharmacy would have thousands)
- Doesn't check for drug interactions

