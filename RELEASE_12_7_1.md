# Single service deployment
Existing database only. Build: pip install -r requirements.txt
Start: python single_service.py
Runs upgrade-saas before launching Gunicorn and a supervised wallet worker. PostgreSQL advisory lock coordinates overlapping worker cycles. Stop any separately deployed wallet worker. Existing environment variables remain required. Free Render sleep pauses polling; 15-minute review is not guaranteed while asleep. No live gateway or Neon test performed.
