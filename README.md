--------------------------------------------------------------- MENU ---------------------------------------------------------------
<img width="955" height="590" alt="Captura de tela 2026-12-03 174341" src="https://github.com/user-attachments/assets/def885ca-eaec-428e-9c3a-4f2980b0977e" />

--------------------------------------------------------------- Warrior ------------------------------------------------------------
<img width="954" height="593" alt="Captura de tela 2026-12-03 174405" src="https://github.com/user-attachments/assets/a0b7a3c2-e916-4aa3-8b88-d3df9709c427" />

--------------------------------------------------------------- Wizard ------------------------------------------------------------
<img width="955" height="599" alt="Captura de tela 2026-12-03 174448" src="https://github.com/user-attachments/assets/1a6fbb70-2a9a-4dda-ab5a-91e709b88065" />


## RPG — POO em Python + Pygame

Portfolio project demonstrating **Object-Oriented Programming (OOP)** in Python applied to a turn-based combat RPG with a graphical interface in **Pygame** (pygame-ce) and parallel CLI support (rich).

> Note: AI was used for this development with the **Pygame** tool.

> This is a basic game created to practice Python (OOP) skills.

## Applied Concepts and Best Practices

- **Separation of Domain and Presentation (`src/domain` vs `src/ui`)**: The RPG classes (`Guerreiro`, `Mago`, `Orc`) do not import **pygame**. Every action (Attach, defend, heal) returns an immutable AcaoResultado object, allowing the same rules to run both in Pygame and in the terminal (`src/cli.py`), and to be tested with unittest without opening a graphical window

- **Abstraction and Polymorphism (`ABC` / `@abstractmethod`)**:
`Personagem` defines the common combat contract and the abstract method curar() -> heal, specialized by `Guerreiro`, `Mago`, and `Orc`.
- **Encapsulamento**:
  Atributos protegidos (`_vida`, `_vida_maxima`, `_defendendo`) expostos com `@property` e invariantes garantidas (HP nunca negativo nem acima do máximo).
- **Encapsulation**:
Protected attributes (`_vida`, `_vida_maxima`, `_defendendo`) exposed via @property with enforced invariants (HP is never negative or above the maximum).
- **State Pattern for Screens (`src/engine/scene.py`)**:
Scene and `SceneManager` isolate `CharacterSelectScene` and `BattleScene`, keeping the *game loop* clean with frame-rate-independent movement and animations via *delta time* (`dt`).
- **Composition / Visual Adapter (`CharacterSprite`)**:
`CharacterSprite(pygame.sprite.Sprite)` receives a Personagem via composition to synchronize spritesheets (`idle`, `attack`, `defend`) and visual feedback (damage flash, floating text, health bar).

## Project Structure

```text
RPG /
├── assets/
│   └── sprites/
│       ├── guerreiro/   # idle.png, attack.png, defend.png (4 frames)
│       ├── mago/        # idle.png, attack.png, defend.png (4 frames)
│       └── orc/         # idle.png, attack.png, defend.png (4 frames)
├── RPG/                 # Versão inicial original (referência de evolução)
├── src/
│   ├── domain/          # Regras puras do RPG (POO)
│   ├── engine/          # SceneManager, AssetManager, Animation
│   ├── scenes/          # CharacterSelectScene, BattleScene
│   ├── ui/              # CharacterSprite, HealthBar, ActionButton, FloatingText
│   └── cli.py           # Executor em terminal com Rich
├── tests/
│   └── test_domain.py   # Testes unitários do domínio
├── main.py              # Ponto de entrada do jogo em Pygame
└── requirements.txt
```

## How to run

```bash
pip install -r requirements.txt
python main.py
```

### Runnig on terminal (CLI) or run test

```bash
python -m src.cli
python -m unittest discover -s tests -v
```
