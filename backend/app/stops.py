from flask import Blueprint, abort, jsonify, request
from sqlalchemy import select

from .extensions import db
from .models import Stop

stops_bp = Blueprint("stops", __name__)

BOOLEAN_FIELDS = ("wheelchair_accessible", "has_shelter", "has_ticket_machine")


def serialize_stop(stop: Stop) -> dict[str, int | str | bool | None]:
    return {
        "id": stop.id,
        "name": stop.name,
        "image_url": stop.image_url,
        "wheelchair_accessible": stop.wheelchair_accessible,
        "has_shelter": stop.has_shelter,
        "has_ticket_machine": stop.has_ticket_machine,
    }


@stops_bp.errorhandler(400)
@stops_bp.errorhandler(404)
def handle_stop_error(error):
    return {"message": error.description}, error.code


def read_stop_input() -> dict[str, str | bool | None]:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, description="A JSON object is required.")

    name = data.get("name")
    if not isinstance(name, str) or not name.strip() or len(name) > 255:
        abort(400, description="name must be a non-empty string of at most 255 characters.")

    image_url = data.get("image_url")
    if image_url is not None and (not isinstance(image_url, str) or len(image_url) > 255):
        abort(400, description="image_url must be null or a string of at most 255 characters.")

    fields = {"name": name, "image_url": image_url}
    for field in BOOLEAN_FIELDS:
        value = data.get(field)
        if not isinstance(value, bool):
            abort(400, description=f"{field} must be a boolean.")
        fields[field] = value

    return fields


def get_stop_record(stop_id: int) -> Stop:
    return db.get_or_404(Stop, stop_id, description="Stop not found.")


@stops_bp.get("")
def list_stops():
    stops = db.session.scalars(select(Stop).order_by(Stop.id))
    return jsonify([serialize_stop(stop) for stop in stops])


@stops_bp.post("")
def create_stop():
    stop = Stop(**read_stop_input())
    db.session.add(stop)
    db.session.commit()
    return serialize_stop(stop), 201


@stops_bp.get("/<int:stop_id>")
def get_stop(stop_id: int):
    return serialize_stop(get_stop_record(stop_id))


@stops_bp.put("/<int:stop_id>")
def update_stop(stop_id: int):
    stop = get_stop_record(stop_id)
    for field, value in read_stop_input().items():
        setattr(stop, field, value)
    db.session.commit()
    return serialize_stop(stop)


@stops_bp.delete("/<int:stop_id>")
def delete_stop(stop_id: int):
    stop = get_stop_record(stop_id)
    db.session.delete(stop)
    db.session.commit()
    return "", 204
