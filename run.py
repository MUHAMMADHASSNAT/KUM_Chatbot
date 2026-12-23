"""Start the chatbot web server:  python run.py  ->  http://127.0.0.1:5000"""
import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    print(f"\n  Chatbot:      http://127.0.0.1:{port}/")
    print(f"  Admin panel:  http://127.0.0.1:{port}/admin/login\n")
    app.run(host="127.0.0.1", port=port, debug=False)
