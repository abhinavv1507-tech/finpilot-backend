import firebase_admin
from firebase_admin import credentials, firestore
from config import CREDENTIALS_PATH

# Initialize Firebase Admin SDK
if not firebase_admin._apps:
    cred = credentials.Certificate(CREDENTIALS_PATH)
    firebase_admin.initialize_app(cred)

# Export the Firestore client
db = firestore.client()