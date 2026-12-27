-- Corda: só a conta, sem nada do motor. Roda no aparelho de cada um; o servidor nunca vê isto.
-- Dois estados, com passagem suave entre eles pela tensão (caminho entre as pontas / comprimento):
--   frouxa    partículas com Verlet, muitos passos curtos por quadro e restrição de distância (PBD);
--   esticada  segmentos retos pelo caminho mais curto, dobrando nas quinas do que estiver no meio.
-- Quem usa entrega as formas em volta (`formas`), a altura do chão e a da água; quem desenha lê `c.p`.
local V = Vector3.new
local sqrt, abs, max, min, floor = math.sqrt, math.abs, math.max, math.min, math.floor
local ZERO = Vector3.zero
local K = {}
K.GRAVIDADE = 110
K.FROUXA, K.ESTICADA = 0.955, 0.995 -- tensão em que a passagem começa e termina

-- FORMAS -----------------------------------------------------------------------------------------
-- Caixa ou cilindro em pé, com a distância até a superfície (SDF) e as quinas onde a corda dobra.
-- `n` da quina aponta para fora: a corda passa a um raio da superfície.
function K.caixa(cf, tam)
	local x, y, z, c = cf.XVector, cf.YVector, cf.ZVector, cf.Position
	local hx, hy, hz = tam.X / 2, tam.Y / 2, tam.Z / 2
	local f = { c = c, x = x, y = y, z = z, hx = hx, hy = hy, hz = hz, alcance = sqrt(hx * hx + hy * hy + hz * hz), quinas = {} }
	for _, a in { -1, 1 } do
		for _, b in { -1, 1 } do
			table.insert(f.quinas, { p = c + x * hx * a + z * hz * b, d = y, m = hy, n = x * a + z * b })
			table.insert(f.quinas, { p = c + x * hx * a + y * hy * b, d = z, m = hz, n = x * a + y * b })
			table.insert(f.quinas, { p = c + y * hy * a + z * hz * b, d = x, m = hx, n = y * a + z * b })
		end
	end
	return f
end
function K.cilindro(cf, raio, alto) -- em pé no eixo Y de `cf`
	local x, y, z, c = cf.XVector, cf.YVector, cf.ZVector, cf.Position
	local f = { c = c, x = x, y = y, z = z, raio = raio, hy = alto / 2, alcance = sqrt(raio * raio + alto * alto / 4), quinas = {} }
	local fora = 1 / math.cos(math.pi / 8) -- oito quinas por fora: o lado entre duas encosta no círculo
	for i = 0, 7 do
		local n = (x * math.cos(i * math.pi / 4) + z * math.sin(i * math.pi / 4)) * fora
		table.insert(f.quinas, { p = c + n * raio, d = y, m = alto / 2, n = n })
	end
	return f
end

-- Distância até a superfície (negativa por dentro) e a direção para fora.
local function distancia(f, p)
	local d = p - f.c
	local x, y, z = d:Dot(f.x), d:Dot(f.y), d:Dot(f.z)
	if f.raio then
		local r = sqrt(x * x + z * z)
		local a, b = r - f.raio, abs(y) - f.hy
		local lado = if r > 1e-4 then (f.x * x + f.z * z) / r else f.x
		local topo = if y < 0 then -f.y else f.y
		if a > 0 and b > 0 then
			local l = sqrt(a * a + b * b)
			return l, (lado * a + topo * b) / l
		end
		if a > b then return a, lado end
		return b, topo
	end
	local a, b, c = abs(x) - f.hx, abs(y) - f.hy, abs(z) - f.hz
	if a <= 0 and b <= 0 and c <= 0 then
		if a >= b and a >= c then return a, if x < 0 then -f.x else f.x end
		if b >= c then return b, if y < 0 then -f.y else f.y end
		return c, if z < 0 then -f.z else f.z
	end
	local u, v, w = max(a, 0), max(b, 0), max(c, 0)
	local l = sqrt(u * u + v * v + w * w)
	return l, (f.x * (if x < 0 then -u else u) + f.y * (if y < 0 then -v else v) + f.z * (if z < 0 then -w else w)) / l
