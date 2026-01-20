"""
Update templates_merged.json with filled fields from database.
"""

import sys
import json
from pathlib import Path

backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from dotenv import load_dotenv
load_dotenv(backend_dir / ".env")

from app import create_app, db
from app.models import MemeTemplate


def update_json_from_db():
    """Update JSON file with category and usage_pattern from database."""
    json_path = backend_dir.parent / "data" / "imgflip_memes" / "templates_merged.json"

    # Load JSON
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    app = create_app()

    with app.app_context():
        updated_count = 0

        for template_data in data["templates"]:
            slug = template_data["slug"]
            db_template = MemeTemplate.query.filter_by(slug=slug).first()

            if db_template:
                changed = False

                # Update category if missing in JSON but exists in DB
                if not template_data.get("category") and db_template.category:
                    template_data["category"] = db_template.category
                    changed = True

                # Update usage_pattern if missing in JSON but exists in DB
                if not template_data.get("usage_pattern") and db_template.usage_pattern:
                    template_data["usage_pattern"] = db_template.usage_pattern
                    changed = True

                if changed:
                    updated_count += 1
                    print(f"Updated: {slug}")
                    print(f"  category: {template_data.get('category')}")
                    print(f"  usage_pattern: {template_data.get('usage_pattern')}")
                    print()

    # Save updated JSON
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"{'='*50}")
    print(f"Updated {updated_count} templates in JSON file")
    print(f"Saved to: {json_path}")


if __name__ == "__main__":
    update_json_from_db()
