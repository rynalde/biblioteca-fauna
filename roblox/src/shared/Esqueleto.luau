-- Contas do esqueleto dos bichos, sem nada do motor: serve ao jogo e ao "filme" fora do Studio (roblox/testes/filme.mjs).
-- Todo osso nasce alinhado aos eixos do bicho: X para a direita, Y para cima, -Z para a frente. `giro` é a rotação do osso
-- sobre a própria junta, no espaço do pai; `desl` empurra a junta, também no espaço do pai.
local E = {}
local V, C = Vector3.new, CFrame.new
local ZERO, UM = V(0, 0, 0), C(0, 0, 0)

-- m = Modelos3D[tipo]; k = escala do bicho.
function E.novo(m, k)
	local s = { k = k, n = #m.ossos, nomes = {}, indice = {}, pai = {}, rep = {}, loc = {}, giro = {}, desl = {}, mundo = {}, solas = {}, apoios = {}, contornos = {}, tam = V(m.tam[1], m.tam[2], m.tam[3]) * k }
	for i, o in m.ossos do
		s.nomes[i], s.indice[o[1]], s.pai[i] = o[1], i, o[2] + 1
		s.rep[i] = V(o[3], o[4], o[5]) * k
		s.loc[i] = if o[2] >= 0 then s.rep[i] - s.rep[o[2] + 1] else s.rep[i]
		s.giro[i], s.desl[i] = UM, ZERO
	end
	if m.cauda then s.cauda = V(m.cauda[1], m.cauda[2], m.cauda[3]) * k end -- da última junta da cauda até a ponta da malha
	for nome, p in m.solas or {} do s.solas[nome] = V(p[1], p[2], p[3]) * k end
	for nome, raio in m.apoios or {} do s.apoios[nome] = V(raio[1], 0, raio[2]) * k end
	for nome, pts in m.contornos or {} do
		local a = {}
		for _, p in pts do table.insert(a, V(p[1], p[2], p[3]) * k) end
		s.contornos[nome] = a
	end
	return s
end
-- Volta à pose de repouso. Chame no começo de cada quadro, antes de somar movimento.
function E.limpar(s)
	for i = 1, s.n do s.giro[i], s.desl[i] = UM, ZERO end
end
function E.girar(s, nome, cf) local i = s.indice[nome] if i then s.giro[i] = if s.giro[i] == UM then cf else s.giro[i] * cf end end
function E.empurrar(s, nome, v) local i = s.indice[nome] if i then s.desl[i] += v end end
function E.tem(s, nome) return s.indice[nome] ~= nil end

-- Guarda o lado atingido no instante do choque, antes que o bicho vire.
-- O tranco dura meio segundo. A proteção do lado dolorido dura mais.
function E.impacto(e)
	local g, m = e.golpe, e.mem.impacto
	if g and (not m or m.n ~= g.n) then
		local d = e.cf:VectorToObjectSpace(g.dir)
		m = { n = g.n, t = g.t, forca = g.forca, dir = d, lado = if d.X > 0 then -1 else 1 }
		e.mem.impacto = m
	end
	if not m then return 0, 0, ZERO, 0 end
	local tempo = math.max(0, e.relogio - m.t)
	local tranco = if tempo < 0.52 then m.forca * math.sin(tempo * 14) * math.exp(-6 * tempo) else 0
	local dor = math.clamp(m.forca * (1 - tempo / 6), 0, 1) * math.min(1, tempo * 8)
	return tranco, dor, m.dir, m.lado
end

-- Quadro do osso no mundo, com `base` no chão, embaixo do bicho. Sobe a corrente de pais; não depende de E.resolver.
function E.osso(s, base, nome)
	local i = if type(nome) == "string" then s.indice[nome] else nome
	-- Transladar a rotação evita criar e multiplicar uma matriz por ancestral.
	local cf = s.giro[i] + (s.loc[i] + s.desl[i])
	i = s.pai[i]
	while i > 0 do
		cf = (s.giro[i] + (s.loc[i] + s.desl[i])) * cf
		i = s.pai[i]
	end
	return base * cf
end
-- Todos de uma vez, em s.mundo.
function E.resolver(s, base)
	for i = 1, s.n do
		s.mundo[i] = (if s.pai[i] > 0 then s.mundo[s.pai[i]] else base) * (s.giro[i] + (s.loc[i] + s.desl[i]))
	end
	return s.mundo
end

-- Base ortonormal com X no rumo `d` e Z perto de `n`.
local function quadro(d, n)
	local x = d.Unit
	local z = n - x * n:Dot(x)
	z = if z.Magnitude > 1e-4 then z.Unit else x:Cross(V(0.3, 1, 0.2)).Unit
	return CFrame.fromMatrix(ZERO, x, z:Cross(x), z)
end
-- Perna de dois segmentos: gira `a` (coxa) e `b` (canela) até a junta de `c` (tornozelo) chegar em `alvo`, no mundo.
-- `lado` é o eixo do joelho no mundo (em geral, a direita do bicho). `dobra`: 1 joelho para a frente, -1 para trás; só vale se
-- a perna de repouso for reta, porque a dobra modelada manda. `rot` (opcional) é a rotação do pé no mundo.
-- Devolve quanto faltou para alcançar.
function E.perna(s, base, a, b, c, alvo, lado, dobra, rot)
	local ia, ib, ic = s.indice[a], s.indice[b], s.indice[c]
	local P = if s.pai[ia] > 0 then E.osso(s, base, s.pai[ia]) else base
	local H = P * (s.loc[ia] + s.desl[ia])
	local va, vb = s.loc[ib], s.loc[ic]
	local la, lb = va.Magnitude, vb.Magnitude
	local para = alvo - H
	local d = para.Magnitude
	if d < 1e-3 then return 0 end
	local dd = math.clamp(d, math.abs(la - lb) * 1.02 + 1e-3, (la + lb) * 0.998)
	local nr = va:Cross(vb)
	local X = V(1, 0, 0)
	-- Sinal da dobra: +1 quando o joelho vai para a frente (-Z).
	local sinal = if nr.Magnitude > 0.02 * la * lb then (if nr:Dot(X) < 0 then 1 else -1) else (dobra or 1)
	local nw = lado.Unit * -sinal
	local u = para.Unit
	nw = nw - u * nw:Dot(u)
	nw = if nw.Magnitude > 1e-4 then nw.Unit else u:Cross(V(0, 1, 0.01)).Unit
	local cosA = math.clamp((la * la + dd * dd - lb * lb) / (2 * la * dd), -1, 1)
	local alt = la * math.sqrt(1 - cosA * cosA)
	local K = H + u * (la * cosA) + u:Cross(nw) * alt
	local T = H + u * dd
	local nr0 = X * -sinal
	local Ra = quadro(K - H, nw) * quadro(va, nr0):Inverse()
	local Rb = quadro(T - K, nw) * quadro(vb, nr0):Inverse()
	s.giro[ia] = P.Rotation:Inverse() * Ra
	s.giro[ib] = Ra:Inverse() * Rb
	if rot then s.giro[ic] = Rb:Inverse() * rot.Rotation end
	return d - dd
end

-- Mola amortecida crítica ou não: x, v = E.mola(x, v, alvo, frequência em Hz, amortecimento, dt). Serve a número e a Vector3.
function E.mola(x, v, alvo, hz, amortece, dt)
	local w = hz * 6.28318
	local passos = math.max(1, math.ceil(dt * w / 0.6))
	dt /= passos
	for _ = 1, passos do
		v += ((alvo - x) * (w * w) - v * (2 * amortece * w)) * dt
		x += v * dt
	end
	return x, v
end
return E
