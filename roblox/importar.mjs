// GLB do Blender para a malha compacta em studs, em roblox/malhas. Lê roblox/modelos (com esqueleto) e modelos/ (parados).
// Com esqueleto sai Vivo_<bicho>.txt; parado sai Obj_<bicho>.txt. Medidas de tudo em Modelos3D.txt.
// uso: node roblox/importar.mjs [nome ...]
import { readFileSync, writeFileSync, readdirSync, renameSync, mkdirSync, rmdirSync, statSync } from 'node:fs'
import { zstdCompressSync } from 'node:zlib'
import assert from 'node:assert/strict'

const METRO = 3.57, PASSO = .0013
const pedidos = process.argv.slice(2)
if (process.argv[1]?.endsWith('importar.mjs')) process.chdir(new URL('..', import.meta.url).pathname)
const srgb = v => v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055
const LARG = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 }
const LER = {  5121: [1, 'readUInt8', 255], 5123: [2, 'readUInt16LE', 65535], 5125: [4, 'readUInt32LE', 1], 5126: [4, 'readFloatLE', 1] }

export function abrir(arq) {
  const b = readFileSync(arq), fim = 20 + b.readUInt32LE(12)
  const j = JSON.parse(b.subarray(20, fim)), d = b.subarray(fim + 8)
  const campo = id => {
    const a = j.accessors[id], v = j.bufferViews[a.bufferView], [t, f, div] = LER[a.componentType], n = LARG[a.type]
    const ini = (v.byteOffset ?? 0) + (a.byteOffset ?? 0), passo = v.byteStride ?? t * n
    return Array.from({ length: a.count }, (_, i) => Array.from({ length: n }, (_, k) => d[f](ini + i * passo + k * t) / (a.normalized ? div : 1)))
  }
  // Corpo vivo: a junta de cada osso sai da matriz de ligação; o giro de repouso não interessa, porque todo osso nasce alinhado.
  const esqueleto = skin => {
    const ib = campo(skin.inverseBindMatrices), pai = new Map()
    j.nodes.forEach((n, i) => n.children?.forEach(c => pai.set(c, i)))
    const lista = skin.joints.map((no, i) => {
      const m = ib[i], p = [0, 1, 2].map(e => -(m[e * 4] * m[12] + m[e * 4 + 1] * m[13] + m[e * 4 + 2] * m[14]))
      return { nome: j.nodes[no].name, p: p.map(v => v * METRO), pai: skin.joints.indexOf(pai.get(no)), i }
    })
    // Pai sempre antes do filho.
    const ordem = [], por = q => { if (ordem.includes(q)) return; if (q.pai >= 0) por(lista[q.pai]); ordem.push(q) }
    lista.forEach(por)
    return { ordem, novo: lista.map(q => ordem.indexOf(q)) }
  }
  return j.nodes.filter(n => n.mesh !== undefined).map(n => {
    assert(!n.rotation && !n.scale, `${arq}: ${n.name} tem giro ou escala; use juntar()`)
    const V = [], F = []
    for (const p of j.meshes[n.mesh].primitives) {
      const base = V.length, P = campo(p.attributes.POSITION), N = campo(p.attributes.NORMAL)
      assert(p.attributes.COLOR_0 !== undefined, `${arq}: ${n.name} sem cor de vértice`)
      const C = campo(p.attributes.COLOR_0), I = campo(p.indices).flat()
      const UV = p.attributes.TEXCOORD_0 !== undefined && campo(p.attributes.TEXCOORD_0)
      const J = p.attributes.JOINTS_0 !== undefined && campo(p.attributes.JOINTS_0), W = J && campo(p.attributes.WEIGHTS_0)
      P.forEach((q, i) => V.push({ p: q.map(v => v * METRO), n: N[i], uv: UV && UV[i], c: C[i].slice(0, 3).map(v => srgb(v) * 255), j: J && J[i], w: W && W[i] }))
      for (let i = 0; i < I.length; i += 3) F.push([I[i] + base, I[i + 1] + base, I[i + 2] + base])
    }
    return { nome: n.name, ao: n.extras?.ao === 1, junta: (n.translation ?? [0, 0, 0]).map(v => v * METRO), V, F, corpo: n.skin !== undefined && esqueleto(j.skins[n.skin]) }
  })
}

