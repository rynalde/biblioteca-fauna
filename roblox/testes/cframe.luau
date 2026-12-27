-- Vector3 e CFrame completos o bastante para rodar o corpo dos bichos fora do Roblox.
local VM = {}
local function V3(x, y, z) return setmetatable({ X = x or 0, Y = y or 0, Z = z or 0 }, VM) end
VM.__index = function(a, k)
	if k == "Magnitude" then return math.sqrt(a.X * a.X + a.Y * a.Y + a.Z * a.Z) end
	if k == "Unit" then local m = math.sqrt(a.X * a.X + a.Y * a.Y + a.Z * a.Z) return V3(a.X / m, a.Y / m, a.Z / m) end
	return VM[k]
end
VM.__add = function(a, b) return V3(a.X + b.X, a.Y + b.Y, a.Z + b.Z) end
VM.__sub = function(a, b) return V3(a.X - b.X, a.Y - b.Y, a.Z - b.Z) end
VM.__mul = function(a, b)
	if type(a) == "number" then return V3(a * b.X, a * b.Y, a * b.Z) end
	if type(b) == "number" then return V3(a.X * b, a.Y * b, a.Z * b) end
	return V3(a.X * b.X, a.Y * b.Y, a.Z * b.Z)
end
VM.__div = function(a, b) return if type(b) == "number" then V3(a.X / b, a.Y / b, a.Z / b) else V3(a.X / b.X, a.Y / b.Y, a.Z / b.Z) end
VM.__unm = function(a) return V3(-a.X, -a.Y, -a.Z) end
VM.__eq = function(a, b) return a.X == b.X and a.Y == b.Y and a.Z == b.Z end
VM.__tostring = function(a) return string.format("%.3f, %.3f, %.3f", a.X, a.Y, a.Z) end
function VM.Dot(a, b) return a.X * b.X + a.Y * b.Y + a.Z * b.Z end
function VM.Cross(a, b) return V3(a.Y * b.Z - a.Z * b.Y, a.Z * b.X - a.X * b.Z, a.X * b.Y - a.Y * b.X) end
function VM.Lerp(a, b, t) return a + (b - a) * t end
function VM.Min(a, b) return V3(math.min(a.X, b.X), math.min(a.Y, b.Y), math.min(a.Z, b.Z)) end
function VM.Max(a, b) return V3(math.max(a.X, b.X), math.max(a.Y, b.Y), math.max(a.Z, b.Z)) end
function VM.Abs(a) return V3(math.abs(a.X), math.abs(a.Y), math.abs(a.Z)) end
function VM.Angle(a, b) return math.acos(math.clamp(a.Unit:Dot(b.Unit), -1, 1)) end
Vector3 = { new = V3, zero = V3(), one = V3(1, 1, 1), xAxis = V3(1), yAxis = V3(0, 1), zAxis = V3(0, 0, 1) }

-- Colunas x, y, z e posição p.
local CM = {}
local function Q(p, x, y, z) return setmetatable({ p = p, x = x, y = y, z = z }, CM) end
local LER = {
	Position = function(c) return c.p end, X = function(c) return c.p.X end, Y = function(c) return c.p.Y end, Z = function(c) return c.p.Z end,
	RightVector = function(c) return c.x end, UpVector = function(c) return c.y end, LookVector = function(c) return -c.z end,
	XVector = function(c) return c.x end, YVector = function(c) return c.y end, ZVector = function(c) return c.z end,
	Rotation = function(c) return Q(V3(), c.x, c.y, c.z) end,
}
CM.__index = function(c, k) local f = LER[k] if f then return f(c) end return CM[k] end
function CM.VectorToWorldSpace(c, v) return c.x * v.X + c.y * v.Y + c.z * v.Z end
function CM.VectorToObjectSpace(c, v) return V3(c.x:Dot(v), c.y:Dot(v), c.z:Dot(v)) end
function CM.PointToWorldSpace(c, v) return c.p + CM.VectorToWorldSpace(c, v) end
function CM.PointToObjectSpace(c, v) return CM.VectorToObjectSpace(c, v - c.p) end
function CM.Inverse(c)
	local r = Q(V3(), V3(c.x.X, c.y.X, c.z.X), V3(c.x.Y, c.y.Y, c.z.Y), V3(c.x.Z, c.y.Z, c.z.Z))
	r.p = -CM.VectorToWorldSpace(r, c.p)
	return r
end
CM.__mul = function(a, b)
	if getmetatable(b) == VM then return CM.PointToWorldSpace(a, b) end
	return Q(CM.PointToWorldSpace(a, b.p), CM.VectorToWorldSpace(a, b.x), CM.VectorToWorldSpace(a, b.y), CM.VectorToWorldSpace(a, b.z))
