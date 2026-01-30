import cv2
import mediapipe as mp
import pygame
import time
import random
import math


# ================= INIT =================
pygame.init()
pygame.mixer.init()

#SOUND_LOVE = pygame.mixer.Sound("sounds/hidup-jokowi.mp3")

sawit_img = cv2.imread("assets/sawit.png", cv2.IMREAD_UNCHANGED)
sawit_img = cv2.resize(sawit_img, (120, 120))

icon_particles = []

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)

cap = cv2.VideoCapture(0)

last_time = 0

# ================= ICON PARTICLES =================
def spawn_icons(x, y):
    for _ in range(12):  # makin gede makin rame
        angle = random.uniform(0, 2 * math.pi)   # arah 360°
        speed = random.uniform(2, 6)     
        vx = math.cos(angle + time.time()) * speed
        vy = math.sin(angle + time.time()) * speed         # kecepatan acak

        icon_particles.append({
            "x": x,
            "y": y,
            "vx": math.cos(angle) * speed,
            "vy": math.sin(angle) * speed,
            "life": random.randint(30, 50)
        })

    for _ in range(18):
        icon_particles.append({
            "x": x + random.randint(-15, 15),
            "y": y + random.randint(-15, 15),
            "vx": random.uniform(-2.5, 2.5),
            "vy": random.uniform(-6, -2),
            "life": random.randint(25, 40)
        })

def overlay_icon(frame, img, x, y):
    h, w = img.shape[:2]

    if x < 0 or y < 0 or x + w > frame.shape[1] or y + h > frame.shape[0]:
        return

    alpha = img[:, :, 3] / 255.0
    for c in range(3):
        frame[y:y+h, x:x+w, c] = (
            alpha * img[:, :, c] +
            (1 - alpha) * frame[y:y+h, x:x+w, c]
        )

def draw_icons(frame):
    for p in icon_particles[:]:
        p["x"] += p["vx"]
        p["y"] += p["vy"]
        p["life"] -= 1

        overlay_icon(frame, sawit_img, int(p["x"]), int(p["y"]))

        if p["life"] <= 0:
            icon_particles.remove(p)

# ================= GESTURE UTILS =================
def fingers_state(hand):
    tips = [8, 12, 16, 20]
    pip = [6, 10, 14, 18]
    return [hand.landmark[t].y < hand.landmark[p].y for t, p in zip(tips, pip)]

def is_palm_open(hand):
    return all(fingers_state(hand))

def is_fist(hand):
    return not any(fingers_state(hand))

# ================= MAIN LOOP =================
while True:
    ret, frame = cap.read()
    if not ret:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    h, w, _ = frame.shape
    text = ""
    text_sawit = ""

    if result.multi_hand_landmarks:
        hand = result.multi_hand_landmarks[0]
        fingers = fingers_state(hand)
        now = time.time()

        # 👉 TELUNJUK
        if fingers == [True, False, False, False]:
            text = "Woyyy"

        # ✌️ DUA JARI
        elif fingers == [True, True, False, False]:
            text = "Raisollll"

        # 🤟 TIGA JARI
        elif fingers == [True, True, True, False]:
            text = "Kamu"

        # ✋ TELAPAK (SAWIT MODE)
        elif is_palm_open(hand):
            text_sawit= "Sawit Mode"
            if now - last_time > 0.15:
                cx = int(hand.landmark[0].x * w)
                cy = int(hand.landmark[0].y * h)

                spawn_icons(cx, cy)
                last_time = now

        # ✊ KEPALAN
        elif is_fist(hand):
            text = "STOP"
            icon_particles.clear()

        if text:
            cv2.putText(
                frame,
                text,
                (40, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                2,
                ( 255, 0, 255),
                5
            )
        if text_sawit:
            cv2.putText(
                frame,
                text_sawit,
                (40, 90),
                cv2.FONT_HERSHEY_SIMPLEX,
                2,
                (0, 255, 0),
                5
            )
        
    draw_icons(frame)

    cv2.imshow("Gesture Full Mode 🔥", frame)
    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()
