-- Roda uma cena com o corpo de verdade (client/Corpo) e escreve um quadro por linha: base e ossos, 12 números cada.
local Esq, Patas, Aves, Musculos, Ragdoll = M.Esqueleto, M.Patas, M.Aves, M.Musculos, M.Ragdoll
local cena = assert(M.Cenas[CENA], "cena desconhecida: " .. CENA)
local s = Esq.novo(MODELO, ESCALA)
local e = { tipo = TIPO, jeito = M.Jeitos[TIPO] or {}, esq = s, k = ESCALA, cf = CFrame.new(0, 0, 0), vel = Vector3.new(), acel = Vector3.new(), giro = 0, estado = "pasta", desde = 0, relogio = 0,
	fase = FASE, vigor = VIGOR, mem = {}, semente = 0.37, chao = cena.chao or function() return 0 end, agua = -999 }
local dt, total = 1 / (FPS or 60), cena.seg
local quadros = if CENA=="boteOnca" then math.floor(total/dt)+1 else QTD or 24
local antes, velAntes, rumoAntes = nil, nil, nil
local proximo, inicio, piorSalto, ultimo = 0, os.clock(), 0, nil
local apoioAnterior,desliza,erro,contatos={},0,0,0
local penetra,folga,deriva,medicao=0,0,0,0
local dedos={}
for pe,pontos in MODELO.dedos or {} do
	dedos[pe]={}
	for _,v in pontos do table.insert(dedos[pe],Vector3.new(unpack(v))*ESCALA-s.rep[s.indice[pe]]) end
end
-- Na dobra do tornozelo o vértice acompanha mais de um osso.
-- Ele pode se mover durante o apoio, mas também não pode entrar na terra.
local tornozelos={}
for _,q in MODELO.tornozelos or {} do
	local v=Vector3.new(unpack(q[1]))*ESCALA
	local partes={}
	for _,par in q[2] do
		local i,peso=par[1],par[2]
		table.insert(partes,{i,peso,v-s.rep[i]})
	end
	table.insert(tornozelos,partes)
