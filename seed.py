"""Fill the database with SAMPLE data.

    python seed.py            # only if the database is empty
    python seed.py --reset    # delete everything (including chat logs) and re-seed

The admin login created is:  admin / Admin@12345  (change it after first login).
Use --password to choose another one.
"""
import argparse

from app import create_app
from app.data.seeder import seed_database


def main():
    parser = argparse.ArgumentParser(description="Seed the chatbot database with sample data.")
    parser.add_argument("--reset", action="store_true", help="wipe all tables first")
    parser.add_argument("--username", default="admin", help="admin username (default: admin)")
    parser.add_argument("--password", default="Admin@12345", help="admin password")
    args = parser.parse_args()

    app = create_app()
    with app.app_context():
        result = seed_database(reset=args.reset, admin_username=args.username,
                               admin_password=args.password)
    if result["status"] == "skipped":
        print("Database already has data, nothing changed. Use --reset to start over.")
    else:
        print("Sample data loaded:")
        for key in ("programs", "faqs", "deadlines", "documents"):
            print(f"  {key:<10} {result[key]}")
        print(f"\nAdmin login:  {args.username} / {args.password}  (change it after first login)")


if __name__ == "__main__":
    main()
