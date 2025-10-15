# Import necessary libraries
import cv2  # OpenCV for camera and image processing
import time
import numpy as np
import HandTrackingModule as htm  # Custom module for hand tracking
import math
from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume  # For system volume control

# Initialize webcam
cap = cv2.VideoCapture(0)  # 0 for default camera
wCam, hCam = 640, 480  # Width and height of the camera frame
cap.set(3, wCam)  # Set width
cap.set(4, hCam)  # Set height

# For FPS calculation
pTime = 0

# Initialize hand detector with detection confidence of 0.77
detector = htm.handDetector(detectionCon=0.77)

# Initialize system volume control
devices = AudioUtilities.GetSpeakers()
interface = devices.Activate(
    IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
volume = cast(interface, POINTER(IAudioEndpointVolume))

# Get volume range (typically -65.25 to 0.0 for 0-100% volume)
volRange = volume.GetVolumeRange()
minVol = volRange[0]  # Minimum volume (usually -65.25)
maxVol = volRange[1]  # Maximum volume (usually 0.0)

# Initialize volume variables
vol = volPer = 0  # Current volume and percentage
volBar = 350  # Initial position of volume bar (pixels from left)

# Main loop for video capture and processing
while True:
    # Read frame from camera
    success, img = cap.read()
    
    # Find hands in the frame
    img = detector.findHands(img)
    
    # Get hand landmarks (21 points) if hand is detected
    lmList = detector.findPosition(img, draw=False)
    
    # If hand landmarks are detected
    if len(lmList) != 0:
        # Get coordinates of thumb and index finger tips
        x1, y1 = lmList[4][1], lmList[4][2]
        x2, y2 = lmList[8][1], lmList[8][2]
        
        # Calculate the midpoint of the line between the two points
        cx, cy = (x1+x2)//2, (y1+y2)//2
        
        # Draw circles at the two points and a line between them

        cv2.circle(img, (x1, y1), 10, (255, 0, 255), cv2.FILLED)
        cv2.circle(img, (x2, y2), 10, (255, 0, 255), cv2.FILLED)
        cv2.line(img, (x1, y1), (x2, y2), (255, 0, 255), 2)
        cv2.circle(img, (cx, cy), 8, (255, 0, 255), cv2.FILLED)

        length = math.hypot(x2-x1, y2-y1)
        # print(length)


        # Hand Range 25 - 250
        # Vol Range -65 - 0
        vol = np.interp(length, [25, 250], [minVol, maxVol])
        volBar = np.interp(length, [25, 250], [350, 150])
        volPer = np.interp(length, [25, 250], [0, 100])
        print(int(volPer))


        volume.SetMasterVolumeLevel(vol, None)

        if length < 30:
            cv2.circle(img, (cx, cy), 8, (0, 255, 0), cv2.FILLED)

    cv2.rectangle(img, (50, 150), (75, 350), (0,255,0), 2)
    cv2.rectangle(img, (50, int(volBar)), (75, 350), (0, 255, 0), cv2.FILLED)
    cv2.putText(img, f'{int(volPer)} %', (44, 390), cv2.FONT_HERSHEY_COMPLEX, 0.6, (200, 0, 0), 2)

    cTime = time.time()
    fps = 1 / (cTime - pTime)
    pTime = cTime

    cv2.putText(img, f'FPS : {int(fps)}', (35, 50), cv2.FONT_HERSHEY_COMPLEX, 0.7, (255, 0, 0), 2)

    cv2.imshow("Image", img)
    cv2.waitKey(1)