-- Demonstração: a onça anda em círculo em volta da origem, no chão em Y = 0.
local Bicho = require(script.Bicho)
local onca = Bicho.novo("onca", 1.05)
local RAIO, t = 14, 0
onca.estado = "anda"
game:GetService("RunService").PreRender:Connect(function(dt)
	t += dt * onca.jeito.anda / RAIO
	onca.cf = CFrame.new(math.cos(t) * RAIO, 0, -math.sin(t) * RAIO) * CFrame.Angles(0, t, 0)
	onca:passo(dt)
end)
