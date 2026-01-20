"""
Database initialization and seeding script.
Creates tables and populates meme templates from templates_merged.json.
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


def seed_template_merged(template_data: dict) -> MemeTemplate:
    """Create a MemeTemplate from templates_merged.json format."""
    # Build image path from slug
    slug = template_data["slug"]

    # Try to find the actual image file
    images_dir = backend_dir.parent / "data" / "imgflip_memes" / "images"
    image_path = None
    for ext in ['.jpg', '.png', '.gif']:
        potential_path = images_dir / f"{slug}{ext}"
        if potential_path.exists():
            image_path = f"images/{slug}{ext}"
            break

    if not image_path:
        image_path = f"images/{slug}.jpg"  # Default

    template = MemeTemplate(
        name=template_data["name"],
        slug=slug,
        description=template_data.get("ai_context", ""),  # Use ai_context as description
        external_id=template_data.get("id"),
        image_path=image_path,
        width=template_data.get("width", 800),
        height=template_data.get("height", 600),
        box_count=template_data.get("box_count", 2),
        category=template_data.get("category"),
        template_type=template_data.get("category", "classic"),  # Use category as template_type
        tags=[],  # Not in merged format
        crypto_tags=template_data.get("crypto_tags", []),
        sentiment=template_data.get("sentiment", []),
        emotions=template_data.get("emotions", []),
        humor_type=template_data.get("humor_type"),
        ai_context=template_data.get("ai_context"),
        usage_pattern=template_data.get("usage_pattern"),
        best_for=template_data.get("best_for", []),
        example_texts=template_data.get("examples", []),  # Imgflip examples
        crypto_examples=template_data.get("crypto_examples", []),
        is_active=True,
    )
    return template


def seed_text_zones_merged(template: MemeTemplate, zones_data: list[dict]) -> list[TextZone]:
    """Create TextZones from templates_merged.json format."""
    zones = []
    for i, zone_data in enumerate(zones_data):
        # templates_merged.json has simpler zone format: {"zone": "top", "description": "..."}
        zone_name = zone_data.get("zone") or zone_data.get("zone_name", f"zone_{i}")

        zone = TextZone(
            template=template,
            zone_name=zone_name,
            zone_order=i,
            description=zone_data.get("description"),
            # Default positions - will be refined later
            x=0.5,
            y=0.1 + (i * 0.4),  # Stack vertically
            width=0.9,
            height=0.25,
            is_relative=True,
            font_size=32,
            font_color="#FFFFFF",
            stroke_color="#000000",
            stroke_width=2,
            align_horizontal="center",
            align_vertical="center",
            uppercase=True,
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
        # Default to templates_merged.json
        json_path = backend_dir.parent / "data" / "imgflip_memes" / "templates_merged.json"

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
            template = seed_template_merged(template_data)
            db.session.add(template)
            db.session.flush()  # Get template ID

            # Add text zones
            zones_data = template_data.get("text_zones", [])
            zones = seed_text_zones_merged(template, zones_data)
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
