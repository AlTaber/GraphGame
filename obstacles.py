import math

class Obstacle:
    def __init__(self, color, destructible):
        self.color = color; self.destructible = destructible; self.holes = []
        
    def add_hole(self, x, y, r=0.5):
        if self.destructible: self.holes.append((x, y, r))
        
    def in_hole(self, x, y):
        for hx, hy, hr in self.holes:
            if (x - hx)**2 + (y - hy)**2 <= hr**2: return True
        return False
        
    def collide(self, x, y): 
        return False

class CircleObstacle(Obstacle):
    def __init__(self, cx, cy, r, color, destructible):
        super().__init__(color, destructible)
        self.cx, self.cy, self.r = cx, cy, r
        
    def collide(self, x, y):
        if (x - self.cx)**2 + (y - self.cy)**2 <= self.r**2: return not self.in_hole(x, y)
        return False

class SegmentObstacle(Obstacle):
    def __init__(self, x1, y1, x2, y2, thickness, color, destructible):
        super().__init__(color, destructible)
        self.x1, self.y1, self.x2, self.y2 = x1, y1, x2, y2; self.thickness = thickness
        
    def collide(self, x, y):
        l2 = (self.x2 - self.x1)**2 + (self.y2 - self.y1)**2
        if l2 == 0: dist = math.hypot(x - self.x1, y - self.y1)
        else:
            t = max(0, min(1, ((x - self.x1)*(self.x2 - self.x1) + (y - self.y1)*(self.y2 - self.y1)) / l2))
            px, py = self.x1 + t*(self.x2 - self.x1), self.y1 + t*(self.y2 - self.y1)
            dist = math.hypot(x - px, y - py)
        if dist <= self.thickness / 2: return not self.in_hole(x, y)
        return False