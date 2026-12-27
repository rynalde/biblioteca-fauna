-- Cenas do filme. Cada cena é f(e, t, dt): move e.cf e os campos do corpo como o jogo faria. `chao` é opcional.
local C, A, V = CFrame.new, CFrame.Angles, Vector3.new
local Cenas = {}
local function reta(vel, estado) return { seg = 2.4, passo = function(e, t) e.cf = C(0, 0, -vel * t) e.estado = estado or (if vel < 6 then "anda" else "foge") end } end
Cenas.parado = { seg = 4, passo = function(e) e.estado = "pasta" end }
-- Da caminhada à velocidade de fuga da espécie, com o alvo mudando de lado.
Cenas.marchas = { seg = 4, passo = function(e,t,dt)
	local u = math.clamp((t-1)/2,0,1)
	local v = e.jeito.anda+(e.jeito.corre-e.jeito.anda)*u
	e.cf *= C(0,0,-v*dt)
	e.alvo = e.cf * V(6*math.sin(t*2),e.esq.tam.Y*.9,-8)
	e.estado = if u<.5 then "anda" else "foge"
end }
Cenas.anda = reta(4)
Cenas.trota = reta(9)
Cenas.corre = reta(20)
Cenas.curva = { seg = 3, passo = function(e, t) local r, w = 7, 1.1 e.cf = C(-r + math.cos(t * w) * r, 0, -math.sin(t * w) * r) * A(0, t * w, 0) e.estado = "anda" end }
Cenas.morro = { seg = 3, chao = function(x, z) return math.sin(z * 0.5) * 1.1 + math.max(0, x) * 0.4 end, passo = function(e, t) e.cf = C(0, 0, -5 * t) e.estado = "anda" end }
Cenas.dorme = { seg = 5, passo = function(e, t) e.estado = if t < 1 then "pasta" else "dorme" end }
Cenas.bebe = { seg = 4, passo = function(e, t) e.estado = if t < 0.5 then "pasta" else "bebe" end }
Cenas.golpe = { seg = 2, passo = function(e, t) e.estado = "pasta" if t > 0.4 and not e.mem.bateu then e.mem.bateu = true e.golpe = { dir = V(1, 0.2, 0), forca = 1, n = 1, t = e.relogio } end end }
Cenas.morte = { seg = 3.5, passo = function(e, t) e.cf = C(0, 0, -math.min(t, 0.8) * 14) e.estado = if t < 0.8 then "foge" else "morto" if t >= 0.8 and not e.mem.bateu then e.mem.bateu = true e.golpe = { dir = V(0.7, 0.3, -0.7), forca = 1.6, n = 1, t = e.relogio } end end }
Cenas.voa = { seg = 2.4, passo = function(e, t) e.cf = C(0, 12, -20 * t) e.estado = "voa" end }
Cenas.plana = { seg = 4, passo = function(e, t) local r, w = 22, 0.6 e.cf = C(-r + math.cos(t * w) * r, 14, -math.sin(t * w) * r) * A(0, t * w, 0) e.estado = "plana" end }
Cenas.decola = { seg = 2.4, passo = function(e, t) local q = math.max(0, t - 0.5) e.cf = C(0, q * q * 3, -q * q * 5) e.estado = if t < 0.5 then "alerta" else "voa" end }
-- Chega voando e pousa num galho a 8 studs de altura.
Cenas.pousa = { seg = 3.6, galho = V(0, 8, -20), passo = function(e, t) local q = math.min(1, t / 2) e.cf = C(0, 8 + (1 - q) ^ 2 * 5, -20 * (1 - (1 - q) ^ 2)) e.estado = if q < 1 then "voa" else "pousa" e.galho = V(0, 8, -20) end }
-- Queda e retomada do controle.
local function queda(morre, altura, chao, agua)
	return { seg = 2.8, chao = chao, passo = function(e,t)
		e.agua = agua or -999
		local quedaLivre = math.max(0,t-.42)
		e.cf = C(0, math.max(0,altura-30*math.min(quedaLivre,if morre then 1 else .22)^2*(if morre then 1 else math.clamp((1.2-t)/.55,0,1))), 0)
		e.estado = if t >= .42 and morre then "morto" elseif altura > 0 then "voa" else "alerta"
		if t >= .42 and not e.golpe then e.golpe = { n=8, t=e.relogio, dir=V(1,.25,0), forca=1.8 } end
	end }