end
K.distancia = distancia

-- Trecho de `a` até `b` que fica dentro da forma, engordada de `folga`: entrada e saída de 0 a 1, ou nil.
local function atravessa(f, a, b, folga)
	local o, d = a - f.c, b - a
	local t0, t1 = 0, 1
	local oy, dy, hy = o:Dot(f.y), d:Dot(f.y), f.hy + folga
	if abs(dy) < 1e-7 then
		if abs(oy) > hy then return nil end
	else
		local u, v = (-hy - oy) / dy, (hy - oy) / dy
		if u > v then u, v = v, u end
		t0, t1 = max(t0, u), min(t1, v)
		if t0 >= t1 then return nil end
	end
	local ox, dx, oz, dz = o:Dot(f.x), d:Dot(f.x), o:Dot(f.z), d:Dot(f.z)
	if f.raio then
		local r = f.raio + folga
		local A, B, C = dx * dx + dz * dz, ox * dx + oz * dz, ox * ox + oz * oz - r * r
		if A < 1e-9 then return if C > 0 then nil else t0, t1 end
		local D = B * B - A * C
		if D <= 0 then return nil end
		D = sqrt(D)
		t0, t1 = max(t0, (-B - D) / A), min(t1, (-B + D) / A)
		if t0 >= t1 then return nil end
		return t0, t1
	end
	local hx, hz = f.hx + folga, f.hz + folga
	if abs(dx) < 1e-7 then
		if abs(ox) > hx then return nil end
	else
		local u, v = (-hx - ox) / dx, (hx - ox) / dx
		if u > v then u, v = v, u end
		t0, t1 = max(t0, u), min(t1, v)
		if t0 >= t1 then return nil end
	end
	if abs(dz) < 1e-7 then
		if abs(oz) > hz then return nil end
	else
		local u, v = (-hz - oz) / dz, (hz - oz) / dz
		if u > v then u, v = v, u end
		t0, t1 = max(t0, u), min(t1, v)
		if t0 >= t1 then return nil end
	end
	return t0, t1
end
K.atravessa = atravessa

-- CORDA --------------------------------------------------------------------------------------------
-- `o`: a (ponta presa), b (outra ponta, ou nil se solta, e aí `rumo` diz para onde ela é jogada), L, n (partículas), raio, boia, duro (0 a 1, resiste a dobrar), barriga.
function K.nova(o)
	local n = o.n or 24
	local c = { n = n, L = o.L, vao = o.L / (n - 1), raio = o.raio or 0.09, p = table.create(n), q = table.create(n), boia = o.boia, duro = o.duro,
		peso = o.peso or 1, amortece = o.amortece or 0.006, formas = {}, solo = {}, h = 1 / 360, fixos = {}, trechos = {}, k = 0, r = 0, quieta = 0, dorme = false, vento = ZERO }
	local b = o.b or o.a + (o.rumo or V(1, 0, 0)) * o.L * 0.98
	local reta = (b - o.a).Magnitude
	-- Nasce já com a barriga que o comprimento pede, para não cair de repente.
	local cai = sqrt(max(0, o.L * o.L - reta * reta)) * 0.45
	for i = 1, n do
		local u = (i - 1) / (n - 1)
		-- Um fio de cabelo fora da reta: corda perfeitamente alinhada empilha em vez de dobrar.
		c.p[i] = o.a:Lerp(b, u) + V(math.sin(i * 2.4), 0, math.cos(i * 1.7)) * 0.01 - V(0, 4 * u * (1 - u) * cai, 0)
		c.q[i], c.solo[i] = c.p[i], -1e4
	end
	K.prender(c, { { s = 0, p = o.a, nome = "a" }, if o.b then { s = o.L, p = o.b, nome = "b" } else nil })
	return c
end

