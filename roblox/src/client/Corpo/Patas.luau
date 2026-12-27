-- A sola fica em coordenadas do mundo do pouso até o próximo impulso.
local G = if game then require(game.ReplicatedStorage.Shared.Gestos) else require("Gestos")
local ler = G.ler
local E = if game then require(game.ReplicatedStorage.Shared.Esqueleto) else require("Esqueleto")
local Patas = {}
local V = Vector3.new
local zero=V(0,0,0)
-- Patas abre o quadro com a pose limpa. Musculos soma depois.
local function girar(s,n,r)
	local i=s.indice[n]
	if i then s.giro[i]=r end
end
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
-- Comprimento da passada, altura do pé, oscilação da bacia, início do galope.
local porte = {
	cutia={1,.26,.12,7}, quati={1,.22,.065,9}, guariba={.94,.19,.08,10},
	capivara={.93,.16,.045,15}, jacare={.94,.14,.025,25}, onca={1.13,.21,.08,12},
	anta={.94,.15,.04,16}, tatu={.72,.17,.025,13}, tamandua={.92,.17,.055,12},
	lobo_guara={1.07,.24,.085,14}, bode={1,.29,.125,10},
}
-- Fração de apoio, intervalo posterior/anterior, elevação, gesto da cabeça, tempo de atenção.
local gesto={
	cutia={.57,.22,G.levantar,.075,2.2}, capivara={.72,.23,G.rasteiro,.035,6.7},
	tatu={.66,.26,G.rasteiro,.04,3.2}, tamandua={.73,.24,G.levantar,.05,5.6},
	anta={.7,.22,G.rasteiro,.045,5.9}, lobo_guara={.61,.035,G.levantar,.038,4.8},
	bode={.6,.23,G.levantar,.08,3.1}, quati={.62,.25,G.rasteiro,.12,2.6},
	guariba={.68,.72,G.levantar,.064,4}, jacare={.74,.43,G.rasteiro,.018,7.2},
	onca={.64,.21,G.levantar,.012,5.1},
}
local nomes={"fe","fd","te","td"}
local caudas={"cauda1","cauda2","cauda3","cauda4","cauda5"}
-- Ponto mais baixo da ponta da cauda, no espaço da última junta.
local pontas={onca=V(0,-.215,.213),jacare=V(0,-.199,.412),guariba=V(-.02,-.088,-.153)}
local function apoiarCauda(s,cf,raiz,ponta,chao)
	local pe=ponta*s.k
	if ponta==pontas.onca then
		-- Só precisamos da posição mais baixa da curva, não de outra matriz por junta.
		local j=s.indice.cauda4
		while j~=s.indice.raiz do
			pe=s.loc[j]+s.desl[j]+s.giro[j]*pe
			j=s.pai[j]
		end
		pe=raiz*pe
	else
		pe=E.osso(s,cf,"cauda5")*pe
	end
	local falta=chao(pe.X,pe.Z)+(if ponta==pontas.onca then .11 else .015)*s.k-pe.Y
	if falta<=0 then return end
	-- Ao baixar a bacia depois de um golpe, levanta a cauda pelo arco
	-- da primeira junta. O tronco e as quatro solas ficam no lugar.
	local i=s.indice.cauda1
	local r=pe-raiz*s.loc[i]
	if ponta==pontas.onca then
		-- A cauda pende quase a prumo. Sobe sempre para trás: pelo lado mais perto ela trocava de sentido num quadro.
		local tras=(raiz.ZVector*V(1,0,1)).Unit
		local x=r:Dot(tras)
		local a=math.asin(limite((r.Y+falta)/math.max(.01,math.sqrt(x*x+r.Y*r.Y)),-1,1))-math.atan2(r.Y,x)
		s.giro[i]=CFrame.fromAxisAngle(raiz:VectorToObjectSpace(tras:Cross(Vector3.yAxis)),limite(a,0,1.9))*s.giro[i]
		return
	end
	local eixo=r:Cross(Vector3.yAxis)
	if eixo.Magnitude<.02 then return end
	local a=math.asin(limite((r.Y+falta)/r.Magnitude,-1,1))-math.atan2(r.Y,eixo.Magnitude)
	s.giro[i]=CFrame.fromAxisAngle(raiz:VectorToObjectSpace(eixo.Unit),math.min(a,.45))*s.giro[i]
