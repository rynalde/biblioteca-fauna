// Filme dos bichos fora do Studio: roda client/Corpo no Luau e desenha a malha vestida, 24 quadros por cena.
// uso: node roblox/testes/filme.mjs <bicho> <cena[,cena...]> [saida.png] [--escala 1] [--fase filhote|jovem|adulto|idoso] [--vigor 0..1]
//      --fps 30 para repetir em outra cadência. MEDIR=1 SO_NUMEROS=1 pula a imagem.
//      Cenas em roblox/testes/cenas.luau. Linha de cima de lado, linha de baixo em três quartos. Saída padrão: saida/filmes/<bicho>_<cena>.png
import { readFileSync, writeFileSync, mkdtempSync, rmSync, mkdirSync } from 'node:fs'
import { spawnSync, execFileSync } from 'node:child_process'
import { tmpdir } from 'node:os'
import { join } from 'node:path'
import { zstdDecompressSync } from 'node:zlib'
import { abrir } from '../importar.mjs'
const raiz = new URL('../..', import.meta.url).pathname, ler = f => readFileSync(raiz + f, 'utf8')
process.chdir(raiz)
const args = process.argv.slice(2), op = (n, d) => { const i = args.indexOf('--' + n); return i < 0 ? d : args.splice(i, 2)[1] }
const fps = +op('fps', 60), escala = +op('escala', 1), fase = op('fase', 'adulto'), vigor = +op('vigor', 1), [tipo, cenas, saida] = args
const LUAU = process.env.LUAU || 'luau'
const m = JSON.parse(ler('roblox/malhas/Modelos3D.txt'))[tipo]
if (!m?.ossos) throw Error(`${tipo} ainda não tem esqueleto: rode kit.exportar_vivo e depois node roblox/importar.mjs ${tipo}`)
const [peca] = abrir(`roblox/modelos/${tipo}.glb`)
// Pontos reais da malha, inclusive unhas. Independente da aproximação usada pela IK.
if (!(fps >= 10 && fps <= 240)) throw Error('--fps deve estar entre 10 e 240')
const medir = cena => !!process.env.MEDIR || !!m.apoios && ['anda','trota','corre','curva','morro','subida','descida','arranque','freada','marchas'].includes(cena)
if (m.apoios && (cenas.split(',').some(medir) || cenas.split(',').includes('boteOnca'))) {
  // Leia as posições e os pesos de 8 bits da mesma fonte que o cliente.
  // As costuras de cor repetem vértices. Copas usa o primeiro de cada posição.
  const dados = zstdDecompressSync(Buffer.from(ler(`roblox/malhas/Vivo_${tipo}.txt`), 'base64'))
  const n = dados.readUInt32LE(4), faces = dados.readUInt32LE(8)
  if (faces !== peca.F.length || n !== peca.V.length) throw Error(`${tipo} precisa ser reimportado`)
  const inicio = 12 + 15 * n + 7 * faces
  const vistos = new Set()
  m.dedos = Object.fromEntries(Object.keys(m.solas).map(pe => [pe, []]))
  m.tornozelos = []
  for (let i = 0; i < n; i++) {
    const p = [0, 1, 2].map(e => dados.readInt16LE(12 + i * 15 + 2 * e) * .0013)
    const chave = p.join()
    if (vistos.has(chave)) continue
    vistos.add(chave)
    const k = inicio + 8 * i, pesos = []
    let pe
    for (let j = 0; j < 4; j++) {
      const w = dados[k + 4 + j]
      if (!w) continue
      const osso = dados[k + j], nome = m.ossos[osso][0]
      if (m.dedos[nome]) pe = nome
      pesos.push([osso + 1, w / 255])
    }
    if (!pe) continue
    if (pesos.length === 1) m.dedos[pe].push(p)
    else m.tornozelos.push([p, pesos])
  }
  for (const [pe, pontos] of Object.entries(m.dedos)) if (!pontos.length) throw Error(`${tipo} sem vértices de apoio em ${pe}`)
}
const luau = v => Array.isArray(v) ? `{${v.map(luau)}}` : typeof v === 'object' ? `{${Object.entries(v).map(([k, q]) => `["${k}"]=${luau(q)}`)}}` : JSON.stringify(v)
const mod = (nome, arq) => `\nM.${nome} = (function()\n${ler(arq)}\nend)()`
const base = `${ler('roblox/testes/cframe.luau')}\nlocal game, M = nil, {}\nlocal function require(n) return M[(n:match("[%w_]+$"))] end`
  + mod('Jeitos', 'roblox/src/shared/Jeitos.luau') + mod('AcoesOnca', 'roblox/src/shared/AcoesOnca.luau') + mod('Gestos', 'roblox/src/shared/Gestos.luau') + mod('Esqueleto', 'roblox/src/shared/Esqueleto.luau')
  + ['Musculos', 'Felino', 'Patas', 'Aves', 'Ragdoll'].map(n => mod(n, `roblox/src/client/Corpo/${n}.luau`)).join('') + mod('Corda', 'roblox/src/client/Corda.luau') + mod('Cauda', 'roblox/src/client/Corpo/Cauda.luau') + mod('Cenas', 'roblox/testes/cenas.luau')
