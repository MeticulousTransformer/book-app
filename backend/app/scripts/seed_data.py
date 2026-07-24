import argparse

from sqlalchemy import select

from app.core.database import SessionLocal, engine, init_db
from app.models.base import Base
from app.models.book import Book
from app.models.character import Character
from app.models.entry import Entry
from app.models.event import Event
from app.models.main_section import MainSection
from app.models.place import Place
from app.models.subsection import Subsection
from app.models.tag import Tag
from app.models.world import World

SEED_WORLD_NAME = "Aetherfall"


def reset_database() -> None:
    import app.models  # noqa: F401

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def seed_sample_data() -> None:
    init_db()
    with SessionLocal() as db:
        existing_world = db.execute(select(World).where(World.name == SEED_WORLD_NAME)).scalars().first()
        if existing_world is not None:
            print(f"Seed skipped: world '{SEED_WORLD_NAME}' already exists (id={existing_world.id}).")
            print("Use --reset to rebuild the database and re-seed from scratch.")
            return

        world = World(
            name=SEED_WORLD_NAME,
            description=(
                "A storm-ravaged world where archives, signal towers, and fractured maps "
                "shape the fate of every city-state."
            ),
        )

        book = Book(
            world=world,
            title="The Ember Archive",
            summary="A mapmaker and a fallen captain race to recover a lost celestial index.",
            order_index=0,
        )

        act_one = MainSection(
            book=book,
            title="Act I - Ash and Signal",
            summary="Introductions, first clues, and the dangerous call to adventure.",
            order_index=0,
        )
        act_two = MainSection(
            book=book,
            title="Act II - Faultlines",
            summary="Underground pursuit, broken alliances, and widening political risk.",
            order_index=1,
        )

        sub_one = Subsection(
            main_section=act_one,
            title="Arrival at Cinder Port",
            summary="Lyra returns to a city she barely recognizes.",
            order_index=0,
        )
        sub_two = Subsection(
            main_section=act_one,
            title="The First Map",
            summary="A fragmentary chart points to the old observatory.",
            order_index=1,
        )
        sub_three = Subsection(
            main_section=act_two,
            title="Descent into the Glass Tunnels",
            summary="The crew follows a signal under the basalt districts.",
            order_index=0,
        )

        entry_one = Entry(
            subsection=sub_one,
            title="Smoke Over the Harbor",
            content=(
                "Lyra arrives under ashfall and finds Cinder Port locked under emergency bells."
            ),
            order_index=0,
        )
        entry_two = Entry(
            subsection=sub_one,
            title="Meeting the Cartographer",
            content="Captain Roan reveals a damaged map that should not exist.",
            order_index=1,
        )
        entry_three = Entry(
            subsection=sub_two,
            title="Broken Observatory",
            content="Archivist Sen deciphers the observatory vault coordinates.",
            order_index=0,
        )
        entry_four = Entry(
            subsection=sub_three,
            title="Echoes in Glass",
            content="The tunnel walls begin replaying voices from the Star Gate collapse.",
            order_index=0,
        )

        character_lyra = Character(
            world=world,
            name="Lyra Quill",
            summary="A stubborn mapmaker with a talent for reading damaged charts.",
            notes="Main point-of-view character.",
            order_index=0,
        )
        character_roan = Character(
            world=world,
            name="Captain Roan Vale",
            summary="Former harbor captain forced back into service.",
            notes="Ally with unclear motives.",
            order_index=1,
        )
        character_sen = Character(
            world=world,
            name="Archivist Sen Marrow",
            summary="Keeper of the Ember Archive and forbidden route indexes.",
            notes="Knows the old observatory systems.",
            order_index=2,
        )

        place_port = Place(
            world=world,
            name="Cinder Port",
            summary="The largest ash-coast port in Aetherfall.",
            notes="High surveillance and strict signal curfews.",
            order_index=0,
        )
        place_observatory = Place(
            world=world,
            name="Broken Observatory",
            summary="A collapsed star charting station above the harbor cliffs.",
            notes="Vault access requires archive credentials.",
            order_index=1,
        )
        place_tunnels = Place(
            world=world,
            name="Glass Tunnels",
            summary="Subterranean transit channels reinforced with fused crystal.",
            notes="Carries unstable echo-signals after seismic storms.",
            order_index=2,
        )

        event_blackout = Event(
            world=world,
            name="Harbor Blackout",
            summary="All beacon towers around Cinder Port fail for one night.",
            notes="Kicks off the investigation.",
            order_index=0,
        )
        event_collapse = Event(
            world=world,
            name="Fall of the Star Gate",
            summary="Historic structural failure that reshaped coastal politics.",
            notes="Still classified by city officials.",
            order_index=1,
        )

        tag_mystery = Tag(
            world=world,
            name="mystery",
            color="#f59e0b",
            order_index=0,
        )
        tag_politics = Tag(
            world=world,
            name="politics",
            color="#60a5fa",
            order_index=1,
        )

        entry_one.characters.extend([character_lyra, character_roan])
        entry_one.places.append(place_port)
        entry_one.events.append(event_blackout)
        entry_one.tags.append(tag_mystery)

        entry_two.characters.extend([character_lyra, character_roan, character_sen])
        entry_two.places.append(place_port)
        entry_two.tags.extend([tag_mystery, tag_politics])

        entry_three.characters.extend([character_lyra, character_sen])
        entry_three.places.append(place_observatory)
        entry_three.events.append(event_collapse)
        entry_three.tags.append(tag_mystery)

        entry_four.characters.extend([character_lyra, character_roan])
        entry_four.places.append(place_tunnels)
        entry_four.events.append(event_collapse)
        entry_four.tags.append(tag_politics)

        db.add(world)
        db.commit()
        db.refresh(world)

        print("Seed complete.")
        print(f"World: {world.name} (id={world.id})")
        print(f"Book: {book.title} (id={book.id})")
        print("Main sections: 2")
        print("Subsections: 3")
        print("Entries: 4")
        print("Characters: 3")
        print("Places: 3")
        print("Events: 2")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Seed local SQLite database with a starter world and writing data."
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Drop all tables before seeding.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.reset:
        reset_database()
        print("Database reset complete.")
    seed_sample_data()


if __name__ == "__main__":
    main()