end
-- A perna que dobra no plano lateral precisa só de dois ângulos.
-- A abertura para fora gira o plano inteiro, preservando a largura da junta.
local function projeta(x,y,z,v)
	return V(x:Dot(v),y:Dot(v),z:Dot(v))
end
local function plano(s,b,pai,alvo,rot)
	local v=pai:PointToObjectSpace(alvo)-s.loc[b.i]-s.desl[b.i]
	-- O degrau pode trazer a pata quase à altura do quadril. Abre espaço
	-- para dobrar os dois segmentos sem inverter o sentido do joelho.
	local minimo=math.sqrt(math.max(.000001,b.x*b.x+(math.abs(b.a-b.b)+.001)^2-v.X*v.X-v.Z*v.Z))
	if v.Y > -minimo then
		s.desl[b.i]+=V(0,v.Y+minimo,0)
		v=V(v.X,-minimo,v.Z)
	end
	local baixo=math.sqrt(math.max(.000001,v.X*v.X+v.Y*v.Y-b.x*b.x))
	local abre=math.atan2(v.X,-v.Y)-math.atan2(b.x,baixo)
	local d=limite(math.sqrt(baixo*baixo+v.Z*v.Z),math.abs(b.a-b.b)+.00001,(b.a+b.b)*.999)
	local rumo=math.atan2(-v.Z,baixo)
	local u=rumo+b.sinal*math.acos(limite((d*d+b.dif)/(2*d*b.a),-1,1))-b.u
	local w=rumo-b.sinal*math.acos(limite((d*d-b.dif)/(2*d*b.b),-1,1))-b.w
	local c,r=math.cos(abre),math.sin(abre)
	local a,f=math.cos(u),math.sin(u)
	s.giro[b.i]=CFrame.fromMatrix(zero,V(c,r,0),V(-r*a,c*a,f),V(r*f,-c*f,a))
	s.giro[b.j]=A(w-u,0,0)
	local y,z=math.cos(w),math.sin(w)
	local x1=pai:VectorToWorldSpace(V(c,r,0))
	local y1=pai:VectorToWorldSpace(V(-r*y,c*y,z))
	local z1=pai:VectorToWorldSpace(V(r*z,-c*z,y))
	s.giro[b.k]=CFrame.fromMatrix(zero,projeta(x1,y1,z1,rot.XVector),projeta(x1,y1,z1,rot.YVector),projeta(x1,y1,z1,rot.ZVector))
end

local function iniciar(e)
	local s=e.esq
	local m={fase=e.semente, patas={}, molas={}, altura=s.rep[s.indice.coxa_fe].Y, movimento=0, agua=0, giro=0, impulso=0}
	for i,q in nomes do
		local pe="pe_"..q
		local sola=s.solas[pe]
		m.patas[i]={coxa="coxa_"..q,canela="canela_"..q,pe=pe,sola=sola,
			offset=s.rep[s.indice[pe]]-sola, lado=if i%2==0 then 1 else -1,
			musculo=(if i<=2 then "musc_ombro_" else "musc_anca_")..q:sub(2), carga=0}
		local b=m.patas[i]
		b.i,b.j,b.k=s.indice[b.coxa],s.indice[b.canela],s.indice[pe]
		local a,c=s.loc[b.j],s.loc[b.k]
		b.raio=s.apoios[pe] or V(m.altura*.14,0,m.altura*.21)
		b.contorno=s.contornos[pe] or {zero}
		b.x=a.X+c.X
		b.a,b.b=math.sqrt(a.Y*a.Y+a.Z*a.Z),math.sqrt(c.Y*c.Y+c.Z*c.Z)
		b.alcance=math.sqrt((b.a+b.b)^2+b.x*b.x)*.995
		b.dif=b.a*b.a-b.b*b.b
		b.u,b.w=math.atan2(-a.Z,-a.Y),math.atan2(-c.Z,-c.Y)
		b.sinal=if b.u>b.w then 1 else -1
	end
	e.mem.patas=m
	return m
end

-- Um osso continua o impulso que recebeu mesmo depois de a passada acabar.
local function mola(m,n,alvo,hz,amortece,dt)
	local q=m.molas[n]
	if not q then
		q={x=alvo,v=zero}
		m.molas[n]=q
	end
	q.x,q.v=E.mola(q.x,q.v,alvo,hz,amortece,dt)
	return A(q.x.X,q.x.Y,q.x.Z)
end

