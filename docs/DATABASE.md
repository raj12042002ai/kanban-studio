# Database

SQLite file at `/app/data/app.db`, on the `pm-data` Docker volume so it survives container rebuilds. Schema: [schema.json](schema.json).

## Approach

- Python stdlib `sqlite3`, no ORM.
- On startup, create the `data` directory and both tables if they don't exist (`CREATE TABLE IF NOT EXISTS`).
- `users` holds one row per user. Passwords are not stored: sign in is hardcoded for the MVP.
- `boards` holds one board per user (`user_id` is unique). The whole board is one JSON document in `data`, in the same shape the frontend uses (`columns` in order, each with ordered `cardIds`; `cards` keyed by id).
- On first access for a user, the user row and a default board (5 columns, sample cards) are created.
- Reads return the whole board. Writes replace the whole board after Pydantic validation (every card in exactly one column, every column card id exists in `cards`, 5 columns).
- The AI chat applies its operations to the board in Python, then saves it the same way.

## Why one JSON document

The board is small, always read and written as a unit, and already has this shape in the frontend. Separate column and card tables would add joins and ordering columns with no MVP benefit. Multiple boards per user later would mean dropping the unique constraint on `user_id`.
