from flask import Blueprint
from sqlalchemy.exc import IntegrityError

from .extensions import db
from .models import Team

TEAM_SLUG = "enkor"
TEAM_NAME = "Enkor"
TEAM_MEMBERS = ("Samuel Klimko", "Peter Bors")

team_bp = Blueprint("team", __name__)


def seed_team() -> None:
    team = db.session.get(Team, TEAM_SLUG)
    if team is None:
        db.session.add(Team(slug=TEAM_SLUG, name=TEAM_NAME, members=list(TEAM_MEMBERS)))
        try:
            db.session.commit()
            return
        except IntegrityError:
            # A second app process may already have inserted the team.
            db.session.rollback()
            team = db.session.get(Team, TEAM_SLUG)
            if team is None:
                raise

    if all(member in team.members for member in TEAM_MEMBERS):
        return

    team = db.session.get_one(
        Team, TEAM_SLUG, populate_existing=True, with_for_update=True
    )
    missing_members = [member for member in TEAM_MEMBERS if member not in team.members]
    team.members = [*team.members, *missing_members]
    db.session.commit()


@team_bp.get("/team")
def get_team():
    team = db.get_or_404(Team, TEAM_SLUG)
    return {"name": team.name, "members": team.members}
