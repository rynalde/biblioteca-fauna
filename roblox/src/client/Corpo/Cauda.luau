-- A cauda é uma corda: a mesma conta de client/Corda.luau (partículas, distância, chão, água, vento), presa na garupa.
-- A pose da animação vira a guia que cada partícula persegue: firme na base, solta na ponta. Roda depois da pose pronta.
local K = if game then require(script.Parent.Parent.Corda) else require("Corda")
local E = if game then require(game.ReplicatedStorage.Shared.Esqueleto) else require("Esqueleto")
local V = Vector3.new
local Cauda = {}
local N = 9 -- partículas
local PASSOS = 3 -- por quadro de 60 por segundo
local VIRADA = 20 -- rad/s de cada osso, no máximo
local ACOMPANHA = 0.6 -- quanto do ar anda junto com o bicho: sem isto a corrida esticaria a cauda para trás feito fita
-- Frequência da guia na base e na ponta (Hz), freio (1/s) e raio. Jacaré e tatu empurram a cauda com músculo: ficam de fora.
local JEITO = {
	onca = { 6, 1.55, 5.5, 0.11 },
	lobo_guara = { 6, 1.9, 6.5, 0.1 },
	quati = { 7, 2.6, 6, 0.05 },
	guariba = { 5, 1.7, 5, 0.06 },
	tamandua = { 5.5, 2, 7, 0.45 },
}

local function preparar(e)
	local s, j = e.esq, JEITO[e.tipo]
	local ossos, arcos, L = {}, {}, 0
	local i = 1
	while s.indice["cauda" .. i] do
		ossos[i] = s.indice["cauda" .. i]
		i += 1
	end
	if #ossos < 3 or not s.cauda then return nil end
	arcos[1] = 0
	for a = 1, #ossos do
		-- Até a junta seguinte; na última, até a ponta da malha.
		L += (if ossos[a + 1] then s.loc[ossos[a + 1]] else s.cauda).Magnitude
		arcos[a + 1] = L
	end
	local m = { esq = s, ossos = ossos, arcos = arcos, L = L, guia = {}, w2 = {}, segues = {}, juntas = {}, mundo = {}, giros = {} }
	for a = 1, N do
		local u = (a - 1) / (N - 1)
		local w = 6.28318 * (j[1] + (j[2] - j[1]) * math.sqrt(u)) / math.sqrt(s.k)
		m.w2[a] = w * w
	end
	return m
end

-- Menor giro que leva a direção `de` até `para`, sem passar do limite.
local function girarAte(de, para, limite)
	local eixo = de:Cross(para)
	local seno = eixo.Magnitude
	if seno < 1e-6 then return CFrame.new() end
	return CFrame.fromAxisAngle(eixo / seno, math.min(math.atan2(seno, de:Dot(para)), limite))
end

function Cauda.passo(e, dt)
	local j = JEITO[e.tipo]
	if not j or dt <= 0 then return end
	local m = e.mem.cauda
	if m == nil or m and m.esq ~= e.esq then
		m = preparar(e) or false
		e.mem.cauda = m
	end
	if not m then return end
	local s, ossos, juntas = e.esq, m.ossos, m.juntas
	local pai = E.osso(s, e.cf, s.pai[ossos[1]])
	local cf = pai
	for a, i in ossos do
		cf *= s.giro[i] + (s.loc[i] + s.desl[i])
		juntas[a] = cf.Position
	end
	juntas[#ossos + 1] = cf * s.cauda
	-- Guia: pontos a distâncias iguais na cauda posada, erguidos o bastante para o peso trazê-los de volta à pose.
	local guia, trecho = m.guia, 1
	for a = 1, N do
		local arco = m.L * (a - 1) / (N - 1)
		while trecho < #ossos and arco > m.arcos[trecho + 1] do trecho += 1 end
		local u = (arco - m.arcos[trecho]) / (m.arcos[trecho + 1] - m.arcos[trecho])
		guia[a] = juntas[trecho]:Lerp(juntas[trecho + 1], math.min(u, 1))
	end
	local c, novo = m.corda, false
	-- Nasceu, voltou de um tombo ou foi levado para longe: recomeça na pose, já com a velocidade do corpo.
	if not c or e.relogio - m.visto > 0.25 or (c.p[1] - guia[1]).Magnitude > 4 * s.k + 60 * dt then
		c = K.nova({ a = guia[1], b = nil, rumo = V(0, -1, 0), L = m.L, n = N, raio = j[4] * s.k, duro = 0.86 })
		for a = 1, N do
			c.p[a] = guia[a]
			c.q[a] = guia[a] - e.vel * c.h
			c.solo[a] = e.chao(guia[a].X, guia[a].Z)
		end
		novo = true
		c.guia, c.segues, m.corda = guia, m.segues, c
	end
	m.visto = e.relogio
	local passos = math.clamp(math.ceil(PASSOS * math.min(dt, 1 / 15) * 60 - 0.1), 2, 12)
	local h = math.min(dt, 1 / 15) / passos
	for a = 1, N do
		m.segues[a] = 1 - math.exp(-m.w2[a] * h * h)
		guia[a] += V(0, K.GRAVIDADE / m.w2[a], 0)
	end
	c.amortece = 1 - math.exp(-j[3] * h)
	c.vento = (e.vento or Vector3.zero) + e.vel * (j[3] * ACOMPANHA)
	c.dorme, c.quieta = false, 0 -- a guia se mexe mesmo com a garupa parada
	K.mover(c, "a", juntas[1])
	m.mundo.chao, m.mundo.agua = e.chao, e.agua
	K.passo(c, dt, PASSOS, m.mundo)
	-- Cada osso aponta para o lugar da junta seguinte na corda. O comprimento dos ossos não muda.
	cf = pai
	for a, i in ossos do
		local meu = cf * (s.giro[i] + (s.loc[i] + s.desl[i]))
		local de = meu:VectorToWorldSpace(if ossos[a + 1] then s.loc[ossos[a + 1]] else s.cauda)
		local para = K.em(c, m.arcos[a + 1] / m.L) - meu.Position
		local rot = girarAte(de, para, 1.7) * meu.Rotation
		-- O osso é reto entre duas partículas: se a ponta dele furar o chão, deita sobre ele.
		local vai = rot * (if ossos[a + 1] then s.loc[ossos[a + 1]] else s.cauda)
		local longo = vai.Magnitude
		local sobra = c.solo[math.round(m.arcos[a + 1] / m.L * (N - 1)) + 1] + c.raio - meu.Position.Y
		if vai.Y < sobra then
			local plano, seno = V(vai.X, 0, vai.Z), math.min(sobra / longo, 0.95)
			if plano.Magnitude < 1e-3 then plano = e.cf.ZVector end
			rot = girarAte(vai, plano.Unit * math.sqrt(1 - seno * seno) + V(0, seno, 0), math.pi) * rot
		end
		-- Dobrada no chão, a ponta podia virar de lado num quadro só.
		local giro = cf.Rotation:Inverse() * rot
		local antes = if novo then nil else m.giros[a]
		if antes then
			local _, quanto = antes:ToObjectSpace(giro):ToAxisAngle()
			if quanto > VIRADA * dt then giro = antes:Lerp(giro, VIRADA * dt / quanto) end
		end
		m.giros[a], s.giro[i] = giro, giro
		meu = cf.Rotation * giro + meu.Position
		cf = meu
	end
end
return Cauda
