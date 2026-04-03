# FinalAdzap

FinalAdzap is an AI-powered advertisement generation system that creates poster-style ads from either text prompts or uploaded images.

## Features

- Text to Ad generation
- Image to Ad generation
- AI-generated headline, description, and CTA
- Poster composition with image, caption, and contact details
- Contact info support:
  - Email
  - Phone
  - Address
  - Website
- Clerk authentication for login and registration
- FastAPI backend
- React + Vite frontend
- Feedback-driven prompt optimization layer

## Tech Stack

### Frontend
- React
- Vite
- Clerk
- CSS

### Backend
- FastAPI
- Python
- Pillow
- SQLite

### AI / Models
- Gemini for ad copy generation
- BLIP for image captioning
- YOLO for object detection
- Stability AI for image generation

## Project Structure

```bash
FinalAdzap/
|
|-- backend/
|   |-- app/
|   |-- requirements.txt
|   |-- main.py
|   `-- .env
|
|-- frontend/
|   |-- src/
|   |-- package.json
|   `-- .env
|
`-- README.md
```

## Installation Guide

### 1. Clone the repository

```bash
git clone https://github.com/priyanshu05-loop/FinalAdzap.git
cd FinalAdzap
```

## Backend Setup

### 2. Move to backend

```bash
cd backend
```

### 3. Create virtual environment

```bash
python -m venv .venv
```

### 4. Activate virtual environment

#### Windows

```bash
.venv\Scripts\activate
```

#### Linux / Mac

```bash
source .venv/bin/activate
```

### 5. Install backend dependencies

```bash
pip install -r requirements.txt
```

### 6. Create backend `.env`

Create a file named `.env` inside the `backend` folder and add:

```env
GEMINI_API_KEY=your_gemini_api_key
STABILITY_API_KEY=your_stability_api_key
```

### 7. Run backend server

```bash
uvicorn main:app --reload
```

Backend will run at:

```bash
http://localhost:8000
```

Swagger docs:

```bash
http://localhost:8000/docs
```

## Frontend Setup

Open a new terminal.

### 8. Move to frontend

```bash
cd FinalAdzap/frontend
```

### 9. Install frontend dependencies

```bash
npm install
```

### 10. Create frontend `.env`

Create a file named `.env` inside the `frontend` folder and add:

```env
VITE_CLERK_PUBLISHABLE_KEY=your_clerk_publishable_key
```

### 11. Run frontend

```bash
npm run dev
```

Frontend will run at:

```bash
http://localhost:5173
```

## Important Notes

- First run may take time because AI models can load or download.
- Make sure the backend runs before the frontend.
- Use valid API keys for Gemini, Stability AI, and Clerk.

## How It Works

### Text to Ad

User prompt -> Gemini generates ad copy -> image generation -> poster rendering

### Image to Ad

Uploaded image -> YOLO detects objects -> BLIP captions image -> Gemini writes ad copy -> poster composition

### Feedback Optimization

Generated ads can be rated by users -> reward stored -> prompt patterns improved for future generations

## Run Summary

### Backend

```bash
cd backend
.venv\Scripts\activate
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## Author

Priyanshu
