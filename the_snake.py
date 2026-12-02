from random import choice, randint

import pygame as pg

# Константы для размеров поля и сетки:
SCREEN_WIDTH, SCREEN_HEIGHT = 640, 480
GRID_SIZE = 20
GRID_WIDTH = SCREEN_WIDTH // GRID_SIZE
GRID_HEIGHT = SCREEN_HEIGHT // GRID_SIZE
SCREEN_CENTER_X, SCREEN_CENTER_Y = SCREEN_WIDTH / 2, SCREEN_HEIGHT / 2


# Направления движения:
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

# Цвет фона - черный:
BOARD_BACKGROUND_COLOR = (0, 0, 0)

# Цвет границы ячейки
BORDER_COLOR = (93, 216, 228)

# Цвет яблока
APPLE_COLOR = (255, 0, 0)

# Цвет змейки
SNAKE_COLOR = (0, 255, 0)

# Скорость движения змейки:
SPEED = 20

# Настройка игрового окна:
screen = pg.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT), 0, 32)

# Заголовок окна игрового поля:
pg.display.set_caption('Змейка')

# Настройка времени:
clock = pg.time.Clock()


# Тут опишите все классы игры.
class GameObject:
    """
    Базовый класс игровых обьектов.
    Атрибуты:
        position - позиция объекта на игровом поле.
        body_color - цвет объекта, необходимо определить в дочерних классах.
    """

    def __init__(self, body_color=None) -> None:
        self.position = (SCREEN_CENTER_X, SCREEN_CENTER_Y)
        self.body_color = body_color

    def draw(self) -> None:
        """Абстрактный метод. Создан для наследования"""
        raise NotImplementedError(
            f"Метод draw() не определен в классе {self.__class__.__name__} "
        )

    def draw_rect(self, position):
        """Метод рисует клетку"""
        rect = pg.Rect(position, (GRID_SIZE, GRID_SIZE))
        pg.draw.rect(screen, self.body_color, rect)
        pg.draw.rect(screen, BORDER_COLOR, rect, 1)


class Apple(GameObject):
    """
    Класс Яблоко.
    Атрибуты:
        position - Позиция яблока на игровом поле. Выбирается случайно.
        body_color - Цвет яблока. По умолчанию - красный.
    """

    def __init__(self, body_color=APPLE_COLOR, used=None) -> None:
        super().__init__(body_color)
        self.randomize_position(used)

    def randomize_position(self, used=None) -> None:
        """Метод задает случайную позицию обьекта"""
        while True:
            self.position = (
                randint(0, GRID_WIDTH - 1) * GRID_SIZE,
                randint(0, GRID_HEIGHT - 1) * GRID_SIZE,
            )
            if used is None or self.position not in used:
                return

    def draw(self) -> None:
        """Метод отрисовки Яблока на игровом поле"""
        self.draw_rect(self.position)


class Snake(GameObject):
    """
    Класс Змейка.
    Атрибуты:
        length - Размер змейки. Изначально равно 1.
        positions - Список сегментов. Начинается с центра экрана.
        direction - Направление движения змейки.
        next_direction - Следующее направление движения змейки.
        body_color - Цвет змейки. По умолчанию - зеленый.
        last - Координаты последнего сегмента перед его удалением
    """

    def __init__(self, body_color=SNAKE_COLOR) -> None:
        super().__init__(body_color)
        self.reset()
        self.direction = RIGHT

    def get_head_position(self) -> set:
        """Возращает позицию головы Змейки"""
        return self.positions[0]

    def move(self) -> None:
        """Обновляет позицию Змейки"""
        x, y = self.get_head_position()
        dx, dy = self.direction
        new_head = (
            (x + dx * GRID_SIZE) % SCREEN_WIDTH,
            (y + dy * GRID_SIZE) % SCREEN_HEIGHT,
        )
        self.positions.insert(0, new_head)
        self.last = self.positions[-1]
        if len(self.positions) > self.length:
            del self.positions[-1]

    def update_direction(self) -> None:
        """Обновляет направление движения Змейки"""
        if self.next_direction:
            self.direction = self.next_direction
            self.next_direction = None

    def draw(self) -> None:
        """Метод отрисовки Змейки на игровом поле"""
        for position in self.positions[:-1]:
            self.draw_rect(position)

        # Отрисовка головы змейки
        self.draw_rect(self.get_head_position())

        # Затирание последнего сегмента
        if self.last:
            last_rect = pg.Rect(self.last, (GRID_SIZE, GRID_SIZE))
            pg.draw.rect(screen, BOARD_BACKGROUND_COLOR, last_rect)

    def reset(self) -> None:
        """Cбрасывает Змейку в начальное состояние"""
        self.length = 1
        self.positions = [(SCREEN_CENTER_X, SCREEN_CENTER_Y)]
        self.direction = choice([UP, DOWN, LEFT, RIGHT])
        self.next_direction = None
        self.last = None


def handle_keys(game_object) -> None:
    """
    Функция обработки нажатия клавиш.
    Изменяет направление движения.
    """
    for event in pg.event.get():
        if event.type == pg.QUIT:
            pg.quit()
            raise SystemExit
        elif event.type == pg.KEYDOWN:
            if event.key == pg.K_UP and game_object.direction != DOWN:
                game_object.next_direction = UP
            elif event.key == pg.K_DOWN and game_object.direction != UP:
                game_object.next_direction = DOWN
            elif event.key == pg.K_LEFT and game_object.direction != RIGHT:
                game_object.next_direction = LEFT
            elif event.key == pg.K_RIGHT and game_object.direction != LEFT:
                game_object.next_direction = RIGHT


def main() -> None:
    """Запуск программы"""
    # Инициализация PyGame:
    pg.init()
    # Тут нужно создать экземпляры классов.
    snake = Snake()
    apple = Apple()

    while True:
        clock.tick(SPEED)

        handle_keys(snake)
        snake.update_direction()
        snake.move()
        # Проверка сьела ли Змейка яблоко
        if snake.get_head_position() == apple.position:
            snake.length += 1
            apple.randomize_position()

        # Проверка стоклновения с телом змейки
        elif snake.get_head_position() in snake.positions[1:]:
            snake.reset()
            screen.fill(BOARD_BACKGROUND_COLOR)

        snake.draw()
        apple.draw()
        pg.display.update()


if __name__ == '__main__':
    main()
