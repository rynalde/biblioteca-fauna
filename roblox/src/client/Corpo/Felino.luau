-- Poses locais dos clipes. Os contatos usam o mesmo resolvedor das outras espécies.
local clips=if game then require(game.ReplicatedStorage.Shared.AcoesOnca) else require("AcoesOnca")
local E=if game then require(game.ReplicatedStorage.Shared.Esqueleto) else require("Esqueleto")
local Felino={}
local V=Vector3.new
local zero=V()
-- Monta XYZ uma vez, sem compor três quadros intermediários.
local function A(x,y,z)
	local a,b,c,d,f,g=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z)
	return CFrame.fromMatrix(zero,V(c*f,a*g+b*d*f,b*g-a*d*f),
		V(-c*g,a*f-b*d*g,b*f+a*d*g),V(d,-b*c,a*c))
end
local sin, tau, limite = math.sin, 2*math.pi, math.clamp
local function unidade(x) return limite(x,0,1) end
local function mistura(a,b,t) return a+(b-a)*t end
local function peso(m,n,sim,k)
	m[n] = mistura(m[n] or 0,if sim then 1 else 0,k)
	return m[n]
end

local graus=math.pi/1800
local function aplicar(e,m,dt,nome,u,ciclo)
	local s=e.esq
	local valores=m.canais
	if not valores then
		valores=table.create(s.n*6,0)
		m.canais=valores
		m.pernas={}
		for _,b in m.patas do m.pernas[b.i],m.pernas[b.j],m.pernas[b.k]=true,true,true end
		m.origem=table.clone(valores)
		m.zeros=table.clone(valores)
	end
	if nome~=m.nome then
		table.move(valores,1,#valores,1,m.origem)
		m.troca=if m.nome then 0 else 1
		m.nome=nome
	end
	m.troca=math.min(1,m.troca+dt*(if nome=="dormir" or nome=="repouso" then 2.8 elseif e.ataque and e.relogio-e.ataque<.5 then 23 else 7))
	local t=if ciclo then (u%1)*4 else unidade(u)*3
	local a=math.floor(t)
	local b=if ciclo then (a+1)%4 else math.min(3,a+1)
	local f=t-a
	if not ciclo then f=f*f*(3-2*f) end
	table.move(m.zeros,1,#valores,1,valores)
	local dados=clips[nome]
	for i=1,#dados,5 do
		valores[dados[i]]=mistura(dados[i+a+1],dados[i+b+1],f)
	end
	if m.troca<1 then
		local blend=m.troca*m.troca*(3-2*m.troca)
		for i=1,#valores do valores[i]=mistura(m.origem[i],valores[i],blend) end
	end
	return valores
end
local function escolher(e,m,v,dt)
	local est=e.estado
	local tempo=e.relogio-(e.desde or 0)
	local golpe=e.tipoGolpe or "bote"
	local t=if e.ataque then e.relogio-e.ataque else 10
	if t>=0 and t<.56 then
		if t<.3 then
			if golpe~="bote" then return golpe,t/.3 end
			if t<.06 then return "preparar",t/.06 end
			return "saltar",(t-.06)/.24
		end
		if t<.34 then return "contato",0 end
		if e.errou then return if t<.46 then "derrapar" else "recompor",(t-.34)/.22 end
		return "pousar",(t-.34)/.22
	end
	if e.golpe and e.relogio-e.golpe.t<.35 then return "pancada",(e.relogio-e.golpe.t)/.35 end
	if est=="dorme" or est=="descansa" then
		m.dormiu=true
		if tempo<.7 and (not m.deitado or m.nome=="deitar") then return "deitar",tempo/.7 end
		m.deitado=true
		return if est=="descansa" then "repouso" else "dormir",e.relogio*.28,true
	elseif m.dormiu then
		m.deitado=nil
		if tempo<.48 and v<3 then return "levantar",tempo/.48 end
		m.dormiu=nil
	end
	if est=="arranhar" then return "arranhar",e.relogio*1.5,true end
	if est=="bebe" then return "beber",e.relogio*1.3,true end
	if est=="come" or est=="pasta" then return "comer",e.relogio*.93,true end
	if est=="alerta" then return "alerta",tempo*.45,true end
	if est=="caca" then return "rosnar",tempo*.9,true end
	if est=="ronda" then return "espreitar",m.fase,true end
	if est=="bote" and v<5 then return "circular",m.fase,true end
	if est=="fuga" and tempo<.28 then return "recuar",tempo/.28 end
	if v<.7 and math.abs(e.giro)>.4 then return if e.giro>0 then "virarE" else "virarD",m.fase,true end
	if m.impulso>.45 and v<10 then return "arrancar",unidade(v/10) end
	if m.impulso<-.4 and v<8 then return "frear",1-v/8 end
	if v<.55 then return "parada",e.relogio*.31+e.semente,true end
	return if m.galope>.42 then "galope" elseif m.trote>.48 then "trote" else "anda",m.fase,true
end
-- Limita a velocidade angular depois da IK, inclusive quando a pata volta
-- ao solo. A translação da escápula preserva a posição da sola apoiada.
local function traco(a,r)
	return a.YVector:Dot(r.YVector)+a.XVector:Dot(r.XVector)+a.ZVector:Dot(r.ZVector)
end
local function limitar(s,b,passo,livre)
	local i,j,k=b.i,b.j,b.k
	local a,c,p=s.giro[i],s.giro[j],s.giro[k]
	if b.ultimaCoxa then
		-- A canela só gira no eixo X.
		local minimo=math.min(traco(b.ultimaCoxa,a),1+2*b.ultimaCanela.YVector:Dot(c.YVector),traco(b.ultimoPe,p))
		if minimo<1+2*math.cos(passo) then
			-- A mesma fração nas três juntas evita descarregar todo o giro no punho.
			local f=passo/math.acos(limite((minimo-1)*.5,-1,1))
			local u,v=b.ultimaCoxa:Lerp(a,f),b.ultimaCanela:Lerp(c,f)
			if livre then
				p=b.ultimoPe:Lerp(p,f)
			else
				p=(u*v):ToObjectSpace(a*c*p)
				s.desl[i]+=a*(s.loc[j]+c*s.loc[k])-u*(s.loc[j]+v*s.loc[k])
			end
			a,c=u,v
			s.giro[i],s.giro[j],s.giro[k]=a,c,p
		end
	end
	b.ultimaCoxa,b.ultimaCanela,b.ultimoPe=a,c,p
end
function Felino.passo(e,dt,iniciar,plantar,plano,apoiarCauda,ponta)
	local s,cf,tipo,estado=e.esq,e.cf,e.tipo,e.estado
	local m=e.mem.patas or iniciar(e)
	local h,p=m.altura,{1.13,.21,.08,12}
	local t=e.relogio+e.semente*6
	local velho,filho=e.fase=="idoso",e.fase=="filhote"
	local agua=0
	local _,dor=E.impacto(e)
	local v=math.sqrt(e.vel.X^2+e.vel.Z^2)
	local k=1-math.exp(-dt*9)
	local deita=peso(m,"deita",estado=="dorme" or estado=="descansa",1-math.exp(-dt*3))
	local sono=peso(m,"sono",estado=="dorme",1-math.exp(-dt*4))
	local espreita=peso(m,"espreita",estado=="ronda" or estado=="caca",k)
	local raspa=peso(m,"raspa",estado=="arranhar",k)
	local empina=raspa*.63
	local bote=peso(m,"bote",estado=="bote",k)
	local voo,atras,ataca,pouso=0,0,0,0
	local varre,ergue,transfere=0,0,0
	local mao=e.tipoGolpe=="direita" or e.tipoGolpe=="esquerda"
	if e.ataque then
		local lance=(e.relogio-e.ataque)/.3
		local salto=not e.tipoGolpe or e.tipoGolpe=="bote" or e.tipoGolpe=="investida"
		if mao then
			-- Eleva por fora e cruza o eixo no contato aos 300 ms.
			transfere=sin(math.pi*unidade(lance/1.35))^2
			ergue=sin(math.pi*.5*unidade((lance-.12)/.56))^2
				* (1-sin(math.pi*.5*unidade((lance-1.04)/.76))^2)
			varre=unidade((lance-.57)/.56)
			varre=varre*varre*(3-2*varre)
		end
		if salto then
			voo=sin(math.pi*unidade((lance-.12)/1.09))^2
			atras=sin(math.pi*unidade((lance-.33)/1.15))^2
		end
		ataca=sin(math.pi*.5*unidade((lance-.2)/.8))^2*(1-sin(math.pi*.5*unidade((lance-1)/.42))^2)
		pouso=sin(math.pi*unidade((lance-1.1)/.55))^2
	end
	local salta=voo
	local pula,ferida=if filho then 1.3 else 1,1+math.floor(e.semente*4)%4
	m.curva=mistura(m.curva or 0,math.min(4,math.abs(e.giro)),1-math.exp(-dt*15))
	local girando=m.curva*s.tam.Z*.26*(1-deita)
	local marcha=unidade((v+girando)/(h*1.2))
	m.movimento=mistura(m.movimento,marcha,k)
	local anda=m.movimento*(1-deita)
	local caminhada=e.jeito.anda or 4
	m.trote=mistura(m.trote or 0,unidade((v-caminhada*.86)/(caminhada*.83)),k)
	local trote=m.trote
	m.galope=mistura(m.galope or 0,unidade((v-p[4]*.7)/(p[4]*.45)),k)
	local galope=m.galope
	local felino=tipo=="onca"
	local perfil={.64,.21}
	local apoio=mistura(perfil[1],.49,trote)-(if felino then .29 else .22)*galope
	local passo=h*p[1]*(1.18+.42*trote+1.26*galope)*(if velho then .88 else 1)
	if felino then passo*=1+.44*galope end
	-- Encurta a passada nas curvas apertadas para a pata de fora não atrasar.
	passo/=1+math.min(.28,girando*.14)
	local hz=((if e.distancia then e.distancia/dt else v)+girando)/passo
	local mancando=math.min(.85,math.max(.62*dor,.55-e.vigor)+(if velho then .15 else 0))
	-- Preserva ao menos um quadro no ar ao arrancar ou cair a taxa de atualização.
	m.fase=(m.fase+math.min(dt*hz,.34,apoio*.96))%1
	local fase=m.fase*tau
	local corrida=anda*galope*(1-voo)
	local recolhe=corrida*math.max(0,sin(fase-.38))^2
	local estende=corrida*math.max(0,-sin(fase-.38))^2
	m.giro=mistura(m.giro,limite(e.giro,-2,2),k)
	m.impulso=mistura(m.impulso,limite(e.acel:Dot(cf.LookVector)/36,-1,1),k)
	local quadril=s.rep[s.indice.raiz]
	local frente,tras=cf*s.rep[s.indice.coxa_fd],cf*quadril
	local chao=e.chao
	local fundo=chao(tras.X,tras.Z)
	local rampa=limite(math.atan2(chao(frente.X,frente.Z)-fundo,quadril.Z-s.rep[s.indice.coxa_fd].Z),-.55,.55)
	local nome,u,ciclo=escolher(e,m,v,dt)
	local canais=aplicar(e,m,dt,nome,u,ciclo)
	local escala=h/520
	local altura=fundo-cf.Y
	for i=1,s.n do
		local j=(i-1)*6
		local x,y,z=canais[j+1],canais[j+2],canais[j+3]
		if (x~=0 or y~=0 or z~=0) and not m.pernas[i] then s.giro[i]=A(x*graus,y*graus,z*graus) end
		if canais[j+4]~=0 or canais[j+5]~=0 or canais[j+6]~=0 then
			s.desl[i]=V(canais[j+4]*escala,canais[j+5]*escala,canais[j+6]*escala)
		end
	end
	altura+=s.desl[s.indice.raiz].Y
	if e.alvo and deita<.05 then
		local d=cf:PointToObjectSpace(e.alvo)
		m.olhar=mistura(m.olhar or 0,limite(math.atan2(-d.X,-d.Z),-.75,.75),k)
		E.girar(s,"pescoco",A(0,m.olhar*.65,0))
		E.girar(s,"cabeca",A(0,m.olhar*.35,0))
	end
	m.atraso=mistura(m.atraso or 0,m.giro,1-math.exp(-4*dt))
	if m.atraso~=0 then
		local atraso=A(0,-.08*m.atraso,0)
		for i=1,4 do E.girar(s,"cauda"..i,atraso) end
	end
	-- Primeiro decide os contatos. Depois a garupa e a cernelha recebem a carga.
	local cargaF,cargaT,quedaF,quedaT=0,0,0,0
	local limiteF,limiteT=math.huge,math.huge
	local eixo=cf.LookVector
	local curso=if v>.05 then V(e.vel.X,0,e.vel.Z)/v else zero
	m.impacto=0
	for i,b in m.patas do
		local f=i<=2
		local atraso=mistura(perfil[2],.5,trote)
		local desloca=if f then 0 else atraso
		if b.lado>0 then desloca+=.5 end
		-- Encurta a distância entre as duas mãos no galope.
		local par=.065
		local q=(m.fase+mistura(desloca,(if f then 0 else .49)+(if b.lado>0 then par else 0),galope))%1
		local u=unidade((q-apoio)/(1-apoio))
		local arco=sin(u*math.pi)
		local ref=cf*b.sola
		local alvo=ref
		if not b.fixo then b.fixo=ref b.inicial=true end
		if v+girando>.05 then
			local anterior=b.fixo
			local distancia=(b.fixo-ref).Magnitude
			if u==0 and not b.saida and not b.curtou and ((b.inicial and q>.07 and distancia>h*.34) or distancia>h*(.67-.23*unidade(math.abs(e.giro)*.4))) then
				-- No primeiro arranque a pata já estava no chão. Encerra esse apoio
				-- com uma passada curta em vez de puxar o quadril para trás.
				b.saida=b.fixo
				b.curtou=q
				b.inicial=false
			end
			if b.curtou then
				if q<b.curtou or (q~=b.curtou and b.anterior and q<b.anterior-.5) then b.curtou=nil
				else
					u=limite((q-b.curtou)/(1-b.curtou),.08,1)
					arco=sin(u*math.pi)
				end
			end
			if u>0 or b.curtou then
				local destino=ref+curso*(passo*(apoio*.5+1-q))
				b.saida=b.saida or b.fixo
				alvo=b.saida:Lerp(destino,u*u*(3-2*u))
				b.fixo=alvo
			else
				if b.saida then
					b.fixo=ref+curso*(passo*(apoio*.5-q))
					b.inicial=false
					m.impacto+=anda
				end
				b.saida=nil
				alvo=b.fixo
			end
			-- A fase inicial pode cair no meio do balanço. Limita o avanço
			-- até o pouso e firma a sola onde chegou, inclusive na troca de marcha.
			if felino and alvo~=anterior then
				local delta=alvo-anterior
				local maximo=(h*4.4+v*1.84)*dt
				if delta.Magnitude>maximo then
					alvo=anterior+delta.Unit*maximo
					b.fixo=alvo
				end
			end
		else
			if b.fixo then
				alvo=b.fixo
			end
			b.saida=nil
		end
		b.anterior=q
		b.carga=if u==0 and q<apoio then sin(math.pi*q/apoio)*anda else 0
		local levanta=arco*marcha*h*p[2]*anda*pula*(if i==ferida then 1-.65*mancando else 1)
		if filho then levanta*=1+.22*sin(t*8+i) end
		local ataque=if f then raspa*(.58+.21*sin(t*10+b.lado*1.57)) else 0
		if f and (not mao or (e.tipoGolpe=="direita")== (b.lado>0)) then
			ataque+=ataca*(if mao then .12 elseif e.tipoGolpe=="mordida" then .06 else .31)
		end
		if deita>0 then
			alvo=alvo:Lerp(ref+cf.RightVector*(b.lado*h*(if f then -.045 else .18)),deita)
		end
		if estado=="bote" and arco>0 and not e.ataque then
			local lateral=curso:Dot(cf.RightVector)
			alvo+=cf.LookVector*(h*.17*arco*lateral*b.lado)
		end
		local dobra=if f then .52+.12*sono else .25
		alvo+=cf.LookVector*h*(dobra*deita+ataque*(if felino then 1.15 else .54))
		if felino and (corrida>0 or voo>0 or atras>0 or ataca>0) then
			local lado=if f then 1 else -1
			-- O salto substitui a passada. Somar as duas trajetórias faz a
			-- pata recolher e esticar de novo enquanto o corpo está no ar.
			local solta=math.max(voo,atras,if mao then 0 else ataca)
			alvo=alvo:Lerp(ref,solta)
			levanta*=1-solta
			local alcance=(estende*.24-recolhe*.51)*arco*(1-solta)
			local salto=if f then .44*voo else -.52*atras
			alvo+=cf.LookVector*h*(alcance*lado+salto)
			alvo+=cf.RightVector*h*b.lado*(if f then .13*voo else .16*recolhe*arco)
			levanta+=h*(if f then .38*voo else .28*atras)+h*arco*(.10*recolhe+.09*estende)
		end
		if mao and f and ergue>0 and (e.tipoGolpe=="direita")==(b.lado>0) then
			alvo=alvo:Lerp(ref,ergue)+cf.RightVector*(b.lado*h*ergue*(.32-.88*varre))
				+cf.LookVector*(h*ergue*(.5+.56*varre))
			ataque=ergue*(.98-.12*varre)
			levanta*=1-ergue
		end
		-- Orientação livre da perna anima a passada antes de projetar a sola.
		local gesto=canais[(b.i-1)*6+1]*graus
		local dobraJoelho=canais[(b.j-1)*6+1]*graus
		alvo+=cf.LookVector*h*(.05*gesto+.04*dobraJoelho)*arco*anda
		local y=chao(alvo.X,alvo.Z)+levanta+h*(ataque+salta*.4+(if f then empina else 0))
		alvo=V(alvo.X,y,alvo.Z)
		if agua>.001 then alvo=alvo:Lerp(ref+V(0,altura+.44*h,0)-cf.LookVector*h*.46,agua) end
		b.apoio=(u==0 or v+girando<=.05) and (f or atras<.001) and ataque<.001 and salta<.001 and agua<.001 and empina<.001 and deita<.001
		b.arco=arco*anda
		local angulo=rampa-.26*arco*anda
		angulo+=graus*canais[(b.k-1)*6+1]*arco*.14
		local rot=if angulo==0 then cf else cf*A(angulo,0,0)
		if b.apoio then
			if not b.pouso then
				b.soltar=nil
				plantar(b,cf,V(alvo.X,chao(alvo.X,alvo.Z),alvo.Z),chao)
				-- Depois de um golpe a pata pousa fora da passada. O próximo passo sai de onde ela está.
				b.fixo=V(alvo.X,b.fixo.Y,alvo.Z)
				-- Só soa a sola que saiu mesmo do chão; acertar o apoio parado não é passo.
				if b.voou and e.pisou then e.pisou(e,alvo) end
				b.voou=nil
			end
			alvo,rot=b.pouso,b.plano
		else
			-- Quando o corpo vira sobre uma sola fixa, solte a orientação
			-- aos poucos. Copiar a nova direção no primeiro quadro torcia o pé.
			if b.pouso and b.plano.LookVector:Dot(cf.LookVector)<.987 then
				b.soltar=b.plano
				b.tempoLivre=0
			end
			b.pouso=nil
			if b.soltar then
				b.tempoLivre+=dt
				local f=unidade(b.tempoLivre/.105+u*.5)
				rot=b.soltar:Lerp(rot,f*f*(3-2*f))
				if f>=1 then b.soltar=nil end
			end
			if u>.3 then b.voou=true end
			if deita<.001 then
				-- Ao sair do apoio, o dedo mais baixo ainda precisa passar pelo solo. Nadando no raso também.
				local ponta=rot.ZVector*b.raio.Z
				local lado=rot.RightVector*b.raio.X
				local folga=math.max(chao(alvo.X+ponta.X,alvo.Z+ponta.Z)-ponta.Y,
					chao(alvo.X-ponta.X,alvo.Z-ponta.Z)+ponta.Y)
				if alvo.Y-folga<b.raio.X*.65 then
					for _,v in {lado,-lado,ponta+lado,ponta-lado,lado-ponta,-lado-ponta} do
						folga=math.max(folga,chao(alvo.X+v.X,alvo.Z+v.Z)-v.Y)
					end
				end
				alvo=V(alvo.X,math.max(alvo.Y,folga+.004),alvo.Z)
			end
		end
		b.rot=rot
		b.alvo=alvo+rot:VectorToWorldSpace(b.offset)
		if b.apoio then
			local pouso=unidade(1-q/apoio)*anda
			local teto=b.alvo.Y+math.sqrt(math.max(0,b.alcance^2-((b.alvo-cf*s.rep[b.i]):Dot(eixo))^2))-s.rep[b.i].Y-cf.Y
			if f then
				limiteF=math.min(limiteF,teto)
				cargaF+=b.carga
				quedaF=math.max(quedaF,pouso)
			else
				limiteT=math.min(limiteT,teto)
				cargaT+=b.carga
				quedaT=math.max(quedaT,pouso)
			end
		end
	end
	local vao=quadril.Z-s.rep[s.indice.coxa_fd].Z
	local trasY=math.min(altura+h*(.035*cargaT-.065*quedaT),limiteT)
	local frenteY=math.min(altura+math.sin(rampa)*vao+h*(.032*cargaF-.082*quedaF),limiteF)
	-- Uma pata sozinha não pode puxar o ventre através do chão.
	trasY=math.max(trasY,altura-.115*h)
	frenteY=math.max(frenteY,altura+math.sin(rampa)*vao-.135*h)
	local alisa=1-math.exp(-dt*28)
	local folga=if felino then h*(.05+.18*math.max(voo,atras,pouso,corrida)) else .05*h
	m.tras=math.min(trasY+folga,mistura(m.tras or trasY,trasY,alisa))
	m.frente=math.min(frenteY+folga,mistura(m.frente or frenteY,frenteY,alisa))
	local pitch=limite(math.asin(limite((m.frente-m.tras)/vao,-.64,.64)),-.64,.64)
	-- Aplica a correção de altura antes de resolver as pernas.
	local i=s.indice.raiz
	local desloca=s.desl[i]
	s.desl[i]=V(desloca.X,m.tras,desloca.Z-.12*h*ataca)
	E.girar(s,"raiz",A(pitch,0,m.giro*.075*anda))
	if m.giro~=0 then
		E.girar(s,"lombo",A(0,.06*m.giro,0))
		E.girar(s,"peito",A(0,.075*m.giro,0))
	end
	local ladoGolpe=if e.tipoGolpe=="direita" then 1 else -1
	s.desl[s.indice.peito]+=V(-ladoGolpe*h*.14*transfere,-h*(.06*pouso+.06*varre*ergue),h*(.13*recolhe-.09*estende-.07*ataca))
	local raiz=E.osso(s,cf,"raiz")
	if ponta and agua<.98 then apoiarCauda(s,cf,raiz,ponta,chao) end
	local il,ip=s.indice.lombo,s.indice.peito
	local peito=raiz*(s.giro[il]+s.loc[il])*(s.giro[ip]+s.loc[ip]+s.desl[ip])
	for i,b in m.patas do
		local pai=if i<=2 then peito else raiz
		if i<=2 then
			local sobeEscapula=.05*b.arco-.018*b.carga
			if b.lado==ladoGolpe then
				sobeEscapula+=ergue*(.25-.14*varre)
			else
				b.carga+=.65*transfere
			end
			if felino then sobeEscapula+=.105*espreita-.035*pouso end
			s.desl[b.i]=V(0,h*sobeEscapula,-h*.045*b.arco)
		end
		if b.apoio or (b.arco>0 and (not felino or corrida<.2 and salta<.01 and atras<.01) and agua<.001 and deita<.001) then
			-- A escápula desliza sobre o tórax quando o chão foge da passada.
			local delta=pai:PointToObjectSpace(b.alvo)-s.loc[b.i]-s.desl[b.i]
			local excesso=delta.Magnitude-b.alcance
			if excesso>0 then s.desl[b.i]+=delta.Unit*excesso end
		end
		do
			if ergue>0 and i<=2 and b.lado==ladoGolpe then
				-- Conserva espaço para o cotovelo quando o punho cruza o peito.
				local delta=pai:PointToObjectSpace(b.alvo)-s.loc[b.i]-s.desl[b.i]
				local sobe=math.max(0,delta.Y+.12*h)
				if sobe>0 then b.alvo-=pai.UpVector*sobe end
			end
			plano(s,b,pai,b.alvo,b.rot)
			limitar(s,b,math.min(.38+.09*galope,dt*(if e.ataque then 20 else 14+24*galope)),ergue>0 and i<=2 and b.lado==ladoGolpe)
			-- Contração excêntrica ao absorver, extensão ao levantar.
			local flexao=1-s.giro[b.j].YVector.Y
			local choque=if i<=2 then pouso*.77 else recolhe*.38+.48*espreita
			local tensao=limite(b.carga+.34*flexao-.44*b.arco+choque,-.42,1.32)
			b.tensao=mistura(b.tensao or 0,tensao,1-math.exp(-dt*18))
			local lado=b.lado
			local d=b.tensao*h
			local id=if lado==1 then "_d" else "_e"
			-- A pele em volta da coxa escorrega com ela, sem girar nem subir.
			local meio=s.giro[b.i].YVector*(-.7*b.a)
			E.empurrar(s,(if i<=2 then "musc_ombro" else "musc_anca")..id,V(meio.X*.5,0,meio.Z)+s.desl[b.i]*.6)
			if i<=2 then
				E.empurrar(s,"musc_escapula"..id,V(.014*lado*d,h*.055*b.arco+.036*d,-h*.03*b.arco))
				E.empurrar(s,"musc_triceps"..id,V(.03*lado*d,.009*d,.007*d))
				E.empurrar(s,"musc_antebraco"..id,V(.016*lado*d,.006*d,0))
				E.empurrar(s,"musc_peitoral"..id,V(.018*lado*d,-.014*d,0))
			else
				E.empurrar(s,"musc_dorso"..id,V(.011*lado*d,.013*d,0))
				E.empurrar(s,"musc_coxa"..id,V(.032*lado*d,.01*d,-.008*d))
				E.empurrar(s,"musc_gemeo"..id,V(.016*lado*d,.006*d,.007*d))
			end
		end
	end
end
return Felino
