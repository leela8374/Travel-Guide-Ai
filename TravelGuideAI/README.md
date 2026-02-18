# TravelGuideAI 🌍

TravelGuideAI is an intelligent travel planning assistant that leverages AI to create personalized itineraries and provides advanced routing tools to help you explore the world with ease.

## 🚀 Features

- **AI-Powered Itineraries:** Generate detailed day-wise travel plans based on your destination, duration, budget, and interests using the Google `flan-t5-base` model.
- **Route Optimizer:** Calculate the shortest path between multiple stops to maximize your travel efficiency.
- **Find Route:** Get precise directions and interactive maps between any two locations.
- **Secure Authentication:** User registration and login system with email-based OTP (One-Time Password) verification for enhanced security.
- **Personalized Profile:** Manage your travel preferences and saved information.
- **Interactive Maps:** Visualized routes and destinations using Folium and OpenRouteService.

## 🛠️ Technology Stack

- **Frontend:** [Streamlit](https://streamlit.io/)
- **Backend:** Python
- **AI/ML:** [Hugging Face Transformers](https://huggingface.co/docs/transformers/index) (Model: `google/flan-t5-base`)
- **Database:** [MongoDB](https://www.mongodb.com/) (via `pymongo`)
- **Mapping Services:** [OpenRouteService (ORS)](https://openrouteservice.org/), [Folium](https://python-visualization.github.io/folium/)
- **Authentication:** `bcrypt` for password hashing, `smtplib` for OTP delivery.

## 📁 Project Structure

```text
TravelGuideAI/
├── backend/
│   ├── ai_engine.py    # AI itinerary generation logic
│   ├── auth.py         # Authentication and OTP handling
│   ├── db.py           # MongoDB connection setup
│   ├── maps.py         # Routing and geocoding via ORS
│   ├── prompts.py      # AI prompt templates
│   └── requirements.txt # Backend dependencies
├── frontend/
│   ├── app.py          # Main Streamlit application
│   ├── style.css       # Custom CSS for the UI
│   └── test_app_imports.py # Import verification script
├── .env                # Environment variables (API keys, DB URIs)
└── README.md           # Project documentation
```

## ⚙️ Setup and Installation

### Prerequisites

- Python 3.8+
- MongoDB instance (Local or Atlas)
- OpenRouteService API Key (Free tier available)
- Gmail account (for OTP email services)

### Installation Steps

1. **Clone the repository:**
   ```bash
   git clone <repository-url>
   cd TravelGuideAI
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS/Linux
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r backend/requirements.txt
   ```

4. **Configure Environment Variables:**
   Create a `.env` file in the root directory and add the following:
   ```env
   # MongoDB Configuration
   MONGO_URI=your_mongodb_uri
   DB_NAME=TravelGuideAI

   # Email Configuration (Gmail)
   EMAIL_USER=your_email@gmail.com
   EMAIL_PASS=your_app_password

   # Mapping API
   ORS_API_KEY=your_openrouteservice_api_key
   ```

## 🖥️ Usage

1. **Start the application:**
   ```bash
   streamlit run frontend/app.py
   ```

2. **Access the Web UI:**
   Open your browser and navigate to `http://localhost:8501`.

3. **Register/Login:**
   Create an account, verify your email via OTP, and log in to start planning your trips.

## 📜 License

This project is licensed under the MIT License.
