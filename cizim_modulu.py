import cv2

class CizimModulu:
    def cizim_yap(self, canvas, strokes):
        for stroke in strokes:
            points = stroke['points']
            color = stroke['color']
            thickness = stroke['thickness']
            if len(points) > 1:
                for i in range(1, len(points)):
                    if points[i-1] is None or points[i] is None: continue
                    cv2.line(canvas, points[i-1], points[i], color, thickness, cv2.LINE_AA)