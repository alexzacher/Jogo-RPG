<img width="956" height="597" alt="Captura de tela 2026-12-03 172824" src="https://github.com/user-attachments/assets/c747630b-42ff-455a-b19e-802480d65790" />
<img width="965" height="598" alt="Captura de tela 2026-12-03 172855" src="https://github.com/user-attachments/assets/f9f22cc5-f91d-4295-a896-1d6b593b57bc" />
<img width="954" height="574" alt="Captura de tela 2026-12-03 172924" src="https://github.com/user-attachments/assets/21df2118-99ca-4dbb-8b6d-94a829c2e397" />

# RPG — POO em Python + Pygame

Projeto de portfólio demonstrando **Programação Orientada a Objetos (POO)** em Python aplicada a um RPG de combate por turnos com interface gráfica em **Pygame** (`pygame-ce`) e suporte paralelo em **CLI** (`rich`).

## Conceitos e Boas Práticas Aplicadas

- **Separação entre Domínio e Apresentação (`src/domain` vs `src/ui`)**:
  As classes do RPG (`Personagem`, `Guerreiro`, `Mago`, `Orc`) não importam `pygame`. Toda ação (`atacar`, `defender`, `curar`) retorna um objeto imutável `AcaoResultado`, permitindo executar as mesmas regras tanto no Pygame quanto no terminal (`src/cli.py`) e testá-las com `unittest` sem abrir janela gráfica.
- **Abstração e Polimorfismo (`ABC` / `@abstractmethod`)**:
  `Personagem` define o contrato comum de combate e o método abstrato `curar()`, especializado por `Guerreiro`, `Mago` e `Orc`.
- **Encapsulamento**:
  Atributos protegidos (`_vida`, `_vida_maxima`, `_defendendo`) expostos com `@property` e invariantes garantidas (HP nunca negativo nem acima do máximo).
- **State Pattern para Telas (`src/engine/scene.py`)**:
  `Scene` e `SceneManager` isolam `CharacterSelectScene` e `BattleScene`, mantendo o *game loop* limpo e com movimento/animações independentes de FPS via *delta time* (`dt`).
- **Composição / Adaptador Visual (`CharacterSprite`)**:
  `CharacterSprite(pygame.sprite.Sprite)` recebe um `Personagem` por composição para sincronizar spritesheets (`idle`, `attack`, `defend`) e feedback visual (flash de dano, texto flutuante, barra de vida).

## Estrutura do Projeto

```text
Gravity/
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

## Como Executar

```bash
pip install -r requirements.txt
python main.py
```

### Executar no terminal (CLI) ou rodar testes

```bash
python -m src.cli
python -m unittest discover -s tests -v
```
