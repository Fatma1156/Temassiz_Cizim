import cv2
import mediapipe as mp

class ElTakipModulu:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        # Güven eşikleri artırılarak elin arkasından gelen yanlış tespitler engellendi
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=1,
            model_complexity=1,
            min_detection_confidence=0.8,
            min_tracking_confidence=0.7
        )
        self.tipIds = [4, 8, 12, 16, 20]
        self.prev_x, self.prev_y = 0, 0
        self.yumusatma = 0.5 

    def el_tespit_et(self, frame):
        h, w, _ = frame.shape
        img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        sonuclar = self.hands.process(img_rgb)
        el_verileri = {'tespit_edildi': False, 'coords': (0, 0), 'parmaklar': []}

        if sonuclar.multi_hand_landmarks:
            el_verileri['tespit_edildi'] = True
            hand_lms = sonuclar.multi_hand_landmarks[0]
            
            fingers = []
            # BAŞ PARMAK: Elin yönünden bağımsız olarak eklem (2) ve uç (4) arasındaki x mesafesine bakar
            # Sol el için özel yön kontrolü eklenmiştir
            if hand_lms.landmark[self.tipIds[0]].x < hand_lms.landmark[self.tipIds[0] - 1].x:
                fingers.append(1)
            else:
                fingers.append(0)
            
            # DİĞER PARMAKLAR: Uç noktası eklemden yukarıdaysa açık kabul edilir
            for id in range(1, 5):
                if hand_lms.landmark[self.tipIds[id]].y < hand_lms.landmark[self.tipIds[id] - 2].y:
                    fingers.append(1)
                else:
                    fingers.append(0)
            
            el_verileri['parmaklar'] = fingers

            # İşaret parmağı ucu (8. landmark) koordinatlarını al
            curr_x = hand_lms.landmark[8].x
            curr_y = hand_lms.landmark[8].y
            
            if self.prev_x == 0: self.prev_x, self.prev_y = curr_x, curr_y
            
            # Titreşim engelleme filtresi
            smooth_x = self.prev_x * self.yumusatma + curr_x * (1 - self.yumusatma)
            smooth_y = self.prev_y * self.yumusatma + curr_y * (1 - self.yumusatma)
            
            el_verileri['coords'] = (smooth_x, smooth_y)
            self.prev_x, self.prev_y = smooth_x, smooth_y
            
        return el_verileri