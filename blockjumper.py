from time import perf_counter
from random import choice, randint
from retrogamelib import Game, ShapeEntity, RectangleEntity

# Game constants
BLOCK_SPAWN_INTERVAL = 20
BLOCK_SPEED = 1
BLOCK_SPEED_REDUCTION = 0.33
PLAYER_STATE_TIMER_LIMIT = 33
PLAYER_MOVEMENT_SPEED = 2
BLOCK_COLORS = ["green", "yellow", "pink"]
BLOCK_CHARACTERS = ["@", "#", "&"]
BLOCK_SIZE_RANGE = (1, 25)
SCORE_UPDATE_INTERVAL = 1
SCORE_STEP_DIVISOR = 90
SCORE_PROGRESS_THRESHOLD = 50

JUMPER_NORMAL_SHAPE = r"""
 /---\
| o o |
 \---/
"""

JUMPER_JUMP_SHAPE = r"""
 /|||\
| O O |
 \---/
"""

JUMPER_RECOVER_SHAPE = r"""
 /---\
| - - |
 \---/
"""

JUMPER_DEAD_SHAPE = r"""
 /---\
| x x |
 \---/
"""

JUMPER_STATES = { # state_name: (shape, color,)
   'normal': (JUMPER_NORMAL_SHAPE, 'steelblue'),
   'jump': (JUMPER_JUMP_SHAPE, 'steelblue1'),
   'recover': (JUMPER_JUMP_SHAPE, 'steelblue4'),
   'dead': (JUMPER_DEAD_SHAPE, 'firebrick2'),
}

class Blockjumper(Game):
   def __init__(self):
      super().__init__()
      player = Player(self.width/2 ,self.height/2, 7,3, JUMPER_STATES["normal"][1], JUMPER_STATES["normal"][0])
      score = Score(0,self.height, self.width,1, "green", "$")
      self.entities=[player, score]
      self._block_timer = 0

   def update(self) -> None:
      """Update game logic including block spawning and win/lose conditions."""
      self._block_timer += 1
      
      if self._block_timer == BLOCK_SPAWN_INTERVAL:
         color = choice(BLOCK_COLORS)
         char = choice(BLOCK_CHARACTERS)
         
         # Create blocks from different directions
         blocks = [
               Block(randint(0, self.width), 0, 
                     randint(*BLOCK_SIZE_RANGE), randint(*BLOCK_SIZE_RANGE), 
                     color, char, "bottom"),
               Block(randint(0, self.width), self.height, 
                     randint(*BLOCK_SIZE_RANGE), randint(*BLOCK_SIZE_RANGE), 
                     "yellow", char, "top"),
               Block(0, randint(0, self.height), 
                     randint(*BLOCK_SIZE_RANGE), randint(*BLOCK_SIZE_RANGE), 
                     color, char, "right"),
               Block(self.width, randint(0, self.height), 
                     randint(*BLOCK_SIZE_RANGE), randint(*BLOCK_SIZE_RANGE), 
                     color, char, "left")
         ]
         self.entities.append(choice(blocks))
         self._block_timer = 0

      # Check win/lose conditions
      score_entities = self.get_entities_of_type(Score)
      if score_entities:
         score = score_entities[0]
         if score.width < 0:
               print("You have lost")
         elif score.right >= self.width:
               pass  # Continue playing
         if score.progress >= score.max_width:
               print("You won!")
               self.inp = "q"