-- Inclinação da sola nos dois eixos. Guarda também a orientação do pouso:
-- em curva os dedos ficam no lugar até o calcanhar sair do chão.
local function plantar(b,cf,p,chao)
	local x,z=cf.RightVector*b.raio.X,cf.ZVector*b.raio.Z
	local function y(d) return chao(p.X+d.X,p.Z+d.Z) end
	local a,c,d,f=y(-x-z),y(x-z),y(-x+z),y(x+z)
	local dx,dz=(c+f-a-d)*.25,(d+f-a-c)*.25
	local lateral=x+V(0,dx,0)
	local cima=(z+V(0,dz,0)):Cross(lateral).Unit
	local direita=lateral.Unit
	b.plano=CFrame.fromMatrix(zero,direita,cima,direita:Cross(cima))
	local piso=math.max(p.Y,a+dx+dz,c-dx+dz,d+dx-dz,f-dx-dz)
	-- Na quebra da encosta a tangente não basta. Mede os extremos reais
	-- da base já inclinada, incluindo a unha, uma vez por passada.
	if math.abs(piso-p.Y)>.0005 or math.abs(dx)+math.abs(dz)>.001 then
		piso=-math.huge
		for _,v in b.contorno do
			local q=b.plano:VectorToWorldSpace(v)
			piso=math.max(piso,chao(p.X+q.X,p.Z+q.Z)-q.Y)
		end
	end
	b.pouso=V(p.X,piso,p.Z)
end

