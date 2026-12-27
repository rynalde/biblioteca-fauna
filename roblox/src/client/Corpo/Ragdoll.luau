-- Pêndulos em coordenadas articulares. Só a raiz translada, portanto nenhuma
-- iteração de contato consegue alongar uma canela ou separar uma asa.
local Esq = if game then require(game.ReplicatedStorage.Shared.Esqueleto) else require("Esqueleto")
local V, A = Vector3.new, CFrame.Angles
local R = {}
-- A sola do jacaré apoia os dedos muito além do tornozelo.
local larguraPe = { jacare = 0.255, tatu = 0.151, guariba = 0.104, onca = 0.102 }

-- Folga para a parte da pele que passa da linha entre juntas.
local folga = { jacare = 0.064, tamandua = 0.023, arara = 0.006, tatu = 0.011 }
local zero = V()
-- Pontas sem junta própria, em studs do adulto.
local extremos = {
	tamandua = { cauda4 = V(0, -0.838, 1.679), cauda3 = V(0, -0.55, 0.43) },
	arara = { pena_d = V(0.42, -0.09, 0.64), pena_e = V(-0.42, -0.09, 0.64) },
}
local function contato(e, cf, p)
	local q = cf * (p * e.k)
	return e.chao(q.X, q.Z) + 0.046 * e.esq.tam.Y - q.Y
end
-- Na queda o pé vira de lado. Conferir só o centro deixa os dedos
-- atravessarem a encosta. Os raios vêm do contorno da malha importada.
local function cantos(e, cf, nome, centro, sobe)
	local raio = e.esq.apoios[nome]
	if not raio or centro.Y - e.chao(centro.X, centro.Z) > raio.Magnitude * 1.5 then return sobe end
	local x, z = cf.XVector * raio.X, cf.ZVector * raio.Z
	for _, p in { centro + x + z, centro + x - z, centro - x + z, centro - x - z } do
		sobe = math.max(sobe, e.chao(p.X, p.Z) - p.Y)
	end
	return sobe
end
-- Interpola as bases e recompõe a perpendicular. Para uma meia-volta
-- os eixos quase se anulam, então usa a rotação pelo arco mais curto.
local function misturar(a, b, t)
	local x = a.XVector:Lerp(b.XVector, t)
	local y = a.YVector:Lerp(b.YVector, t)
	local z = x:Cross(y)
	if z.Magnitude < 0.25 then return a:Lerp(b, t) end
	x, z = x.Unit, z.Unit
	return CFrame.fromMatrix(zero, x, z:Cross(x), z)
