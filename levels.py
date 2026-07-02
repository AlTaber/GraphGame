import math
import random
from config import *
from obstacles import CircleObstacle, SegmentObstacle

class LevelManager:
    @staticmethod
    def generate_tunnel(func_str, turret_pos, x_dir, x_min, x_max, step, gap, obs_radius, c_obs):
        obstacles = []
        MATH_ENV['x'] = 0
        try: y0 = eval(func_str, {"__builtins__": {}}, MATH_ENV)
        except Exception: return []
        
        path_points = []
        px = 0
        while px <= x_max + 5:
            local_x = px * x_dir
            MATH_ENV['x'] = local_x
            try:
                y = eval(func_str, {"__builtins__": {}}, MATH_ENV)
                global_y = turret_pos[1] + (y - y0)
                global_x = turret_pos[0] + local_x
                path_points.append((global_x, global_y))
            except Exception: pass
            px += 0.5
            
        x = x_min
        while x <= x_max:
            local_x = x * x_dir
            MATH_ENV['x'] = local_x
            try:
                y = eval(func_str, {"__builtins__": {}}, MATH_ENV)
                global_y = turret_pos[1] + (y - y0)
                global_x = turret_pos[0] + local_x
                
                MATH_ENV['x'] = local_x + 0.01 * x_dir
                y_plus = eval(func_str, {"__builtins__": {}}, MATH_ENV)
                dy = y_plus - y
                dx = 0.01 * x_dir
                
                l = math.hypot(dx, dy)
                if l == 0: l = 1
                nx, ny = -dy/l, dx/l
                
                cx1, cy1 = global_x + nx * gap, global_y + ny * gap
                cx2, cy2 = global_x - nx * gap, global_y - ny * gap
                
                def is_valid(cx, cy):
                    if math.hypot(cx - turret_pos[0], cy - turret_pos[1]) < obs_radius + 2.0:
                        return False
                    for p_x, p_y in path_points:
                        if math.hypot(cx - p_x, cy - p_y) < gap - 0.2:
                            return False
                    return True

                if is_valid(cx1, cy1):
                    obstacles.append(CircleObstacle(cx1, cy1, obs_radius, c_obs, False))
                if is_valid(cx2, cy2):
                    obstacles.append(CircleObstacle(cx2, cy2, obs_radius, c_obs, False))
            except Exception: pass
            x += step
        return obstacles

    @staticmethod
    def get_tutorial_level(level_num):
        c_blue = (50, 80, 180)
        cfg = {
            'type': 'tutorial', 'turret_pos': (-25, -10), 'x_dir': 1,
            'max_angle': None, 'string_targets': [], 'targets': []
        }
        
        def place_target(func, x_local_dist):
            MATH_ENV['x'] = 0
            y0 = eval(func, {"__builtins__": {}}, MATH_ENV)
            MATH_ENV['x'] = x_local_dist * cfg['x_dir']
            y_tgt = eval(func, {"__builtins__": {}}, MATH_ENV)
            global_x = cfg['turret_pos'][0] + (x_local_dist * cfg['x_dir'])
            global_y = cfg['turret_pos'][1] + (y_tgt - y0)
            cfg['targets'] = [{'pos': (global_x, global_y), 'radius': 1.5, 'hit': False}]

        if level_num == 1:
            cfg['display_template'] = "A*x"
            cfg['eval_template'] = "({A})*x"
            cfg['params'] = ['A']
            func = "0.5*x"
            place_target(func, 30)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 45, 1.5, 3.5, 1.5, c_blue)
            
        elif level_num == 2:
            cfg['turret_pos'] = (-20, 0)
            cfg['display_template'] = "A*(x + B)^2"
            cfg['eval_template'] = "({A})*(x + ({B}))**2"
            cfg['params'] = ['A', 'B']
            func = "-0.01*(x - 20)**2"
            place_target(func, 35)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 45, 1.5, 4.0, 1.5, c_blue)
            
        elif level_num == 3:
            cfg['turret_pos'] = (-25, 0)
            cfg['display_template'] = "A*sin(B*x)"
            cfg['eval_template'] = "({A})*sin(({B})*x)"
            cfg['params'] = ['A', 'B']
            func = "8*sin(0.2*x)"
            place_target(func, 40)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 4, 45, 1.5, 3.8, 1.5, c_blue)
            
        elif level_num == 4:
            cfg['turret_pos'] = (-20, -10)
            cfg['display_template'] = "A*abs(x + B)"
            cfg['eval_template'] = "({A})*abs(x + ({B}))"
            cfg['params'] = ['A', 'B']
            func = "-1*abs(x - 20)"
            place_target(func, 40) 
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 45, 1.5, 4.5, 1.5, c_blue)
            
        elif level_num == 5:
            cfg['turret_pos'] = (-25, -12)
            cfg['display_template'] = "A*e^(B*x)"
            cfg['eval_template'] = "({A})*e**(({B})*x)"
            cfg['params'] = ['A', 'B']
            func = "0.5*e**(0.1*x)"
            place_target(func, 35)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 40, 1.5, 4.0, 1.5, c_blue)
            
        elif level_num == 6:
            cfg['turret_pos'] = (-25, 0)
            cfg['display_template'] = "A*(x + B)^3"
            cfg['eval_template'] = "({A})*(x + ({B}))**3"
            cfg['params'] = ['A', 'B']
            func = "0.001*(x - 20)**3"
            place_target(func, 40)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 45, 1.5, 4.0, 1.5, c_blue)
            
        elif level_num == 7:
            cfg['turret_pos'] = (-25, -10)
            cfg['display_template'] = "A*sqrt(x + B)"
            cfg['eval_template'] = "({A})*sqrt(x + ({B}))"
            cfg['params'] = ['A', 'B']
            func = "4*sqrt(x)"
            place_target(func, 40)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 2, 45, 1.5, 3.5, 1.5, c_blue)

        elif level_num == 8:
            cfg['turret_pos'] = (-25, -5)
            cfg['display_template'] = "A*x + B*sin(C*x)"
            cfg['eval_template'] = "({A})*x + ({B})*sin(({C})*x)"
            cfg['params'] = ['A', 'B', 'C']
            func = "0.2*x + 3*sin(0.3*x)"
            place_target(func, 45)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 4, 45, 1.5, 4.2, 1.5, c_blue)

        elif level_num == 9:
            cfg['turret_pos'] = (-25, -10)
            cfg['display_template'] = "A*abs(x + B) + C*x"
            cfg['eval_template'] = "({A})*abs(x + ({B})) + ({C})*x"
            cfg['params'] = ['A', 'B', 'C']
            func = "-0.5*abs(x - 20) + 0.3*x"
            place_target(func, 45)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 5, 45, 1.5, 4.2, 1.5, c_blue)

        elif level_num == 10:
            cfg['turret_pos'] = (-25, 0)
            cfg['display_template'] = "A*sin(B*x)*e^(C*x)"
            cfg['eval_template'] = "({A})*sin(({B})*x)*e**(({C})*x)"
            cfg['params'] = ['A', 'B', 'C']
            func = "3*sin(0.25*x)*e**(0.03*x)" 
            place_target(func, 45)
            cfg['obstacles'] = LevelManager.generate_tunnel(func, cfg['turret_pos'], cfg['x_dir'], 4, 45, 1.5, 4.5, 1.5, c_blue)
            
        return cfg

    @staticmethod
    def get_standard_level(level_num):
        c_black = (40, 40, 40) 
        c_blue = (50, 80, 180)
        
        cfg = {
            'type': 'standard', 'turret_pos': (-20, -10), 'x_dir': 1,
            'max_angle': None, 'targets': [], 'string_targets': [], 'obstacles': []
        }
        
        if level_num == 1:
            cfg['targets'] = [{'pos': (15, 8), 'radius': 1.0, 'hit': False}]
            
        elif level_num == 2:
            cfg['turret_pos'] = (-28, 14)
            cfg['targets'] = [
                {'pos': (10, 10), 'radius': 1.0, 'hit': False},
                {'pos': (25, -2), 'radius': 1.0, 'hit': False},
                {'pos': (15, -12), 'radius': 1.0, 'hit': False},
                {'pos': (-10, -5), 'radius': 1.0, 'hit': False},
                {'pos': (0, 5), 'radius': 1.0, 'hit': False}
            ]
            
        elif level_num == 3:
            cfg['turret_pos'] = (-25, -5)
            cfg['targets'] = [{'pos': (22, 10), 'radius': 1.0, 'hit': False}]
            cfg['obstacles'] = [
                CircleObstacle(-5, 0, 4, c_black, True),
                CircleObstacle(10, -8, 3.5, c_blue, False),
                SegmentObstacle(-15, 12, 0, 12, 2.0, c_black, True),
                SegmentObstacle(8, 2, 8, 15, 1.5, c_blue, False)
            ]
            
        elif level_num == 4:
            cfg['turret_pos'] = (25, -5) 
            cfg['x_dir'] = -1 
            cfg['max_angle'] = 45.0 
            cfg['string_targets'] = [{'p1': (-25, -10), 'p2': (-25, 10), 'hit': False}]
            cfg['obstacles'] = [
                CircleObstacle(10, -5, 4.0, c_blue, False),   
                CircleObstacle(15, 8, 3.5, c_blue, False),
                CircleObstacle(-5, 2, 4.5, c_blue, False),
                CircleObstacle(0, -10, 4.0, c_blue, False),
                CircleObstacle(-15, -6, 4.0, c_blue, False),
                CircleObstacle(-10, 12, 4.5, c_blue, False),
                CircleObstacle(5, 5, 3.5, c_blue, False)
            ]
            
        elif level_num == 5:
            cfg['turret_pos'] = (-25, -10)
            cfg['string_targets'] = [
                {'p1': (-10, -12), 'p2': (-10, -6), 'hit': False},
                {'p1': (15, 6), 'p2': (15, 12), 'hit': False}
            ]
            cfg['obstacles'] = [
                CircleObstacle(-15, 2, 6.0, c_blue, False),
                SegmentObstacle(-25, -5, -10, -5, 2.0, c_blue, False),
                CircleObstacle(0, -12, 6.0, c_blue, False),
                CircleObstacle(15, -4, 6.0, c_blue, False),
                SegmentObstacle(-5, 10, 20, 10, 2.0, c_blue, False),
                CircleObstacle(-10, -8.8, 1.5, c_black, True),
                CircleObstacle(5, 7.6, 1.5, c_black, True)
            ]
            
        elif level_num == 6:
            cfg['turret_pos'] = (-28, -15)
            cfg['string_targets'] = [
                {'p1': (-18, -17), 'p2': (-18, -11), 'hit': False}, 
                {'p1': (-8, -4), 'p2': (-8, 2), 'hit': False},      
                {'p1': (-3, -3), 'p2': (-3, 3), 'hit': False},      
                {'p1': (7, 4), 'p2': (7, 10), 'hit': False},        
                {'p1': (17, 12), 'p2': (17, 18), 'hit': False}      
            ]
            cfg['obstacles'] = [
                CircleObstacle(-20, -2, 6.0, c_blue, False),  
                CircleObstacle(-5, -12, 5.0, c_blue, False),  
                CircleObstacle(5, 15, 6.0, c_blue, False),    
                CircleObstacle(18, 2, 6.0, c_blue, False),    
                SegmentObstacle(-30, -9, -15, -9, 2.0, c_blue, False), 
                SegmentObstacle(-10, 5, 5, 5, 2.0, c_blue, False),     
                SegmentObstacle(12, 8, 25, 8, 2.0, c_blue, False),     
                CircleObstacle(-13, -7.5, 1.5, c_black, True),
                CircleObstacle(2, 1.1, 1.5, c_black, True),
                CircleObstacle(12, 13.9, 1.5, c_black, True)
            ]
        return cfg

    @staticmethod
    def get_random_level(seed_str, targets_cnt, strings_cnt, black_obs, blue_obs, gen_path):
        if seed_str.strip(): random.seed(seed_str)
        else: random.seed()

        c_black = (40, 40, 40)
        c_blue = (50, 80, 180)
        
        turret_pos = (-25, random.uniform(-8, 8))
        x_dir = 1
        
        cfg = {
            'type': 'random', 'turret_pos': turret_pos, 'x_dir': x_dir,
            'max_angle': None, 'targets': [], 'string_targets': [], 'obstacles': []
        }
        
        if targets_cnt == 0 and strings_cnt == 0:
            targets_cnt = 1
        
        total_goals = targets_cnt + strings_cnt
        if total_goals <= 2: num_paths = 1
        elif total_goals <= 4: num_paths = 2
        else: num_paths = 3

        obstacles = []
        if black_obs or blue_obs:
            obs_count = 160 if gen_path else random.randint(10, 15)
            for _ in range(obs_count):
                cx = random.uniform(-20, MAP_W - 2)
                cy = random.uniform(-MAP_H + 2, MAP_H - 2)
                
                is_black = False
                if black_obs and blue_obs: is_black = random.choice([True, False])
                elif black_obs: is_black = True
                
                color = c_black if is_black else c_blue
                
                if not is_black and not gen_path:
                    too_close_to_blue = False
                    for existing_obs in obstacles:
                        if not existing_obs.destructible:
                            if isinstance(existing_obs, CircleObstacle):
                                if math.hypot(cx - existing_obs.cx, cy - existing_obs.cy) < 6.0: 
                                    too_close_to_blue = True; break
                            elif isinstance(existing_obs, SegmentObstacle):
                                if math.hypot(cx - existing_obs.x1, cy - existing_obs.y1) < 6.0:
                                    too_close_to_blue = True; break
                    if too_close_to_blue: continue

                if random.random() < 0.7:
                    r = random.uniform(1.5, 4.0) if gen_path else random.uniform(1.0, 2.0)
                    if math.hypot(cx - turret_pos[0], cy - turret_pos[1]) < r + 2.0:
                        continue
                    obstacles.append(CircleObstacle(cx, cy, r, color, is_black))
                else:
                    length = random.uniform(3.0, 8.0) if gen_path else random.uniform(2.0, 5.0)
                    angle = random.uniform(0, 2 * math.pi)
                    x2 = cx + math.cos(angle) * length
                    y2 = cy + math.sin(angle) * length
                    thickness = random.uniform(1.5, 3.0) if gen_path else random.uniform(1.0, 1.5)
                    
                    dist_to_turret = math.hypot((cx+x2)/2 - turret_pos[0], (cy+y2)/2 - turret_pos[1])
                    if dist_to_turret < length/2 + thickness + 2.0:
                        continue
                    obstacles.append(SegmentObstacle(cx, cy, x2, y2, thickness, color, is_black))
                
        goals_to_place = ['T'] * targets_cnt + ['S'] * strings_cnt
        random.shuffle(goals_to_place)
        placed_goals_data = []

        def dist_point_to_segment(px, py, sx, sy1, sy2):
            dx = abs(px - sx)
            if sy1 <= py <= sy2: dy = 0
            elif py < sy1: dy = sy1 - py
            else: dy = py - sy2
            return math.hypot(dx, dy)
            
        def dist_seg_to_seg(sx1, sy1_a, sy2_a, sx2, sy1_b, sy2_b):
            dx = abs(sx1 - sx2)
            if sy2_a < sy1_b: dy = sy1_b - sy2_a
            elif sy2_b < sy1_a: dy = sy1_a - sy2_b
            else: dy = 0 
            return math.hypot(dx, dy)

        def check_goal_spacing(new_goal):
            for g in placed_goals_data:
                if new_goal['type'] == 'circle' and g['type'] == 'circle':
                    if math.hypot(new_goal['x'] - g['x'], new_goal['y'] - g['y']) < 3.0: return False
                elif new_goal['type'] == 'circle' and g['type'] == 'string':
                    if dist_point_to_segment(new_goal['x'], new_goal['y'], g['x'], g['y1'], g['y2']) < 2.5: return False
                elif new_goal['type'] == 'string' and g['type'] == 'circle':
                    if dist_point_to_segment(g['x'], g['y'], new_goal['x'], new_goal['y1'], new_goal['y2']) < 2.5: return False
                elif new_goal['type'] == 'string' and g['type'] == 'string':
                    if dist_seg_to_seg(new_goal['x'], new_goal['y1'], new_goal['y2'], g['x'], g['y1'], g['y2']) < 2.0: return False
            return True

        leftover_goals = []

        if gen_path:
            funcs = [
                ("A*x", lambda x, A: A*x, [random.uniform(-0.4, 0.4)]),
                ("A*x**2", lambda x, A: A*x**2, [random.uniform(-0.015, 0.015)]),
                ("A*sin(B*x)", lambda x, A, B: A*math.sin(B*x), [random.uniform(3, 6), random.uniform(0.15, 0.3)]),
                ("A*abs(x - B)", lambda x, A, B: A*abs(x - B), [random.uniform(-0.4, 0.4), random.uniform(10, 20)]),
                ("A*sqrt(abs(x))", lambda x, A: A*math.sqrt(abs(x)), [random.choice([-1, 1]) * random.uniform(2, 4)]),
            ]
            
            all_path_points = []
            paths = []
            
            for _ in range(num_paths):
                f_str, f_lambda, params = random.choice(funcs)
                path_pts = []
                for px in range(0, 55, 1): 
                    try:
                        local_y = f_lambda(px, *params)
                        y0 = f_lambda(0, *params)
                        global_x = turret_pos[0] + px
                        global_y = turret_pos[1] + (local_y - y0)
                        
                        if global_x > MAP_W - 2 or global_y > MAP_H - 2 or global_y < -MAP_H + 2:
                            path_pts.append((global_x, global_y))
                            break
                        path_pts.append((global_x, global_y))
                    except Exception: pass
                if len(path_pts) > 5:
                    paths.append(path_pts)
                    all_path_points.extend(path_pts)
            
            surviving_obs = []
            for obs in obstacles:
                too_close = False
                for px, py in all_path_points:
                    if isinstance(obs, CircleObstacle):
                        if math.hypot(obs.cx - px, obs.cy - py) < obs.r + 2.8: 
                            too_close = True; break
                    elif isinstance(obs, SegmentObstacle):
                        l2 = (obs.x2 - obs.x1)**2 + (obs.y2 - obs.y1)**2
                        if l2 == 0: dist = math.hypot(px - obs.x1, py - obs.y1)
                        else:
                            t = max(0, min(1, ((px - obs.x1)*(obs.x2 - obs.x1) + (py - obs.y1)*(obs.y2 - obs.y1)) / l2))
                            proj_x, proj_y = obs.x1 + t*(obs.x2 - obs.x1), obs.y1 + t*(obs.y2 - obs.y1)
                            dist = math.hypot(px - proj_x, py - proj_y)
                        if dist < (obs.thickness / 2) + 2.8:
                            too_close = True; break
                if not too_close:
                    surviving_obs.append(obs)
            obstacles = surviving_obs
            
            if paths:
                chunks = [[] for _ in paths]
                for i, goal in enumerate(goals_to_place):
                    chunks[i % len(paths)].append(goal)
                
                for path_idx, chunk in enumerate(chunks):
                    pts = paths[path_idx]
                    k = len(chunk)
                    if k == 0: continue
                    
                    valid_pts = [p for p in pts if -11 <= p[1] <= 12 and -10 <= p[0] <= MAP_W - 3]
                    
                    if len(valid_pts) < k:
                        leftover_goals.extend(chunk)
                        continue
                        
                    for i, goal in enumerate(chunk):
                        target_idx = len(valid_pts) * (i + 1) // k - 1
                        placed = False
                        
                        for offset in range(len(valid_pts)):
                            idx = target_idx - offset
                            if idx < 0: break
                            pt = valid_pts[idx]
                                
                            if goal == 'T':
                                cand = {'type': 'circle', 'x': pt[0], 'y': pt[1], 'r': 1.0}
                            else:
                                sy1 = max(-12, min(pt[1] - random.uniform(3, 5), 13))
                                sy2 = max(-12, min(pt[1] + random.uniform(3, 5), 13))
                                cand = {'type': 'string', 'x': pt[0], 'y1': sy1, 'y2': sy2}
                                
                            if check_goal_spacing(cand):
                                placed_goals_data.append(cand)
                                if goal == 'T':
                                    cfg['targets'].append({'pos': pt, 'radius': 1.0, 'hit': False})
                                else:
                                    cfg['string_targets'].append({'p1': (pt[0], sy1), 'p2': (pt[0], sy2), 'hit': False})
                                placed = True
                                break
                        
                        if not placed:
                            leftover_goals.append(goal)
            else:
                leftover_goals = goals_to_place
        else:
            leftover_goals = goals_to_place

        def check_string_obs_overlap(sx, sy1, sy2, obs):
            pts = [(sx, sy1), (sx, (sy1+sy2)/2), (sx, sy2)]
            for px, py in pts:
                if isinstance(obs, CircleObstacle):
                    if math.hypot(obs.cx - px, obs.cy - py) < obs.r + 0.8: return True
                elif isinstance(obs, SegmentObstacle):
                    l2 = (obs.x2 - obs.x1)**2 + (obs.y2 - obs.y1)**2
                    if l2 == 0: dist = math.hypot(px - obs.x1, py - obs.y1)
                    else:
                        t = max(0, min(1, ((px - obs.x1)*(obs.x2 - obs.x1) + (py - obs.y1)*(obs.y2 - obs.y1)) / l2))
                        proj_x, proj_y = obs.x1 + t*(obs.x2 - obs.x1), obs.y1 + t*(obs.y2 - obs.y1)
                        dist = math.hypot(px - proj_x, py - proj_y)
                    if dist < (obs.thickness / 2) + 0.8: return True
            return False

        for goal in leftover_goals:
            for _ in range(150):
                tx = random.uniform(-10, MAP_W - 3)
                ty = random.uniform(-12, 13) 
                
                if goal == 'T':
                    cand = {'type': 'circle', 'x': tx, 'y': ty, 'r': 1.0}
                else:
                    sy1 = max(-12, min(ty - random.uniform(3, 5), 13))
                    sy2 = max(-12, min(ty + random.uniform(3, 5), 13))
                    cand = {'type': 'string', 'x': tx, 'y1': sy1, 'y2': sy2}
                    
                if not check_goal_spacing(cand):
                    continue
                    
                overlap = False
                for obs in obstacles:
                    if goal == 'T':
                        if isinstance(obs, CircleObstacle):
                            if math.hypot(obs.cx - tx, obs.cy - ty) < obs.r + 1.2:
                                overlap = True; break
                        elif isinstance(obs, SegmentObstacle):
                            l2 = (obs.x2 - obs.x1)**2 + (obs.y2 - obs.y1)**2
                            if l2 == 0: dist = math.hypot(tx - obs.x1, ty - obs.y1)
                            else:
                                t = max(0, min(1, ((tx - obs.x1)*(obs.x2 - obs.x1) + (ty - obs.y1)*(obs.y2 - obs.y1)) / l2))
                                proj_x, proj_y = obs.x1 + t*(obs.x2 - obs.x1), obs.y1 + t*(obs.y2 - obs.y1)
                                dist = math.hypot(tx - proj_x, ty - proj_y)
                            if dist < (obs.thickness / 2) + 1.2:
                                overlap = True; break
                    else: 
                        if check_string_obs_overlap(tx, sy1, sy2, obs):
                            overlap = True; break
                            
                if not overlap:
                    placed_goals_data.append(cand)
                    if goal == 'T':
                        cfg['targets'].append({'pos': (tx, ty), 'radius': 1.0, 'hit': False})
                    else:
                        cfg['string_targets'].append({'p1': (tx, sy1), 'p2': (tx, sy2), 'hit': False})
                    break

        cfg['obstacles'] = obstacles
        random.seed()
        return cfg