end
Cenas.ladeira = queda(true,0,function(x,z) return .21*x-.12*z end)
Cenas.boiando = queda(true,0,function() return -2 end,0)
Cenas.tombo = queda(false,0)
Cenas.abatida = queda(true,5)
Cenas.recupera = queda(false,5)

Cenas.banho = { seg = 4, passo = function(e,t)
	e.cf=C(0,0,-4*t)
	e.agua=e.esq.tam.Y*(.65*math.sin(t*.92)-.1)
	e.estado="anda"
end }
Cenas.disputa = { seg = 4, passo = function(e,t)
	e.estado=if t<1 then "alerta" elseif t<2 then "corteja" else "briga"
end }
Cenas.espreita = { seg = 4, passo = function(e,t)
	e.estado=if t<1 then "ronda" elseif t<2 then "caca" elseif t<2.6 then "bote" else "come"
	e.cf=C(0,0,-2*math.min(t,2)-12*math.clamp(t-2,0,.6))
	if t>=2.3 and not e.ataque then e.ataque=e.relogio end
end }
Cenas.paredeOnca = { seg=3, passo=function(e,t) e.estado=if t<.4 then "ronda" elseif t<2.6 then "arranhar" else "fuga" end }
Cenas.pasta = Cenas.parado
for _, estado in { "ninho", "choca", "corteja", "cuida", "briga", "alerta", "mama" } do
	Cenas[estado] = Cenas[estado] or { seg = 3, passo = function(e) e.estado = estado end }
end

Cenas.subida=reta(4)
Cenas.subida.chao=function(x,z) return -.38*z end
Cenas.descida=reta(4)
Cenas.descida.chao=function(x,z) return .38*z end
Cenas.arranque={seg=3,passo=function(e,t)
	local u=math.max(0,t-.5)
	e.cf=C(0,0,-3*u*u)
	e.estado=if u>1 then "foge" else "anda"
end}
Cenas.freada={seg=3,passo=function(e,t)
	local u=math.min(t,1.8)
	e.cf=C(0,0,-14*u+7*u*u/1.8)
	e.estado=if t<1.8 then "anda" else "alerta"
end}
Cenas.galho = { seg=4, passo=function(e,t)
	e.galho=V(.13*math.sin(6*t),8+.085*math.cos(6*t),0)
	e.galhoRumo=V(1,0,0)
	e.cf=C(e.galho)
	e.estado="pousa"
end }
Cenas.curvaVoo = { seg=3, passo=function(e,t)
	e.cf=C(16*math.cos(t),12,-16*math.sin(t))*A(0,t,0)
	e.estado="voa"
end }
Cenas.passosAve = { seg=3, passo=function(e,t)
	e.cf=C(0,0,-e.jeito.anda*t)
	e.estado="anda"
end }
Cenas.viradaEma = { seg=3, passo=function(e,t)
	e.cf=C(math.sin(t*4)*2,0,-20*t)*A(0,-.38*math.cos(4*t),0)
	e.estado="foge"
end }
-- A mesma marca de partida para comparar contato e aterrissagem a 60 Hz.
Cenas.boteOnca = { seg=.7667, passo=function(e,t)
	e.estado=if t<.2 then "caca" elseif t<.5 then "bote" else "fuga"
	e.cf=C(0,0,-6*math.clamp(t-.2,0,.3))
	if t>=.2 then e.ataque=.2 end
end }
Cenas.erroOnca = { seg=2, passo=function(e,t)
	Cenas.boteOnca.passo(e,t)
	local u=math.max(0,t-.5)
	local a=math.min(math.pi,2.8*u)
	e.cf*=C(-3*(1-math.cos(a)),0,-3*math.sin(a))*A(0,a,0)
end }
-- Os cinco golpes em sequência, com o alvo parado, como na luta contínua.
local golpesOnca={"bote","direita","esquerda","mordida","investida"}
Cenas.lutaOnca = { seg=5, passo=function(e,t)
	local n=math.min(5,1+math.floor(t))
	local u=t-(n-1)
	e.estado="bote"
	e.tipoGolpe=golpesOnca[n]
	e.ataque=if u>=.3 then n-1+.3 else nil
	e.alvo=e.cf*V(0,2.4,-5)
	local passo=if u<.3 then .6*u else .18+2.2*math.min(u-.3,.3)
	e.cf=C(.5*math.sin(t*1.3),0,-(n-1)*.84-passo)
end }
return Cenas