end
local function iniciar(e, morto, golpe)
	local s = e.esq
	local mundo = s.mundo
	-- O cliente já limpou as tabelas deste quadro. A malha ainda tem a pose exibida.
	if e.ossos and e.parte then
		for i, osso in e.ossos do
			local pose = osso.Transform
			s.giro[i], s.desl[i] = pose.Rotation, pose.Position
		end
		mundo = Esq.resolver(s, e.parte.CFrame)
		Esq.limpar(s)
	elseif not mundo[1] then mundo = Esq.resolver(s, e.cf) end
	local dir = if golpe then golpe.dir * golpe.forca else V()
	local sinal = if dir:Dot(e.cf.RightVector) > 0 then -1 else 1
	local r = {
		t = 0,
		morto = morto,
		juntas = {},
		inicio = {},
		giro = {},
		raiz = s.indice.raiz,
		pos = mundo[s.indice.raiz].Position,
		vel = (if e.mem.rag then e.mem.rag.vel else e.mem.embalo or e.vel) + dir * 1.25,
		lado = sinal,
		rolo = 0,
		omega = sinal * (2.3 + dir.Magnitude),
		base = e.cf.Rotation,
		altura = s.tam.Y,
		ar = e.cf.Y - e.chao(e.cf.X, e.cf.Z) > 2,
	}
	for i, n in s.nomes do
		local pai = s.pai[i]
		local antes = if pai > 0 then mundo[pai] else e.cf
		r.inicio[i] = antes.Rotation:Inverse() * mundo[i].Rotation
		r.giro[i] = r.inicio[i]
		local tipo = n:match("^%a+")
		local asa = tipo == "asa"
		local perna = tipo == "coxa" or tipo == "canela"
		local cauda = tipo == "cauda"
		local coluna = tipo == "peito" or tipo == "lombo"
		if perna or cauda or asa or coluna or tipo == "pescoco" or tipo == "cabeca" then
			local lado = if n:sub(-1) == "e" then -1 else 1
			local limite = if coluna then 0.21 elseif perna then 1.19 elseif asa then 0.83 elseif cauda then 0.36 else 0.48
			local dobra = if n:find("_t") then -1 else 1
			local alvo = if tipo == "canela"
				then dobra * 0.85
				elseif perna then -dobra * 0.53 + lado * 0.27
				elseif asa then -lado * 0.13
				else math.sin(i * 3.7) * limite * 0.53
			if cauda and (e.tipo == "onca" or e.tipo == "tamandua") then
				alvo = sinal * (if e.tipo == "onca" then 0.155 else 0.076)
			end
			local dobraAsa = if n:match("^asa1") then CFrame.fromMatrix(V(), V(0, 0, lado), V(lado, 0, 0), V(0, 1, 0)) else nil
			local fim = i
			for k, p in s.pai do
				if p == i and not s.nomes[k]:match("^musc") and s.nomes[k] ~= "barriga" then
					fim = k
					break
				end
			end
			local massa = if coluna then 4 elseif perna then 1.5 else 0.65
			table.insert(r.juntas, {
				i = i,
				fim = fim,
				asa = dobraAsa,
				a = 0,
				w = math.sin(i * 7) * dir.Magnitude,
				lim = limite,
				alvo = alvo,
				m = massa,
				eixo = if asa then V(0, 0, 1) elseif cauda then V(0, 1, 0) else V(1, 0, 0),
			})
		end
	end
	r.apoios = {}
	r.largura = larguraPe[e.tipo] or 0.09
	r.extremos = extremos[e.tipo] or {}
	if extremos[e.tipo] then
		for i, n in s.nomes do
			if r.extremos[n] then
				local k = i
				while k > 0 do
					r.apoios[k] = true
					k = s.pai[k]
				end
			end
		end
	end
	for nome in s.solas do
		local i = s.indice[nome]
		while i and i > 0 do
			r.apoios[i] = true
			i = s.pai[i]
		end
	end
	return r
end

