"""
Fill missing category and usage_pattern fields in database.
Based on humor_type and ai_context analysis.
"""

import sys
from pathlib import Path

backend_dir = Path(__file__).parent.parent
sys.path.insert(0, str(backend_dir))

from dotenv import load_dotenv
load_dotenv(backend_dir / ".env")

from app import create_app, db
from app.models import MemeTemplate


# Mapping: slug -> (category, usage_pattern)
FILL_DATA = {
    "bernie-i-am-once-again-asking-for-your-support": (
        "reaction",
        "single panel with request/demand text"
    ),
    "left-exit-12-off-ramp": (
        "comparison",
        "car = person/entity, straight road = sensible choice, exit = impulsive/preferred choice"
    ),
    "uno-draw-25-cards": (
        "comparison",
        "card text = action to avoid, person holding cards = refusing to do the action"
    ),
    "yall-got-any-more-of-that": (
        "reaction",
        "single panel showing desperate need/craving for something"
    ),
    "tuxedo-winnie-the-pooh": (
        "comparison",
        "top = basic/normal version, bottom = fancy/sophisticated version"
    ),
    "i-bet-hes-thinking-about-other-women": (
        "dialogue",
        "woman thought = assumption, man thought = actual random/absurd thought"
    ),
    "theyre-the-same-picture": (
        "comparison",
        "two images = supposedly different things, caption = pointing out they're identical"
    ),
    "this-is-where-id-put-my-trophy-if-i-had-one": (
        "reaction",
        "panel 1 = proudly showing something, panel 2 = revealing it's empty/missing"
    ),
    "hide-the-pain-harold": (
        "reaction",
        "panel 1 = expectation/hope, panel 2 = painful reality with forced smile"
    ),
    "clown-applying-makeup": (
        "progression",
        "each panel = increasingly foolish decision, final = full clown realization"
    ),
    "boardroom-meeting-suggestion": (
        "dialogue",
        "boss asks question, employees give suggestions, honest answer gets person thrown out"
    ),
    "blank-nut-button": (
        "reaction",
        "button label = action, hand slamming = immediate/eager reaction"
    ),
    "im-the-captain-now": (
        "dialogue",
        "person takes control, declares themselves the new leader/owner"
    ),
    "roll-safe-think-about-it": (
        "reaction",
        "top = flawed logic premise, bottom = sarcastic 'smart' conclusion"
    ),
    "leonardo-dicaprio-cheers": (
        "reaction",
        "single panel celebrating/toasting to something with appreciation"
    ),
    "types-of-headaches-meme": (
        "label",
        "diagram labels = headache types, fourth panel = real source of headache"
    ),
    "the-scroll-of-truth": (
        "revelation",
        "scroll text = uncomfortable truth, reaction = rejecting the truth"
    ),
    "grandma-finds-the-internet": (
        "reaction",
        "top = confused/shocked discovery, bottom = naive interpretation"
    ),
    "spongebob-ight-imma-head-out": (
        "reaction",
        "single panel showing leaving/abandoning situation when it gets bad"
    ),
    "the-rock-driving": (
        "dialogue",
        "panel 1 = happy driving, panel 2 = passenger says something, panel 3 = shocked reaction"
    ),
}


def fill_missing_fields():
    """Fill NULL category and usage_pattern fields."""
    app = create_app()

    with app.app_context():
        updated = 0

        for slug, (category, usage_pattern) in FILL_DATA.items():
            template = MemeTemplate.query.filter_by(slug=slug).first()

            if template:
                changed = False

                if not template.category:
                    template.category = category
                    changed = True

                if not template.usage_pattern:
                    template.usage_pattern = usage_pattern
                    changed = True

                if changed:
                    updated += 1
                    print(f"Updated: {template.name}")
                    print(f"  category: {category}")
                    print(f"  usage_pattern: {usage_pattern}")
                    print()
            else:
                print(f"WARNING: Template not found: {slug}")

        db.session.commit()
        print(f"\n{'='*50}")
        print(f"Total updated: {updated}")


def verify_fields():
    """Verify all templates have category and usage_pattern."""
    app = create_app()

    with app.app_context():
        templates = MemeTemplate.query.all()

        null_cat = [t for t in templates if not t.category]
        null_usage = [t for t in templates if not t.usage_pattern]

        print("=== VERIFICATION ===")
        print(f"Total templates: {len(templates)}")
        print(f"Without category: {len(null_cat)}")
        print(f"Without usage_pattern: {len(null_usage)}")

        if null_cat:
            print("\nMissing category:")
            for t in null_cat:
                print(f"  - {t.slug}")

        if null_usage:
            print("\nMissing usage_pattern:")
            for t in null_usage:
                print(f"  - {t.slug}")

        if not null_cat and not null_usage:
            print("\nAll fields are filled!")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--fill", action="store_true", help="Fill missing fields")
    parser.add_argument("--verify", action="store_true", help="Verify fields")

    args = parser.parse_args()

    if args.verify:
        verify_fields()
    elif args.fill:
        fill_missing_fields()
    else:
        fill_missing_fields()
        print()
        verify_fields()
