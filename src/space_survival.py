from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *
import math
import random
import time

# === Constants ===
WIN_WIDTH = 1000
WIN_HEIGHT = 800
MAX_LIVES = 10
BASE_SPEED = 2
WARP_SPEED = 5
ENEMY_SPAWN_RATE = 0.005
BULLET_SPEED = 10
MAX_BULLETS = 50
SHIELD_COST = 5
SHIELD_DURATION = 240  # Frames of invulnerability
FONT = GLUT_BITMAP_HELVETICA_18
LARGE_FONT = GLUT_BITMAP_HELVETICA_18

# === Game State ===
class GameState:
    def __init__(self):
        self.reset()
        self.stars = []
        self.planets = []
        self.generate_space_objects()
        # Pre-create quadric objects for reuse
        self.quadric = gluNewQuadric()

    def reset(self):
        self.camera_mode = "third_person"
        self.player_pos = [0, 0, 0]
        self.lives = 5
        self.score = 0
        self.game_active = True
        
        # Lists
        self.enemies = []
        self.bullets = []
        self.alien_bullets = []
        self.powerups = []
        
        # Difficulty & Stats
        self.difficulty_level = 1
        self.last_shot_time = 0
        self.shoot_cooldown = 0.2
        
        # Player Mechanics
        self.bank_angle = 0.0
        self.roll_angle = 0.0
        self.is_rolling = False
        self.shield_active = 0  # Frame countdown when active
        self.frame_count = 0
        self.cheat_mode = False  # Auto-pilot cheat mode
        self.auto_fire_cooldown = 0  # Cooldown for auto-fire
        self.energy_points = 0
        self.shield_cost = SHIELD_COST
    
    def get_difficulty_level(self):
        return (self.score // 500) + 1

    def generate_space_objects(self):
        # Starfield
        self.stars = [[random.uniform(-2000, 2000), 
                       random.uniform(-1500, 1500), 
                       random.uniform(-3000, 1000)] for _ in range(2000)]
        
        # Planets/Asteroids with z-axis movement
        self.planets = [{
            'x': random.uniform(-2000, 2000),
            'y': random.uniform(-1500, 1500),
            'z': random.uniform(-3500, -300),
            'size': random.uniform(30, 100),
            'color': (random.uniform(0.3, 1), random.uniform(0.3, 1), random.uniform(0.3, 1)),
            'rot_x': random.random(),
            'rot_y': random.random(),
            'z_speed': random.uniform(1.5, 4.0)  # Speed towards player
        } for _ in range(20)]

game_state = GameState()

# ==========================================
#           DRAWING FUNCTIONS
# ==========================================

def draw_space_background():
    """Optimized starfield and space objects rendering"""
    # Stars
    glPointSize(1)
    glBegin(GL_POINTS)
    
    parallax_factor = 0.3
    px = game_state.player_pos[0] * parallax_factor
    py = game_state.player_pos[1] * parallax_factor
    
    for star in game_state.stars:
        star_x = star[0] - px
        star_y = star[1] - py
        star_z = star[2]
        
        glColor3f(1, 1, 1)
        glVertex3f(star_x, star_y, star_z)
    glEnd()

    # Sun
    glPushMatrix()
    sun_x = -800 - (game_state.player_pos[0] * 0.1)
    sun_y = 500 - (game_state.player_pos[1] * 0.1)
    glTranslatef(sun_x, sun_y, -1500)
    glColor3f(1, 0.8, 0.2)
    gluSphere(game_state.quadric, 100, 20, 20)
    glPopMatrix()

    # Planets
    for planet in game_state.planets:
        glPushMatrix()
        px = planet['x'] - (game_state.player_pos[0] * 0.2)
        py = planet['y'] - (game_state.player_pos[1] * 0.2)
        glTranslatef(px, py, planet['z'])
        glRotatef(game_state.frame_count, planet['rot_x'], planet['rot_y'], 0)
        glColor3f(*planet['color'])
        gluSphere(game_state.quadric, planet['size'], 10, 10)
        glPopMatrix()

def draw_text(x, y, text, font=FONT, color=(1, 1, 1)):
    """Optimized 2D text rendering"""
    glColor3f(*color)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_WIDTH, 0, WIN_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

def draw_3d_hud():
    """3D floating HUD with life cubes"""
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, WIN_WIDTH, 0, WIN_HEIGHT)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    
    # Draw life cubes
    lives_count = int(game_state.lives)
    for i in range(lives_count):
        glPushMatrix()
        glTranslatef(30 + (i * 30), WIN_HEIGHT - 50, 0)
        glRotatef(game_state.frame_count * 2, 1, 1, 0)
        glScalef(10, 10, 10)
        glColor3f(1, 0, 0)
        glutSolidCube(1.0)
        glPopMatrix()
        
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)
    glPopMatrix()