local function integrar(e, r, dt)
	local s = e.esq
	local h = r.altura
	local agua = e.agua or -999
	local boia = r.pos.Y < agua + h * 0.07
	local g = if boia then math.clamp((agua + h * 0.04 - r.pos.Y) * 85 - r.vel.Y * 14, -45, 70) else -64
	local arrasto = math.exp(-(if r.ar then 3 else math.max(12, 40 / h)) * dt)
	r.vel = V(r.vel.X * arrasto, r.vel.Y + g * dt, r.vel.Z * arrasto)
	r.pos += r.vel * dt
	r.omega += ((r.lado * 1.54 - r.rolo) * 39 - r.omega * 10) * dt
	r.rolo += r.omega * dt
	local q = math.min(1, r.t * 3.8)
	q = q * q * (3 - 2 * q)
	r.giro[r.raiz] = r.inicio[r.raiz]:Lerp(A(0, 0, r.rolo), q)
	for _, j in r.juntas do
		-- Peso na ponta do segmento e reação do chão dão torque à junta.
		local i = j.i
		local ponta = s.mundo[j.fim].Position
		local pai = s.mundo[if j.fim == i then s.pai[i] else i]
		local braco = ponta - pai.Position
		local apoio = j.apoio or 0
		local eixo = if j.eixo.X == 1 then pai.XVector elseif j.eixo.Y == 1 then pai.YVector else pai.ZVector
		local torque = (braco.X * eixo.Z - braco.Z * eixo.X) * (apoio * 90 - 9 * j.m)
		j.w += ((j.alvo - j.a) * 58 + torque / j.m - 12 * j.w) * dt
		j.a = math.clamp(j.a + j.w * dt, -j.lim, j.lim)
		local rot = CFrame.fromAxisAngle(j.eixo, j.a)
		if j.asa then rot = j.asa * rot end
		r.giro[i] = if q < 1 then misturar(r.inicio[i], rot, q) else rot
	end
	-- A pose integrada fornece pontos de apoio. A raiz recebe o choque.
	local base = e.cf
	for i = 1, s.n do
		if i == r.raiz then
			s.mundo[i] = r.base * r.giro[i] + r.pos
		else
			s.mundo[i] = s.mundo[s.pai[i]] * (r.giro[i] + s.loc[i])
		end
	end
	local sobe = -math.huge
	local apoio = r.apoio or {}
	r.apoio = apoio
	for i, cf in s.mundo do
		local nome = s.nomes[i]
		if r.extremos[nome] then sobe = math.max(sobe, contato(e, cf, r.extremos[nome])) end
		local raio = if i == r.raiz or nome == "peito"
			then (if e.jeito.ave then 0.166 else math.min(0.27, s.tam.X * 0.46 / h))
			elseif nome == "cabeca" then math.min(0.157, s.tam.X * 0.34 / h)
			elseif nome:sub(1, 3) == "pe_" then 0.032
			else 0.053
		if nome:sub(1, 4) == "coxa" or nome:sub(1, 5) == "musc_" then raio = if e.tipo == "anta" then 0.157 else 0.11 end
		if nome:sub(1, 5) == "garra" then raio = 0.082 end
		if e.tipo == "tatu" and (i == r.raiz or nome == "peito") then raio = 0.414 end
		if nome:sub(1, 4) == "pena" then raio = 0.19 end
		if nome:sub(1, 3) == "asa" then raio = 0.142 end
		if nome:sub(1, 4) == "asa3" then
			local lado = if nome:sub(-1) == "e" then -1 else 1
			local ponta = cf * V(lado * (s.tam.X * 0.5 - math.abs(s.rep[i].X)), 0, 0)
			sobe = math.max(sobe, e.chao(ponta.X, ponta.Z) + 0.091 * h - ponta.Y)
		end
		if nome:sub(1, 6) == "orelha" then raio = if e.tipo == "bode" then 0.14 else 0.108 end
		if e.tipo == "jacare" and nome:sub(1, 4) == "coxa" then raio = 0.319 end
		if e.tipo == "tamandua" and nome:sub(1, 5) == "cauda" then raio = if nome == "cauda4" then 0.306 else 0.259 end
		local sola = s.solas[nome]
		if sola then
			local p = cf * (sola - s.rep[i])
			sobe = cantos(e, cf, nome, p, sobe)
			local margem = math.abs(cf.RightVector.Y) * h * r.largura + math.abs(cf.LookVector.Y) * (sola - s.rep[i]).Magnitude
			sobe = math.max(
				sobe,
				e.chao(p.X, p.Z) + margem + (if e.tipo == "tatu" or e.tipo == "guariba" then 0.024 else 0.012) * h - p.Y
			)
		end
		apoio[i] = e.chao(cf.X, cf.Z)
			+ raio * h
			+ (if e.tipo == "arara" then 0.012 elseif e.tipo == "jacare" then 0.025 else 0.006) * h
			- cf.Y
		sobe = math.max(sobe, apoio[i])
	end
	-- As patas e a cauda apoiadas fazem o tronco rolar junto.
	local momento = 0
	for _, j in r.juntas do
		j.apoio = math.clamp(apoio[j.fim] + 0.018 * h, 0, 0.12 * h)
		momento += j.m * j.apoio * (s.mundo[j.fim].Position - r.pos):Dot(base.RightVector)
	end
	r.omega += math.clamp(momento / (h * h), -0.4, 0.4) * dt * 12
	sobe += (folga[e.tipo] or 0) * h
	if sobe >= 0 then
		r.pos += V(0, sobe, 0)
		local atrito = math.exp(-10 * dt)
		local x, z = r.pos.X, r.pos.Z
		local l = h * 0.35
		local rampa = V(e.chao(x - l, z) - e.chao(x + l, z), 0, e.chao(x, z - l) - e.chao(x, z + l)) / (2 * l)
		local deslize = if rampa.Magnitude > 0.16 then rampa * math.max(0, 1 - r.t / 1.2) * dt * 23 else V()
		r.vel = V(r.vel.X * atrito, math.max(0, -r.vel.Y * 0.09), r.vel.Z * atrito) + deslize
	elseif boia then
		r.vel *= math.exp(-4 * dt)
	end
end