local Felino=if game then require(script.Parent.Felino) else require("Felino")
function Patas.passo(e,dt)
	if e.tipo=="onca" then return Felino.passo(e,dt,iniciar,plantar,plano,apoiarCauda,pontas.onca) end
	local s,cf,tipo,estado=e.esq,e.cf,e.tipo,e.estado
	local m=e.mem.patas or iniciar(e)
	local h,p=m.altura,porte[tipo] or porte.onca
	local t=e.relogio+e.semente*6
	local jac,filho,velho=tipo=="jacare",e.fase=="filhote",e.fase=="idoso"
	local tranco,dor,dir,ladoFerido=E.impacto(e)
	local ferida=(if dir.Z>=0 then 1 else 3)+(if ladoFerido>0 then 1 else 0)
	local v=math.sqrt(e.vel.X*e.vel.X+e.vel.Z*e.vel.Z)
	local k=1-math.exp(-dt*9)
	local deita=peso(m,"deita",estado=="dorme" or estado=="descansa",1-math.exp(-dt*3))
	local sono=peso(m,"sono",estado=="dorme",k)
	local bebe=peso(m,"bebe",estado=="bebe",k)
	-- Quem repara em alguém para de comer e levanta a cabeça. Sobe e desce em meio segundo, sem tranco.
	local come=m.come or 0
	local querCome=if (estado=="pasta" or estado=="come") and not e.reparou then 1 else 0
	come+=limite((querCome-come)*(1-math.exp(-dt*(if e.reparou then 4 else 9))),-1.7*dt,1.7*dt)
	m.come=come
	local alerta=peso(m,"alerta",estado=="alerta",k)
	local foge=peso(m,"foge",estado=="foge" or estado=="fuga",k)
	local espreita=peso(m,"espreita",estado=="caca" or estado=="ronda",k)
	local briga=peso(m,"briga",estado=="briga",k)
	local mostra=peso(m,"mostra",estado=="corteja",k)
	local mama=peso(m,"mama",estado=="mama",k)
	local cuida=peso(m,"cuida",estado=="cuida",k)
	local raspa=peso(m,"raspa",estado=="arranhar",k)
	local bote=peso(m,"bote",estado=="bote",k)
	local agua=peso(m,"agua",(jac or tipo=="capivara") and e.agua>cf.Y+h*.36,k)
	-- Só salta no último lance. A onça estende as patas, o jacaré abre
	-- a boca rente ao solo e o tamanduá se firma atrás para dar a unhada.
	local garra=tipo=="tamandua"
	local prepara,ataca,abre=0,0,0
	local voo,pouso,impulsao,atras=0,0,0,0
	if e.ataque then
		local lance=(e.relogio-e.ataque)/(if garra then .4 else .3)
		prepara=sin(math.pi*unidade(lance/.68))^2
		ataca=sin(math.pi*unidade((lance-.34)/1.28))^2
		abre=sin(math.pi*unidade(lance/1.14))^2
		if tipo=="onca" then
			-- O servidor resolve a mordida em lance=1. As mãos chegam
			-- estendidas, a mandíbula fecha e só então o peito absorve o peso.
			prepara=sin(math.pi*unidade(lance/.38))^2
			local u=unidade((lance-.12)/1.09)
			voo=sin(math.pi*u)^2
			impulsao=sin(math.pi*unidade((lance-.07)/.82))^2
			atras=sin(math.pi*unidade((lance-.33)/1.15))^2
			ataca=sin(math.pi*.5*unidade((lance-.2)/.8))^2*(1-sin(math.pi*.5*unidade((lance-1)/.42))^2)
			abre=sin(math.pi*unidade((lance-.25)/.75))^2
			pouso=sin(math.pi*unidade((lance-1.1)/.55))^2
		end
	end
	local salta=if tipo=="onca" then voo elseif jac or garra then 0 else ataca*.83
	local exibe=math.max(0,sin(t*4))^2
	local empina=raspa*.63+(if tipo=="bode" then (.48*briga+.32*mostra)*exibe elseif garra then .45*briga+.38*prepara+.24*ataca else 0)
	local girando=math.abs(e.giro)*s.tam.Z*.26
	local marcha=unidade((v+girando)/(h*1.2))
	m.movimento=mistura(m.movimento,marcha,k)
	local anda=m.movimento*(1-deita)
	local caminhada=e.jeito.anda or 4
	m.trote=mistura(m.trote or 0,unidade((v-caminhada*.86)/(caminhada*.83)),k)
	local trote=m.trote
	m.galope=mistura(m.galope or 0,unidade((v-p[4]*.7)/(p[4]*.45)),k)
	local galope=m.galope
	local felino=tipo=="onca"
	local perfil,clipe=gesto[tipo],G[tipo]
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
	local onda=ler(G.transferir,m.fase)
	local carga=ler(clipe[1],2*m.fase)
	local acento=ler(clipe[2],2*m.fase)
	-- O olhar e a distribuição do peso continuam durante as pausas.
	local tempo=t/perfil[5]
	local repouso=(1-anda)*(1-deita)*(1-bebe)*(1-come)*(1-bote)*(1-espreita)
	local escuta=ler(G.escutar,tempo)*repouso
	local fareja=ler(G.farejar,tempo*.71+.23)
	local pula=(if filho then 1.4 elseif velho then .57 else 1)
	local suspensao=ler(G.salto,m.fase)*galope
	local sobe=anda*pula*(p[3]*carga*.48+suspensao*(if tipo=="cutia" then .24 else .13))
	-- Depois do apoio das mãos os pés vêm por fora. Na outra
	-- suspensão a anca fica para trás e o peito avança.
	local corrida=if felino then anda*galope*(1-voo) else 0
	local recolhe=corrida*math.max(0,sin(fase-.38))^2
	local estende=corrida*math.max(0,-sin(fase-.38))^2
	local curva=limite(e.giro,-2,2)
	m.giro=mistura(m.giro,curva,k)
	m.impulso=mistura(m.impulso,limite(e.acel:Dot(cf.LookVector)/36,-1,1),k)
	local quadril=s.rep[s.indice.raiz]
	local frente=cf*s.rep[s.indice.coxa_fd]
	local tras=cf*quadril
	local chao=e.chao
	if tipo=="guariba" and e.galho and (cf.Position-e.galho).Magnitude<h then
		chao=function() return e.galho.Y end
	end
	local fundo=chao(tras.X,tras.Z)
	local rampa=limite(math.atan2(chao(frente.X,frente.Z)-fundo,quadril.Z-s.rep[s.indice.coxa_fd].Z),-.55,.55)
	local baixo=deita*(if jac then .15 elseif tipo=="guariba" then .59 elseif tipo=="lobo_guara" then .66 elseif tipo=="bode" then .55 elseif tipo=="tatu" then .27 else .44)+.22*espreita+.15*bebe+.085*come
	baixo+=.15*pouso+.13*tranco+.036*dor+(if garra then 0 else .12*prepara)+.045*bote
	-- Anda de perna quase esticada; só o galope abaixa o corpo.
	local altura=fundo-cf.Y+h*(sobe-baixo-(if tipo=="onca" then .06+.085*galope else .055+.035*galope)*anda+.35*salta+.1*mostra*exibe)
	if felino then
		altura+=h*(.37*voo-.065*prepara-.085*espreita+.24*estende+.06*recolhe)
	end
	if jac then altura+=h*(.25*trote-.16) end
	altura=mistura(altura,math.max(-h,e.agua-cf.Y)-quadril.Y+h*(.12+.04*sin(t*5)),agua)
	if tipo=="capivara" then altura+=h*agua*(1-agua)*1.4 end
	m.onda=(m.onda or 0)+dt*agua*5
	local serpente=if jac then .11*sin(fase+m.onda)*(.85*anda+agua) else 0
	local flex=if tipo=="tatu" then 0 else anda*(galope*(if tipo=="anta" then .045 else .14)*onda+(if felino then .048 else .023)*ler(clipe[1],2*m.fase-.09))
	if felino then flex+=.21*recolhe+.035*estende+.11*prepara end
	local escora=anda*(if felino then .077 else .033)*sin(fase-.5)
	local torce=onda*anda*(if tipo=="tatu" then .014 elseif tipo=="onca" then .108 else .062)
	local troca=.036*repouso*(ler(G.folga,tempo*.62)-ler(G.folga,tempo*.62+.46))
	local inclina=empina+flex+.07*m.impulso-.06*bebe-(.065+.13*dir.Z)*tranco-.045*ataca

	if felino then inclina+=.22*impulsao-.085*ataca-.055*pouso end
	local olhar,mira=0,0
	if e.alvo then
		local d=cf:PointToObjectSpace(e.alvo)
		-- Bem em cima ou embaixo do bicho a direção não quer dizer nada: a cabeça volta para a frente.
		local chato=math.sqrt(d.X*d.X+d.Z*d.Z)
		local vale=unidade(chato/h-.3)
		olhar=limite(math.atan2(-d.X,-d.Z),-.86,.86)*vale
		mira=limite(math.atan2(d.Y-s.rep[s.indice.cabeca].Y,chato),-.39,.4)*(1-come)*(1-bebe)*vale
		-- Pescoço de jacaré é curto e duro.
		if jac then olhar*=.45 end
	end
	-- Quem estava olhando alguém continua calmo por um segundo depois de perder a pessoa de vista. A cabeça tem um giro máximo.
	m.calma=if e.reparou then 1 else math.max(0,(m.calma or 0)-dt)
	local taxa=1-math.exp(-dt*(if m.calma>0 then 5 else 12))
	local giroMax=dt*(if m.calma>0 then 2.6 else 7)
	m.mira=(m.mira or 0)+limite((mira-(m.mira or 0))*taxa,-giroMax,giroMax)
	local vigia=ler(G.escutar,tempo*.84)^3
	local mastiga=ler(G.mastigar,t*1.73)
	local cabeca=.32*alerta+.17*mostra+.26*mama-.35*sono-.24*espreita-.2*(1-e.vigor)
	cabeca-=come*(.72-.8*vigia+.07*mastiga)+.88*bebe+cuida*(.49+.12*sin(6*t))
	if felino then cabeca-=.14*anda+.15*flex+.035*espreita+.18*prepara+.14*impulsao end
	cabeca+=perfil[4]*acento*anda+.12*escuta
	if tipo=="anta" then
		cabeca-=.12*anda
		girar(s,"tromba",A(.28*fareja+.17*come,.18*ler(G.transferir,tempo*2),0))
	elseif tipo=="quati" or tipo=="tatu" then
		cabeca+=.24*fareja*(1-foge)*(1-deita)
	elseif tipo=="lobo_guara" then cabeca+=.14*escuta
	elseif tipo=="tamandua" then cabeca-=.13*anda end
	if tipo=="bode" then cabeca-=briga*(.68-.32*exibe) end
	cabeca+=m.mira+.13*tranco-.075*dor+.12*abre-.11*ataca
	if jac then cabeca*=.26 end
	local vira=olhar+(if e.alvo then 0 else escuta*.42*ler(G.transferir,tempo*.5))+.23*curva+.56*sono+.35*vigia*come*sin(t)+.17*mostra*sin(t*5)
	m.olhar=(m.olhar or 0)+limite((vira-(m.olhar or 0))*taxa,-giroMax,giroMax)
	vira=m.olhar
	girar(s,"pescoco",mola(m,"pescoco",V(cabeca*.65-inclina*.42-rampa*.42-.04*anda*sin(2*fase),vira*.53,-escora*.55),4,.81,dt))
	girar(s,"cabeca",A(cabeca*.35-.04*anda*sin(2*fase)+.16*tranco,vira*.47-.42*dir.X*tranco,.08*cuida))
	local boca=if garra then 0 elseif jac then .62*abre+.1*alerta else .45*abre+.08*bote
	girar(s,"mandibula",A(-(.055*(come+mama+cuida)+.13*briga)*(1+mastiga)-boca-.18*math.max(0,tranco),0,0))
	for i,n in {"orelha_e","orelha_d"} do
		local lado=if i==1 then -1 else 1
		local sacode=anda*.13*sin(2*fase+lado*.48)-.08*(m.impacto or 0)
		local escuta=lado*math.max(0,sin(t*2.2+lado)-.87)
		girar(s,n,mola(m,n,V(-.56*foge+.19*alerta+sacode-.4*tranco-.22*dor,vira*.4+escuta,lado*sacode*.5),5.6,.55,dt))
	end
	m.atraso=mistura(m.atraso or 0,m.giro,1-math.exp(-4*dt))
	for i,n in caudas do
		if not s.indice[n] then break end
		local ondaCauda=ler(G.transferir,m.fase+tempo*.73-i*.11)
		local lateral=.055*ondaCauda-.065*m.atraso
		local vertical=-.025*foge
		if jac then lateral=(.13*anda+.23*agua)*sin(fase+m.onda-i*.87)
		elseif felino then lateral-=.035*m.atraso vertical-=.13*voo+.09*impulsao+.065*estende-.06*pouso
		elseif tipo=="guariba" then lateral=.16*ondaCauda vertical=-.1*anda+.09*sin(t*4-i)-(if i==1 then .78*deita else 0)
		elseif tipo=="quati" then vertical=.065*ondaCauda+.25*deita
		elseif tipo=="tamandua" then vertical=.034*anda lateral*=.6
		end
		local inercia=V(vertical-.035*m.impulso,lateral,if tipo=="quati" then .07*ondaCauda else 0)
		girar(s,n,mola(m,n,inercia,4.6-.49*i,.68,dt))
	end

	-- Primeiro decide os contatos. Depois a garupa e a cernelha recebem a carga.
	local cargaF,cargaT,quedaF,quedaT=0,0,0,0
	local limiteF,limiteT=math.huge,math.huge
	local eixo=cf.LookVector
	local curso=if v>.05 then V(e.vel.X,0,e.vel.Z)/v else zero
	m.impacto=0
	for i,b in m.patas do
		local f=i<=2
		local atraso=if tipo=="lobo_guara" then perfil[2] else mistura(perfil[2],.5,trote)
		local desloca=if f then 0 else atraso
		if b.lado>0 then desloca+=.5 end
		-- Encurta a distância entre as duas mãos no galope.
		local par=if tipo=="cutia" then .035 elseif tipo=="bode" then .065 elseif felino then .065 else .115
		local q=(m.fase+mistura(desloca,(if f then 0 else .49)+(if b.lado>0 then par else 0),galope))%1
		local u=unidade((q-apoio)/(1-apoio))
		local arco=if felino then sin(u*math.pi) else ler(perfil[3],u)
		local ref=cf*b.sola
		local alvo=ref
		if not b.fixo then b.fixo=ref b.inicial=true end
		if v+girando>.05 then
			local anterior=b.fixo
			local distancia=(b.fixo-ref).Magnitude
			if u==0 and not b.saida and not b.curtou and ((b.inicial and q>.07 and distancia>h*.34) or distancia>h*.67) then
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
					arco=if felino then sin(u*math.pi) else ler(perfil[3],u)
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
				local maximo=(h*4.8+v*1.88)*dt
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
		if f and not jac then ataque+=ataca*(if garra then .82 elseif felino then .31 else .16) end
		if f and tipo=="onca" and b.lado>0 then ataque+=briga*exibe*.7 end
		if f and tipo=="quati" then ataque+=briga*.34*exibe end
		local dobra=if f then .27 else -.24
		alvo+=cf.LookVector*h*(dobra*deita+ataque*(if felino then 1.15 else .54))
		if felino and (corrida>0 or voo>0 or atras>0 or ataca>0) then
			local lado=if f then 1 else -1
			-- O salto substitui a passada. Somar as duas trajetórias faz a
			-- pata recolher e esticar de novo enquanto o corpo está no ar.
			local solta=math.max(voo,atras,ataca)
			alvo=alvo:Lerp(ref,solta)
			levanta*=1-solta
			local alcance=(estende*.32-recolhe*.65)*arco*(1-solta)
			local salto=if f then .44*voo else -.52*atras
			alvo+=cf.LookVector*h*(alcance*lado+salto)
			alvo+=cf.RightVector*h*b.lado*(if f then .13*voo else .16*recolhe*arco)
			levanta+=h*(if f then .38*voo else .28*atras)+h*arco*(.10*recolhe+.09*estende)
		end
		local y=chao(alvo.X,alvo.Z)+levanta+h*(ataque+salta*.4+(if f then empina else 0))
		alvo=V(alvo.X,y,alvo.Z)
		if agua>.001 then alvo=alvo:Lerp(ref+V(0,altura+.44*h,0)-cf.LookVector*h*.46,agua) end
		b.apoio=(u==0 or v+girando<=.05) and (f or atras<.001) and ataque<.001 and salta<.001 and agua<.001 and empina<.001 and deita<.001
		b.arco=arco*anda
		local angulo=rampa-.26*arco*anda
		local rot=if angulo==0 then cf else cf*A(angulo,0,0)
		if b.apoio then
			if not b.pouso then
				plantar(b,cf,V(alvo.X,chao(alvo.X,alvo.Z),alvo.Z),chao)
				-- Só soa a sola que saiu mesmo do chão; acertar o apoio parado não é passo.
				if b.voou and e.pisou then e.pisou(e,alvo) end
				b.voou=nil
			end
			alvo,rot=b.pouso,b.plano
		else
			b.pouso=nil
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
	local pesoLado=m.patas[4].carga-m.patas[3].carga
	-- O corpo recua sobre as patas que ainda têm apoio. Resolver as
	-- pernas depois deste deslocamento mantém a sola no mesmo ponto.
	local cede=.16*tranco
	E.empurrar(s,"raiz",V(h*(.042*pesoLado+troca+cede*dir.X-.025*ladoFerido*dor),m.tras,h*(cede*dir.Z-.13*ataca)))
	girar(s,"raiz",A(pitch+inclina,serpente+torce,m.giro*.075*anda+.04*onda*anda+troca-.1*tranco*dir.X))
	girar(s,"lombo",A(-flex*1.45,-serpente*1.65+.06*m.giro-torce-.07*pesoLado,.025*anda*onda))
	girar(s,"peito",A(-.035*come-.06*espreita-flex*.25-.12*dir.Z*tranco,.075*m.giro-serpente-torce+.07*pesoLado,-escora-.17*tranco*dir.X))
	local ombros=m.patas[2].carga-m.patas[1].carga
	s.desl[s.indice.peito]=V(h*escora*.43,h*.024*(cargaF-cargaT),h*.045*ombros)
	if felino then
		s.desl[s.indice.peito]+=V(0,-h*.09*pouso,h*(.23*recolhe-.14*estende-.09*ataca))
	end
	local raiz=E.osso(s,cf,"raiz")
	if pontas[tipo] and agua<.98 then apoiarCauda(s,cf,raiz,pontas[tipo],chao) end
	local il,ip=s.indice.lombo,s.indice.peito
	local peito=raiz*(s.giro[il]+s.loc[il])*(s.giro[ip]+s.loc[ip]+s.desl[ip])
	for i,b in m.patas do
		local pai=if i<=2 then peito else raiz
		if i<=2 then
			local sobeEscapula=(if tipo=="onca" then .12 else .062)*b.arco-.024*b.carga
			if felino then sobeEscapula+=.105*espreita-.035*pouso end
			s.desl[b.i]=V(0,h*sobeEscapula,-h*.045*b.arco)
		end
		if b.apoio or (b.arco>0 and (not felino or corrida<.2 and salta<.01 and atras<.01) and agua<.001 and deita<.001) then
			-- A escápula desliza sobre o tórax quando o chão foge da passada.
			local delta=pai:PointToObjectSpace(b.alvo)-s.loc[b.i]-s.desl[b.i]
			local excesso=delta.Magnitude-b.alcance
			if excesso>0 then s.desl[b.i]+=delta.Unit*excesso end
		end
		if jac then
			E.perna(s,cf,b.coxa,b.canela,b.pe,b.alvo,cf.RightVector,if i<=2 then -1 else 1,b.rot)
		else
			plano(s,b,pai,b.alvo,b.rot)
		end
	end
end
return Patas