const L = 300, COL = 8
const dir = mkdtempSync(join(tmpdir(), 'fauna-filme-'))
try {
  for (const cena of cenas.split(',')) {
    const arq = join(dir, cena + '.luau')
    writeFileSync(arq, `${base}\nlocal MEDIR, FPS = ${medir(cena)}, ${fps}\nlocal QTD = ${process.env.QTD || 'nil'}\nlocal SEM_CAUDA = ${!!process.env.SEM_CAUDA}\nlocal DEPURA = ${!!process.env.DEPURA}\nlocal TIPO, CENA, ESCALA, FASE, VIGOR, MODELO = "${tipo}", "${cena}", ${escala}, "${fase}", ${vigor}, ${luau(m)}\n${ler('roblox/testes/filme.luau')}`)
    const r = spawnSync(LUAU, ['-O2', arq], { encoding: 'utf8', maxBuffer: 1 << 28 })
    const linhas = r.stdout.split('\n'), quadros = linhas.filter(l => l.startsWith('Q '))
    console.log(`${tipo} ${cena}:`, linhas.filter(l => l && !l.startsWith('Q ')).join(' '), r.stderr.trim())
    if (r.status) process.exitCode = 1
    // Posição e giro de cada osso por quadro, para fotografar a pose no Blender.
    if (process.env.QUADROS) writeFileSync(join(process.env.QUADROS, `${tipo}_${cena}.txt`), quadros.join('\n'))
    if (r.status || process.env.SO_NUMEROS) continue
    const linhasImg = Math.ceil(quadros.length / COL), W = L * COL, H = L * 2 * linhasImg, img = Buffer.alloc(W * H * 3, 196), z = new Float32Array(W * H).fill(-1e9)
    const alcance = Math.max(m.tam[2], m.tam[1] * 1.3, m.tam[0] * 1.3) * escala * 1.12
    let minimoCauda = Infinity
    quadros.forEach((q, i) => {
      const v = q.split(' ').slice(3).map(Number), mats = []
      for (let k = 0; k + 12 <= v.length - 9; k += 12) mats.push(v.slice(k, k + 12))
      const chao = v.slice(-9), corpo = mats.shift()
      // Vértice vestido: soma dos ossos, cada um levando o ponto de repouso.
      const P = peca.V.map(t => {
        const o = [0, 0, 0]
        for (let n = 0; n < 4; n++) if (t.w[n]) {
          const j = peca.corpo.novo[t.j[n]], b = m.ossos[j], M = mats[j], d = [0, 1, 2].map(e => (t.p[e] - b[2 + e]) * escala)
          for (let e = 0; e < 3; e++) o[e] += t.w[n] * (M[e] + M[3 + e] * d[0] + M[6 + e] * d[1] + M[9 + e] * d[2])
        }
        return o
      })
      if (cena === 'paredeOnca') {
        P.forEach((p, i) => {
          if (peca.V[i].p[2] > 2.56) minimoCauda = Math.min(minimoCauda,p[1])
        })
      }
      const frente = [-corpo[9], 0, -corpo[11]], nf = Math.hypot(...frente) || 1; frente[0] /= nf; frente[2] /= nf
      const dir3 = [-frente[2], 0, frente[0]], meio = [corpo[0], corpo[1] + m.tam[1] * escala * .45, corpo[2]]
      ;[0, 1].forEach(vista => {
        const a = vista ? .9 : 0, el = vista ? .38 : .05
        // Câmera: olha o bicho pela direita dele; a vista de baixo gira para a frente e sobe.
        const dc = [0, 1, 2].map(e => (dir3[e] * Math.cos(a) + frente[e] * Math.sin(a)) * Math.cos(el) + (e === 1 ? Math.sin(el) : 0))
        const h = [dc[2], 0, -dc[0]], nh = Math.hypot(...h), hx = h.map(q => q / nh), up = [dc[1] * hx[2] - dc[2] * hx[1], dc[2] * hx[0] - dc[0] * hx[2], dc[0] * hx[1] - dc[1] * hx[0]]
        const x0 = (i % COL) * L, y0 = (Math.floor(i / COL) * 2 + vista) * L, k = L / alcance
        const proj = p => { const d = p.map((q, e) => q - meio[e]); return [x0 + L / 2 + k * d.reduce((s, q, e) => s + q * hx[e], 0), y0 + L * .56 - k * d.reduce((s, q, e) => s + q * up[e], 0), d.reduce((s, q, e) => s + q * dc[e], 0)] }
        const tri = (A, B, D, cor) => {
          const area = (B[0] - A[0]) * (D[1] - A[1]) - (B[1] - A[1]) * (D[0] - A[0]); if (Math.abs(area) < 1e-6) return
          for (let y = Math.max(y0, Math.floor(Math.min(A[1], B[1], D[1]))); y <= Math.min(y0 + L - 1, Math.ceil(Math.max(A[1], B[1], D[1]))); y++)
            for (let x = Math.max(x0, Math.floor(Math.min(A[0], B[0], D[0]))); x <= Math.min(x0 + L - 1, Math.ceil(Math.max(A[0], B[0], D[0]))); x++) {
              const w1 = ((x - A[0]) * (D[1] - A[1]) - (y - A[1]) * (D[0] - A[0])) / area, w2 = ((B[0] - A[0]) * (y - A[1]) - (B[1] - A[1]) * (x - A[0])) / area
              if (w1 < 0 || w2 < 0 || w1 + w2 > 1) continue
              const pz = A[2] + w1 * (B[2] - A[2]) + w2 * (D[2] - A[2]), c = y * W + x
              if (pz > z[c]) { z[c] = pz; img[c * 3] = cor[0]; img[c * 3 + 1] = cor[1]; img[c * 3 + 2] = cor[2] }
            }
        }
        // Chão: faixa ao longo do rumo, com marcas que mostram o pé escorregando.
        const faixa = q => { const f = Math.max(0, Math.min(7.999, q + 4)), a = Math.floor(f); return chao[a] + (chao[a + 1] - chao[a]) * (f - a) }, passo = m.tam[2] * escala * .35
        const anda = corpo[0] * frente[0] + corpo[2] * frente[2], larg = alcance * .3
        for (let g = Math.floor((anda - 4 * passo)); g < anda + 4 * passo; g++) {
          const q = [g, g + 1].map(t => { const s = t - anda, y = faixa(-s / passo) - .02; return [-larg, larg].map(l => proj([corpo[0] + frente[0] * s + dir3[0] * l, y, corpo[2] + frente[2] * s + dir3[2] * l])) })
          const cor = g & 1 ? [150, 140, 116] : [166, 156, 130]
          tri(q[0][0], q[0][1], q[1][0], cor); tri(q[0][1], q[1][1], q[1][0], cor)
        }
        const T = P.map(proj)
        for (const f of peca.F) {
          const [a, b, c] = f.map(n => P[n]), u = b.map((q, e) => q - a[e]), w = c.map((q, e) => q - a[e])
          const n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...n) || 1
          const luz = .62 + .38 * Math.max(0, (n[0] * dc[0] + n[1] * dc[1] + n[2] * dc[2]) / l * .55 + n[1] / l * .6)
          tri(T[f[0]], T[f[1]], T[f[2]], peca.V[f[0]].c.map(q => Math.min(255, q * luz * 1.1)))
        }
      })
    })
    for (let y = 0; y < H; y += L) for (let x = 0; x < W; x++) img.fill(120, (y * W + x) * 3, (y * W + x) * 3 + 3)
    for (let x = 0; x < W; x += L) for (let y = 0; y < H; y++) img.fill(120, (y * W + x) * 3, (y * W + x) * 3 + 3)
    mkdirSync('saida/filmes', { recursive: true })
    if (cena === 'paredeOnca') {
      console.log('altura mínima da cauda', minimoCauda)
      if (!(minimoCauda > 0 && Number.isFinite(minimoCauda))) throw Error('Cauda sem folga no chão')
    }
    const alvo = saida ?? `saida/filmes/${tipo}_${cena}.png`
    execFileSync('magick', ['ppm:-', '-resize', '75%', alvo], { input: Buffer.concat([Buffer.from(`P6 ${W} ${H} 255\n`), img]) })
    console.log(' ', alvo)
  }
} finally { rmSync(dir, { recursive: true }) }
