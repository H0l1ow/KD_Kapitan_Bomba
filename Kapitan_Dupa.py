import sys

import pygame

from game import Game


if __name__ == "__main__":
    try:
        Game().run()
    except FileNotFoundError as error:
        pygame.quit()
        print(error)
        print()
        print("Upewnij się, że katalogi images/ i sounds/ są obok plików .py.")
        sys.exit(1)
