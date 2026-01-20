"""
Database initialization and seeding script.
Creates tables and populates meme templates from JSON.
"""

import sys
import json
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from dotenv import load_dotenv
load_dotenv(backend_dir / ".env")

from app import create_app, db
from app.models import MemeTemplate, TextZone


def load_templates_from_json(json_path: Path) -> list[dict]:
    """Load templates from JSON file."""
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("templates", [])


def seed_template(template_data: dict) -> MemeTemplate:
    """Create a MemeTemplate from JSON data."""
    template = MemeTemplate(
        name=template_data["name"],
        slug=template_data["slug"],
        description=template_data.get("description"),
        image_path=template_data.get("image_file", ""),
        width=template_data.get("width", 800),
        height=template_data.get("height", 600),
        box_count=len(template_data.get("text_zones", [])),
        category=template_data.get("category"),
        template_type=template_data.get("template_type", "classic"),
        tags=template_data.get("tags", []),
        crypto_tags=template_data.get("crypto_tags", []),
        sentiment=template_data.get("sentiment", []),
        emotions=template_data.get("emotions", []),
        humor_type=template_data.get("humor_type"),
        ai_context=template_data.get("ai_context"),
        usage_pattern=template_data.get("usage_pattern"),
        best_for=template_data.get("best_for", []),
        example_texts=template_data.get("example_texts", []),
        crypto_examples=template_data.get("crypto_examples", []),
        is_active=True,
    )
    return template


def seed_text_zones(template: MemeTemplate, zones_data: list[dict]) -> list[TextZone]:
    """Create TextZones for a template."""
    zones = []
    for i, zone_data in enumerate(zones_data):
        position = zone_data.get("position", {})
        style = zone_data.get("style", {})

        zone = TextZone(
            template=template,
            zone_name=zone_data["zone_name"],
            zone_order=i,
            description=zone_data.get("description"),
            x=position.get("x", 0.5),
            y=position.get("y", 0.5),
            width=position.get("width", 0.9),
            height=position.get("height", 0.2),
            is_relative=position.get("is_relative", True),
            font_size=style.get("font_size", 32),
            font_color=style.get("font_color", "#FFFFFF"),
            stroke_color=style.get("stroke_color", "#000000"),
            stroke_width=style.get("stroke_width", 2),
            align_horizontal=style.get("align_horizontal", "center"),
            align_vertical=style.get("align_vertical", "center"),
            uppercase=style.get("uppercase", True),
        )
        zones.append(zone)

    return zones


def init_database(drop_existing: bool = False):
    """Initialize database and create tables."""
    app = create_app()

    with app.app_context():
        if drop_existing:
            print("Dropping existing tables...")
            db.drop_all()

        print("Creating tables...")
        db.create_all()
        print("Tables created successfully!")

        return app


def seed_templates(json_path: Path = None):
    """Seed database with templates from JSON."""
    if json_path is None:
        json_path = backend_dir.parent / "data" / "meme_templates" / "templates.json"

    if not json_path.exists():
        print(f"Error: JSON file not found: {json_path}")
        return

    app = create_app()

    with app.app_context():
        # Check if templates already exist
        existing_count = MemeTemplate.query.count()
        if existing_count > 0:
            print(f"Found {existing_count} existing templates.")
            response = input("Do you want to delete and re-seed? (y/N): ")
            if response.lower() != 'y':
                print("Skipping seed.")
                return
            # Delete existing
            TextZone.query.delete()
            MemeTemplate.query.delete()
            db.session.commit()
            print("Deleted existing templates.")

        # Load and seed templates
        templates_data = load_templates_from_json(json_path)
        print(f"Loading {len(templates_data)} templates from {json_path.name}...")

        for i, template_data in enumerate(templates_data, 1):
            template = seed_template(template_data)
            db.session.add(template)
            db.session.flush()  # Get template ID

            # Add text zones
            zones_data = template_data.get("text_zones", [])
            zones = seed_text_zones(template, zones_data)
            for zone in zones:
                db.session.add(zone)

            print(f"  [{i}/{len(templates_data)}] {template.name} ({len(zones)} zones)")

        db.session.commit()
        print(f"\nSeeded {len(templates_data)} templates successfully!")


def verify_connection():
    """Verify database connection."""
    app = create_app()

    with app.app_context():
        try:
            # Try a simple query
            result = db.session.execute(db.text("SELECT 1"))
            result.fetchone()
            print("Database connection: OK")

            # Check tables
            from sqlalchemy import inspect
            inspector = inspect(db.engine)
            tables = inspector.get_table_names()
            print(f"Tables: {', '.join(tables) if tables else 'None'}")

            # Count records
            template_count = MemeTemplate.query.count()
            zone_count = TextZone.query.count()
            print(f"Templates: {template_count}, Text Zones: {zone_count}")

            return True
        except Exception as e:
            print(f"Database connection failed: {e}")
            return False


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Database initialization and seeding")
    parser.add_argument("--init", action="store_true", help="Initialize database (create tables)")
    parser.add_argument("--seed", action="store_true", help="Seed templates from JSON")
    parser.add_argument("--verify", action="store_true", help="Verify database connection")
    parser.add_argument("--drop", action="store_true", help="Drop existing tables before init")
    parser.add_argument("--json", type=str, help="Path to templates JSON file")

    args = parser.parse_args()

    if args.verify:
        verify_connection()
    elif args.init:
        init_database(drop_existing=args.drop)
    elif args.seed:
        json_path = Path(args.json) if args.json else None
        seed_templates(json_path)
    else:
        # Default: verify, init, and seed
        print("=== Database Setup ===\n")
        print("1. Verifying connection...")
        if verify_connection():
            print("\n2. Initializing database...")
            init_database()
            print("\n3. Seeding templates...")
            seed_templates()
