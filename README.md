# AI-Assisted Customer Support Response Generator

An end-to-end Support Response Generator utilizing React for the frontend, FastAPI for the backend, BM25 for intelligent document retrieval, and the Sarvam AI API for generation.

## Project Structure
- `backend/`: FastAPI Python server utilizing `rank_bm25` for text retrieval and prompting strategies.
- `frontend/`: React single-page application for the user interface.

## Prerequisites
- Node.js & npm
- Python 3.8+

## Setup Instructions

### 1. Backend Setup
Navigate into the backend directory and install the requirements:
```bash
cd backend
pip install -r requirements.txt
```

Create a `.env` file from the example:
```bash
cp .env.example .env
```
Open the `.env` file and insert your actual Sarvam API Key.

Run the Backend Server:
```bash
python main.py
```
*(Runs on http://localhost:8000)*

### 2. Frontend Setup
Navigate into the frontend directory and install the dependencies:
```bash
cd frontend
npm install
```

Start the React Development Server:
```bash
npm start
```
*(Runs on http://localhost:3000)*
