# Biblioteca de fauna

Quinze bichos do Brasil gerados por código no Blender: onça-pintada, anta, capivara, cutia, guariba, lobo-guará, quati, tamanduá, tatu, bode, jacaré, arara, carcará, ema e guará.

![Os quinze bichos de corpo inteiro](galeria/corpo.jpg)
![Os quinze rostos](galeria/rostos.jpg)

Cada bicho é um arquivo Python curto. O corpo é um campo de distância: as formas se fundem numa superfície só, que vira uma malha leve de 4 a 10 mil triângulos. As manchas são recortadas na própria malha e a cor fica nos vértices, sem textura.

## Usar os modelos prontos

Os `.glb` estão em [`modelos/`](modelos), em metros, com o pé no chão e a cor no atributo de vértice. São modelos parados, sem esqueleto.

## Gerar

Precisa do Blender 5.3 (o Python dele já traz `numpy` e `openvdb`) e do bash.

```sh
BLENDER=/caminho/do/blender ./gerar.sh              # todos
BLENDER=/caminho/do/blender ./gerar.sh onca tatu    # só estes
```

Cada bicho sai em `saida/<bicho>/` com o `.blend`, o `.glb` e seis fotos. `VEZES` muda quantos Blenders rodam juntos (o padrão é 2) e `SAIDA` muda a pasta.

## Criar um bicho

Copie um arquivo de `bichos/` e troque as formas. As medidas são em centímetros, com o bicho olhando para +Y e o chão em z = 0. Só a metade x ≥ 0 é esculpida; a outra é espelhada.

```python
e = Escultura("nome", 25, (-52, 68), (0, 74), .42, 3300)  # nome, meia largura, y, z, passo da grade, triângulos da pele
e.une(ovo((0, 0, 40), (15, 30, 18)), 6)                   # soma uma forma; o último número é a maciez da emenda
e.tira(...)                                               # escava
e.olho(...); e.pata(...)                                  # peças prontas
e.pele = lambda x, y, z, n: hexa("8a6a48")                # cor de cada ponto
e.marca(lambda x, y, z: z - 50, "221c18")                 # mancha de beira nítida onde o valor é positivo
e.fecha()                                                 # malha, cor, arquivos e fotos
```

| pasta | o que tem |
|---|---|
| `motor/` | `escultura.py` (formas, malha, manchas, exportação e fotos) e `aves.py` (penas, asa fechada e pés) |
| `bichos/` | um arquivo por bicho |
| `onca/` | a onça, feita em duas etapas: `corpo.py` e depois `cabeca.py` |
| `modelos/` | os `.glb` prontos |

## Roblox

A branch [`roblox`](../../tree/roblox) traz a adaptação para o Roblox: medidas em studs, FBX para o Import 3D, malha compacta, esqueleto da onça e animação em Luau.

## Licença

[MIT](LICENSE).
