# AirCast – Smart Travel Planner with Air Quality Prediction

AirCast is a smart travel planning application that helps users plan trips while considering air quality conditions at their destinations. It combines live air quality information, historical machine learning predictions, tourist attractions, day-wise itineraries, and travel expense management.

## Table of Contents

- [Project Overview](#project-overview)
- [Features](#features)
- [Technology Stack](#technology-stack)
- [System Architecture](#system-architecture)
- [Machine Learning](#machine-learning)
- [Data Sources](#data-sources)
- [Installation](#installation)
- [Running the Application](#running-the-application)
- [Testing](#testing)
- [Known Limitations](#known-limitations)
- [Future Enhancements](#future-enhancements)

## Project Overview

AirCast helps travellers make informed travel decisions by considering environmental conditions and organizing their trips efficiently.

Users can register, create trips, check air quality, explore destinations, generate itineraries, and manage travel expenses.

## Features

### 1. User Authentication
- User registration and login.
- Secure password hashing.
- Token-based authentication.
- User-specific trip management.

### 2. Trip Planning
- Select travel destinations.
- Choose trip dates.
- Specify number of travellers.
- Set travel budget.
- Select travel style.
- Choose expense categories.

### 3. Live Air Quality Monitoring
- Current AQI information.
- Pollutant measurements including PM2.5, PM10, NO2, SO2, CO and O3.
- Air quality forecast information.
- Integration with Open-Meteo API.

### 4. Machine Learning AQI Prediction
- Random Forest model.
- XGBoost model.
- Historical-pattern AQI reports.
- Historical data availability validation.

### 5. Places and Attractions
- Explore tourist attractions.
- View destination information.
- Select places for trips.

### 6. Day-wise Itinerary
- Generate day-wise itineraries.
- Save itinerary activities.
- Manage activities associated with individual trips.

### 7. Expense Management
- Add and delete manual expenses.
- View expense summaries.
- Generate automatic trip expense estimates.
- Estimate expenses using trip duration, travel style, travellers and selected categories.

### 8. Accommodation
The accommodation page and backend API are implemented. Populating accommodation listings is planned for future development.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| Database | SQLAlchemy-supported database |
| Authentication | Token-based authentication |
| Machine Learning | Scikit-learn, XGBoost |
| Data Processing | Pandas, NumPy |
| External API | Open-Meteo |
| API Documentation | Swagger UI |
| Development | Visual Studio Code |
| Version Control | Git and GitHub |

## System Architecture

AirCast uses a simple frontend-backend architecture. The frontend communicates with the backend, which processes requests and connects to the database, machine learning models and external AQI API.

```mermaid
flowchart TD
    A(["USER"]) --> B["Frontend<br/>HTML, CSS, JavaScript"]
    B --> C["FastAPI Backend"]

    C <--> D[("Database<br/>Users, Trips, Places, Expenses")]

    C --> E["Machine Learning<br/>Random Forest + XGBoost"]
    C --> F["Open-Meteo API<br/>Live AQI and Forecast"]

    E --> G["AQI Prediction Report"]
    F --> H["Live AQI Results"]

    G --> B
    H --> B

    style A fill:#d9ead3,stroke:#38761d,color:#000
    style B fill:#cfe2f3,stroke:#0b5394,color:#000
    style C fill:#fce5cd,stroke:#e69138,color:#000
    style D fill:#eadcf8,stroke:#674ea7,color:#000
    style E fill:#fff2cc,stroke:#bf9000,color:#000
    style F fill:#d9eaf7,stroke:#3d85c6,color:#000
```

### Simple Explanation

1. **User:** Enters trip details and interacts with AirCast.
2. **Frontend:** Displays pages and collects user input using HTML, CSS and JavaScript.
3. **FastAPI Backend:** Processes requests and manages application operations.
4. **Database:** Stores user accounts, trips, destinations, places, itineraries and expenses.
5. **Machine Learning:** Random Forest and XGBoost generate historical-pattern AQI predictions.
6. **Open-Meteo API:** Provides live air quality information and forecasts.

The backend sends the processed results back to the frontend for display.

## Machine Learning

AirCast uses two trained machine learning models:

- Random Forest
- XGBoost

### Input Features

The prediction pipeline uses:

- City
- PM2.5
- PM10
- NO2
- SO2
- CO
- O3
- Month
- Day of week

### Prediction Process

1. Historical air quality data is used for model training.
2. Trained models are saved and loaded by the backend.
3. The selected destination is checked for historical data availability.
4. The models generate the supported prediction report.

**Note:** ML predictions are historical-pattern estimates. They are not guaranteed future AQI forecasts or medical safety recommendations.

## Data Sources

### Historical Air Quality Dataset

The original historical CSV dataset used for training the machine learning models is used for historical-pattern analysis.

### Open-Meteo API

Open-Meteo provides external air quality observations and forecast information.

The live US AQI values and historical Indian AQI data used for machine learning are different measurements and are presented separately.

## Installation

### Prerequisites

- Python 3.13 or a compatible Python version.
- Visual Studio Code.
- Git.
- Web browser.

### 1. Clone the Repository

```bash
git clone https://github.com/rohit1909200-commits/AirCast.git
```

### 2. Open the Project Folder

```bash
cd AirCast
```

### 3. Create a Virtual Environment

```bash
py -3.13 -m venv .venv_model
```

### 4. Activate the Environment

Windows PowerShell:

```powershell
.\.venv_model\Scripts\Activate.ps1
```

### 5. Install Dependencies

If a requirements.txt file is available:

```bash
pip install -r requirements.txt
```

Configure any required database settings and environment variables according to the project configuration.

Do not upload passwords, secret keys or private credentials to GitHub.

## Running the Application

AirCast requires two local development servers.

### 1. Start the Backend

From the project root, activate the virtual environment and run:

```bash
python -m uvicorn backend.main:app --reload
```

Backend URL:

http://127.0.0.1:8000

### 2. Open API Documentation

http://127.0.0.1:8000/docs

Swagger UI provides access to the backend API endpoints.

### 3. Start the Frontend

Open another PowerShell terminal in the project root and run:

```powershell
py -m http.server 5500 --directory frontend
```

### 4. Open AirCast

http://127.0.0.1:5500

The application is ready to use locally.

## Application Modules

| Module | Purpose |
|---|---|
| Authentication | Registration and login |
| Dashboard | Manage user trips |
| Trip Planner | Create trips and preferences |
| AQI | Current air quality and forecasts |
| ML Prediction | Historical-pattern AQI reports |
| Places | Explore tourist attractions |
| Itinerary | Organize activities day by day |
| Expenses | Track and estimate trip expenses |
| Accommodation | Future listing integration |

## Testing

The following functional tests were performed:

| Test Case | Result |
|---|---|
| Backend startup | Passed |
| Frontend startup | Passed |
| User registration | Passed |
| User login and logout | Passed |
| Trip creation | Passed |
| Trip preferences | Passed |
| Dashboard trip management | Passed |
| Trip deletion | Passed |
| Places loading | Passed |
| Itinerary generation | Passed |
| Itinerary saving | Passed |
| Live AQI and forecast | Passed |
| ML prediction for supported destinations | Passed |
| Expense management | Passed |
| Automatic expense estimates | Passed |
| Navigation and data persistence | Passed |
| User trip isolation | Passed |

## Known Limitations

1. **Historical Data Availability:** Some destinations do not have sufficient historical records for ML validation. For example, Panaji currently has zero validation records for 2019, so its ML report cannot be generated.

2. **Places Coverage:** Some destinations have limited tourist attraction records, which may reduce variety in longer itineraries.

3. **Accommodation Data:** Accommodation listings are not yet populated. This feature is planned for future development.

4. **AQI Forecast Availability:** External forecasts depend on API availability and forecast coverage.

5. **Prediction Reliability:** Historical-pattern estimates should not be interpreted as guaranteed future air quality conditions.

## Future Enhancements

- Expand tourist attraction coverage.
- Integrate verified accommodation listings.
- Improve historical air quality data coverage.
- Enhance itinerary recommendations.
- Add maps and route planning.
- Improve travel cost estimation.
- Add additional travel personalization features.

## Project Status

**Core AirCast application development and functional testing completed.**

The application currently supports authentication, trip planning, live air quality information, historical-pattern ML reports, places, itineraries and expense management.

Accommodation data integration and additional destination coverage are planned for future development.

## Author

**AirCast – Smart Travel Planner with Air Quality Prediction**

GitHub Repository:

https://github.com/rohit1909200-commits/AirCast

---

*AirCast aims to make travel planning more informed by combining air quality information, machine learning and trip management.*


