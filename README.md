# Flask API with Basic Authentication

A Flask application demonstrating HTTP Basic Authentication protected by environment variables (`APP_USERNAME` and `APP_PASSWORD`).

## Endpoints

- `GET /` — Protected welcome endpoint
- `GET /status` — Protected health/authentication check returning `{"status": "authenticated"}`
- `GET /records` — Protected endpoint returning JSON records from `records.json`

## Setup and Run

Export credentials in your shell environment and start the Flask server:

export APP_USERNAME="your-username"
export APP_PASSWORD="your-password"
python lab7_app.py
