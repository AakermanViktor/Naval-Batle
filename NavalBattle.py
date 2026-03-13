import random

class ExceptionGame(Exception):
    """для всех исключений в игре"""
    pass


class BoardOutException(ExceptionGame):
    """выстрел за пределы поля"""
    pass


class ShipTouchException(ExceptionGame):
    """корабли касаются друг друга"""
    pass


class AlreadyShotException(ExceptionGame):
    """В эту клетку уже стреляли"""
    pass


class IncorrectInputException(ExceptionGame):
    """Неверный формат ввода"""
    pass


class Dot:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

    def __hash__(self):
        return hash((self.x, self.y))


class Ship:
    def __init__(self, length, dot_start, direction):
        if direction not in ['up', 'down', 'left', 'right']:
            raise IncorrectInputException("Направление должно быть up/down/left/right")
        self.length = length
        self.dot_start = dot_start
        self.direction = direction
        self.lives = length

    def is_alive(self):
        if self.lives > 0:
            return True
        else:
            return False

    def dots(self):
        list_of_dots = []
        for i in range(self.length):
            if self.direction == 'up':
                new_dot = Dot(self.dot_start.x - i, self.dot_start.y)
            elif self.direction == 'down':
                new_dot = Dot(self.dot_start.x + i, self.dot_start.y)
            elif self.direction == 'left':
                new_dot = Dot(self.dot_start.x, self.dot_start.y - i)
            elif self.direction == 'right':
                new_dot = Dot(self.dot_start.x, self.dot_start.y + i)
            else:
                raise IncorrectInputException("Вы ввели некоректное направление")
            list_of_dots.append(new_dot)
        return list_of_dots

    def contour_points(self):
        list_of_contour = set()
        ship_dots = self.dots()
        for dot in ship_dots:
            for i in range(-1, 2):
                for j in range(-1, 2):
                    if i == 0 and j == 0:
                        continue
                    neighbor = Dot(dot.x + i, dot.y + j)
                    if neighbor not in ship_dots:
                        list_of_contour.add(neighbor)
        return list(list_of_contour)


class Board:
    def __init__(self, size=6, hid=False):
        self.size = size
        self.hid = hid
        self.field = [['O' for _ in range(size)] for _ in range(size)]
        self.list_ships = []
        self.alive_ships = 0

    def out(self, dot):
        return dot.x < 0 or dot.x >= self.size or dot.y < 0 or dot.y >= self.size

    def add_ship(self, ship):
        ship_dots = ship.dots()
        ship_contour = ship.contour_points()


        for dot in ship_dots:
            if self.out(dot):
                raise BoardOutException('точка за пределами поля')


        for dot in ship_dots:
            if self.field[dot.x][dot.y] != 'O':
                raise ShipTouchException('клетка занята')


        for dot in ship_contour:
            if not self.out(dot):
                if self.field[dot.x][dot.y] == '■':
                    raise ShipTouchException('Контур касается другого корабля')


        self.alive_ships += 1
        self.list_ships.append(ship)
        for dot in ship_dots:
            self.field[dot.x][dot.y] = '■'

        self.contour(ship)


    def contour(self, ship):
        ship_contour = ship.contour_points()
        for dot in ship_contour:
            if not self.out(dot):
                if self.field[dot.x][dot.y] == 'O':
                    self.field[dot.x][dot.y] = '.'

    def show_the_board(self):
        print('    0   1   2   3   4   5')
        for i, row in enumerate(self.field):
            if self.hid:
                display_row = []
                for cell in row:
                    if cell == 'X':
                        display_row.append('X')
                    elif cell == 'T':
                        display_row.append('T')
                    else:
                        display_row.append('O')
            else:

                display_row = row

            row_str = ' | '.join(display_row)
            print(f"{i}   {row_str}")
            if i < 5:
                print(' ')


    def shot(self, shot_player_x, shot_player_y):
        shot_1 = Dot(shot_player_x, shot_player_y)
        if self.out(shot_1):
            raise BoardOutException('Выстрел за пределы поля! ')
        elif self.field[shot_1.x][shot_1.y] in ('T', 'X'):
            raise AlreadyShotException('В эту клетку уже стреляли! ')
        elif self.field[shot_1.x][shot_1.y] == '■':
            self.field[shot_1.x][shot_1.y] = 'X'
            for ship in self.list_ships:
                for dot in ship.dots():
                    if dot == shot_1:
                        ship.lives -= 1
                        if ship.lives == 0:
                            self.alive_ships -= 1
                            for dot in ship.contour_points():
                                if not self.out(dot) and self.field[dot.x][dot.y] == 'O':
                                    self.field[dot.x][dot.y] = 'T'
                        break
            return True
        else:  # 'O' или '.'
            self.field[shot_1.x][shot_1.y] = 'T'
            return False
