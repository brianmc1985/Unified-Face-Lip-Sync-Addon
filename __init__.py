# __init__.py

bl_info = {
    "name": "Unified Face & Lip Sync Addon",
    "author": "Bruno",
    "version": (1, 0),
    "blender": (4, 5, 0),
    "description": "Blender addon for face tracking from webcam and Papagayo lip sync, unified in a single panel.",
    "category": "Animation"
}

# Import sub-modules
from . import FaceTrack
from . import LipSync

def register():
    FaceTrack.register()
    LipSync.register()

def unregister():
    LipSync.unregister()
    FaceTrack.unregister()

if __name__ == "__main__":
    register()