class Player(ShapeEntity):
   def __init__(self, x, y, width, height, color, shape):
      super().__init__(x, y, width, height, color, shape)
      self._state_timer=0
      self._state="normal"
      self._recovery=False
      self.invincible = False

   def update(self, game, inp) -> None:
      """Update player movement, state management, and collision detection."""
      self._state_timer += 1
      
      # Handle movement
      if inp.name == "KEY_DOWN" and self.y + self.height + 1 < game.height:
         self.y += 1
      if inp.name == "KEY_UP" and self.y >= 0:
         self.y -= 1
      if inp.name == "KEY_LEFT" and self.x > 0:
         self.x -= PLAYER_MOVEMENT_SPEED
      if inp.name == "KEY_RIGHT" and self.x + self.width <= game.width:
         self.x += PLAYER_MOVEMENT_SPEED
         
      # Handle jump
      if inp.name == "KEY_ENTER":
         if (self._shape != JUMPER_STATES["recover"][0] and 
               self.color != JUMPER_STATES["dead"][1]):
               self._state = "jump"
               self._shape = JUMPER_STATES["jump"][0]
               self._state_timer = 0

      # Handle state transitions
      if self._state_timer >= PLAYER_STATE_TIMER_LIMIT:
         self._state_timer = 0
         if self.invincible:
               self.invincible = False
               
         if self._state == "jump":
               self._state = "recover"
               self._shape = JUMPER_STATES["recover"][0]
               self.color = JUMPER_STATES['recover'][1]
               self._recovery = True
         elif self._state == "recover":
               self._shape = JUMPER_STATES["recover"][0]
               self.color = JUMPER_STATES['recover'][1]
               self._state = "normal"
         else:
               self._recovery = False
               self._shape = JUMPER_STATES["normal"][0]
               self.color = JUMPER_STATES["normal"][1]
               self._state = "normal"

      # Handle block collisions
      for block in game.get_entities_of_type(Block):
         if (self.collides_with(block) and 
               (self._state == "normal" or self._state == "recover")):
               self._shape = JUMPER_STATES["dead"][0]
               self.color = JUMPER_STATES["dead"][1]
               self._state_timer = 0
               
               score_entities = game.get_entities_of_type(Score)
               if score_entities and not self.invincible:
                  score_entities[0].progress = score_entities[0].progress / 2
                  self.invincible = True

class Block(RectangleEntity):
   """Moving block that the player must avoid."""
   
   def __init__(self, x, y, width, height, color, 
               character, direction) -> None:
      """Initialize a block with movement direction."""
      super().__init__(x, y, width, height, color, character)
      self._direction = direction
      self._speed = float(BLOCK_SPEED)
      
      # Adjust initial position based on direction
      if direction == "bottom":
         self.y = y - height
      elif direction == "right":
         self.x = x - width

   def update(self, game, inp) -> None:
      """Update block movement and remove when off-screen."""
      if self._direction == "bottom":
         if self.y < game.height:
               self.y += self._speed - BLOCK_SPEED_REDUCTION
         else:
               game.entities.remove(self)
      elif self._direction == "top":
         if self.y + self.height > 0:
               self.y -= self._speed - BLOCK_SPEED_REDUCTION
         else:
               game.entities.remove(self)
      elif self._direction == "right":
         if self.x < game.width:
               self.x += self._speed
         else:
               game.entities.remove(self)
      elif self._direction == "left":
         if self.x + self.width > 0:
               self.x -= self._speed
         else:
               game.entities.remove(self)


class Score(RectangleEntity):
   """Progress bar that shows game progress and acts as health bar."""
   
   def __init__(self, x, y, width, height, color, character) -> None:
      """Initialize the score/progress bar."""
      super().__init__(x, y, width, height, color, character)
      self.max_width = width
      self.step = width / SCORE_STEP_DIVISOR
      self.progress = 0
      self.width = 0
      self.timer = perf_counter()


   def update(self, game, inp) -> None:
      """Update the progress bar based on time elapsed."""
      if perf_counter() - self.timer >= SCORE_UPDATE_INTERVAL:
         self.progress += self.step
         self.timer = perf_counter()
         if self.progress > SCORE_PROGRESS_THRESHOLD:
               pass  # Continue growing
         self.width = int(self.progress)

if __name__ == "__main__":
   """Run the blockjumper game."""
   game = Blockjumper()
   game.run()