class Player:
    def __init__(self, own_board, another_board):
        self.own_board = own_board
        self.another_board = another_board

    def ask(self):
        pass

    def move(self):
        while True:
            try:
                x, y = self.ask()
                result = self.another_board.shot(x, y)
                if result:
                    print("Попадание!")
                else:
                    print("Промах!")
                return result
            except (BoardOutException, AlreadyShotException) as e:
                print(f'Ошибка: {e}. Попробуйте снова.')


class AI(Player):
    def ask(self):
        x = random.randint(0, 5)
        y = random.randint(0, 5)
        return x, y



class User(Player):
    def ask(self):
        while True:
            try:
                print('Ваш ход. Введите координаты (x и y от 0 до 5):')
                x = int(input())
                y = int(input())
                if x < 0 or x > 5 or y < 0 or y > 5:
                    print('Ошибка: координаты должны быть от 0 до 5!')
                    continue
                return x, y
            except ValueError:
                print('Ошибка: введите целые числа!')

class Game:
    def __init__(self,):
        self.user = None
        self.ai = None
    def random_board(self):
        ships_to_place = [(3, 1), (2, 2), (1, 4)]
        attempt = 0
        while True:
            attempt += 1
            print(attempt,'попытка')
            board = Board()
            success = True
            for length, count in sorted(ships_to_place, reverse=True):
                for _ in range(count):
                    placed = False
                    attempts_for_ship = 0
                    while not placed:
                        attempts_for_ship += 1
                        if attempts_for_ship > 2000:
                            success = False
                            break
                        x = random.randint(0, board.size - 1)
                        y = random.randint(0, board.size - 1)
                        direction = random.choice(['up', 'down', 'left', 'right'])
                        start_dot = Dot(x, y)
                        ship = Ship(length, start_dot, direction)
                        try:
                            board.add_ship(ship)
                            placed = True
                        except Exception:
                            pass
                    if not success:
                        break
                if not success:
                    break
            if success:
                return board


    def greet(self):
        print('!ПРАВИЛА ИГРЫ!', '\n''1. Чтобы сделать ход, нужно ввести координаты(сначала строку,потом столбец',
              "\n", '2. Клетки-палубы располагают строго по горизонтали или по вертикали', "\n",
              '3. судно не может быть диагональным или изогнутым под прямым углом.', "\n",
              '4. Два стоящих рядом корабля не касаются друг друга.', "\n",
              '5. Расстояние между соседними судами — не менее одной клетки.', "\n",
              'РАЗМЕЩЕНИЕ КОРАБЛЕЙ:', "\n",
              '1 крейсер — трёхпалубные, занимают по 3 клетки;'
              '2 эсминца — двухпалубные, занимают по 2 клетки;'
              '4 катера — однопалубные, обозначаются 1 клеткой.')

    def loop(self):
        while True:
            print("ТВОЙ ХОД:")
            print("Твоя доска:")
            self.user.own_board.show_the_board()
            print("Доска врага:")
            self.user.another_board.show_the_board()

            repeat = True
            while repeat:
                repeat = self.user.move()

                print("\nПосле вашего выстрела:")
                print("Доска врага:")
                self.user.another_board.show_the_board()

                if self.ai.own_board.alive_ships == 0:
                    print("\n" + "=" * 30)
                    print(" ТЫ ПОБЕДИЛ! ")
                    print("Финальная доска компьютера:")
                    self.ai.own_board.hid = False
                    self.ai.own_board.show_the_board()
                    return


            print("ХОД КОМПЬЮТЕРА...")

            repeat = True
            while repeat:
                repeat = self.ai.move()

                print("\nПосле выстрела компьютера:")
                print("Твоя доска:")
                self.user.own_board.show_the_board()

                if self.user.own_board.alive_ships == 0:
                    print(" КОМПЬЮТЕР ПОБЕДИЛ! ")
                    return
    def start(self):
        self.greet()
        print("Генерация досок...")

        user_board = self.random_board()
        ai_board = self.random_board()
        ai_board.hid = True

        self.user = User(user_board, ai_board)
        self.ai = AI(ai_board, user_board)

        print("Доски сгенерированы! Начинаем игру!")
        self.loop()

if __name__ == "__main__":
    game = Game()
    game.start()

















