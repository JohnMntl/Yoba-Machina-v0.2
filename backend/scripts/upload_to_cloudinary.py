"""
Upload meme template images to Cloudinary and update database URLs.
"""

import sys
import os
from pathlib import Path

# Add backend to path
backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from dotenv import load_dotenv
load_dotenv(backend_dir / ".env")

import cloudinary
import cloudinary.uploader
from app import create_app, db
from app.models import MemeTemplate


def configure_cloudinary():
    """Configure Cloudinary with credentials from .env"""
    cloudinary.config(
        cloud_name=os.getenv("CLOUDINARY_CLOUD_NAME"),
        api_key=os.getenv("CLOUDINARY_API_KEY"),
        api_secret=os.getenv("CLOUDINARY_API_SECRET"),
        secure=True
    )
    print(f"Cloudinary configured: {os.getenv('CLOUDINARY_CLOUD_NAME')}")


def upload_image(image_path: Path, public_id: str) -> dict:
    """Upload a single image to Cloudinary."""
    result = cloudinary.uploader.upload(
        str(image_path),
        public_id=public_id,
        folder="yobamachina/memes",
        overwrite=True,
        resource_type="image"
    )
    return result


def upload_all_templates():
    """Upload all template images to Cloudinary and update database."""
    configure_cloudinary()

    app = create_app()
    images_dir = backend_dir.parent / "data" / "imgflip_memes" / "images"

    with app.app_context():
        templates = MemeTemplate.query.all()
        total = len(templates)
        success_count = 0
        error_count = 0

        print(f"\nUploading {total} template images to Cloudinary...\n")

        for i, template in enumerate(templates, 1):
            # Find the actual image file
            image_path = None
            for ext in ['.jpg', '.png', '.gif', '.jpeg']:
                potential_path = images_dir / f"{template.slug}{ext}"
                if potential_path.exists():
                    image_path = potential_path
                    break

            if not image_path:
                print(f"  [{i}/{total}] {template.slug} - ERROR: Image not found")
                error_count += 1
                continue

            try:
                # Upload to Cloudinary
                result = upload_image(image_path, template.slug)

                # Update database with Cloudinary URL
                template.image_url = result["secure_url"]
                db.session.commit()

                print(f"  [{i}/{total}] {template.slug} - OK ({result['secure_url'][:50]}...)")
                success_count += 1

            except Exception as e:
                print(f"  [{i}/{total}] {template.slug} - ERROR: {e}")
                error_count += 1

        print(f"\n{'='*50}")
        print(f"Upload complete!")
        print(f"  Success: {success_count}")
        print(f"  Errors: {error_count}")
        print(f"  Total: {total}")


def verify_uploads():
    """Verify that all templates have Cloudinary URLs."""
    app = create_app()

    with app.app_context():
        templates = MemeTemplate.query.all()

        with_url = [t for t in templates if t.image_url]
        without_url = [t for t in templates if not t.image_url]

        print(f"\nVerification:")
        print(f"  Templates with Cloudinary URL: {len(with_url)}")
        print(f"  Templates without URL: {len(without_url)}")

        if without_url:
            print(f"\nMissing URLs:")
            for t in without_url:
                print(f"  - {t.slug}")

        if with_url:
            print(f"\nSample URLs:")
            for t in with_url[:3]:
                print(f"  - {t.slug}: {t.image_url}")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Upload images to Cloudinary")
    parser.add_argument("--upload", action="store_true", help="Upload all images")
    parser.add_argument("--verify", action="store_true", help="Verify uploads")

    args = parser.parse_args()

    if args.verify:
        verify_uploads()
    elif args.upload:
        upload_all_templates()
    else:
        # Default: upload all
        upload_all_templates()
