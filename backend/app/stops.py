import re
from hashlib import sha256
from hmac import compare_digest
from urllib.parse import urlsplit

from flask import Blueprint, abort, current_app, jsonify, request
from sqlalchemy import select

from .extensions import db
from .models import Stop

stops_bp = Blueprint("stops", __name__)

BOOLEAN_FIELDS = ("wheelchair_accessible", "has_shelter", "has_ticket_machine")
INPUT_FIELDS = frozenset(("name", "image_url", *BOOLEAN_FIELDS))
INVALID_URI_CHARACTER = re.compile(r"[^A-Za-z0-9._~:/?#\[\]@!$&'()*+,;=%-]|%(?![0-9A-Fa-f]{2})")
MAX_STOP_ID = 2**31 - 1


@stops_bp.before_request
def require_stop_admin():
    if request.method not in {"POST", "PUT", "DELETE"}:
        return None

    authorization = request.authorization
    if authorization is not None and authorization.type == "bearer" and authorization.token:
        supplied_digest = sha256(authorization.token.encode()).hexdigest().encode("ascii")
        expected_digest = current_app.config["STOP_ADMIN_TOKEN_SHA256"].lower().encode()
        if compare_digest(supplied_digest, expected_digest):
            return None

    return (
        {"error": "Missing or invalid administrator API key"},
        401,
        {"WWW-Authenticate": "Bearer"},
    )


def serialize_stop(stop: Stop) -> dict[str, int | str | bool | None]:
    image_url = stop.image_url
    if image_url is not None and image_url.startswith("/stop-images/"):
        origin = current_app.config["PUBLIC_WEB_ORIGIN"].rstrip("/")
        image_url = origin + image_url

    return {
        "id": stop.id,
        "name": stop.name,
        "image_url": image_url,
        "wheelchair_accessible": stop.wheelchair_accessible,
        "has_shelter": stop.has_shelter,
        "has_ticket_machine": stop.has_ticket_machine,
    }


@stops_bp.errorhandler(400)
@stops_bp.errorhandler(404)
def handle_stop_error(error):
    return {"error": error.description}, error.code


def valid_image_url(value: str) -> bool:
    if len(value) > 255 or INVALID_URI_CHARACTER.search(value):
        return False

    try:
        url = urlsplit(value)
        if url.scheme in {"http", "https", "ftp"}:
            return bool(url.hostname) and (url.port is None or url.port > 0)
        return bool(url.scheme and (url.netloc or url.path))
    except ValueError:
        return False


def read_stop_input() -> dict[str, str | bool | None]:
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        abort(400, description="A JSON object is required.")

    unknown_fields = data.keys() - INPUT_FIELDS
    if unknown_fields:
        abort(400, description=f"Unrecognized fields: {', '.join(sorted(unknown_fields))}.")

    name = data.get("name")
    if not isinstance(name, str) or not name.strip() or len(name) > 255:
        abort(400, description="name must be a non-empty string of at most 255 characters.")

    image_url = data.get("image_url")
    if image_url is not None and (not isinstance(image_url, str) or not valid_image_url(image_url)):
        abort(400, description="image_url must be null or a valid URL of at most 255 characters.")

    fields = {"name": name, "image_url": image_url}
    for field in BOOLEAN_FIELDS:
        value = data.get(field)
        if not isinstance(value, bool):
            abort(400, description=f"{field} must be a boolean.")
        fields[field] = value

    return fields


def get_stop_record(stop_id: str) -> Stop:
    digits = stop_id.lstrip("0")
    if not digits or not stop_id.isascii() or not stop_id.isdecimal():
        abort(400, description="Invalid stop ID.")

    if len(digits) > len(str(MAX_STOP_ID)) or int(digits) > MAX_STOP_ID:
        abort(404, description="Stop not found")
    return db.get_or_404(Stop, int(digits), description="Stop not found")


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


@stops_bp.get("/<stop_id>")
def get_stop(stop_id: str):
    return serialize_stop(get_stop_record(stop_id))


@stops_bp.put("/<stop_id>")
def update_stop(stop_id: str):
    stop = get_stop_record(stop_id)
    for field, value in read_stop_input().items():
        setattr(stop, field, value)
    db.session.commit()
    return serialize_stop(stop)


@stops_bp.delete("/<stop_id>")
def delete_stop(stop_id: str):
    stop = get_stop_record(stop_id)
    db.session.delete(stop)
    db.session.commit()
    return "", 204
