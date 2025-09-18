import cv2
import mediapipe as mp
import pyautogui
import time

# Inisialisasi MediaPipe Hands
mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=1, min_detection_confidence=0.7)
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(0)

last_action_time = 0
cooldown = 0.5  # delay 0.5 detik biar tidak spam tombol

def count_fingers(hand_landmarks, img_w, img_h):
    """
    Hitung jumlah jari yang terangkat.
    """
    finger_tips = [4, 8, 12, 16, 20]  # Thumb, Index, Middle, Ring, Pinky
    finger_open = []

    # Ambil posisi semua landmark
    landmarks = []
    for id, lm in enumerate(hand_landmarks.landmark):
        landmarks.append((int(lm.x * img_w), int(lm.y * img_h)))

    # Ibu jari (cek sumbu x karena arah horizontal)
    if landmarks[finger_tips[0]][0] < landmarks[finger_tips[0] - 1][0]:
        finger_open.append(1)
    else:
        finger_open.append(0)

    # 4 jari lain (cek sumbu y karena arah vertikal)
    for tip in finger_tips[1:]:
        if landmarks[tip][1] < landmarks[tip - 2][1]:
            finger_open.append(1)
        else:
            finger_open.append(0)

    return sum(finger_open)

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)  # Mirror
    h, w, c = img.shape

    imgRGB = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    results = hands.process(imgRGB)

    if results.multi_hand_landmarks:
        for handLms in results.multi_hand_landmarks:
            mp_draw.draw_landmarks(img, handLms, mp_hands.HAND_CONNECTIONS)

            # Hitung jari
            fingers = count_fingers(handLms, w, h)

            # Cooldown biar gak spam
            if time.time() - last_action_time > cooldown:
                if fingers == 5:
                    pyautogui.press("up")
                    cv2.putText(img, "JUMP", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,0), 3)
                    last_action_time = time.time()
                elif fingers == 1:
                    pyautogui.press("down")
                    cv2.putText(img, "SLIDE", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,255,255), 3)
                    last_action_time = time.time()
                elif fingers == 2:
                    pyautogui.press("right")
                    cv2.putText(img, "RIGHT", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255,0,0), 3)
                    last_action_time = time.time()
                elif fingers == 3:
                    pyautogui.press("left")
                    cv2.putText(img, "LEFT", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (0,0,255), 3)
                    last_action_time = time.time()
                elif fingers == 0:
                    cv2.putText(img, "NEUTRAL", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (200,200,200), 3)

    cv2.imshow("Subway Surfers Gesture Control", img)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