function gravar(nome, V, F, ossos) {
  assert(V.length < 65536, nome)
  const b = Buffer.alloc(12 + V.length * 15 + F.length * 7)
  b.writeUInt32LE(0x334d4600); b.writeUInt32LE(V.length, 4); b.writeUInt32LE(F.length, 8)
  V.forEach(({ p, n, c, uv }, i) => {
    const k = 12 + i * 15
    p.forEach((v, j) => b.writeInt16LE(Math.round(v / PASSO), k + j * 2))
    c.forEach((v, j) => { b[k + 6 + j] = Math.max(0, Math.min(255, Math.round(v))) })
    if (uv) uv.forEach((v, j) => b.writeUInt16LE(Math.round(65535 * Math.max(0, Math.min(1, v))), k + 9 + 2 * j))
    let [x, y, z] = n; const s = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1; x /= s; z /= s
    if (y < 0) [x, z] = [(1 - Math.abs(z)) * (x < 0 ? -1 : 1), (1 - Math.abs(x)) * (z < 0 ? -1 : 1)]
    b[k + 13] = Math.round(127.5 * (1 + x)); b[k + 14] = Math.round(127.5 * (1 + z))
  })
  F.forEach((f, i) => f.forEach((v, j) => b.writeUInt16LE(v, 12 + V.length * 15 + i * 7 + 2 * j)))
  const t = zstdCompressSync(ossos ? Buffer.concat([b, vestir(V, ossos)]) : b).toString('base64')
  assert(t.length < 200000, `${nome}: ${t.length} caracteres`)
  writeFileSync(`roblox/malhas/${nome}.txt`, t)
}

// Depois das faces, 8 bytes por vértice: quatro ossos e quatro pesos que somam 255.
function vestir(V, corpo) {
  const b = Buffer.alloc(V.length * 8)
  V.forEach((v, i) => {
    const w = v.w.map(q => Math.round(q * 255)); w[w.indexOf(Math.max(...w))] += 255 - w.reduce((a, q) => a + q, 0)
    for (let q = 0; q < 4; q++) { b[i * 8 + q] = w[q] ? corpo.novo[v.j[q]] : 0; b[i * 8 + 4 + q] = w[q] }
  })
  return b
}

