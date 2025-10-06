# This allows you to use circular dependencies in type hints.
from __future__ import annotations
from ast import Break
from turtle import width

import blessed, time
from abc import ABC, abstractmethod


class Game:
    def __init__(self):
        self._terminal = blessed.Terminal()
        self.inp = ""

    @property
    def width(self):
        """
        returns width of the game screen
        """
        return self._terminal.width
    
    @property
    def height(self):
        """
        returns height of the game screen
        """
        return self._terminal.height
    
    def run(self):
        """
        the game loop
        """
        FRAME_TIME = 0.033  # ~30 FPS

        with self._terminal.fullscreen(), self._terminal.cbreak(), self._terminal.hidden_cursor():
         while self.inp != 'q':
            start_timer=time.perf_counter()
            self.inp = self._terminal.inkey(timeout=FRAME_TIME)
            while time.perf_counter()-start_timer<=FRAME_TIME:
                pass
            self.update()
            for entity in self.entities:
               entity.update(self,self.inp)
            print(self._terminal.clear)
            for entity in self.entities:
               entity.draw(self._terminal)

    def update(self):
        pass

    def get_entities_of_type(self,type):
        return [entity for entity in self.entities if isinstance(entity, type)]


class Entity(ABC):    
    def __init__(self,x, y, width, height, color):
        self.x = float(x)
        self.y = float(y)
        self.width = width
        self.height = height
        self.color = color

    @property
    def top(self):
        '''
         returns y position of the top side of the entity
        '''
        return self.y

    @property
    def right(self):
        '''
        returns x position of the right side of the entity
        '''
        return self.x + self.width

    @property
    def bottom(self):
        '''
         returns y position of the bottom side of the entity
        '''
        return self.y + self.height

    @property
    def left(self):
        '''
        returns x position of the left side of the entity
        '''
        return self.x

    @abstractmethod
    def update(game):
        pass

    @abstractmethod
    def draw(terminal):
        pass

    def collides_with(self, other):
        """
        requires another entity
        
        checks if self touches other given entity

        returns a Boolean
        """        
        return self.right > other.left and self.left < other.right and \
            self.top < other.bottom and self.bottom >= other.top


class ShapeEntity(Entity):
    def __init__(self, x, y, width, height, color,shape):
        super().__init__(x, y, width, height, color)
        self._shape = shape
    
    def draw(self, terminal):
        """
        draws entity in the terminal
        """
        print(getattr(terminal, self.color),end="")
        for i, line in enumerate(self._shape.split("\n"),0):
            xy = terminal.move_xy(int(self.x),int(self.y)+i)
            print(xy+line, end='', flush=True)     
        print(terminal.normal,end="")

    
class RectangleEntity(Entity):
    def __init__(self, x, y, width, height, color,character):
        super().__init__(x, y, width, height, color)
        self._character = character
    
    @property
    def shape(self):
        shape=[]
        for _ in range(self.height):
            shape.append(self._character*self.width)
        return shape
    
    def draw(self, terminal):
        """
        draws entity in the terminal
        """
        print(getattr(terminal, self.color),end="")
        for i in range(self.height):
            if self.y + i >= 0:
                shape_i = self.shape[i]
                if self.x < 0:
                    shape_i = shape_i[int(abs(self.x)):]
                if (self.x + self.width) >= terminal.width:
                    shape_i = shape_i[:terminal.width - int(self.x)]
                print(terminal.move_xy(max(0,min(round(self.x),terminal.width)), max(0,round(self.y + i))) + shape_i, end='',flush=True)
        print(terminal.normal,end="")