-- Pontos presos, em ordem ao longo da corda: { s = distância desde a ponta a, p = lugar, nome }. As dobras que já existem ficam
-- com o trecho a que pertencem: segurar no meio parte a corda em duas sem desenrolar nada, e soltar junta de novo.
local VAGA = 0.6 -- duas mãos nunca ficam mais perto que isto na corda
function K.prender(c, lista)
	table.sort(lista, function(a, b) return a.s < b.s end)
	for i = 2, #lista do lista[i].s = max(lista[i].s, lista[i - 1].s + VAGA) end
	for i = #lista, 1, -1 do lista[i].s = min(lista[i].s, if lista[i + 1] then lista[i + 1].s - VAGA else c.L) end
	local dobras, fixos, trechos = {}, c.fixos, c.trechos
	for i, t in c.trechos do
		local de, ate = c.fixos[i], c.fixos[i + 1]
		local anda, antes = 0, de.p
		for _, d in t.dobras do
			anda += (d.p - antes).Magnitude
			antes = d.p
			d.s = de.s + (ate.s - de.s) * min(1, anda / max(t.anda or 1, 1e-3))
			table.insert(dobras, d)
		end
	end
	for _, f in lista do
		local velho = K.fixo(c, f.nome)
		f.antes = velho and velho.antes or f.p
	end
	c.fixos, c.trechos = lista, {}
	for i = 1, #lista - 1 do
		-- Cada trecho continua com a tensão que aquele pedaço da corda já tinha.
		local meio, k = (lista[i].s + lista[i + 1].s) / 2, c.k
		for j, t in trechos do if fixos[j].s <= meio and meio <= fixos[j + 1].s then k = t.k end end
		local t = { dobras = {}, k = k, r = 0, anda = 0 }
		for _, d in dobras do if d.s > lista[i].s and d.s <= lista[i + 1].s then table.insert(t.dobras, d) end end
		c.trechos[i] = t
	end
	c.dorme, c.quieta = false, 0
end
function K.fixo(c, nome) for i, f in c.fixos do if f.nome == nome then return f, i end end end
function K.mover(c, nome, p)
	local f = K.fixo(c, nome)
	if not f then return end
	if c.dorme then
		-- Dormindo, o lugar guardado não muda: senão um passo bem lento nunca acordava a corda e ela ficava para trás.
		if (f.p - p).Magnitude < 0.02 then return end
		c.dorme, c.quieta = false, 0
	end
	f.p = p
end
-- A mão escorrega ao longo da corda, sem passar pela mão vizinha. Devolve onde ela ficou.
function K.deslizar(c, nome, s)
	local f, i = K.fixo(c, nome)
	if not f then return s end
	local a, b = c.fixos[i - 1], c.fixos[i + 1]
	s = math.clamp(s, if a then a.s + VAGA else 0, if b then max(b.s - VAGA, if a then a.s + VAGA else 0) else c.L)
	if abs(s - f.s) > 1e-3 then f.s = s c.dorme, c.quieta = false, 0 end
	return s
