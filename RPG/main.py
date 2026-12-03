from Classes import *

def main():
    g = Guerreiro("Gurreiro", 100)
    m = Mago("Mago", 100)

    g.atacar(m, 100000)
    m.curar(100)

    m.atacar(g, 100)
    g.curar(100)
    inspect(g, methods=True)
    inspect(m, methods=True)


if __name__ == '__main__':
    main()