def draw_alien_ship(ship_type='alien'):
    """Draw alien or boss ship"""
    
    if ship_type == 'boss':
        # BOSS: Large spiked battle station
        glPushMatrix()
        
        # Central core - dark red/black
        glColor3f(0.3, 0.0, 0.0)
        gluSphere(game_state.quadric, 50, 20, 20)
        
        # Inner energy core - glowing red
        glColor3f(1.0, 0.1, 0.1)
        gluSphere(game_state.quadric, 40, 15, 15)
        
        # Armor plates (cubes around the sphere)
        glColor3f(0.2, 0.2, 0.25)
        for angle in [0, 90, 180, 270]:
            glPushMatrix()
            glRotatef(angle, 0, 0, 1)
            glTranslatef(45, 0, 0)
            glScalef(1.5, 3, 3)
            glutSolidCube(10)
            glPopMatrix()
        
        # Top and bottom armor
        for z_pos in [40, -40]:
            glPushMatrix()
            glTranslatef(0, 0, z_pos)
            glScalef(2, 2, 1)
            glutSolidCube(15)
            glPopMatrix()
        
        # Large forward spikes (main weapons)
        glColor3f(0.6, 0.6, 0.7)
        spike_positions = [
            (30, 0, 0, 0, 90, 0),      # Right
            (-30, 0, 0, 0, -90, 0),    # Left
            (0, 30, 0, -90, 0, 0),     # Top
            (0, -30, 0, 90, 0, 0),     # Bottom
        ]
        
        for x, y, z, rot_x, rot_y, rot_z in spike_positions:
            glPushMatrix()
            glTranslatef(x, y, z)
            glRotatef(rot_x, 1, 0, 0)
            glRotatef(rot_y, 0, 1, 0)
            glRotatef(rot_z, 0, 0, 1)
            # Sharp spike (cone)
            gluCylinder(game_state.quadric, 8, 0, 60, 8, 8)
            glPopMatrix()
        
        # Diagonal spikes (medium)
        glColor3f(0.5, 0.5, 0.6)
        diagonal_spikes = [
            (20, 20, 20),
            (20, -20, 20),
            (-20, 20, 20),
            (-20, -20, 20),
            (20, 20, -20),
            (20, -20, -20),
            (-20, 20, -20),
            (-20, -20, -20),
        ]
        
        for x, y, z in diagonal_spikes:
            glPushMatrix()
            glTranslatef(x, y, z)
            # Point spike toward its position
            length = 40
            if x != 0:
                glRotatef(90 if x > 0 else -90, 0, 1, 0)
            if y != 0:
                glRotatef(-90 if y > 0 else 90, 1, 0, 0)
            gluCylinder(game_state.quadric, 5, 0, length, 6, 6)
            glPopMatrix()
        
        # Small detail spikes (short)
        glColor3f(0.4, 0.4, 0.5)
        for angle in range(0, 360, 30):
            glPushMatrix()
            glRotatef(angle, 0, 0, 1)
            glTranslatef(48, 0, 0)
            glRotatef(90, 0, 1, 0)
            gluCylinder(game_state.quadric, 3, 0, 20, 6, 6)
            glPopMatrix()
        
        # Rotating weapon rings
        glPushMatrix()
        glRotatef(game_state.frame_count * 0.5, 0, 0, 1)
        glColor3f(0.8, 0.0, 0.0)
        for radius in [55, 65]:
            for angle in range(0, 360, 45):
                glPushMatrix()
                glRotatef(angle, 0, 0, 1)
                glTranslatef(radius, 0, 0)
                glutSolidCube(5)
                glPopMatrix()
        glPopMatrix()
        
        glPopMatrix()
        
    else:
        # REGULAR ALIEN: Cyan ship with wings
        glPushMatrix()
        
        # Main body
        glColor3f(0.0, 1.0, 1.0)
        gluSphere(game_state.quadric, 15, 20, 20)

        # Wings
        glColor3f(0.5, 0.1, 0.5)
        for side in [-1, 1]:
            glPushMatrix()
            glTranslatef(side * 20, -5, 0)
            glScalef(2, 0.2, 0.5)
            glutSolidCube(10)
            glPopMatrix()
            
        glPopMatrix()

