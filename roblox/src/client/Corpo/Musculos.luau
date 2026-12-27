-- Respiração e resposta à carga. O golpe vem no espaço do mundo.
local E = if game then require(game.ReplicatedStorage.Shared.Esqueleto) else require("Esqueleto")
local Musculos = {}
local V,A=Vector3.new,CFrame.Angles
local sin=math.sin
function Musculos.passo(e,dt)
	local s,t,m=e.esq,e.relogio,e.mem.musculos
	if not m then
		m={ar=e.semente*6,carne=0,vel=0,molhado=false,seca=-10,ultimoY=0}
		e.mem.musculos=m
	end
	local pernas=e.mem.patas
	local h=if pernas then pernas.altura else s.tam.Y*.52
	local esforco=math.clamp(e.vel.Magnitude/18+.44*(1-e.vigor),0,1)
	local repouso=e.estado=="dorme"
	m.ar+=dt*(if repouso then 1.6 else 2.8+5*esforco)
	local ar=sin(m.ar)*(.019+.02*esforco)
	local impacto=if pernas then pernas.impacto else math.clamp((e.vel.Y-m.ultimoY)/12,0,1)
	m.ultimoY=e.vel.Y
	m.vel-=impacto*.39
	m.carne,m.vel=E.mola(m.carne,m.vel,0,4,.42,dt)
	E.empurrar(s,"barriga",V(0,h*(m.carne-ar),0))
	E.empurrar(s,"musc_peito",V(0,h*(ar+m.carne),-h*ar))
	-- O tronco já cedeu antes de resolver as pernas. Aqui só contrai a carne.
	local golpe,_,d=E.impacto(e)
	if golpe~=0 then E.empurrar(s,"musc_peito",d*(-h*.12*golpe)) end
	if pernas then
		-- Na onça o músculo aparece de leve, sem estufar a pele.
		local carga=if e.tipo=="onca" then .014 else .041
		for i,b in pernas.patas do
			local tensao=0
			if golpe~=0 then
				tensao=math.max(0,-d.X*b.lado+(if i<=2 then d.Z else -d.Z))*math.abs(golpe)*.09
			end
			E.empurrar(s,b.musculo,V(b.lado*h*(carga*b.carga+tensao+ar*.31),h*((if carga<.04 then .012 else .028)*b.carga+m.carne),0))
		end
	end
	local molhado=e.agua>e.cf.Y or e.chuva==true
	if m.molhado and not molhado then m.seca=t end
	m.molhado=molhado
	local treme=math.max(0,.36-e.vigor)*.043+(if e.estado=="alerta" then .004 else 0)
	local sacode=if t-m.seca<.85 and e.tipo~="jacare" then .19*(1-(t-m.seca)/.85) else 0
	if treme+sacode>0 then
		local balanco=sin(47*t)*treme+sin(29*t)*sacode
		-- A pata já está plantada. Mexer no pai aqui arrastava as duas mãos.
		if pernas then
			E.empurrar(s,"musc_ombro_d",V(0,balanco*h,0))
			E.empurrar(s,"musc_ombro_e",V(0,-balanco*h,0))
		else
			E.girar(s,"peito",A(0,0,balanco))
		end
		E.girar(s,"cabeca",A(0,-balanco,balanco*.6))
	end
end
return Musculos