end
CM.__add = function(a, v) return Q(a.p + v, a.x, a.y, a.z) end
CM.__sub = function(a, v) return Q(a.p - v, a.x, a.y, a.z) end
function CM.ToObjectSpace(a, b) return CM.Inverse(a) * b end
function CM.ToWorldSpace(a, b) return a * b end
function CM.ToAxisAngle(c)
	local cos = math.clamp((c.x.X + c.y.Y + c.z.Z - 1) / 2, -1, 1)
	local ang = math.acos(cos)
	if ang < 1e-5 then return V3(1), 0 end
	local e = V3(c.y.Z - c.z.Y, c.z.X - c.x.Z, c.x.Y - c.y.X)
	if e.Magnitude > 1e-4 then return e.Unit, ang end
	local d = V3(math.sqrt(math.max(0, (c.x.X + 1) / 2)), math.sqrt(math.max(0, (c.y.Y + 1) / 2)), math.sqrt(math.max(0, (c.z.Z + 1) / 2)))
	if d.X > 0.1 then d = V3(d.X, if c.y.X < 0 then -d.Y else d.Y, if c.z.X < 0 then -d.Z else d.Z) elseif c.z.Y < 0 then d = V3(d.X, d.Y, -d.Z) end
	return d.Unit, ang
end
local function eixo(e, t)
	e = e.Unit
	local c, s, q = math.cos(t), math.sin(t), 1 - math.cos(t)
	return Q(V3(), V3(c + e.X * e.X * q, e.Y * e.X * q + e.Z * s, e.Z * e.X * q - e.Y * s), V3(e.X * e.Y * q - e.Z * s, c + e.Y * e.Y * q, e.Z * e.Y * q + e.X * s),
		V3(e.X * e.Z * q + e.Y * s, e.Y * e.Z * q - e.X * s, c + e.Z * e.Z * q))
end
function CM.Lerp(a, b, t)
	local d = CM.Inverse(a) * b
	local e, ang = CM.ToAxisAngle(d)
	local r = Q(a.p, a.x, a.y, a.z) * eixo(e, ang * t)
	r.p = a.p:Lerp(b.p, t)
	return r
end
function CM.ToEulerAnglesXYZ(c) return math.atan2(-c.z.Y, c.z.Z), math.asin(math.clamp(c.z.X, -1, 1)), math.atan2(-c.y.X, c.x.X) end
function CM.ToEulerAnglesYXZ(c) return math.asin(math.clamp(-c.z.Y, -1, 1)), math.atan2(c.z.X, c.z.Z), math.atan2(c.x.Y, c.y.Y) end
CM.ToOrientation = CM.ToEulerAnglesYXZ
function CM.Orthonormalize(c) local z = c.z.Unit local x = c.y:Cross(z).Unit return Q(c.p, x, z:Cross(x), z) end
CM.__tostring = function(c) return tostring(c.p) end
CFrame = { identity = Q(V3(), V3(1), V3(0, 1), V3(0, 0, 1)) }
function CFrame.lookAt(p, alvo, cima)
	local z = (p - alvo).Unit
	local x = (cima or V3(0, 1)):Cross(z)
	x = if x.Magnitude > 1e-5 then x.Unit else V3(1)
	return Q(p, x, z:Cross(x), z)
end
function CFrame.lookAlong(p, d, cima) return CFrame.lookAt(p, p + d, cima) end
function CFrame.new(a, b, c)
	if type(a) == "table" then return if b then CFrame.lookAt(a, b) else Q(a, V3(1), V3(0, 1), V3(0, 0, 1)) end
	return Q(V3(a, b, c), V3(1), V3(0, 1), V3(0, 0, 1))
end
function CFrame.fromMatrix(p, x, y, z) return Q(p, x, y, z or x:Cross(y).Unit) end
function CFrame.fromAxisAngle(e, t) return eixo(e, t) end
function CFrame.Angles(x, y, z) return eixo(V3(1), x or 0) * eixo(V3(0, 1), y or 0) * eixo(V3(0, 0, 1), z or 0) end
CFrame.fromEulerAnglesXYZ = CFrame.Angles
function CFrame.fromEulerAnglesYXZ(x, y, z) return eixo(V3(0, 1), y) * eixo(V3(1), x) * eixo(V3(0, 0, 1), z) end
CFrame.fromOrientation = CFrame.fromEulerAnglesYXZ
function CFrame.fromRotationBetweenVectors(a, b)
	a, b = a.Unit, b.Unit
	local e = a:Cross(b)
	if e.Magnitude < 1e-6 then return if a:Dot(b) > 0 then CFrame.identity else eixo(if math.abs(a.X) < 0.9 then a:Cross(V3(1)) else a:Cross(V3(0, 1)), math.pi) end
	return eixo(e, math.acos(math.clamp(a:Dot(b), -1, 1)))
end