def draw_player():
    """Optimized player spaceship rendering"""
    glPushMatrix()
    glTranslatef(*game_state.player_pos)
    
    # Barrel roll rotation
    if game_state.is_rolling:
        glRotatef(game_state.roll_angle, 0, 0, 1)
    
    # Main body (red)
    glColor3f(0.8, 0.1, 0.1)
    glPushMatrix()
    glScalef(1, 0.5, 2)
    gluSphere(game_state.quadric, 15, 20, 20)
    glPopMatrix()

    # Nose (gun) - Blue
    glColor3f(0.2, 0.6, 1.0)
    glPushMatrix()
    glTranslatef(0, 0, 30)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(game_state.quadric, 0.1, 8, 15, 10, 10)
    glPopMatrix()

    # Wings (yellow)
    glColor3f(0.8, 0.8, 0.1)
    for side in [-1, 1]:
        glPushMatrix()
        glTranslatef(side * 20, -5, 0)
        glScalef(2, 0.2, 0.5)
        glutSolidCube(10)
        glPopMatrix()

    # Tail - Blue
    glColor3f(0.2, 0.6, 1.0)
    glPushMatrix()
    glTranslatef(0, 5, -25)
    glRotatef(-90, 1, 0, 0)
    gluCylinder(game_state.quadric, 4, 1, 20, 10, 10)
    glPopMatrix()

    # Afterburner (pulsing engine)
    pulse = 1.0 + 0.3 * math.sin(game_state.frame_count * 0.5)
    glColor3f(1.0, 0.5, 0.0)
        
    glPushMatrix()
    glTranslatef(0, 5, -30)
    glScalef(pulse, pulse, pulse)
    gluSphere(game_state.quadric, 3, 10, 10)
    glPopMatrix()
    
    # Force field shield
    if game_state.is_rolling or game_state.shield_active > 0:
        glColor3f(0.2, 0.2, 1.0)
        gluSphere(game_state.quadric, 25, 15, 15)

    glPopMatrix()

def draw_entities():
    """Batch render all game entities"""
    # Enemies
    for enemy in game_state.enemies:
        glPushMatrix()
        glTranslatef(enemy['x'], enemy['y'], enemy['z'])
        
        if enemy.get('hit_flash', 0) > 0:
            glColor3f(1, 1, 1)
            enemy['hit_flash'] -= 1
        
        if enemy['type'] == 'boss':
            glRotatef(game_state.frame_count, 0, 1, 0)
            draw_alien_ship('boss')
        else:
            glRotatef(180, 0, 1, 0)
            draw_alien_ship('alien')
            
        glPopMatrix()

    # Player bullets
    glColor3f(1, 1, 0)
    for bullet in game_state.bullets:
        glPushMatrix()
        glTranslatef(bullet['x'], bullet['y'], bullet['z'])
        gluSphere(game_state.quadric, 2, 8, 8)
        glPopMatrix()
        
    # Alien bullets
    glColor3f(1, 0, 0)
    for bullet in game_state.alien_bullets:
        glPushMatrix()
        glTranslatef(bullet['x'], bullet['y'], bullet['z'])
        gluSphere(game_state.quadric, 3, 8, 8)
        glPopMatrix()
        
    # Powerups
    glColor3f(0, 1, 0)
    for p in game_state.powerups:
        glPushMatrix()
        glTranslatef(p['x'], p['y'], p['z'])
        glRotatef(game_state.frame_count * 5, 1, 1, 1)
        glutSolidCube(10)
        glPopMatrix()

# ==========================================
#           LOGIC FUNCTIONS
# ==========================================

def fire_bullet():
    """Single bullet firing system"""
    curr_time = time.time()
    if curr_time - game_state.last_shot_time < game_state.shoot_cooldown:
        return
    
    if len(game_state.bullets) < MAX_BULLETS:
        # Single bullet from center
        game_state.bullets.append({
            'x': game_state.player_pos[0],
            'y': game_state.player_pos[1],
            'z': game_state.player_pos[2] - 10,
            'speed': BULLET_SPEED
        })
        game_state.last_shot_time = curr_time

