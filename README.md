# 🚕 NAMMA TAXI

A simple web application to help taxi business owners track trips and calculate profits.

## 📁 Project Structure

```
taxi-business/
├── backend/                 # FastAPI Python Backend
│   ├── main.py             # API endpoints
│   ├── database.py         # MongoDB connection
│   ├── schemas.py          # Data validation schemas
│   ├── requirements.txt    # Python dependencies
│   └── .env                # Environment variables
│
└── frontend/               # HTML/CSS/JS Frontend
    ├── index.html          # Main webpage
    ├── style.css           # Styling
    └── app.js              # JavaScript logic
```

## 🚀 Getting Started

### Prerequisites

1. **Python 3.8+** - [Download Python](https://www.python.org/downloads/)
2. **MongoDB Atlas** - Cloud database (already configured)

### Step 1: Install Dependencies

```bash
cd taxi-business/backend
pip install -r requirements.txt
```

### Step 2: Run the Backend

```bash
uvicorn main:app --reload
```

API available at `http://localhost:8000`

### Step 3: Open the Frontend

Open `frontend/index.html` in your browser.

## 📚 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/trips` | Get all trips |
| POST | `/api/trips` | Create a new trip |
| PUT | `/api/trips/{id}` | Update a trip |
| DELETE | `/api/trips/{id}` | Delete a trip |
| GET | `/api/stats` | Get statistics |

## 🧮 Profit Calculation

```
Total Cost = Distance (km) × Cost per km (₹)
Profit = Total Cost - Fuel Cost
```

## 🛠️ Technologies

- **FastAPI** - Python web framework
- **MongoDB Atlas** - Cloud database
- **HTML/CSS/JS** - Frontend

---

**NAMMA TAXI** - Made with ❤️ for local taxi businesses
