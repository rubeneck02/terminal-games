from random import choice, randint, uniform
from retrogamelib import Game, ShapeEntity, RectangleEntity

# Game constants
ASTEROID_SPAWN_INTERVAL = 20
BULLET_SPEED = 1
ASTEROID_X_SPEEDS = [0.8, 1, 1.5]
ASTEROID_Y_SPEED_RANGE = (0, 0.1)
PLAYER_SHOOT_COOLDOWN = 33
PLAYER_AMMO = 2
ASTEROID_COLORS = ["red", "green", "brown"]
BIG_ASTEROID_SPLIT_SPEED = 0.6

ROCKET = r"""
   __
   \ \_____
###[==_____>
   /_/   
"""

ASTEROID1 = r"""
/\
\/
"""

ASTEROID2 = r"""
 /\
<XX>
 \/
"""

BULLET = r"o"

class RocketGame(Game):
    """A space shooter game where the player controls a rocket and shoots asteroids."""
    
    def __init__(self) -> None:
      """Initialize the rocket game with player and score."""
      super().__init__()
      player = Player(1, self.height // 2, 12, 4, "blue", ROCKET)
      score = Score(self.width - 10, 1, 8, 1, "green", "Score: ")
      self._asteroid_timer = 0
      self.entities = [player, score]

   def update(self) -> None:
      """Update game logic including asteroid spawning and game over detection."""
      self._asteroid_timer += 1
      
      if self._asteroid_timer >= ASTEROID_SPAWN_INTERVAL:
         asteroids = [
               BigAsteroid(self.width - 4, randint(0, self.height - 5), 4, 3, 
                        choice(ASTEROID_COLORS), ASTEROID2),
               SmallAsteroid(self.width - 2, randint(0, self.height - 3), 2, 2, 
                           choice(ASTEROID_COLORS), ASTEROID1)
         ]
         asteroid = choice(asteroids)
         self.entities.append(asteroid)
         self._asteroid_timer = 0
         
      if not self.get_entities_of_type(Player):
         score_entities = self.get_entities_of_type(Score)
         if score_entities:
               print(f"You scored {score_entities[0].counter} points!")
         self.inp = "q"


class Player(ShapeEntity):
   """Player-controlled rocket that can move and shoot."""
   
   def __init__(self, x, y, width, height, color, shape) -> None:
      """Initialize the player with shooting capabilities."""
      super().__init__(x, y, width, height, color, shape)
      self.shoot_timer = 0
      self.ammo = PLAYER_AMMO


   def update(self, game, inp) -> None:
      """Update player movement, shooting, and collision detection."""
      self.shoot_timer += 1
      
      # Handle movement
      if inp.name == "KEY_DOWN" and self.y + self.height + 1 < game.height:
         self.y += 1
      if inp.name == "KEY_UP" and self.y >= 0:
         self.y -= 1
         
      # Handle shooting
      if inp.name == "KEY_ENTER":
         if self.ammo > 0:
               self.ammo -= 1
               bullet = Bullet(self.x + self.width, int(self.y + self.height / 2 + 1), 
                              1, 1, "red", BULLET)
               game.entities.append(bullet)
         if self.shoot_timer >= PLAYER_SHOOT_COOLDOWN:
               self.shoot_timer = 0
               self.ammo = PLAYER_AMMO

      # Check for asteroid collisions
      asteroids = (game.get_entities_of_type(SmallAsteroid) + 
                  game.get_entities_of_type(BigAsteroid))
      for asteroid in asteroids:
         if self.collides_with(asteroid):
               game.entities.remove(self)
               break

class Bullet(RectangleEntity):
   """Bullet shot by the player to destroy asteroids."""
   
   def __init__(self, x, y, width, height, color, character) -> None:
      """Initialize a bullet with position and appearance."""
      super().__init__(x, y, width, height, color, character)

   def update(self, game, inp) -> None:
      """Update bullet movement and remove when off-screen."""
      if self.x > game.width:
         game.entities.remove(self)
      else:
         self.x += BULLET_SPEED


class SmallAsteroid(ShapeEntity):
   """Small asteroid that moves across the screen."""
   
   DIRECTIONS = ["n", "s"]
   
   def __init__(self, x, y, width, height, color, shape, 
               direction = None, y_speed = None, x_speed = None) -> None:
      """Initialize a small asteroid with random movement."""
      super().__init__(x, y, width, height, color, shape)
      self._direction = direction or choice(self.DIRECTIONS)
      self._x_speed = x_speed or choice(ASTEROID_X_SPEEDS)
      self._y_speed = y_speed or uniform(*ASTEROID_Y_SPEED_RANGE)

   def update(self, game, inp) -> None:
      """Update asteroid movement and handle collisions with bullets."""
      # Move based on direction
      if self._direction == "n":
         self.y -= self._y_speed
      elif self._direction == "s":
         self.y += self._y_speed
      
      self.x -= self._x_speed

      # Remove if off-screen
      if self.y < 0 or self.x < 0 or self.y > game.height:
         game.entities.remove(self)
         return

      # Check for bullet collisions
      for bullet in game.get_entities_of_type(Bullet):
         if self.collides_with(bullet):
               score_entities = game.get_entities_of_type(Score)
               if score_entities:
                  score_entities[0].counter += 1
               game.entities.remove(self)
               game.entities.remove(bullet)
               return


class BigAsteroid(ShapeEntity):
   """Large asteroid that splits into smaller asteroids when destroyed."""
   
   def __init__(self, x, y, width, height, color, shape, 
               y_speed = None, x_speed = None) -> None:
      """Initialize a big asteroid with random movement."""
      super().__init__(x, y, width, height, color, shape)
      self._direction = choice(SmallAsteroid.DIRECTIONS)
      self._x_speed = x_speed or choice(ASTEROID_X_SPEEDS)
      self._y_speed = y_speed or uniform(*ASTEROID_Y_SPEED_RANGE)

   def update(self, game, inp) -> None:
      """Update asteroid movement and handle collisions with bullets."""
      # Move based on direction
      if self._direction == "n":
         self.y -= self._y_speed
      elif self._direction == "s":
         self.y += self._y_speed
      
      self.x -= self._x_speed

      # Remove if off-screen
      if self.y < 0 or self.x < 0 or self.y > game.height:
         game.entities.remove(self)
         return

      # Check for bullet collisions
      for bullet in game.get_entities_of_type(Bullet):
         if self.collides_with(bullet):
               score_entities = game.get_entities_of_type(Score)
               if score_entities:
                  score_entities[0].counter += 1
               
               # Split into two small asteroids
               game.entities.append(SmallAsteroid(self.x, self.y, 2, 2, "red", ASTEROID1, 
                                                "n", BIG_ASTEROID_SPLIT_SPEED))
               game.entities.append(SmallAsteroid(self.x, self.y, 2, 2, "red", ASTEROID1, 
                                                "s", BIG_ASTEROID_SPLIT_SPEED))
               
               game.entities.remove(self)
               game.entities.remove(bullet)


class Score(ShapeEntity):
   """Score display that shows the current points."""
   
   def __init__(self, x, y, width, height, color, shape) -> None:
      """Initialize score display with starting value."""
      super().__init__(x, y, width, height, color, shape)
      self.counter = 0
      self._score_prefix = shape
   
   def update(self, game, inp) -> None:
      """Update the displayed score."""
      self._shape = f"{self._score_prefix}{self.counter}"


if __name__ == "__main__":
   """Run the rocket game."""
   game = RocketGame()
   game.run()