def spawn_enemy():
    """Optimized enemy spawning with difficulty scaling"""
    difficulty = game_state.get_difficulty_level()
    
    # Max enemies scales with difficulty: Level 1=3, Level 2=4, Level 3=5, Level 4+=6-7
    max_enemies = min(7, 2 + difficulty)
    current_enemy_count = len([e for e in game_state.enemies if e['type'] == 'alien'])
    
    if current_enemy_count >= max_enemies:
        return  # Don't spawn more enemies if at limit
    
    difficulty = game_state.get_difficulty_level()
    spawn_chance = ENEMY_SPAWN_RATE * difficulty
    
    if random.random() < spawn_chance:
        # Calculate how many more enemies we can spawn
        num_aliens = random.randint(1, min(max_enemies - current_enemy_count, 1 + difficulty // 3))
        
        for _ in range(num_aliens):
            base_speed = random.uniform(0.8, 1.5)
            difficulty_multiplier = 1 + (difficulty - 1) * 0.1
            bullet_speed_multiplier = 1 + (difficulty - 1) * 0.1
            
            # Varied spawn positions for more dynamic gameplay
            # Spawn from different areas of the screen and various distances
            spawn_pattern = random.choice(['far', 'medium', 'sides', 'corners'])
            
            if spawn_pattern == 'far':
                # Far behind (original spawn)
                spawn_x = random.uniform(-600, 600)
                spawn_y = random.uniform(-350, 350)
                spawn_z = random.uniform(-2500, -2000)
            elif spawn_pattern == 'medium':
                # Medium distance - more immediate threat
                spawn_x = random.uniform(-700, 700)
                spawn_y = random.uniform(-400, 400)
                spawn_z = random.uniform(-1500, -800)
            elif spawn_pattern == 'sides':
                # From left or right sides
                spawn_x = random.choice([-800, -700, 700, 800])
                spawn_y = random.uniform(-400, 400)
                spawn_z = random.uniform(-2000, -1000)
            else:  # corners
                # From corners of the screen
                spawn_x = random.choice([-750, -650, 650, 750])
                spawn_y = random.choice([-350, -300, 300, 350])
                spawn_z = random.uniform(-1800, -1000)
            
            game_state.enemies.append({
                'x': spawn_x,
                'y': spawn_y,
                'z': spawn_z,
                'type': 'alien',
                'hp': 2,
                'speed': base_speed * difficulty_multiplier,
                'bullet_speed': 4 * bullet_speed_multiplier,
                'hit_flash': 0,
                'size': 15,
                'last_shot': 0,
                'bullet_count': 0,
                'stopped': False,
                'aligned': False,  # Track if enemy is aligned with player
                'alignment_speed': 5  # Speed for horizontal/vertical alignment
            })

    # Boss spawn every 2000 points (doesn't count towards 3 enemy limit)
    if game_state.score > 0 and game_state.score % 2000 == 0:
        if not any(e['type'] == 'boss' for e in game_state.enemies):
            boss_difficulty_mult = 1 + (difficulty - 1) * 0.15
            game_state.enemies.append({
                'x': 0, 'y': 0, 'z': -2500,
                'type': 'boss', 'hp': 50,
                'speed': 0.5 * boss_difficulty_mult,
                'bullet_speed': 5 * boss_difficulty_mult,
                'hit_flash': 0, 'size': 45,
                'last_shot': 0, 'bullet_count': 0, 'stopped': False,
                'aligned': True  # Boss is always considered aligned
            })

    # Powerup spawn
    if random.random() < 0.001:
        game_state.powerups.append({
            'x': random.uniform(-400, 400),
            'y': random.uniform(-300, 300),
            'z': -2000
        })

def update_logic():
    """Main game logic update - optimized"""
    game_state.frame_count += 1

    # Decay shield timer if active
    if game_state.shield_active > 0:
        game_state.shield_active -= 1
    
    # Cheat Mode: Auto-pilot logic
    if game_state.cheat_mode and game_state.game_active:
        # Check for dangerous planets nearby and avoid them
        dangerous_planet = None
        min_planet_dist = float('inf')
        
        for planet in game_state.planets:
            dx_p = planet['x'] - game_state.player_pos[0]
            dy_p = planet['y'] - game_state.player_pos[1]
            dz_p = planet['z'] - game_state.player_pos[2]
            planet_dist = math.sqrt(dx_p*dx_p + dy_p*dy_p + dz_p*dz_p)
            
            # Detect planets within danger zone (size + 100 unit buffer)
            if planet_dist < (planet['size'] + 150) and planet_dist < min_planet_dist:
                min_planet_dist = planet_dist
                dangerous_planet = planet
        
        # Find nearest enemy (prioritize those in combat range)
        nearest_enemy = None
        min_dist = float('inf')
        priority_enemy = None
        priority_dist = float('inf')
        
        for e in game_state.enemies:
            dx = e['x'] - game_state.player_pos[0]
            dy = e['y'] - game_state.player_pos[1]
            dz = e['z'] - game_state.player_pos[2]
            dist = math.sqrt(dx*dx + dy*dy + dz*dz)
            
            # Track overall nearest
            if dist < min_dist:
                min_dist = dist
                nearest_enemy = e
            
            # Prioritize enemies in approach/combat range
            if -800 < e['z'] < -100 and dist < priority_dist:
                priority_dist = dist
                priority_enemy = e
        
        # PRIORITY 1: Avoid dangerous planets (safety first)
        if dangerous_planet:
            evade_speed = 15  # Fast evasion
            dx_p = dangerous_planet['x'] - game_state.player_pos[0]
            dy_p = dangerous_planet['y'] - game_state.player_pos[1]
            
            # Move AWAY from planet
            if abs(dx_p) > 10:  # Not directly on top
                if dx_p > 0 and game_state.player_pos[0] > -800:  # Planet is right, move left
                    game_state.player_pos[0] -= evade_speed
                elif dx_p < 0 and game_state.player_pos[0] < 800:  # Planet is left, move right
                    game_state.player_pos[0] += evade_speed
            
            if abs(dy_p) > 10:
                if dy_p > 0 and game_state.player_pos[1] > -500:  # Planet is above, move down
                    game_state.player_pos[1] -= evade_speed
                elif dy_p < 0 and game_state.player_pos[1] < 500:  # Planet is below, move up
                    game_state.player_pos[1] += evade_speed
        
        # PRIORITY 2: Attack enemies (when no immediate planet threat)
        else:
            # Use priority enemy if available, otherwise use nearest
            target_enemy = priority_enemy if priority_enemy else nearest_enemy
            
            # Auto-move and shoot at target
            if target_enemy:
                move_speed = 12
                dx = target_enemy['x'] - game_state.player_pos[0]
                dy = target_enemy['y'] - game_state.player_pos[1]
                dz = target_enemy['z'] - game_state.player_pos[2]
                
                # Calculate alignment status
                is_well_aligned = abs(dx) <= 80 and abs(dy) <= 80  # Good enough to shoot
                
                # Enemy is approaching and in reasonable range
                enemy_in_shooting_range = -800 < target_enemy['z'] < -100
                
                # ALWAYS move towards enemy to maintain tracking
                if abs(dx) > 5:  # Keep moving unless very close
                    if dx > 0 and game_state.player_pos[0] < 800:
                        game_state.player_pos[0] += min(move_speed, abs(dx))
                    elif dx < 0 and game_state.player_pos[0] > -800:
                        game_state.player_pos[0] -= min(move_speed, abs(dx))
                
                if abs(dy) > 5:  # Keep moving unless very close
                    if dy > 0 and game_state.player_pos[1] < 500:
                        game_state.player_pos[1] += min(move_speed, abs(dy))
                    elif dy < 0 and game_state.player_pos[1] > -500:
                        game_state.player_pos[1] -= min(move_speed, abs(dy))
                
                # Shoot when reasonably aligned and enemy is in range
                if is_well_aligned and enemy_in_shooting_range:
                    current_time = time.time()
                    if current_time - game_state.last_shot_time >= game_state.shoot_cooldown:
                        fire_bullet()
    
    # Barrel roll
    if game_state.is_rolling:
        game_state.roll_angle += 20
        if game_state.roll_angle >= 360:
            game_state.roll_angle = 0
            game_state.is_rolling = False
    
    current_game_speed = BASE_SPEED
    
    # Update planets moving along z-axis
    for planet in game_state.planets:
        planet['z'] += planet['z_speed'] * current_game_speed
        
        # Respawn planet behind player if it passes too far forward
        if planet['z'] > 500:
            planet['z'] = random.uniform(-3500, -3000)
            planet['x'] = random.uniform(-2000, 2000)
            planet['y'] = random.uniform(-1500, 1500)
            planet['size'] = random.uniform(30, 100)
            planet['color'] = (random.uniform(0.3, 1), random.uniform(0.3, 1), random.uniform(0.3, 1))
            planet['z_speed'] = random.uniform(1.5, 4.0)
    
    # Update player bullets
    for b in game_state.bullets[:]:
        b['z'] -= b['speed'] * 2
        if b['z'] < -3000:
            game_state.bullets.remove(b)
            continue
        
        # Collision detection
        for e in game_state.enemies[:]:
            dx = b['x'] - e['x']
            dy = b['y'] - e['y']
            dz = b['z'] - e['z']
            dist_sq = dx*dx + dy*dy + dz*dz
            
            if dist_sq < (e['size'] + 5) ** 2:
                e['hp'] -= 1
                e['hit_flash'] = 5
                if b in game_state.bullets:
                    game_state.bullets.remove(b)
                
                if e['hp'] <= 0:
                    game_state.score += 500 if e['type'] == 'boss' else 100
                    game_state.energy_points += 2 if e['type'] == 'boss' else 1
                    if e in game_state.enemies:
                        game_state.enemies.remove(e)
                break

    # Update enemies
    for e in game_state.enemies[:]:
        dx = game_state.player_pos[0] - e['x']
        dy = game_state.player_pos[1] - e['y']
        dz = game_state.player_pos[2] - e['z']
        dist_sq = dx*dx + dy*dy + dz*dz
        dist = math.sqrt(dist_sq)
        
        if e['type'] == 'alien':
            # Z-axis position control (approach)
            if e['z'] < -300:
                e['z'] += e['speed'] * current_game_speed
            elif e['z'] > -200:
                e['z'] -= e['speed'] * current_game_speed * 0.5
            else:
                e['stopped'] = True
            
            # Alignment logic: Move enemy towards player's X/Y position
            alignment_threshold = 50  # How close is "aligned"
            alignment_speed = e.get('alignment_speed', 5)
            
            # Align X position
            if abs(dx) > alignment_threshold:
                if dx > 0:  # Player is to the right
                    e['x'] += alignment_speed
                else:  # Player is to the left
                    e['x'] -= alignment_speed
            
            # Align Y position
            if abs(dy) > alignment_threshold:
                if dy > 0:  # Player is above
                    e['y'] += alignment_speed
                else:  # Player is below
                    e['y'] -= alignment_speed
            
            # Check if aligned with player (within threshold)
            e['aligned'] = (abs(dx) <= alignment_threshold and abs(dy) <= alignment_threshold)
            
            # Shooting logic - only shoot when aligned and in position
            if (e['aligned'] and  # Must be aligned with player
                e['stopped'] and  # Must be in combat zone
                not e['z'] > game_state.player_pos[2] and 
                abs(e['x']) < 800 and abs(e['y']) < 500 and
                -800 < e['z'] < -100 and
                e['bullet_count'] < 2):
                
                current_time = time.time()
                if current_time - e.get('last_shot', 0) > random.uniform(2.0, 4.0):
                    if dist > 0:
                        bullet_spd = e.get('bullet_speed', 4)
                        game_state.alien_bullets.append({
                            'x': e['x'], 'y': e['y'], 'z': e['z'],
                            'dx': (dx / dist) * bullet_spd,
                            'dy': (dy / dist) * bullet_spd,
                            'dz': (dz / dist) * bullet_spd,
                            'damage': 0.5,
                            'owner': e
                        })
                        e['bullet_count'] += 1
                        e['last_shot'] = current_time
            
            # Kamikaze collision
            if not game_state.is_rolling and not game_state.cheat_mode and dist < 40:
                if game_state.shield_active > 0:
                    game_state.shield_active = 0
                else:
                    game_state.lives -= 0.5
                    if game_state.lives <= 0:
                        game_state.game_active = False
                if e in game_state.enemies:
                    game_state.enemies.remove(e)
                continue
        
        elif e['type'] == 'boss':
            # Boss positioning
            if e['z'] < -500:
                e['z'] += e['speed'] * current_game_speed
            elif e['z'] > -400:
                e['z'] -= e['speed'] * current_game_speed * 0.5
            else:
                e['stopped'] = True
            
            # Boss shooting
            if random.random() < 0.05 and e['bullet_count'] < 2:
                bullet_spd = e.get('bullet_speed', 5)
                game_state.alien_bullets.append({
                    'x': e['x'], 'y': e['y'], 'z': e['z'],
                    'dx': dx/50 * (bullet_spd/5),
                    'dy': dy/50 * (bullet_spd/5),
                    'dz': bullet_spd * 2,
                    'damage': 1.0,
                    'owner': e
                })
                e['bullet_count'] += 1
        
        # Remove if passed player
        if e['z'] > 500:
            game_state.enemies.remove(e)

    # Update powerups
    for p in game_state.powerups[:]:
        p['z'] += BASE_SPEED * 2
        dx = game_state.player_pos[0] - p['x']
        dy = game_state.player_pos[1] - p['y']
        dz = game_state.player_pos[2] - p['z']
        dist = math.sqrt(dx*dx + dy*dy + dz*dz)
        
        if dist < 30:
            game_state.lives = min(game_state.lives + 1, MAX_LIVES)
            game_state.energy_points += 2
            game_state.powerups.remove(p)
        elif p['z'] > 200:
            game_state.powerups.remove(p)

    # Update alien bullets
    for b in game_state.alien_bullets[:]:
        if 'dx' in b:
            b['x'] += b['dx']
            b['y'] += b['dy']
            b['z'] += b['dz']
        else:
            b['z'] += 10
            
        if b['z'] > 200:
            if 'owner' in b and b['owner'] in game_state.enemies:
                b['owner']['bullet_count'] = max(0, b['owner']['bullet_count'] - 1)
            game_state.alien_bullets.remove(b)
            continue
        
        # Player hit detection (ignore in cheat mode)
        if not game_state.is_rolling and not game_state.cheat_mode:
            dx = game_state.player_pos[0] - b['x']
            dy = game_state.player_pos[1] - b['y']
            dz = game_state.player_pos[2] - b['z']
            dist = math.sqrt(dx*dx + dy*dy + dz*dz)
            
            if dist < 15:
                if game_state.shield_active > 0:
                    game_state.shield_active = 0
                else:
                    damage = b.get('damage', 0.5)
                    game_state.lives -= damage
                if 'owner' in b and b['owner'] in game_state.enemies:
                    b['owner']['bullet_count'] = max(0, b['owner']['bullet_count'] - 1)
                if b in game_state.alien_bullets:
                    game_state.alien_bullets.remove(b)
                if game_state.lives <= 0:
                    game_state.game_active = False

    # Update planet collisions with player (ignore in cheat mode)
    if not game_state.is_rolling and not game_state.cheat_mode:
        for planet in game_state.planets[:]:
            dx = game_state.player_pos[0] - planet['x']
            dy = game_state.player_pos[1] - planet['y']
            dz = game_state.player_pos[2] - planet['z']
            dist = math.sqrt(dx*dx + dy*dy + dz*dz)
            
            # Collision detected (planet size + player size ~30)
            if dist < (planet['size'] + 30):
                if game_state.shield_active > 0:
                    game_state.shield_active = 0
                else:
                    game_state.lives -= 1.0  # Planet collision deals 1 full damage
                
                # Respawn planet after collision to avoid repeated damage
                planet['z'] = random.uniform(-3500, -3000)
                planet['x'] = random.uniform(-2000, 2000)
                planet['y'] = random.uniform(-1500, 1500)
                planet['size'] = random.uniform(30, 100)
                planet['color'] = (random.uniform(0.3, 1), random.uniform(0.3, 1), random.uniform(0.3, 1))
                planet['z_speed'] = random.uniform(1.5, 4.0)
                
                if game_state.lives <= 0:
                    game_state.game_active = False

# ==========================================
#           INPUT & SETUP
# ==========================================

def setup_camera():
    """Optimized camera setup"""
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    
    fov = 105
    gluPerspective(fov, WIN_WIDTH / WIN_HEIGHT, 1, 4000)
    
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    
    px, py, pz = game_state.player_pos
    
    if game_state.camera_mode == "first_person":
        gluLookAt(px, py + 5, pz + 20,
                  px, py, pz - 100,
                  0, 1, 0)
    else:
        cam_z_offset = 100
        gluLookAt(px, py + 50, pz + cam_z_offset,
                  px, py, pz - 50,
                  0, 1, 0)

def keyboard_listener(key, x, y):
    """Handle keyboard input"""
    if not game_state.game_active and key == b'r':
        game_state.reset()
    elif key == b' ' and not game_state.cheat_mode:  # Manual fire only when not in cheat mode
        fire_bullet()
    elif key == b'v':
        game_state.camera_mode = "first_person" if game_state.camera_mode == "third_person" else "third_person"
    elif key == b'z' or key == b'Z':
        if not game_state.is_rolling:
            game_state.is_rolling = True
    elif key == b's' or key == b'S':
        if game_state.game_active and game_state.shield_active == 0 and game_state.energy_points >= game_state.shield_cost:
            game_state.shield_active = SHIELD_DURATION
            game_state.energy_points -= game_state.shield_cost
    elif key == b'c' or key == b'C':  # Toggle cheat mode
        game_state.cheat_mode = not game_state.cheat_mode
        if game_state.cheat_mode:
            print("[CHEAT MODE ACTIVATED] Auto-pilot engaged!")
        else:
            print("[CHEAT MODE DEACTIVATED] Manual control restored.")

def keyboard_special(key, x, y):
    """Handle special keys (arrows)"""
    # Disable manual controls in cheat mode
    if game_state.cheat_mode:
        glutPostRedisplay()
        return
    
    difficulty = game_state.get_difficulty_level()
    base_move_speed = 15
    move_speed = base_move_speed * (1 + (difficulty - 1) * 0.05)
    
    if key == GLUT_KEY_LEFT and game_state.player_pos[0] > -800:
        game_state.player_pos[0] -= move_speed
    elif key == GLUT_KEY_RIGHT and game_state.player_pos[0] < 800:
        game_state.player_pos[0] += move_speed
    elif key == GLUT_KEY_UP and game_state.player_pos[1] < 500:
        game_state.player_pos[1] += move_speed
    elif key == GLUT_KEY_DOWN and game_state.player_pos[1] > -500:
        game_state.player_pos[1] -= move_speed

    glutPostRedisplay()

def idle():
    """Idle loop for continuous updates"""
    if game_state.game_active:
        spawn_enemy()
        update_logic()
    glutPostRedisplay()

def show_screen():
    """Main render function"""
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    setup_camera()
    
    draw_space_background()
    
    if game_state.game_active:
        draw_entities()
        if game_state.camera_mode == "third_person":
            draw_player()
        
        draw_3d_hud()
        difficulty = game_state.get_difficulty_level()
        cheat_status = " | [CHEAT MODE]" if game_state.cheat_mode else ""
        draw_text(10, WIN_HEIGHT - 30, f"Score: {game_state.score} | Level: {difficulty}{cheat_status}", color=(0,1,1))
        shield_status = "ACTIVE" if game_state.shield_active > 0 else f"Press S ({game_state.shield_cost} energy)"
        draw_text(400, WIN_HEIGHT - 30, f"Energy: {game_state.energy_points} | Shield: {shield_status}", color=(0.6,0.8,1))
        draw_text(10, 30, "Controls: Arrows=Move | Z=Roll | Space=Shoot | C=Cheat", color=(1,1,0))
    else:
        draw_text(WIN_WIDTH // 2 - 100, WIN_HEIGHT // 2, "GAME OVER", font=LARGE_FONT, color=(1, 0, 0))
        draw_text(WIN_WIDTH // 2 - 120, WIN_HEIGHT // 2 - 40, f"Final Score: {game_state.score}", font=LARGE_FONT)
        draw_text(WIN_WIDTH // 2 - 80, WIN_HEIGHT // 2 - 80, "Press R to Restart", font=FONT)

    glutSwapBuffers()

def main():
    """Initialize and start game"""
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(WIN_WIDTH, WIN_HEIGHT)
    glutCreateWindow(b"Space Survival")
    
    glutDisplayFunc(show_screen)
    glutKeyboardFunc(keyboard_listener)
    glutSpecialFunc(keyboard_special)
    glutIdleFunc(idle)
    glutMainLoop()

if __name__ == '__main__':
    main()
