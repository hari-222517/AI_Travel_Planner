from database import engine
from sqlalchemy import inspect, text

def check_structure():
    inspector = inspect(engine)
    columns = [c['name'] for c in inspector.get_columns('trips')]
    print(f"Columns in 'trips' table: {columns}")
    
    if 'travel_tips' not in columns:
        print("Missing 'travel_tips'. Attempting to add...")
        with engine.connect() as conn:
            conn.execute(text('ALTER TABLE trips ADD COLUMN travel_tips TEXT'))
            conn.commit()
        print("Successfully added 'travel_tips' column.")
    else:
        print("'travel_tips' column already exists.")

if __name__ == "__main__":
    check_structure()
