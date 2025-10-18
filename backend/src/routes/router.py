from fastapi import APIRouter
from pocketbase import PocketBase

# Initialize PocketBase client
POCKETBASEURL = "http://127.0.0.1:8090"
pb = PocketBase(POCKETBASEURL)

# Create router
router = APIRouter()

from routes.recordings.all import *
from routes.recordings.id import *
from routes.recordings.search import *
from routes.recordings.upload import *
from routes.recordings.of_user import *
from routes.users.id import *
from routes.users.login import *
from routes.users.register import *

