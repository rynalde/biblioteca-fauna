// Bicho.luau fora do Studio, com a malha e os Bones de mentira: anda em círculo, para, corre e morre sem erro nem valor quebrado.
// uso: LUAU=/caminho/do/luau node roblox/testes/bicho.mjs
import { readFileSync, writeFileSync, mkdtempSync, rmSync } from 'node:fs'
import { spawnSync } from 'node:child_process'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
const ler = f => readFileSync(new URL('../' + f, import.meta.url), 'utf8')
const mod = (n, f) => `\nM.${n} = (function()\n${ler(f)}\nend)()`
const luau = v => Array.isArray(v) ? `{${v.map(luau)}}` : typeof v === 'object' ? `{${Object.entries(v).map(([k, q]) => `["${k}"]=${luau(q)}`)}}` : JSON.stringify(v)
const onca = JSON.parse(ler('malhas/Modelos3D.txt')).onca
const corpo = ler('testes/cframe.luau') + `
local game, M = nil, {}
local function require(n) return M[type(n) == "string" and n:match("[%w_]+$") or n.nome] end`
  + ['Jeitos', 'AcoesOnca', 'Gestos', 'Esqueleto'].map(n => mod(n, `src/shared/${n}.luau`)).join('')
  + ['Musculos', 'Felino', 'Patas', 'Aves', 'Ragdoll'].map(n => mod(n, `src/client/Corpo/${n}.luau`)).join('')
  + mod('Corda', 'src/client/Corda.luau') + mod('Cauda', 'src/client/Corpo/Cauda.luau') + `
local function pasta() return setmetatable({}, { __index = function(_, k) return { nome = k, Value = "" } end }) end
M.Malha = { montar = function() return { Size = Vector3.new(1, 1, 1) } end }
local Instance = { new = function() return {} end }
local workspace = {}
local script = { Parent = setmetatable({ Corpo = pasta() }, { __index = function(_, k) return { nome = k } end }) }
local game = { ReplicatedStorage = { Shared = pasta(), Malhas = pasta() }, GetService = function() return { JSONDecode = function() return { onca = ${luau(onca)} } end } end }
local Bicho = (function()
${ler('src/client/Bicho.luau')}
end)()
local b, t, mexeu = Bicho.novo("onca", 1.05), 0, 0
assert(#b.ossos == ${onca.ossos.length})
for i = 1, 600 do
	local v = if i < 240 then 5 elseif i < 300 then 0 elseif i < 480 then 20 else 0
	b.estado = if i < 240 then "anda" elseif i < 300 then "pasta" elseif i < 480 then "foge" else "morto"
	t += v / 60 / 14
	b.cf = CFrame.new(math.cos(t) * 14, 0, -math.sin(t) * 14) * CFrame.Angles(0, t, 0)
	b:passo(1 / 60)
	if i == 200 then assert(math.abs(b.giro - 5 / 14) < .02, "giro " .. b.giro) assert(math.abs(b.vel.Magnitude - 5) < .1, "velocidade") end
	for _, o in b.ossos do
		local p, x = o.Transform.Position, o.Transform.XVector
		assert(p.X == p.X and x.X == x.X and p.Magnitude < 10, "osso quebrado no quadro " .. i)
		if x.X < .999 then mexeu += 1 end
	end
end
assert(mexeu > 1000, "nada se mexeu")
print("bicho: 600 quadros, " .. #b.ossos .. " ossos, certo")`
const dir = mkdtempSync(join(tmpdir(), 'fauna-bicho-'))
try {
  writeFileSync(join(dir, 'p.luau'), corpo)
  const r = spawnSync(process.env.LUAU || 'luau', [join(dir, 'p.luau')], { encoding: 'utf8' })
  console.log(r.stdout + r.stderr)
  process.exitCode = r.status || (r.error ? 1 : 0)
} finally { rmSync(dir, { recursive: true }) }
