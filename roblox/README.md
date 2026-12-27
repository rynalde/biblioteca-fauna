# Adaptação para o Roblox

O gerador da `main` não muda. Esta pasta leva os bichos para o Roblox em studs (1 m = 3,57 studs), olhando para -Z.

| | parado | com esqueleto e animação |
|---|---|---|
| onça | sim | sim, 43 ossos |
| os outros 14 | sim | ainda não |

## Caminho curto: Import 3D

Os arquivos de [`fbx/`](fbx) entram pelo Import 3D do Studio, já em studs e com a cor nos vértices. A onça vem com o esqueleto.

## Malha montada pelo jogo

`malhas/` guarda cada bicho compactado em texto, e `src/client/Malha.luau` monta a peça com EditableMesh. Ligue *Allow Mesh / Image APIs* em Experience Settings > Security.

```sh
rojo build roblox -o fauna.rbxlx     # lugar de demonstração: a onça anda em círculo
```

```lua
local onca = Bicho.novo("onca", 1.05)   -- tipo, escala
onca.estado = "anda"
RunService.PreRender:Connect(function(dt)
	onca.cf = ...                       -- no chão, embaixo do bicho
	onca:passo(dt)
end)
```

`Malha.luau`, `Bicho.luau` e a demonstração foram separados do jogo Jirau e ainda não rodaram no Studio neste formato. Fora dele passam os testes abaixo.

| campo | o que faz |
|---|---|
| `estado` | `pasta`, `anda`, `foge`, `alerta`, `bebe`, `dorme`, `descansa`, `ronda`, `caca`, `bote`, `come`, `arranhar`, `morto` |
| `alvo` | Vector3 para onde olhar, ou nil |
| `chao(x, z)` | altura do chão; troque pela do seu terreno para as patas pisarem nele |
| `agua` | altura da água |
| `vigor` | de 0 (exausto) a 1 |
| `golpe` | `{ dir, forca, n, t = b.relogio }`; um golpe novo tem `n` novo |

## Gerar de novo

Da raiz do repositório, com o Blender 5.3 e o Node 22.15 ou mais novo:

```sh
./gerar.sh
blender -b --factory-startup -P roblox/blender/onca_esqueleto.py   # esqueleto e pesos: roblox/modelos/onca.glb
node roblox/importar.mjs                                           # malhas compactas e medidas
blender -b --factory-startup -P roblox/blender/acoes_onca.py       # src/shared/AcoesOnca.luau
blender -b --factory-startup -P roblox/blender/fbx.py              # fbx/
```

Para dar esqueleto a outro bicho, use `exportar_vivo` de `blender/kit.py`, como em `onca_esqueleto.py`.

## Testes, sem Studio

Precisam do [Luau](https://github.com/luau-lang/luau/releases) no PATH ou em `LUAU`; `filme.mjs` usa também o ImageMagick.

```sh
node roblox/testes/bicho.mjs
node roblox/testes/filme.mjs onca anda,corre,lutaOnca   # imagens em saida/filmes/
```
