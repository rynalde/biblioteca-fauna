-- Batida e equilíbrio usam o mesmo ombro. A mão fecha por último.
local G = if game then require(game.ReplicatedStorage.Shared.Gestos) else require("Gestos")
local ler = G.ler
local E = if game then require(game.ReplicatedStorage.Shared.Esqueleto) else require("Esqueleto")
local Aves = {}
local V = Vector3.new
local sin, cos, limite = math.sin, math.cos, math.clamp
-- A pose chega limpa e cada junta recebe só um giro antes dos músculos.
local function girar(s, nome, giro)
	local i = s.indice[nome]
	if i then
		s.giro[i] = giro
	end
end
local function matriz(x, y, z)
	local a, b, c, d, f, g = cos(x), sin(x), cos(y), sin(y), cos(z), sin(z)
	return CFrame.fromMatrix(
		Vector3.zero,
		V(c * f, a * g + b * d * f, b * g - a * d * f),
		V(-c * g, a * f - b * d * g, b * f + a * d * g),
		V(d, -b * c, a * c)
	)
end
local A = if typeof(Vector3.zero) == "Vector3" then CFrame.Angles else matriz
-- Primeiro inclina a asa inteira, depois dobra a pena no eixo comprido.
local function ombro(y, z, x)
	local a, b, c, d, f, g = cos(x), sin(x), cos(y), sin(y), cos(z), sin(z)
	return CFrame.fromMatrix(
		Vector3.zero,
		V(c * f, g, -d * f),
		V(d * b - c * g * a, f * a, d * g * a + c * b),
		V(c * g * b + d * a, -f * b, c * a - d * g * b)
	)
end
local lados = { e = -1, d = 1 }

-- Nas quatro aves, a perna de repouso está no plano YZ e sai da raiz.
-- Resolver nesse plano evita recompor a hierarquia para cada pé.
local function orientar(x, dir, rep)
	local ort = x:Cross(dir)
	local u = rep.Unit
	return CFrame.fromMatrix(Vector3.zero, x, dir * u.Y - ort * u.Z, dir * u.Z + ort * u.Y)
end
local function plantar(s, cf, l, alvo, rotacao)
	local ia, ib, ic = s.indice["coxa_" .. l], s.indice["canela_" .. l], s.indice["pe_" .. l]
	local raiz = s.indice.raiz
	local quadril = s.rep[raiz] + s.desl[raiz] + s.giro[raiz] * s.loc[ia]
	local d = cf:PointToObjectSpace(alvo) - quadril
	local dist = d.Magnitude
	if dist < 0.0001 then
		return
	end
	local u = d / dist
	local eixo = Vector3.xAxis - u * u.X
	if eixo.Magnitude < 0.0001 then
		return
	end
	local x = eixo.Unit
	local a, b = s.loc[ib], s.loc[ic]
	local la, lb = a.Magnitude, b.Magnitude
	local r = limite(dist, math.abs(la - lb) + 0.0001, (la + lb) * 0.998)
	local frente = (la * la + r * r - lb * lb) / (2 * r)
	local joelho = u * frente + u:Cross(x) * math.sqrt(math.max(0, la * la - frente * frente))
	local coxa = orientar(x, joelho / la, a)
	local canela = orientar(x, (u * r - joelho) / lb, b)
	s.giro[ia] = s.giro[raiz]:Inverse() * coxa
	s.giro[ib] = coxa:Inverse() * canela
	local inversa = canela:Inverse()
	s.giro[ic] = if rotacao then inversa * rotacao else inversa
	s.desl[ic] = inversa * (u * (dist - r))
end

-- O pé gira com a rampa. Durante a fase de apoio, a orientação também
-- fica travada no mundo, inclusive se a ave mudar de rumo.
local function pisar(e, ponto, raio)
	local frente = e.cf.LookVector * raio
	local lado = e.cf.RightVector * raio
	local y = e.chao(ponto.X, ponto.Z)
	local function tangente(v)
		return V(v.X, limite(e.chao(ponto.X + v.X, ponto.Z + v.Z) - y, -raio, raio), v.Z)
	end
	local x, z = tangente(lado).Unit, -tangente(frente).Unit
	local cima = z:Cross(x).Unit
	return V(ponto.X, y, ponto.Z), CFrame.fromMatrix(Vector3.zero, x, cima, x:Cross(cima))
end

local function filtrar(m, mistura, chave, alvo)
	local atual = m[chave] or alvo
	local novo = atual + (alvo - atual) * mistura
	m[chave] = novo
	return novo
