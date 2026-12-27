-- Um bicho vestido no esqueleto. Uso: local b = Bicho.novo("onca"); a cada quadro, mude b.cf e b.estado e chame b:passo(dt).
-- `cf` fica no chão, embaixo do bicho, olhando para -Z. Estados em roblox/README.md.
local Shared, malhas = game.ReplicatedStorage.Shared, game.ReplicatedStorage.Malhas
local E, Jeitos = require(Shared.Esqueleto), require(Shared.Jeitos)
local Malha, Corpo = require(script.Parent.Malha), script.Parent.Corpo
local Patas, Aves, Musculos = require(Corpo.Patas), require(Corpo.Aves), require(Corpo.Musculos)
local Ragdoll, Cauda = require(Corpo.Ragdoll), require(Corpo.Cauda)
local medidas = game:GetService("HttpService"):JSONDecode(malhas.Modelos3D.Value)
local Bicho = {}
Bicho.__index = Bicho

function Bicho.novo(tipo, escala, pai)
	local m, k = medidas[tipo], escala or 1
	assert(m and m.ossos, tipo .. " ainda não tem esqueleto")
	local parte = Malha.montar(malhas["Vivo_" .. tipo].Value, m.ossos)
	parte.Name, parte.Size = tipo, parte.Size * k
	local b = setmetatable({ tipo = tipo, jeito = Jeitos[tipo] or {}, esq = E.novo(m, k), k = k, parte = parte, ossos = {}, mem = {},
		cf = CFrame.identity, vel = Vector3.zero, acel = Vector3.zero, giro = 0, estado = "pasta", desde = 0, relogio = 0,
		fase = "adulto", vigor = 1, semente = math.random(), agua = -999, chao = function() return 0 end }, Bicho)
	for i, nome in b.esq.nomes do
		local osso = Instance.new("Bone")
		osso.Name, osso.CFrame, osso.Parent = nome, CFrame.new(b.esq.loc[i]), b.ossos[b.esq.pai[i]] or parte
		b.ossos[i] = osso
	end
	parte.Parent = pai or workspace
	return b
end

function Bicho:passo(dt)
	if self.estado ~= self.antes then self.antes, self.desde = self.estado, self.relogio end
	self.relogio += dt
	-- Velocidade, aceleração e giro saem do caminho de `cf`.
	local velho = self.cfAntes or self.cf
	local vel = (self.cf.Position - velho.Position) / math.max(dt, 1e-3)
	local a, b = velho.LookVector, self.cf.LookVector
	local giro = math.atan2(a.Z * b.X - a.X * b.Z, a.X * b.X + a.Z * b.Z) / math.max(dt, 1e-3)
	local u = 1 - math.exp(-10 * dt)
	local nova = self.vel:Lerp(vel, u)
	self.acel = self.acel:Lerp((nova - self.vel) / math.max(dt, 1e-3), u)
	self.vel, self.giro, self.cfAntes = nova, self.giro + (giro - self.giro) * u, self.cf
	local s = self.esq
	E.limpar(s)
	if not Ragdoll.passo(self, dt) then
		if self.jeito.ave then Aves.passo(self, dt) else Patas.passo(self, dt) end
		Musculos.passo(self, dt)
		Cauda.passo(self, dt)
	end
	self.parte.CFrame = self.cf
	if self.golpe or self.estado == "morto" then E.resolver(s, self.cf) end
	for i, osso in self.ossos do osso.Transform = s.giro[i] + s.desl[i] end
end

function Bicho:sumir() self.parte:Destroy() end
return Bicho