end
-- Vira a corda do avesso: a ponta `b` passa a ser a `a`. Nada muda de lugar no mundo.
function K.virar(c)
	local n = c.n
	for _, l in { c.p, c.q, c.solo } do
		for i = 1, floor(n / 2) do l[i], l[n + 1 - i] = l[n + 1 - i], l[i] end
	end
	local function avesso(l) for i = 1, floor(#l / 2) do l[i], l[#l + 1 - i] = l[#l + 1 - i], l[i] end end
	avesso(c.fixos)
	avesso(c.trechos)
	for _, t in c.trechos do avesso(t.dobras) end
	for _, f in c.fixos do
		f.s = c.L - f.s
		f.nome = if f.nome == "a" then "b" elseif f.nome == "b" then "a" else f.nome
	end
	c.dorme, c.quieta = false, 0
end
-- Dá ou recolhe corda (linha de pesca): as partículas são as mesmas, o vão entre elas é que muda.
function K.comprida(c, L)
	if abs(L - c.L) < 0.01 then return end
	local k = L / c.L
	for _, f in c.fixos do f.s *= k end
	c.L, c.vao = L, L / (c.n - 1)
	c.dorme, c.quieta = false, 0
end
function K.acordar(c) c.dorme, c.quieta = false, 0 end

-- CAMINHO -------------------------------------------------------------------------------------------
-- Ponto da quina que deixa A-ponto-B mais curto: a quina vira o eixo e os dois lados abrem num plano só.
local function naQuina(e, A, B, raio)
	local base = e.p + e.n * raio
	local a, b = A - base, B - base
	local ua, ub = a:Dot(e.d), b:Dot(e.d)
	local da, db = (a - e.d * ua).Magnitude, (b - e.d * ub).Magnitude
	local u = if da + db < 1e-6 then ua else ua + (ub - ua) * da / (da + db)
	return base + e.d * math.clamp(u, -e.m - raio, e.m + raio)
end
local function dobrar(c, f, A, B, k, chao)
	local melhor, nota
	for _, e in f.quinas do
		local P = naQuina(e, A, B, c.raio)
		if chao and P.Y < chao(P.X, P.Z) + c.raio * 0.5 then continue end
		local a, b = atravessa(f, A, P, -0.01) == nil, atravessa(f, P, B, -0.01) == nil
		if not a and not b then continue end
		local n = (P - A).Magnitude + (B - P).Magnitude + (if a and b then 0 else 1000)
		-- Corda frouxa decide o lado pelo lugar por onde ela já passa.
		if k < 1 then
			local perto = math.huge
			for i = 1, c.n, 2 do perto = min(perto, (c.p[i] - P).Magnitude) end
			n += 2 * (1 - k) * perto
		end
		if not nota or n < nota then melhor, nota = { p = P, quina = e, forma = f }, n end
	end
	return melhor
end
-- A dobra sobra quando a corda, solta dela, não encosta mais na forma.
local function sobra(d, A, B)
	if atravessa(d.forma, A, B, 0) then return false end
	local v = B - A
	local perto = A + v * math.clamp((d.p - A):Dot(v) / max(v:Dot(v), 1e-6), 0, 1)
	return atravessa(d.forma, d.p, perto, -0.01) == nil
end
local MAX_DOBRAS = 14
local function caminho(c, t, A, B, chao)
	local q = t.dobras
	-- Enrolar e desenrolar: as dobras escorregam na quina, saem quando sobram e entram quando um trecho corta uma forma.
	for _ = 1, 2 do for i, d in q do d.p = naQuina(d.quina, if i > 1 then q[i - 1].p else A, if q[i + 1] then q[i + 1].p else B, c.raio) end end
	local i = 1
	while i <= #q do
		if not c.tem[q[i].forma] or sobra(q[i], if i > 1 then q[i - 1].p else A, if q[i + 1] then q[i + 1].p else B) then table.remove(q, i) i = max(1, i - 1) else i += 1 end
	end
	i = 0
	local vezes = 0
	while i <= #q and vezes < 10 do
		local a, b = if i > 0 then q[i].p else A, if q[i + 1] then q[i + 1].p else B
		local perto, forma = 2, nil
		for _, f in c.formas do
			local t0 = atravessa(f, a, b, -0.02)
			-- Ponta amarrada por dentro da própria forma não conta.
			if t0 and t0 < perto and not (i == 0 and distancia(f, A) < 0) and not (i == #q and distancia(f, B) < 0) then perto, forma = t0, f end
		end
		local d = if forma and #q < MAX_DOBRAS then dobrar(c, forma, a, b, t.k, chao) else nil
		if d then
			table.insert(q, i + 1, d)
			vezes += 1
		else
			i += 1
		end
	end
	local anda, antes = 0, A
	for _, d in q do anda += (d.p - antes).Magnitude antes = d.p end
	t.anda = anda + (B - antes).Magnitude
end
-- Lugares das partículas `i0` a `i1` na corda esticada. A partícula mais perto de cada dobra fica em cima dela.
local reta = {}
local function esticar(c, t, de, ate)
	local s0, s1, vao = de.s, ate.s, c.vao
	local escala = t.anda / max(s1 - s0, 1e-4)
	local pontos, m = t.dobras, 1
	local A, B = de.p, if pontos[1] then pontos[1].p else ate.p
	local inicio, longo = 0, (B - A).Magnitude
	local i0, i1 = math.ceil(s0 / vao - 1e-6) + 1, min(c.n, floor(s1 / vao + 1e-6) + 1)
	for i = i0, i1 do
		local s = ((i - 1) * vao - s0) * escala
		while s > inicio + longo and m <= #pontos do
			inicio += longo
			A, m = B, m + 1
			B = if pontos[m] then pontos[m].p else ate.p
			longo = (B - A).Magnitude
		end
		reta[i] = if longo > 1e-5 then A:Lerp(B, min(1, (s - inicio) / longo)) else B
	end
	local anda, antes = 0, de.p
	for _, d in pontos do
		anda += (d.p - antes).Magnitude
		antes = d.p
		local i = floor((s0 + anda / max(escala, 1e-4)) / vao + 0.5) + 1
		if i > i0 and i < i1 then reta[i] = d.p end
	end
	return i0, i1
end

-- PARTÍCULAS ----------------------------------------------------------------------------------------
local pares, elos = {}, {}
local function vizinhos(c, dt, subs)
	table.clear(pares)
	table.clear(elos)
	if #c.formas == 0 then return end
	local base, corre = c.raio + 0.5 + 25 * dt, 0
	for i = 1, c.n do
		local v = c.p[i] - c.q[i]
		corre = max(corre, v:Dot(v))
	end
	-- Quanto mais depressa a corda vem, de mais longe a forma já conta.
	local folga = base + sqrt(corre) * subs
	for _, f in c.formas do
		local r = f.alcance + folga
		local r2, antes = r * r, false
		for i = 1, c.n do
			local d = c.p[i] - f.c
			local perto = d:Dot(d) < r2 and distancia(f, c.p[i]) < folga
			if perto then table.insert(pares, f) table.insert(pares, i) end
			if (perto or antes) and i > 1 then table.insert(elos, f) table.insert(elos, i - 1) end
			antes = perto
		end
	end
end

local function simular(c, dt, subs, agua)
	local p, q, solo, n, vao, raio = c.p, c.q, c.solo, c.n, c.vao, c.raio
	local h = dt / subs
	-- O passo mudou de tamanho: a velocidade guardada na posição anterior acompanha.
	local muda = h / c.h
	if abs(muda - 1) > 0.01 then for i = 1, n do q[i] = p[i] - (p[i] - q[i]) * muda end end
	c.h = h
	local queda = (V(0, -K.GRAVIDADE, 0) + c.vento / c.peso) * (h * h)
	local fica, teto = 1 - c.amortece, 130 * h
	local fixos, vao2 = c.fixos, vao * 2 * (c.duro or 0)
	local ultimo = fixos[#fixos]
	local solta = ultimo.s < c.L - 1e-4
	local guia, segue, segues = c.guia, c.segue or 0, c.segues -- `segues`: uma força por partícula (cauda dos bichos)
	local corre = c.corre or 0
	for _, f in fixos do if f.antes then corre = max(corre, (f.p - f.antes).Magnitude / dt) end end
	local voltas = if corre > 8 then 3 else 1 -- puxão e chicotada pedem mais acerto
	vizinhos(c, dt, subs)
	for passo = 1, subs do
		local u = passo / subs
		for i = 1, n do
			local x = p[i]
			local v = (x - q[i]) * fica
			local rapido = v:Dot(v)
			if rapido > teto * teto then v *= teto / sqrt(rapido) end
			q[i] = x
			x += v + queda
			if agua and x.Y < agua then
				-- Dentro da água: freia e, se a fibra boia, sobe até a flor.
				x -= v * 0.05
				if c.boia then x += V(0, min((agua - x.Y) * 0.2, 0.02) - queda.Y, 0) end
			end
			if guia then x += (guia[i] - x) * (if segues then segues[i] else segue) end
			p[i] = x
		end
		-- Distância entre vizinhos, uma ida ou uma volta por passo: muitos passos curtos valem mais que muitas voltas num passo só.
		local i0, i1, anda = 1, n - 1, 1
		if passo % 2 == 0 then i0, i1, anda = n - 1, 1, -1 end
		for _ = 1, voltas do
			for i = i0, i1, anda do
				local d = p[i + 1] - p[i]
				local l = d.Magnitude
				if l > 1e-6 then
					d *= (l - vao) / l * 0.5
					p[i] += d
					p[i + 1] -= d
				end
			end
			i0, i1, anda = i1, i0, -anda
		end
		if vao2 > 0 then
			for i = 1, n - 2 do
				local d = p[i + 2] - p[i]
				local l = d.Magnitude
				if l < vao2 and l > 1e-6 then
					d *= (l - vao2) / l * 0.25
					p[i] += d
					p[i + 2] -= d
				end
			end
		end
		-- Contato. Primeiro a varredura do lugar anterior até o atual, depois a distância até a superfície.
		for k = 1, #pares, 2 do
			local f, i = pares[k], pares[k + 1]
			local x, de = p[i], q[i]
			local v = x - de
			if v:Dot(v) > raio * raio * 0.5 then
				local t0 = atravessa(f, de, x, raio)
				if t0 and t0 > 0 then
					local bate = de + v * t0
					local _, nn = distancia(f, bate)
					local resto = x - bate
					x = bate + resto - nn * resto:Dot(nn)
				end
			end
			local d, nn = distancia(f, x)
			if d < raio then
				x += nn * (raio - d)
				local w = x - de
				q[i] = de + (w - nn * w:Dot(nn)) * 0.12 -- atrito
			end
			p[i] = x
		end
		-- O elo entre duas partículas também não atravessa poste nem parede fina: sai pelo lado de onde veio.
		for k = 1, #elos, 2 do
			local f, i = elos[k], elos[k + 1]
			local a, b = p[i], p[i + 1]
			local t0, t1 = atravessa(f, a, b, raio * 0.7)
			if not t0 or t0 <= 0 or t1 >= 1 then continue end
			local m = (t0 + t1) / 2
			local _, nn = distancia(f, q[i]:Lerp(q[i + 1], m))
			local ny = abs(nn:Dot(f.y))
			local fundo = ny * f.hy + (if f.raio then f.raio * sqrt(max(0, 1 - ny * ny)) else abs(nn:Dot(f.x)) * f.hx + abs(nn:Dot(f.z)) * f.hz)
			local falta = fundo + raio - (a:Lerp(b, m) - f.c):Dot(nn)
			if falta <= 0 then continue end
			falta = min(falta, vao) / ((1 - m) * (1 - m) + m * m)
			p[i] = a + nn * (falta * (1 - m))
			p[i + 1] = b + nn * (falta * m)
		end
		for i = 1, n do
			local x = p[i]
			local g = solo[i] + raio
			if x.Y < g then
				local de = q[i]
				p[i] = V(x.X, g, x.Z)
				q[i] = V(de.X + (x.X - de.X) * 0.12, min(de.Y, g), de.Z + (x.Z - de.Z) * 0.12)
			end
		end
		-- Pontas e pegada: a corda inteira vai atrás delas, e nenhuma partícula fica mais longe do que o pedaço de corda permite.
		for _, f in fixos do
			local lugar = if f.antes then f.antes:Lerp(f.p, u) else f.p
			local s = f.s / vao
			local i = min(n - 1, floor(s) + 1)
			local w = s - (i - 1)
			local d = (lugar - p[i]:Lerp(p[i + 1], w)) / ((1 - w) * (1 - w) + w * w)
			p[i] += d * (1 - w)
			p[i + 1] += d * w
			if f.leve then continue end
			for j = 1, n do
				local arco = abs((j - 1) * vao - f.s)
				local v = p[j] - lugar
				local l2 = v:Dot(v)
				if l2 > arco * arco and arco > 1e-4 then p[j] = lugar + v * (arco / sqrt(l2)) end
			end
			-- Puxão forte: cada partícula segue a da frente, a partir da mão, até achar um elo no tamanho certo. A posição anterior vai
			-- junto, para o acerto não virar velocidade.
			for lado = -1, 1, 2 do
				local j = if lado < 0 then i else i + 1
				while j + lado >= 1 and j + lado <= n do
					local v = p[j + lado] - p[j]
					local l = v.Magnitude
					if l <= vao * 1.12 then break end
					v *= vao * 1.1 / l - 1
					p[j + lado] += v
					q[j + lado] += v
					j += lado
				end
			end
		end
	end
	-- O acerto das mãos vem por último e pode ter empurrado alguém para dentro da parede ou do chão. A posição anterior vai junto.
	for k = 1, #pares, 2 do
		local f, i = pares[k], pares[k + 1]
		local d, nn = distancia(f, p[i])
		if d < raio then
			nn *= raio - d
			p[i] += nn
			q[i] += nn
		end
	end
	for i = 1, n do
		local falta = solo[i] + raio - p[i].Y
		if falta > 0 then
			local v = V(0, falta, 0)
			p[i] += v
			q[i] += v
		end
	end
	for _, f in fixos do f.antes = f.p end
	return solta
end

-- PASSO --------------------------------------------------------------------------------------------------
-- `subs`: passos curtos num quadro de 60 por segundo; quadro mais comprido ganha mais, para o passo não crescer.
-- `mundo`: { chao(x, z) ou nil, agua (altura) ou nil }. Devolve true se algo mudou de lugar.
local vazio = {}
function K.passo(c, dt, subs, mundo)
	mundo = mundo or vazio
	if c.dorme or dt <= 0 then return false end
	dt = min(dt, 1 / 15)
	subs = math.clamp(math.ceil(subs * dt * 60 - 0.1), 2, 12)
	local chao, fixos, trechos = mundo.chao, c.fixos, c.trechos
	if c.formasDe ~= c.formas then
		c.formasDe, c.tem = c.formas, {}
		for _, f in c.formas do c.tem[f] = true end
	end
	local cheia, tenso, pico = #trechos > 0 and fixos[#fixos].s >= c.L - 1e-4, 0, 0
	for i, t in trechos do
		local de, ate = fixos[i], fixos[i + 1]
		caminho(c, t, de.p, ate.p, chao)
		t.r = t.anda / max(ate.s - de.s, 1e-3)
		local x = math.clamp((t.r - K.FROUXA) / (K.ESTICADA - K.FROUXA), 0, 1)
		x = x * x * (3 - 2 * x)
		t.k += math.clamp(x - t.k, -dt * 6, dt * 9)
		if t.k < 1 then cheia = false end
		tenso, pico = max(tenso, t.k), max(pico, t.r)
	end
	c.k, c.r = tenso, pico
	-- O chão embaixo muda devagar: metade das partículas por vez, e um quarto com a corda esticada.
	if chao then
		local salto = if cheia then 4 else 2
		c.vez = ((c.vez or 0) + 1) % salto
		for i = 1 + c.vez, c.n, salto do c.solo[i] = chao(c.p[i].X, c.p[i].Z) end
	end
	if not cheia then
		simular(c, dt, subs, mundo.agua)
	else
		for _, f in fixos do f.antes = f.p end
	end
	local corre = 0
	for i, t in trechos do
		if t.k <= 0 then continue end
		local i0, i1 = esticar(c, t, fixos[i], fixos[i + 1])
		for j = i0, i1 do
			local x = reta[j]
			if chao and x.Y < c.solo[j] + c.raio then x = V(x.X, c.solo[j] + c.raio, x.Z) end
			local antes = c.p[j]
			local novo = if t.k >= 1 then x else antes:Lerp(x, t.k)
			c.p[j] = novo
			-- Trazida para a reta sem ganhar velocidade.
			c.q[j] += novo - antes
			if cheia then corre = max(corre, (novo - antes).Magnitude / dt) c.q[j] = novo end
		end
	end
	if not cheia then for i = 1, c.n do corre = max(corre, (c.p[i] - c.q[i]).Magnitude / c.h) end end
	c.corre = corre
	-- Parada por meio segundo, dorme até alguém mexer numa ponta.
	c.quieta = if corre < 0.35 then c.quieta + dt else 0
	if c.quieta > 0.5 then
		c.dorme = true
		for i = 1, c.n do c.q[i] = c.p[i] end
	end
	return true
end

-- USO ------------------------------------------------------------------------------------------------------
-- O que segura um ponto preso: última dobra de cada lado e quanto de corda ainda sobra a partir dela.
function K.limites(c, nome)
	local f, i = K.fixo(c, nome)
	if not f then return vazio end
	-- As duas respostas moram no próprio ponto: isto roda todo quadro e não pode criar tabela.
	local r = f.limites
	if not r then r = {} f.limites = r end
	local n = 0
	for lado = -1, 1, 2 do
		local t = c.trechos[if lado < 0 then i - 1 else i]
		local outro = c.fixos[i + lado]
		if not t or not outro then continue end
		local d = if lado < 0 then t.dobras[#t.dobras] else t.dobras[1]
		local ancora = if d then d.p else outro.p
		n += 1
		local l = r[n]
		if not l then l = {} r[n] = l end
		l.lado, l.ancora, l.livre, l.k, l.r, l.quem = lado, ancora, abs(f.s - outro.s) - (t.anda - (f.p - ancora).Magnitude), t.k, t.r, if d then nil else outro.nome
	end
	for j = n + 1, #r do r[j] = nil end
	return r
end
-- Ponto mais perto na corda: fração do comprimento (0 a 1), lugar e distância.
function K.perto(c, x)
	local melhor, t, lugar = math.huge, 0, c.p[1]
	for i = 1, c.n - 1 do
		local a, d = c.p[i], c.p[i + 1] - c.p[i]
		local u = math.clamp((x - a):Dot(d) / max(d:Dot(d), 1e-6), 0, 1)
		local y = a + d * u
		local l = (x - y).Magnitude
		if l < melhor then melhor, t, lugar = l, (i - 1 + u) / (c.n - 1), y end
	end
	return t, lugar, melhor
end
-- Lugar e direção na fração `t`, pela curva que passa pelas partículas (Catmull-Rom).
function K.em(c, t)
	local s = math.clamp(t, 0, 1) * (c.n - 1)
	local i = min(c.n - 1, floor(s) + 1)
	local u, p = s - (i - 1), c.p
	local b, d = p[i], p[i + 1]
	local a, e = p[i - 1] or b * 2 - d, p[i + 2] or d * 2 - b
	local m0, m1 = (d - a) / 2, (e - b) / 2
	local u2, u3 = u * u, u * u * u
	local lugar = b * (2 * u3 - 3 * u2 + 1) + m0 * (u3 - 2 * u2 + u) + d * (3 * u2 - 2 * u3) + m1 * (u3 - u2)
	local rumo = b * (6 * u2 - 6 * u) + m0 * (3 * u2 - 4 * u + 1) + d * (6 * u - 6 * u2) + m1 * (3 * u2 - 2 * u)
	return lugar, if rumo.Magnitude > 1e-5 then rumo.Unit else V(0, -1, 0)
end
function K.comprimento(c)
	local s = 0
	for i = 1, c.n - 1 do s += (c.p[i + 1] - c.p[i]).Magnitude end
	return s
end
return K