end

function Aves.passo(e, dt)
	local s, estado, t = e.esq, e.estado, e.relogio
	local arara, guara, ema = e.tipo == "arara", e.tipo == "guara", e.tipo == "ema"
	local pequeno = e.fase == "filhote"
	local voa = not ema and not pequeno and (estado == "voa" or estado == "plana" or estado == "ninho" and e.vel.Magnitude > 1)

	local berco = pequeno and estado == "mama"
	local m = e.mem.aves
	if not m then
		m = { ar = if voa then 1 else 0, ciclo = e.semente * 6.28, passo = 0, bico = 0, sono = 0, freio = 0, curva = 0 }
		e.mem.aves = m
	end
	-- O atributo do galho some antes da decolagem interpolada. Nesse
	-- intervalo, usar o último apoio, sem buscar o solo abaixo da copa.
	if e.galho then
		m.poleiro, m.eixo = e.galho, e.galhoRumo
	elseif voa or estado ~= "pousa" and estado ~= "dorme" and estado ~= "choca" and estado ~= "cuida" and estado ~= "ninho" then
		m.poleiro, m.eixo = nil, nil
	end
	local distancia = if m.poleiro then (e.cf.Position - m.poleiro).Magnitude else math.huge
	local galho = not voa and distancia < 0.7
	local mistura = 1 - math.exp(-dt * 10)
	local idade = t - e.desde
	local h = s.tam.Y
	local tranco, dor, dir, ferida = E.impacto(e)
	local vel = V(e.vel.X, 0, e.vel.Z).Magnitude
	local curva = limite(e.giro * 0.42, -0.65, 0.65)
	m.curva += (curva - m.curva) * mistura
	m.ar += ((if voa then 1 else 0) - m.ar) * (1 - math.exp(-dt * (if voa then 8 else 5)))
	m.sono += ((if estado == "dorme" then 1 else 0) - m.sono) * math.min(1, dt * 3)

	local frear = if e.galho then limite(1 - distancia / 7, 0, 1) else limite(1 - vel / 9, 0, 1) * limite(-e.vel.Y / 2, 0, 1)
	m.freio += ((if voa then frear elseif m.ar > 0.08 then m.freio else 0) - m.freio) * mistura
	local ar, freio = m.ar, m.freio
	-- A árvore oscila em torno da referência estática do servidor. Aplicar
	-- a diferença só ao esqueleto para não alimentar o filtro do trajeto.
	if distancia < 1.2 or m.oscilacao then
		local alvo = if distancia < 1.2 then (m.poleiro - e.cf.Position) * limite(1 - distancia / 1.2, 0, 1) * freio else Vector3.zero
		if galho then
			alvo = m.poleiro - e.cf.Position
		end
		local oscilacao = (m.oscilacao or Vector3.zero):Lerp(alvo, mistura)
		if oscilacao.Magnitude > 0.0001 then
			m.oscilacao = oscilacao
			E.empurrar(s, "raiz", e.cf:VectorToObjectSpace(oscilacao))
		else
			m.oscilacao = nil
		end
	end
	local garra = filtrar(m, mistura, "garra", if galho then 1 else 0)
	local recolhida = ar * (1 - freio)
	local exibe, luta = estado == "corteja", estado == "briga"
	local come = estado == "pasta" or estado == "bebe" or estado == "come"
	local pede = pequeno and (estado == "mama" or estado == "cuida" or estado == "pasta")
	local anda = if galho or berco then 0 else limite(vel / e.jeito.anda, 0, 1) * (1 - ar)
	local corrida = limite(vel / e.jeito.corre, 0, 1)
	local perna = s.rep[s.indice.coxa_e].Y
	local passada = perna * (1.32 + 0.64 * corrida)
	m.passo += (if voa then 0 else e.distancia or dt*vel) * 6.28318 / passada
	local impulso = filtrar(m, mistura, "impulso", if voa then math.max(limite(e.vel.Y / 13, 0, 1), 1 - ar) else 0)
	-- Em cruzeiro, cada remada é mais longa. Na arrancada, encurta.
	local ritmo = filtrar(m, mistura, "ritmo", 1.06 - 0.18 * corrida + 0.11 * impulso)
	m.ciclo += dt * ritmo * (if arara then 26 else guara and 18 or 14) * (if pequeno then 1.5 else 1)
	local fase = m.ciclo
	local clipe=G[e.tipo]
	local passadaAtual=m.passo/6.28318
	local carga=ler(clipe[1],2*passadaAtual)
	local remada=ler(clipe[2],fase/6.28318)
	local balanca=ler(G.transferir,passadaAtual)
	local plana = estado == "plana" and e.vel.Y < 2 and freio < 0.3
	local pausa = if plana
		then 1
		elseif guara or e.tipo == "carcara" then math.max(0, sin(t * 2.7 + e.semente * 6)) ^ 4 * (1 - impulso)
		else 0
	pausa = filtrar(m, mistura, "planeio", pausa)
	local batida = pausa * 0.06 * sin(t * 3) + (1 - pausa) * remada * (if arara then 0.68 else 0.92) * (1 + 0.23 * impulso)
	local sobe = (1 - pausa) * math.max(0, ler(G.transferir,fase/6.28318+.25))
	local balanco = filtrar(m, mistura, "balanco", if galho then sin(idade * 17) * math.exp(-idade * 3) else 0)
	local troca = if galho and estado == "pousa" then math.max(0, sin(t * 1.7 + e.semente * 6)) ^ 6 else 0
	local arruma = if galho and estado == "pousa" then math.max(0, sin(t * 1.7 + e.semente * 6 + 3)) ^ 6 else 0
	local mostra = if exibe
		then 0.56 + 0.22 * sin(t * 7)
		elseif luta or pede then 0.48 + 0.29 * sin(fase)
		elseif ema then math.abs(m.curva) * corrida
		else 0.26 * math.abs(balanco) + 0.14 * troca
	mostra = filtrar(m, mistura, "mostra", mostra)
	troca = filtrar(m, mistura, "troca", troca)
	arruma = filtrar(m, mistura, "arruma", arruma)
	local abre = ar + (1 - ar) * limite(mostra + 0.52 * math.max(0, tranco), 0, 1)
	local dobra = 1 - abre
	local baixa = if estado == "choca"
		then 0.078
		elseif estado == "descansa" then 0.19
		elseif estado == "alerta" then 0.09 * math.max(0, 1 - math.abs(idade - 0.39) * 6)
		else 0
	baixa = filtrar(m, mistura, "baixa", baixa)
	local salto = 0.31 * ar * (1 - ar) * impulso
	local impacto = if not voa and idade < .4 then ar * sin(idade * 8) else 0
	local mergulho = if come and not pede then (if estado == "bebe" then 1 else math.max(0, sin(t * 3 + e.semente * 5)) ^ 0.7) else 0
	m.bico += (mergulho - m.bico) * mistura
	local bico = m.bico
	local inclina = (if ema then -0.24 * corrida else 0)
		+ ar * ((if guara then -0.34 else -0.49) + freio * 0.78)
		- bico * (if guara then 0.535 else 0.59)
		- troca * (if arara then 0.76 else 0.13)
	local lado = -balanca * anda * (if arara then 0.21 else 0.054) - 0.3 * dir.X * tranco
	inclina -= dir.Z * tranco * 0.24
	local sobeCorpo = ar * (0.012 * pausa * sin(t * 3) - 0.039 * batida)
		+ salto - .077 * impacto
		- baixa
		- 0.085 * m.sono
		- 0.043 * math.abs(balanco)
		- anda * (0.018 + 0.023 * (1-carga))
		- (if guara then 0.06 else 0.1) * bico
		- 0.08 * tranco
	-- A bacia cede na descida e entre apoios de alturas diferentes.
	local desnivel = 0
	if not voa and not galho and not berco then
		for q in lados do
			local p = e.cf * s.solas["pe_" .. q]
			desnivel = math.min(desnivel, e.chao(p.X, p.Z) - e.cf.Y)
		end
	end
	local ajuste = filtrar(m, mistura, "piso", limite(desnivel, -perna * .25, 0))
	E.empurrar(
		s,
		"raiz",
		V(
			h * (troca * 0.077 + lado * 0.09),
			h * sobeCorpo + ajuste,
			-balanco * h * 0.083 + filtrar(m, mistura, "cuida", if estado == "cuida" then 0.22 * h else 0)
		)
	)
	girar(s, "raiz", A(inclina, if ema then 0.1 * anda * balanca else 0, m.curva * (ar + corrida * 0.42) + lado + 0.12 * balanco))
	local oferta = if estado == "cuida" then 0.72 + 0.35 * sin(t * 9) elseif luta then 0.34 * math.max(0, sin(t * 14)) else 0
	local alta = if estado == "alerta" or pede then 0.31 elseif ema then 0.12 * corrida else 0
	oferta = filtrar(m, mistura, "oferta", oferta)
	alta = filtrar(m, mistura, "alta", alta)
	-- Compensa a rolagem e a subida do peito sem tirar os gestos de alimentação.
	local banco = m.curva * (ar + corrida * .42) + lado + .12 * balanco
	local alvo = Vector3.zero
	if e.alvo and not come and m.sono < .2 then
		local d = e.cf:PointToObjectSpace(e.alvo) - s.rep[s.indice.cabeca]
		if d.Magnitude > .01 then
			alvo = V(limite(math.asin(limite(d.Unit.Y, -1, 1)), -.47, .44),
				limite(math.atan2(-d.X, -d.Z), -1.06, 1.06), 0)
		end
	end
	m.olhar, m.velOlhar = E.mola(m.olhar or Vector3.zero, m.velOlhar or Vector3.zero, alvo, 3.4, .91, dt)
	local reacao = V(-.32 * inclina - .13 * anda * balanca, .25 * m.curva, -.57 * banco)
	m.pescoco, m.velPescoco = E.mola(m.pescoco or reacao, m.velPescoco or Vector3.zero, reacao, 3.7, .74, dt)
	local pescoco = m.pescoco + m.olhar * .38
	E.empurrar(s, "pescoco1", V(0, h * (.024 * ar * batida - .48 * anda * (sobeCorpo + baixa)), -.038 * h * anda * carga))
	girar(
		s,
		"pescoco1",
		A(
			pescoco.X - bico * (if guara then 0.6 else 0.76) - ar * (if guara then 0.9 else 0.16) - oferta + alta - 0.6 * arruma,
			1.95 * m.sono + arruma + pescoco.Y,
			pescoco.Z
		)
	)
	girar(
		s,
		"pescoco2",
		A(
			-(if guara then 0.15 else 0.37) * bico + 0.12 * anda * balanca + 0.2 * ar,
			-0.14 * sin(t * 2) * (1 - ar) + 0.74 * m.sono + 0.68 * arruma,
			0
		)
	)
	girar(
		s,
		"cabeca",
		A(
			m.olhar.X * .62 - m.pescoco.X - .12 * anda * balanca + .48 * ar - .55 * ar * freio + (if guara then 0.2 else -0.56) * bico - 0.48 * m.sono - 0.84 * arruma + alta - 0.62 * troca,
			m.olhar.Y * .62 + (if e.alvo then 0 else .21 * sin(t * 2.8 + e.semente * 6) * (1 - ar)),
			-banco - m.pescoco.Z
		)
	)
	girar(
		s,
		"mandibula",
		A(if pede or luta or estado == "cuida" then -0.25 - 0.21 * sin(t * 13) else -(if guara then 0.06 else 0.1) * bico, 0, 0)
	)
	if estado == "ninho" and E.tem(s, "graveto") then
		E.empurrar(
			s,
			"graveto",
			V(
				0,
				if arara then -0.044 elseif guara then -0.083 elseif ema then -0.037 else -0.022,
				if arara then -0.094 elseif guara then -0.24 elseif ema then -0.15 else -0.1
			)
				* 3.57
				* e.k
		)
		girar(s, "graveto", A(0, 1.57, 0))
	end
	local leme = V(-inclina * .56 + .21 * freio * ar - .13 * balanco,
		-m.curva * .46 + .09 * sin(t * 3), -.21 * banco)
	m.cauda, m.velCauda = E.mola(m.cauda or leme, m.velCauda or Vector3.zero, leme, 2.8, .63, dt)
	girar(
		s,
		"cauda1",
		A(
			m.cauda.X + .09 * sin(fase - .8) * ar * (1 - pausa), m.cauda.Y, m.cauda.Z
		)
	)
	girar(s, "cauda2", A(0.12 * sin(fase - 1.7) * ar * (1 - pausa), 0, 0))
	local livre = limite(recolhida * 1.5, 0, 1)
	local a, b, c
	if livre > 0.001 then
		a, b, c = A(-1.04 * recolhida, 0, 0), A((if guara then -0.12 else 0.51) * recolhida, 0, 0), A(-0.52 * recolhida, 0, 0)
	end
	local dedos = A(-1.02 * garra - 0.42 * recolhida, 0, 0)
	for l, q in lados do
		local ang = ar * (batida * (1 - freio) + 0.95 * freio) + mostra * 0.56
		if q == ferida then ang -= ar * (0.25 * tranco + 0.09 * dor) end
		local recuo = ar * (0.1 + 0.14 * (1 - cos(fase)) * (1 - pausa))
		local torce = 1.571
		girar(s, "asa1_" .. l, ombro(-q * (1.571 * dobra + recuo), q * (ang - ((if arara then .297 elseif guara then .157 else .21) * dobra)), torce * dobra))
		local recolhe = ar * sobe * (1 - freio)
		girar(s, "asa2_" .. l, A(0, q * 0.38 * recolhe, q * 0.19 * ang))
		girar(
			s,
			"asa3_" .. l,
			A(0, -q * 0.76 * recolhe, -q * (0.38 * ang + 0.23 * cos(fase) * ar * (1 - pausa) + 0.1 * sin(t * 4) * ar))
		)
		if e.tipo == "carcara" then
			local recuo = V(-q * 0.077 * 3.57 * dobra * e.k, 0, 0)
			E.empurrar(s, "asa2_" .. l, recuo)
			E.empurrar(s, "asa3_" .. l, recuo)
		elseif arara or guara then
			E.empurrar(s, "asa2_" .. l, V(-q * 0.075 * 3.57 * dobra * e.k, 0, 0))
			E.empurrar(s, "asa3_" .. l, V(-q * 0.09 * 3.57 * dobra * e.k, 0, 0))
		end
		if pequeno then
			E.empurrar(s, "asa3_" .. l, -s.loc[s.indice["asa3_" .. l]] * 0.48)
		end
		girar(s, "pena_" .. l, A(0, q * (0.68 * dobra - 0.08 * abre), 0))
		girar(s, "leme_" .. l, A(0, q * (0.22 * abre + 0.32 * freio * ar), 0))
		girar(s, "garra_" .. l, dedos)
		local pe = "pe_" .. l
		local junta = s.rep[s.indice[pe]]
		-- Na freada a perna passa da pose livre ao apoio antes de tocar.
		if livre == 1 then
			m[l] = nil
		else
			-- O apoio fica no mundo até a ponta dos dedos deixar o chão.
			local u = (m.passo / 6.28318 + (if q < 0 then 0.5 else 0)) % 1
			local apoio = if ema and corrida > 0.5 then 0.38 else 0.52
			local v = math.max(0, (u - apoio) / (1 - apoio))
			local passo = if u < apoio then apoio * 0.5 - u else -apoio * 0.5 + apoio * v * v * (3 - 2 * v)
			local sobePe = ler(G.levantar,v) * anda * 0.12 + troca * (if q > 0 then 0.06 else 0) + arruma * (if q < 0 then 0.15 else 0)
			local sola = s.solas[pe]
			local alvo = e.cf * (sola + V(0, 0, -passo * passada * anda))
			local orientacao
			if voa then
				alvo = e.cf * junta + (m.oscilacao or Vector3.zero)
				m[l] = nil
			elseif galho or berco then
				local eixo = m.eixo or e.cf.RightVector
				if eixo:Dot(e.cf.RightVector) < 0 then
					eixo = -eixo
				end
				local trocaPe = if q > 0 then troca * h * 0.087 else 0
				alvo = (if berco then e.cf.Position else m.poleiro) + eixo * (junta.X + trocaPe) + V(0, junta.Y + h * sobePe, 0)
				m[l] = nil
			elseif u < apoio and anda > 0.08 then
				if not m[l] or (m[l] - alvo).Magnitude > perna * 0.44 then
					if not m[l] and e.pisou then e.pisou(e, alvo) end
					m[l], m[pe] = pisar(e, alvo, perna * .23)
				end
				orientacao = e.cf.Rotation:Inverse() * m[pe]
				alvo = m[l] + m[pe] * (junta - sola)
			else
				m[l] = nil
				local piso, giro = pisar(e, alvo, perna * .23)
				orientacao = e.cf.Rotation:Inverse() * giro
				alvo = piso + V(0, h * sobePe, 0) + giro * (junta - sola)
			end
			plantar(s, e.cf, l, alvo, orientacao)
		end
		if livre > 0.001 then
			local ia, ib, ic = s.indice["coxa_" .. l], s.indice["canela_" .. l], s.indice[pe]

			if livre == 1 then
				s.giro[ia], s.giro[ib], s.giro[ic] = a, b, c
			else
				s.giro[ia], s.giro[ib], s.giro[ic] = s.giro[ia]:Lerp(a, livre), s.giro[ib]:Lerp(b, livre), s.giro[ic]:Lerp(c, livre)
				s.desl[ic] *= 1 - livre
			end
		end
	end
end
return Aves
