"""Ponto de entrada do PokéBinder Analyzer."""

from interface import PokeBinderApp


def main() -> None:
    app = PokeBinderApp()
    app.mainloop()


if __name__ == "__main__":
    main()