function R.passo(e, dt)
	local mem, s = e.mem, e.esq
	local morto = e.estado == "morto"
	local golpe = e.golpe
	local novo = golpe and golpe.n ~= mem.ultimoTombo and golpe.forca > 1 and e.relogio - golpe.t < 0.35
	if morto and mem.repouso then
		table.move(mem.repouso, 1, s.n, 1, s.giro)
		-- Uma ave pode tocar o solo antes de chegar a última amostra do servidor.
		s.desl[s.indice.raiz] = e.cf:PointToObjectSpace(mem.repouso.pos) - s.rep[s.indice.raiz]
		return true
	end
	if not morto then mem.repouso = nil end
	local r = mem.rag
	if not r and not morto and not novo then
		mem.embalo = e.vel
	end
	if novo or morto and (not r or not r.morto) then
		r = iniciar(e, morto, if novo or morto and golpe and e.relogio-golpe.t < .15 then golpe else nil)
		mem.rag = r
		if novo then mem.ultimoTombo = golpe.n end
	end
	if not r then return false end
	if not s.mundo[1] then Esq.resolver(s, e.cf) end
	r.t += dt
	local volta = if morto then 0 else math.clamp((r.t - (if r.ar then 0.26 else 0.46)) / 0.63, 0, 1)
	if volta >= 1 then
		mem.rag = nil
		return false
	end
	volta = volta * volta * (3 - 2 * volta)
	if volta == 0 then integrar(e, r, math.min(dt, 0.04)) end
	if volta > 0 then
		local modulo = if e.jeito.ave
			then (if game then require(script.Parent.Aves) else require("Aves"))
			else (if game then require(script.Parent.Patas) else require("Patas"))
		modulo.passo(e, dt)
	end
	for i = 1, s.n do
		local giro = r.giro[i]
		if i == r.raiz then giro = e.cf.Rotation:Inverse() * r.base * giro end
		if volta > 0 then
			-- A anta e o bode firmam o quadril antes de erguer o peito.
			local frente = e.tipo ~= "anta" and e.tipo ~= "bode"
			local nome = s.nomes[i]
			local adianta = nome == "peito" or nome:find("_f")
			local atraso = if adianta then 1 elseif nome:find("_t") or i == r.raiz then -1 else 0
			local peso = volta + (if frente then 1 else -1) * atraso * 0.78 * volta * (1 - volta)
			s.giro[i] = misturar(giro, s.giro[i], peso)
		else
			s.giro[i] = giro
		end
	end
	s.desl[r.raiz] = if volta == 0 then V() else s.desl[r.raiz]
	local desloc = e.cf:PointToObjectSpace(r.pos) - s.rep[r.raiz]
	s.desl[r.raiz] = desloc:Lerp(s.desl[r.raiz], volta)
	if volta > 0 then
		-- A interpolação de rotações descreve arcos. A sola pode passar
		-- abaixo do solo mesmo com os dois extremos da pose corretos.
		local sobe = 0
		for i, nome in s.nomes do
			if i ~= r.raiz then s.desl[i] = zero end
			if not r.apoios[i] then continue end
			local pai = if s.pai[i] > 0 then s.mundo[s.pai[i]] else e.cf
			local cf = pai * (s.giro[i] + (s.loc[i] + s.desl[i]))
			s.mundo[i] = cf
			if r.extremos[nome] then sobe = math.max(sobe, contato(e, cf, r.extremos[nome])) end
			local sola = s.solas[nome]
			if sola then
				local p = cf * (sola - s.rep[i])
				sobe = cantos(e, cf, nome, p, sobe)
				local margem = math.abs(cf.XVector.Y) * r.altura * r.largura
					+ math.abs(cf.ZVector.Y) * (sola - s.rep[i]).Magnitude
				sobe = math.max(
					sobe,
					e.chao(p.X, p.Z)
						+ margem
						+ r.altura * (if e.tipo == "jacare" then 0.018 elseif e.tipo == "arara" then 0.005 else 0.002)
						- p.Y
				)
			end
		end
		s.desl[r.raiz] += V(0, sobe + (folga[e.tipo] or 0) * r.altura * (1 - volta), 0)
	end
	if morto and r.t > 1.45 and math.abs(r.vel.Y) < 0.8 then
		mem.repouso = table.clone(s.giro)
		mem.repouso.pos = r.pos
		mem.rag = nil
	end
	return true
end
return R