if (process.argv[1]?.endsWith('importar.mjs')) {
  const medidas = {}
  const r3 = a => a.map(v => +v.toFixed(3))
  // O que tem esqueleto vale no lugar do parado.
  const arquivos = {}
  for (const pasta of ['modelos', 'roblox/modelos']) for (const f of readdirSync(pasta)) if (f.endsWith('.glb')) arquivos[f.slice(0, -4)] = `${pasta}/${f}`
  for (const [nome, arq] of Object.entries(arquivos).sort()) {
    if (pedidos.length && !pedidos.includes(nome)) continue
    const pecas = abrir(arq)
    let y0 = 1e9, y1 = -1e9
    for (const q of pecas) for (const v of q.V) { y0 = Math.min(y0, v.p[1] + q.junta[1]); y1 = Math.max(y1, v.p[1] + q.junta[1]) }
    const m = { tri: 0, partes: {} }, mn = [1e9, 1e9, 1e9], mx = [-1e9, -1e9, -1e9]
    for (const q of pecas) {
      for (const v of q.V) {
        v.p.forEach((p, i) => { mn[i] = Math.min(mn[i], p + q.junta[i]); mx[i] = Math.max(mx[i], p + q.junta[i]) })
      }
      const c = [0, 1, 2].map(i => { let a = 1e9, b = -1e9; for (const v of q.V) { a = Math.min(a, v.p[i]); b = Math.max(b, v.p[i]) } return (a + b) / 2 })
      const chave = q.corpo ? `Vivo_${nome}` : pecas.length > 1 ? `Bicho_${nome}_${q.nome}` : nome.startsWith('item_') ? `Item_${nome.slice(5)}` : `Obj_${nome}`
      // O compacto do item sai centrado; o centro fica em Modelos3D e Figuras o repõe.
      if (chave.startsWith('Item_')) {
        const centro = r3(c)
        for (const v of q.V) v.p = v.p.map((p, i) => p - centro[i])
      }
      gravar(chave, q.V, q.F, q.corpo)
      if (q.corpo) {
        delete m.partes
        m.ossos = q.corpo.ordem.map(o => [o.nome, q.corpo.ordem.findIndex(p => p.i === o.pai), ...r3(o.p)])
        // Sola: o meio do que o pé encosta no chão. É ela que a animação planta no terreno.
        m.solas = {}
        if (m.ossos.some(([osso]) => osso === 'coxa_fd')) { m.apoios = {}; m.contornos = {} }
        q.corpo.ordem.forEach((o, i) => {
          if (!o.nome.startsWith('pe_')) return
          const meus = q.V.filter(v => v.j.some((k, n) => q.corpo.novo[k] === i && v.w[n] > .4)).map(v => v.p)
          assert(meus.length, `${nome}: ${o.nome} sem vértice`)
          const y = Math.min(...meus.map(p => p[1])), base = meus.filter(p => p[1] < y + .12)
          m.solas[o.nome] = r3([0, 1, 2].map(e => e === 1 ? y : (Math.min(...base.map(p => p[e])) + Math.max(...base.map(p => p[e]))) / 2))
          // Retângulo que inclui a ponta dos dedos. O cliente lê o chão só ao pousar.
          if (m.apoios) {
            const sola = m.solas[o.nome]
            m.apoios[o.nome] = [0, 2].map(e => Math.ceil(1000 * Math.max(...meus.map(p => Math.abs(p[e] - sola[e])))) / 1000)
            const pontos = new Map()
            for (const p of meus) if (p[1] < y + .012) {
              const q = p.map((x, j) => +(Math.round(x / PASSO) * PASSO - sola[j]).toFixed(5))
              pontos.set(q.join(), q)
            }
            m.contornos[o.nome] = [...pontos.values()]
          }
        })
        // Ponta da cauda, a partir da última junta: é até ali que vai a corda de client/Corpo/Cauda.luau.
        const fim = q.corpo.ordem.findLastIndex(o => /^cauda\d$/.test(o.nome))
        if (fim >= 0) {
          const j = q.corpo.ordem[fim].p, longe = q.V.filter(v => v.j.some((k, n) => q.corpo.novo[k] === fim && v.w[n] > .4)).map(v => v.p.map((x, e) => x - j[e]))
            .sort((a, b) => Math.hypot(...b) - Math.hypot(...a)).slice(0, 12)
          if (longe.length) m.cauda = r3([0, 1, 2].map(e => longe.reduce((s, p) => s + p[e], 0) / longe.length))
        }
      } else m.partes[pecas.length > 1 ? q.nome : 'tudo'] = { j: r3(q.junta), c: r3(c) }
      m.tri += q.F.length
    }
    m.tam = r3(mx.map((v, i) => v - mn[i])); m.base = +y0.toFixed(3)
    medidas[nome] = m
    console.log(nome, m.tri, 'triângulos,', m.tam.join(' x '), 'studs')
  }
  // Vários modeladores importam ao mesmo tempo: relê e troca o arquivo inteiro com a vez na mão.
  const vez = 'roblox/malhas/.vez'
  for (let i = 0; ; i++) {
    try { mkdirSync(vez); break } catch (e) {
      try { if (Date.now() - statSync(vez).mtimeMs > 10000) rmdirSync(vez) } catch {}
      if (i > 200) throw e
      await new Promise(r => setTimeout(r, 50))
    }
  }
  try {
    let antes = {}
    try { antes = JSON.parse(readFileSync('roblox/malhas/Modelos3D.txt', 'utf8')) } catch {}
    writeFileSync(vez + '.txt', JSON.stringify({ ...antes, ...medidas }))
    renameSync(vez + '.txt', 'roblox/malhas/Modelos3D.txt')
  } finally { rmdirSync(vez) }
}