end
local y0,y1,a0,a1=math.huge,-math.huge,math.huge,-math.huge
local n = math.floor(total / dt)
local medirOnca=TIPO=="onca" and (CENA=="corre" or CENA=="boteOnca")
local separacao,suspensao,erroOsso=math.huge,0,0
inicio=os.clock()
for i = 0, n do
	local estado = e.estado
	cena.passo(e, i * dt, dt)
	if cena.chao and e.estado ~= "voa" and e.estado ~= "plana" then e.cf = CFrame.new(0, cena.chao(e.cf.X, e.cf.Z) - e.cf.Y, 0) * e.cf end
	if e.estado ~= estado then e.desde = e.relogio end
	e.relogio += dt
	e.vel = if antes then (e.cf.Position - antes) / dt else Vector3.new()
	e.acel = if velAntes then e.acel:Lerp((e.vel - velAntes) / dt, 0.15) else Vector3.new()
	local _, rumo = e.cf:ToEulerAnglesYXZ()
	e.giro = if rumoAntes then ((rumo - rumoAntes + math.pi) % (2 * math.pi) - math.pi) / dt else 0
	antes, velAntes, rumoAntes = e.cf.Position, e.vel, rumo
	Esq.limpar(s)
	if not Ragdoll.passo(e, dt) then
		if e.jeito.ave then Aves.passo(e, dt) else Patas.passo(e, dt) end
		Musculos.passo(e, dt)
		if not SEM_CAUDA then M.Cauda.passo(e, dt) end
	end
	Esq.resolver(s, e.cf)
	if medirOnca then
		local inicioMedida=os.clock()
		local frente,tras,menor=-math.huge,math.huge,math.huge
		for j,b in e.mem.patas.patas do
			local pe=s.mundo[b.k]
			local z=e.cf:PointToObjectSpace(pe.Position).Z
			if j<=2 then frente=math.max(frente,z) else tras=math.min(tras,z) end
			for _,p in dedos[b.pe] do menor=math.min(menor,(pe*p).Y) end
			for _,osso in {b.j,b.k} do
				local tamanho=(s.mundo[osso].Position-s.mundo[s.pai[osso]].Position).Magnitude
				erroOsso=math.max(erroOsso,math.abs(tamanho-s.loc[osso].Magnitude))
			end
		end
		separacao=math.min(separacao,tras-frente)
		suspensao=math.max(suspensao,menor)
		medicao+=os.clock()-inicioMedida
	end
	if MEDIR and e.mem.patas then
		local leitura=os.clock()
		local r=s.mundo[s.indice.raiz]
		local y=r.Y-e.chao(r.X,r.Z)
		local ang=math.asin(r.LookVector.Y)
		y0,y1,a0,a1=math.min(y0,y),math.max(y1,y),math.min(a0,ang),math.max(a1,ang)
		for j,b in e.mem.patas.patas do
			local pe=s.mundo[b.k]
			local comprimento=s.loc[b.j].Magnitude+s.loc[b.k].Magnitude
			local minimo=math.huge
			local primeiro=apoioAnterior[j] or pe
			local pontos=dedos[b.pe] or {b.sola-s.rep[b.k]}
			for _,v in pontos do
				local p=pe*v
				minimo=math.min(minimo,p.Y-e.chao(p.X,p.Z))
				if b.apoio then
					local d=(p-primeiro*v).Magnitude
					desliza=math.max(desliza,d/comprimento)
					deriva=math.max(deriva,d)
				end
			end
			if DEPURA and minimo<-.0001 then print(i,b.pe,minimo,"arco",b.arco,"delta",pe.Position-b.alvo,"apoio",b.apoio,"alvo",b.alvo,"coxa",s.mundo[b.i].Position) end
			penetra=math.max(penetra,-minimo)
			if b.apoio then
				erro=math.max(erro,math.abs(minimo)/comprimento)
				folga=math.max(folga,minimo)
				apoioAnterior[j]=primeiro
				contatos+=1
			else apoioAnterior[j]=nil end
		end
		for _,partes in tornozelos do
			local p=Vector3.zero
			for _,q in partes do p+=(s.mundo[q[1]]*q[3])*q[2] end
			penetra=math.max(penetra,e.chao(p.X,p.Z)-p.Y)
		end
		medicao+=os.clock()-leitura
	end
	-- Tranco: quanto uma junta pula além do que o corpo andou, entre dois quadros.
	if ultimo then for j = 1, s.n do local q = ((e.cf:PointToObjectSpace(s.mundo[j].Position)) - ultimo[j]).Magnitude if q > piorSalto then piorSalto = q end end end
	ultimo = {}
	for j = 1, s.n do
		local p = s.mundo[j].Position
		assert(p.X == p.X and p.Y == p.Y and p.Z == p.Z, "junta sem número: " .. s.nomes[j] .. " em " .. i * dt)
		ultimo[j] = e.cf:PointToObjectSpace(p)
	end
	if CENA=="boteOnca" and e.ataque and not e.fechou then
		-- Desconta a abertura de repouso da corrida e mede a rotação real.
		local angulo = -s.giro[s.indice.mandibula]:ToEulerAnglesXYZ() - .08*e.mem.patas.bote
		if angulo>.3 then e.abriu=true end
		if e.abriu and angulo<.00001 then
			e.fechou=e.relogio-e.ataque
			print(string.format("mandíbula fechou %.1f ms após o contato nominal",(e.fechou-.3)*1000))
		end
	end
	if i >= proximo then
		proximo = math.min(n, proximo + n / (quadros - 1))
		local o = { string.format("%.2f %s", i * dt, e.estado) }
		local function por(c) for _, v in { c.Position, c.XVector, c.YVector, c.ZVector } do table.insert(o, string.format("%.4f %.4f %.4f", v.X, v.Y, v.Z)) end end
		por(e.cf)
		for j = 1, s.n do por(s.mundo[j]) end
		local ch = {}
		for q = -4, 4 do local p = e.cf * Vector3.new(0, 0, q * s.tam.Z * 0.35) table.insert(ch, string.format("%.3f", e.chao(p.X, p.Z))) end
		table.insert(o, table.concat(ch, " "))
		print("Q " .. table.concat(o, " "))
	end
end
if medirOnca then
	print(string.format("distância longitudinal %.3f, suspensão %.3f, erro de comprimento %.6f",separacao,suspensao,erroOsso))
	assert(erroOsso<.001,"perna esticou além da articulação")
	if FPS==60 and ESCALA==1 and FASE=="adulto" and VIGOR==1 then
		if CENA=="corre" then assert(separacao<0 and piorSalto<.545,"galope sem recolher ou com tranco")
		else assert(suspensao>.5 and piorSalto<.445,"bote sem suspensão ou com tranco") end
	end
end
if CENA=="boteOnca" then
	assert(e.fechou and math.abs(e.fechou-.3)<=dt+.00001,"mordida fora do quadro de contato")
end
print(string.format("custo %.3f ms por quadro em Luau puro; maior salto de uma junta entre quadros %.2f studs", (os.clock() - inicio - medicao) / (n + 1) * 1000, piorSalto))
if DEPURA then for p, sola in s.solas do local cf = s.mundo[s.indice[p]] local q = cf * (sola - s.rep[s.indice[p]]) print(p, q, "chao", e.chao(q.X, q.Z), "corpo", e.cf) end end

if MEDIR and e.mem.patas then
	print(string.format("apoios %d deslize %.4f%% solo %.4f%% altura %.3f inclinacao %.2f",contatos,100*desliza,100*erro,y1-y0,math.deg(a1-a0)))
	print(string.format("máximos em studs: deriva %.5f penetração %.5f folga %.5f",deriva,penetra,folga))
	assert(contatos>0 and desliza<.03 and erro<.02 and penetra<.005*ESCALA and y1-y0>.001 and a1-a0>.001,"apoio ou tronco fora do limite")
end
