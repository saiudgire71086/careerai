import os
import sys

# Insert the backend directory path at the top of sys.path
sys.path.insert(0, os.path.dirname(__file__))

try:
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

    # Import the Flask application object
    from app import app as application


except Exception as e:
    import traceback
    with open(os.path.join(os.path.dirname(__file__), 'passenger_error.log'), 'w') as f:
        f.write(traceback.format_exc())
    # Re-raise so Passenger still knows it failed
    raise e

