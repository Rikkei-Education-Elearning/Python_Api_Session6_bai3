from typing import Optional
from fastapi import FastAPI, status
from pydantic import BaseModel, Field, field_validator

rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

room_bookings = [
    {
        "id": 1,
        "room_id": 1,
        "class_name": "Python Basic",
        "student_count": 25,
        "date": "2026-07-01",
        "slot": "MORNING"
    }
]

app = FastAPI()


class post_room(BaseModel):
    id: int
    code: str
    name: str = Field(min_length=1)
    capacity: int = Field(gt=0)
    status: str

    @field_validator("name", "code")
    @classmethod
    def validate_whiteness(cls, value: str):
        stripped = value.strip()
        if not stripped:
            raise ValueError("Field cannot be empty or whitespace")
        return stripped

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str):
        allowed_status = ["AVAILABLE", "IN_USE", "MAINTENANCE"]

        if value not in allowed_status:
            raise ValueError("Invalid room status")

        return value


class put_room_response(BaseModel):
    code: str
    name: str
    capacity: int = Field(gt=0)
    status: str

    @field_validator("status")
    @classmethod
    def validate_status(cls, value: str):
        allowed_status = ["AVAILABLE", "IN_USE", "MAINTENANCE"]

        if value not in allowed_status:
            raise ValueError("Invalid room status")

        return value


class post_room_booking(BaseModel):
    room_id: int
    class_name: str
    student_count: int = Field(gt=0)
    date: str
    slot: str

    @field_validator("class_name")
    @classmethod
    def validate_class_name(cls, value: str):
        stripped = value.strip()

        if not stripped:
            raise ValueError("Class name cannot be empty")

        return stripped

    @field_validator("slot")
    @classmethod
    def validate_slot(cls, value: str):
        allowed_slot = ["MORNING", "AFTERNOON", "EVENING"]

        if value not in allowed_slot:
            raise ValueError("Invalid slot")

        return value


@app.post("/rooms", tags=["post room"], status_code=status.HTTP_201_CREATED)
def add_room(room: post_room):

    for item in rooms:
        if item["code"] == room.code:
            return {
                "message": "Code already exists"
            }

    new_room = {
        "id": room.id,
        "code": room.code,
        "name": room.name,
        "capacity": room.capacity,
        "status": room.status
    }

    rooms.append(new_room)

    return {
        "message": "Room added successfully",
        "room": new_room
    }


@app.get("/rooms", tags=["get full room"])
def get_rooms(
        keyword: Optional[str] = None,
        status_filter: Optional[str] = None,
        min_capacity: Optional[int] = None):

    result = rooms

    if keyword:
        keyword = keyword.lower()

        result = [
            room for room in result
            if keyword in room["code"].lower()
            or keyword in room["name"].lower()
        ]

    if status_filter:
        result = [
            room for room in result
            if room["status"] == status_filter
        ]

    if min_capacity is not None:
        result = [
            room for room in result
            if room["capacity"] >= min_capacity
        ]

    return result


@app.get("/rooms/{room_id}", tags=["get room by id"], status_code=status.HTTP_200_OK)
def get_room_by_id(room_id: int):

    for room in rooms:
        if room["id"] == room_id:
            return room

    return {
        "message": "Room not found"
    }


@app.put("/rooms/{room_id}", tags=["update room by id"], status_code=status.HTTP_202_ACCEPTED)
def update_room(room_id: int, room_info: put_room_response):

    for item in rooms:
        if item["code"] == room_info.code and item["id"] != room_id:
            return {
                "message": "Code already exists"
            }

    for index, room in enumerate(rooms):
        if room["id"] == room_id:

            rooms[index].update({
                "code": room_info.code,
                "name": room_info.name,
                "capacity": room_info.capacity,
                "status": room_info.status
            })

            return {
                "message": "Room updated successfully",
                "room": rooms[index]
            }

    return {
        "message": "Room not found"
    }


@app.delete("/rooms/{room_id}", tags=["delete room by id"], status_code=status.HTTP_200_OK)
def delete_room(room_id: int):

    for room in rooms:
        if room["id"] == room_id:

            rooms.remove(room)

            return {
                "message": "Room deleted successfully",
                "room": room
            }

    return {
        "message": "Room not found"
    }


@app.post("/room-bookings", tags=["post room booking"], status_code=status.HTTP_201_CREATED)
def create_room_booking(booking: post_room_booking):

    room = None

    for item in rooms:
        if item["id"] == booking.room_id:
            room = item
            break

    if room is None:
        return {
            "message": "Room not found"
        }

    if room["status"] != "AVAILABLE":
        return {
            "message": "Room is not available"
        }

    if booking.student_count > room["capacity"]:
        return {
            "message": "Student count exceeds room capacity"
        }

    for item in room_bookings:
        if (
            item["room_id"] == booking.room_id
            and item["date"] == booking.date
            and item["slot"] == booking.slot
        ):
            return {
                "message": "Room already booked for this date and slot"
            }

    new_booking = {
        "id": len(room_bookings) + 1,
        "room_id": booking.room_id,
        "class_name": booking.class_name,
        "student_count": booking.student_count,
        "date": booking.date,
        "slot": booking.slot
    }

    room_bookings.append(new_booking)

    return {
        "message": "Room booking created successfully",
        "booking": new_booking
    }


@app.get("/room-bookings", tags=["get full room booking"])
def get_room_bookings():
    return room_bookings