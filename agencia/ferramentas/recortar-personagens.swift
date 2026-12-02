// recortar-personagens.swift — recorta os personagens das folhas do CEO (grátis, 100% local, sem internet).
//
// Usa só o que já vem no macOS: ImageIO (lê .webp/.png), Vision (recorte de "primeiro plano" — o mesmo do
// "copiar objeto" das Fotos) e CoreGraphics. Nada pago, nenhuma conta, nenhuma API.
//
// USO (na pasta "Agencia IA Dream"):
//   swift ferramentas/recortar-personagens.swift                 → recorta TODOS os personagens do JSON
//   swift ferramentas/recortar-personagens.swift gerente-geral   → recorta só um (ou vários, separados por espaço)
//   swift ferramentas/recortar-personagens.swift --detectar escritorio/referencias-personagens/folhas-2026-11-19/01-especialista-instagram.webp
//        → lista os "blocos" (figuras) achados sobre o fundo cinza, com [x, y, w, h], para montar o JSON
//
// ENTRADA: escritorio/personagens/personagens.json (manifesto editável à mão — veja escritorio/LEIA-ME-PERSONAGENS-FOLHAS.md)
// SAÍDA  : escritorio/personagens/<slug>/<nome>.png (fundo transparente, proporção original, nunca esticado)
//          escritorio/personagens/indice.json (tamanho de cada PNG, ponto do pé/assento e metros por pixel — o escritório lê este arquivo)
import Foundation
import CoreGraphics
import ImageIO
import Vision
import UniformTypeIdentifiers

// ---------------------------------------------------------------- imagem RGBA simples
struct Img {
  var w: Int, h: Int
  var px: [UInt8] // RGBA, alfa NÃO pré-multiplicado
  func i(_ x: Int, _ y: Int) -> Int { (y * w + x) * 4 }
}

func carregar(_ caminho: String) -> (CGImage, Img) {
  let url = URL(fileURLWithPath: caminho)
  guard let src = CGImageSourceCreateWithURL(url as CFURL, nil), let cg = CGImageSourceCreateImageAtIndex(src, 0, nil) else {
    fputs("ERRO: não consegui abrir \(caminho)\n", stderr); exit(1)
  }
  let w = cg.width, h = cg.height
  var px = [UInt8](repeating: 0, count: w * h * 4)
  let cs = CGColorSpace(name: CGColorSpace.sRGB)!
  px.withUnsafeMutableBytes { buf in
    let ctx = CGContext(data: buf.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4, space: cs, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.draw(cg, in: CGRect(x: 0, y: 0, width: w, height: h))
  }
  return (cg, Img(w: w, h: h, px: px)) // as folhas são opacas: pré-multiplicado == normal
}

func salvarPNG(_ img: Img, _ caminho: String) {
  let cs = CGColorSpace(name: CGColorSpace.sRGB)!
  let dados = Data(img.px) as CFData
  let prov = CGDataProvider(data: dados)!
  let cg = CGImage(width: img.w, height: img.h, bitsPerComponent: 8, bitsPerPixel: 32, bytesPerRow: img.w * 4, space: cs,
                   bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.last.rawValue), provider: prov, decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
  let url = URL(fileURLWithPath: caminho)
  try? FileManager.default.createDirectory(at: url.deletingLastPathComponent(), withIntermediateDirectories: true)
  let dest = CGImageDestinationCreateWithURL(url as CFURL, UTType.png.identifier as CFString, 1, nil)!
  CGImageDestinationAddImage(dest, cg, nil)
  if !CGImageDestinationFinalize(dest) { fputs("ERRO ao salvar \(caminho)\n", stderr); exit(1) }
}

// cor do fundo: mediana dos pixels da borda (o fundo das folhas é cinza liso)
func corFundo(_ img: Img, x0: Int = 0, y0: Int = 0, x1: Int? = nil, y1: Int? = nil) -> [Double] {
  let xa = max(0, x0), ya = max(0, y0), xb = min(img.w, x1 ?? img.w), yb = min(img.h, y1 ?? img.h)
  var r: [Int] = [], g: [Int] = [], b: [Int] = []
  func add(_ x: Int, _ y: Int) { let k = img.i(x, y); r.append(Int(img.px[k])); g.append(Int(img.px[k + 1])); b.append(Int(img.px[k + 2])) }
  for x in stride(from: xa, to: xb, by: 2) { for d in 0..<3 { add(x, ya + d); add(x, yb - 1 - d) } }
  for y in stride(from: ya, to: yb, by: 2) { for d in 0..<3 { add(xa + d, y); add(xb - 1 - d, y) } }
  func med(_ a: [Int]) -> Double { let s = a.sorted(); return Double(s[s.count / 2]) }
  return [med(r), med(g), med(b)]
}

func difFundo(_ img: Img, _ x: Int, _ y: Int, _ bg: [Double]) -> Double {
  let k = img.i(x, y)
  return max(abs(Double(img.px[k]) - bg[0]), abs(Double(img.px[k + 1]) - bg[1]), abs(Double(img.px[k + 2]) - bg[2]))
}

// ---------------------------------------------------------------- --detectar: blocos sobre o fundo
func detectar(_ caminho: String) {
  let (_, img) = carregar(caminho)
  let bg = corFundo(img)
  let w = img.w, h = img.h
  var fg = [Bool](repeating: false, count: w * h)
  for y in 0..<h { for x in 0..<w { fg[y * w + x] = difFundo(img, x, y, bg) > 24 } }
  // dilata 5 px (junta partes da mesma figura: dedos, cadarço, sombra fina)
  let r = 5
  var dil = [Bool](repeating: false, count: w * h)
  var linha = [Bool](repeating: false, count: w * h)
  for y in 0..<h { var ult = -999; for x in 0..<w { if fg[y * w + x] { ult = x }; if x - ult <= r { linha[y * w + x] = true } }
    ult = 99999; for x in stride(from: w - 1, through: 0, by: -1) { if fg[y * w + x] { ult = x }; if ult - x <= r { linha[y * w + x] = true } } }
  for x in 0..<w { var ult = -999; for y in 0..<h { if linha[y * w + x] { ult = y }; if y - ult <= r { dil[y * w + x] = true } }
    ult = 99999; for y in stride(from: h - 1, through: 0, by: -1) { if linha[y * w + x] { ult = y }; if ult - y <= r { dil[y * w + x] = true } } }
  var rot = [Int32](repeating: -1, count: w * h)
  var blocos: [(Int, Int, Int, Int, Int)] = []
  var fila = [Int](); fila.reserveCapacity(w * h)
  for s in 0..<(w * h) where dil[s] && rot[s] < 0 {
    let id = Int32(blocos.count)
    fila.removeAll(keepingCapacity: true); fila.append(s); rot[s] = id
    var x0 = w, y0 = h, x1 = -1, y1 = -1, n = 0, q = 0
    while q < fila.count {
      let p = fila[q]; q += 1
      let px = p % w, py = p / w
      if fg[p] { n += 1; x0 = min(x0, px); y0 = min(y0, py); x1 = max(x1, px); y1 = max(y1, py) }
      for dy in -1...1 { for dx in -1...1 {
        let nx = px + dx, ny = py + dy
        if nx < 0 || ny < 0 || nx >= w || ny >= h { continue }
        let o = ny * w + nx
        if dil[o] && rot[o] < 0 { rot[o] = id; fila.append(o) }
      } }
    }
    blocos.append((x0, y0, x1 - x0 + 1, y1 - y0 + 1, n))
  }
  let bons = blocos.filter { $0.4 > 400 }.sorted { ($0.1 / 200, $0.0) < ($1.1 / 200, $1.0) }
  print("fundo = rgb(\(Int(bg[0])), \(Int(bg[1])), \(Int(bg[2])))  ·  \(bons.count) blocos [x, y, w, h] (pixels):")
  for b in bons { print("  [\(b.0), \(b.1), \(b.2), \(b.3)]   pixels=\(b.4)") }
}

// ---------------------------------------------------------------- recorte com o Vision
// Máscara de primeiro plano (0..1) do retângulo, na resolução original. Escolhe as "instâncias" que o Vision achou.
func mascaraVision(_ cg: CGImage, modo: String, foco: CGRect?) -> [Float]? {
  let req = VNGenerateForegroundInstanceMaskRequest()
  let handler = VNImageRequestHandler(cgImage: cg, options: [:])
  do { try handler.perform([req]) } catch { fputs("  Vision falhou: \(error)\n", stderr); return nil }
  guard let obs = req.results?.first else { return nil }
  let w = cg.width, h = cg.height
  func mascara(_ inst: IndexSet) -> [Float]? {
    guard let buf = try? obs.generateScaledMaskForImage(forInstances: inst, from: handler) else { return nil }
    CVPixelBufferLockBaseAddress(buf, .readOnly); defer { CVPixelBufferUnlockBaseAddress(buf, .readOnly) }
    let bw = CVPixelBufferGetWidth(buf), bh = CVPixelBufferGetHeight(buf), bpr = CVPixelBufferGetBytesPerRow(buf)
    let base = CVPixelBufferGetBaseAddress(buf)!
    var out = [Float](repeating: 0, count: w * h)
    for y in 0..<h { let sy = min(bh - 1, y * bh / h)
      let row = (base + sy * bpr).assumingMemoryBound(to: Float32.self)
      for x in 0..<w { out[y * w + x] = row[min(bw - 1, x * bw / w)] } }
    return out
  }
  if modo == "todas" || obs.allInstances.count <= 1 { return mascara(obs.allInstances) }
  // "pessoa": fica com as instâncias que tocam a área de foco (onde está o personagem) e descarta o resto (cubo, pedra, cavalete…)
  var escolhidas = IndexSet()
  var maior = (0, 0)
  for inst in obs.allInstances {
    guard let m = mascara(IndexSet(integer: inst)) else { continue }
    var n = 0, dentro = 0
    for y in 0..<h { for x in 0..<w where m[y * w + x] > 0.5 { n += 1
      if let f = foco, f.contains(CGPoint(x: x, y: y)) { dentro += 1 } } }
    if n > maior.1 { maior = (inst, n) }
    if foco != nil && dentro > max(30, n / 20) { escolhidas.insert(inst) }
  }
  if escolhidas.isEmpty { escolhidas.insert(maior.0) }
  return mascara(escolhidas)
}

func pontoEmPoligono(_ x: Double, _ y: Double, _ pol: [[Double]]) -> Bool {
  var dentro = false; var j = pol.count - 1
  for i in 0..<pol.count {
    let xi = pol[i][0], yi = pol[i][1], xj = pol[j][0], yj = pol[j][1]
    if (yi > y) != (yj > y) && x < (xj - xi) * (y - yi) / (yj - yi) + xi { dentro.toggle() }
    j = i
  }
  return dentro
}

struct Saida: Codable { var arquivo: String; var w: Int; var h: Int; var pe: [Double]; var mPorPx: Double; var tipo: String; var espelhavel: Bool; var olha: String; var origem: [Int]; var figuraPx: Int; var alturaRel: Double? = nil }

func recortarItem(folha: (CGImage, Img), nome: String, item: [String: Any], slug: String, pastaSaida: String, tipo: String) -> Saida? {
  let (cgFolha, img) = folha
  guard let r = item["ret"] as? [Double], r.count == 4 else { fputs("  \(slug)/\(nome): falta \"ret\" [x,y,w,h]\n", stderr); return nil }
  let pad = Int((item["margem"] as? Double) ?? 14)
  let x0 = max(0, Int(r[0]) - pad), y0 = max(0, Int(r[1]) - pad)
  let x1 = min(img.w, Int(r[0] + r[2]) + pad), y1 = min(img.h, Int(r[1] + r[3]) + pad)
  let cw = x1 - x0, ch = y1 - y0
  guard let cgCrop = cgFolha.cropping(to: CGRect(x: x0, y: y0, width: cw, height: ch)) else { return nil }
  let bg = corFundo(img, x0: x0, y0: y0, x1: x1, y1: y1)
  // ---- máscara ----
  let usarVision = (item["mascara"] as? String ?? "vision") != "retangulo"
  var alfa = [Float](repeating: 1, count: cw * ch)
  if usarVision {
    var foco: CGRect? = nil
    if let f = item["foco"] as? [Double], f.count == 4 { foco = CGRect(x: f[0] - Double(x0), y: f[1] - Double(y0), width: f[2], height: f[3]) }
    else { foco = CGRect(x: Double(cw) * 0.3, y: Double(ch) * 0.05, width: Double(cw) * 0.4, height: Double(ch) * 0.5) } // cabeça e tronco
    guard let m = mascaraVision(cgCrop, modo: item["instancias"] as? String ?? "pessoa", foco: foco) else { fputs("  \(slug)/\(nome): o Vision não achou nada\n", stderr); return nil }
    alfa = m
  }
  // fora do retângulo pedido (margem) não entra nada de outras figuras vizinhas
  let rx0 = Int(r[0]) - x0, ry0 = Int(r[1]) - y0, rx1 = rx0 + Int(r[2]), ry1 = ry0 + Int(r[3])
  let folga = Int((item["folga"] as? Double) ?? 6)
  for y in 0..<ch { for x in 0..<cw where x < rx0 - folga || x >= rx1 + folga || y < ry0 - folga || y >= ry1 + folga { alfa[y * cw + x] = 0 } }
  // ---- apagar (cubo/pedra/banco onde o personagem senta; objetos soltos): polígonos em coordenadas da folha ----
  if let pols = item["apagar"] as? [[[Double]]] {
    for pol in pols { for y in 0..<ch { for x in 0..<cw where pontoEmPoligono(Double(x + x0) + 0.5, Double(y + y0) + 0.5, pol) { alfa[y * cw + x] = 0 } } }
  }
  // apagar_cinza: dentro destes retângulos, some só o que é cinza neutro (o cubo), mantendo tênis, mãos e roupa colorida
  if let zonas = item["apagar_cinza"] as? [[Double]] {
    let lumMin = (item["cinza_min"] as? Double) ?? 50, satMax = (item["cinza_sat"] as? Double) ?? 14
    for z in zonas where z.count == 4 {
      for y in max(0, Int(z[1]) - y0)..<min(ch, Int(z[1] + z[3]) - y0) { for x in max(0, Int(z[0]) - x0)..<min(cw, Int(z[0] + z[2]) - x0) {
        let k = img.i(x + x0, y + y0)
        let R = Double(img.px[k]), G = Double(img.px[k + 1]), B = Double(img.px[k + 2])
        let mx = max(R, G, B), mn = min(R, G, B)
        if mx - mn <= satMax && (R + G + B) / 3 >= lumMin { alfa[y * cw + x] = 0 }
      } }
    }
  }
  // ---- limpeza: tira poeira solta (ilhas pequenas) mantendo o maior pedaço e os que encostam nele ----
  removerIlhas(&alfa, cw, ch, minimo: Int((item["ilha_min"] as? Double) ?? 120))
  // ---- borda sem halo cinza: borda 1 px mais justa + "descontamina" a cor do fundo nos pixels semitransparentes ----
  var out = Img(w: cw, h: ch, px: [UInt8](repeating: 0, count: cw * ch * 4))
  let aperto = Float((item["aperto"] as? Double) ?? 0.12)
  for y in 0..<ch { for x in 0..<cw {
    var a = alfa[y * cw + x]
    a = max(0, min(1, (a - aperto) / (1 - aperto)))
    let k = img.i(x + x0, y + y0), o = out.i(x, y)
    if a <= 0.004 { continue }
    // pixels de borda muito parecidos com o fundo ficam mais transparentes (halo)
    let d = difFundo(img, x + x0, y + y0, bg)
    if a < 0.98 && d < 10 { a *= Float(d / 10) }
    if a <= 0.004 { continue }
    for c in 0..<3 {
      var v = Double(img.px[k + c])
      if a < 0.98 { v = (v - (1 - Double(a)) * bg[c]) / Double(a) } // cor sem o cinza do fundo misturado
      out.px[o + c] = UInt8(max(0, min(255, v.rounded())))
    }
    out.px[o + 3] = UInt8(max(0, min(255, (Double(a) * 255).rounded())))
  } }
  // ---- recorta justo (+4 px) ----
  var bx0 = cw, by0 = ch, bx1 = -1, by1 = -1
  for y in 0..<ch { for x in 0..<cw where out.px[out.i(x, y) + 3] > 8 { bx0 = min(bx0, x); by0 = min(by0, y); bx1 = max(bx1, x); by1 = max(by1, y) } }
  if bx1 < 0 { fputs("  \(slug)/\(nome): recorte vazio\n", stderr); return nil }
  let m = 4
  bx0 = max(0, bx0 - m); by0 = max(0, by0 - m); bx1 = min(cw - 1, bx1 + m); by1 = min(ch - 1, by1 + m)
  let fw = bx1 - bx0 + 1, fh = by1 - by0 + 1
  var fin = Img(w: fw, h: fh, px: [UInt8](repeating: 0, count: fw * fh * 4))
  for y in 0..<fh { for x in 0..<fw { let a = out.i(x + bx0, y + by0), b = fin.i(x, y); for c in 0..<4 { fin.px[b + c] = out.px[a + c] } } }
  // cor "sangrada" nos pixels transparentes (evita contorno escuro quando o navegador reduz a imagem)
  sangrarCor(&fin)
  let arquivo = "\(slug)/\(nome).png"
  salvarPNG(fin, "\(pastaSaida)/\(arquivo)")
  // ---- âncora: pé (centro de baixo) ou assento (ponto marcado na folha) ----
  let ox = Double(x0 + bx0), oy = Double(y0 + by0)
  var pe: [Double]
  if let a = item["assento"] as? [Double], a.count == 2 { pe = [a[0] - ox, a[1] - oy] }
  else if let a = item["pe"] as? [Double], a.count == 2 { pe = [a[0] - ox, a[1] - oy] }
  else {
    // pé automático: centro horizontal dos pixels da faixa de baixo (sola), na última linha com pixel
    var soma = 0.0, n = 0.0, base = 0
    for y in stride(from: fh - 1, through: 0, by: -1) { var tem = false; for x in 0..<fw where fin.px[fin.i(x, y) + 3] > 128 { tem = true; break }; if tem { base = y; break } }
    for y in max(0, base - Int(Double(fh) * 0.06))...base { for x in 0..<fw where fin.px[fin.i(x, y) + 3] > 128 { soma += Double(x); n += 1 } }
    pe = [n > 0 ? soma / n : Double(fw) / 2, Double(base) + 1]
  }
  return Saida(arquivo: arquivo, w: fw, h: fh, pe: pe.map { ($0 * 10).rounded() / 10 }, mPorPx: 0, tipo: tipo, espelhavel: (item["espelhavel"] as? Bool) ?? true,
               olha: (item["olha"] as? String) ?? "direita", origem: [Int(ox), Int(oy)], figuraPx: by1 - by0 + 1 - 2 * m)
}

func removerIlhas(_ a: inout [Float], _ w: Int, _ h: Int, minimo: Int) {
  var rot = [Int32](repeating: -1, count: w * h)
  var tam: [Int] = []
  var fila = [Int]()
  for s in 0..<(w * h) where a[s] > 0.35 && rot[s] < 0 {
    let id = Int32(tam.count); fila.removeAll(keepingCapacity: true); fila.append(s); rot[s] = id
    var q = 0
    while q < fila.count { let p = fila[q]; q += 1; let x = p % w, y = p / w
      for dy in -1...1 { for dx in -1...1 { let nx = x + dx, ny = y + dy
        if nx < 0 || ny < 0 || nx >= w || ny >= h { continue }
        let o = ny * w + nx; if a[o] > 0.35 && rot[o] < 0 { rot[o] = id; fila.append(o) } } } }
    tam.append(fila.count)
  }
  guard let maior = tam.max() else { return }
  for s in 0..<(w * h) { let r = rot[s]
    if r >= 0 { let t = tam[Int(r)]; if t < minimo && t < maior { a[s] = 0 } }
    else if a[s] > 0 { // pixel fraco: some se não encosta em nada forte
      let x = s % w, y = s / w; var perto = false
      for dy in -2...2 { for dx in -2...2 { let nx = x + dx, ny = y + dy
        if nx >= 0 && ny >= 0 && nx < w && ny < h { let o = ny * w + nx; if rot[o] >= 0 && tam[Int(rot[o])] >= minimo { perto = true } } } }
      if !perto { a[s] = 0 }
    }
  }
}

func sangrarCor(_ img: inout Img) {
  let w = img.w, h = img.h
  var feito = [Bool](repeating: false, count: w * h)
  for p in 0..<(w * h) where img.px[p * 4 + 3] > 0 { feito[p] = true }
  for _ in 0..<6 {
    var novo = feito
    for y in 0..<h { for x in 0..<w where !feito[y * w + x] {
      var s = [0, 0, 0], n = 0
      for (dx, dy) in [(1, 0), (-1, 0), (0, 1), (0, -1)] { let nx = x + dx, ny = y + dy
        if nx >= 0 && ny >= 0 && nx < w && ny < h && feito[ny * w + nx] { let k = img.i(nx, ny); s[0] += Int(img.px[k]); s[1] += Int(img.px[k + 1]); s[2] += Int(img.px[k + 2]); n += 1 } }
      if n > 0 { let k = img.i(x, y); for c in 0..<3 { img.px[k + c] = UInt8(s[c] / n) }; novo[y * w + x] = true }
    } }
    feito = novo
  }
}

// ---------------------------------------------------------------- principal
let args = Array(CommandLine.arguments.dropFirst())
if args.first == "--versao" { print("recortar-personagens 1.0"); exit(0) }
if args.first == "--detectar" {
  for c in args.dropFirst() { print("== \(c)"); detectar(c) }
  exit(0)
}
let raiz = FileManager.default.currentDirectoryPath
let pastaEsc = "\(raiz)/escritorio"
let caminhoJSON = "\(pastaEsc)/personagens/personagens.json"
guard let dadosJSON = FileManager.default.contents(atPath: caminhoJSON),
      let manifesto = (try? JSONSerialization.jsonObject(with: dadosJSON)) as? [String: Any],
      let lista = manifesto["personagens"] as? [String: Any] else {
  fputs("ERRO: rode na pasta \"Agencia IA Dream\" — não achei \(caminhoJSON) (ou o JSON está com erro de vírgula/aspas).\n", stderr); exit(1)
}
let pastaSaida = "\(pastaEsc)/personagens"
let caminhoIndice = "\(pastaSaida)/indice.json"
var indice: [String: [String: Saida]] = [:]
if let d = FileManager.default.contents(atPath: caminhoIndice), let ant = try? JSONDecoder().decode([String: [String: Saida]].self, from: d) { indice = ant }
let pedidos = Set(args)
let grupos = ["vistas": "corpo", "poses": "acoes", "expressoes": "rosto", "retrato": "rosto"]
for (slug, valor) in lista.sorted(by: { $0.key < $1.key }) {
  if !pedidos.isEmpty && !pedidos.contains(slug) { continue }
  guard let p = valor as? [String: Any], let folhaRel = p["folha"] as? String else { continue }
  let t0 = Date()
  let folha = carregar("\(pastaEsc)/\(folhaRel)")
  let altura = (p["altura_m"] as? Double) ?? 1.75
  var saidas: [String: Saida] = [:]
  var alturaItem: [String: Double] = [:], linhaItem: [String: String] = [:]
  for (grupo, linhaPadrao) in grupos {
    var itens: [String: Any] = [:]
    if grupo == "retrato", let r = p["retrato"] as? [String: Any] { itens = ["retrato": r] }
    else if let g = p[grupo] as? [String: Any] { itens = g }
    for (nome, v) in itens.sorted(by: { $0.key < $1.key }) {
      guard let item = v as? [String: Any] else { continue }
      let chave = grupo == "retrato" ? "retrato" : (grupo == "expressoes" ? "rosto_\(nome)" : nome)
      let tipo = grupo == "vistas" ? "vista" : grupo == "poses" ? "pose" : "rosto"
      if let s = recortarItem(folha: folha, nome: chave, item: item, slug: slug, pastaSaida: pastaSaida, tipo: tipo) {
        saidas[chave] = s
        linhaItem[chave] = item["linha"] as? String ?? linhaPadrao
        if let a = item["altura_px"] as? Double { alturaItem[chave] = a }
      }
    }
  }
  // escala (metros por pixel) de cada linha da folha: altura real ÷ altura em pixels do personagem em pé naquela linha
  let ref = p["altura_px"] as? [String: Any] ?? [:]
  func pxDe(_ v: Any?, _ padrao: String) -> Double {
    if let n = v as? Double { return n }
    if let nome = v as? String, let s = saidas[nome] { return Double(s.figuraPx) }
    if let s = saidas[padrao] { return Double(s.figuraPx) }
    return 400
  }
  let pxCorpo = pxDe(ref["corpo"], "frente")
  let pxLinha = ["corpo": pxCorpo, "acoes": pxDe(ref["acoes"], ""), "rosto": pxCorpo]
  for (k, var s) in saidas {
    let px = alturaItem[k] ?? pxLinha[linhaItem[k] ?? "corpo"] ?? pxCorpo
    s.mPorPx = (altura / px * 1e6).rounded() / 1e6
    // altura da figura em relação ao personagem em pé (vistas ≈ 1,0; sentado ≈ 0,7). Retrato/rostos: escala própria (não medir).
    s.alturaRel = s.tipo == "rosto" ? nil : (Double(s.figuraPx) * s.mPorPx / altura * 1000).rounded() / 1000
    saidas[k] = s
  }
  indice[slug] = saidas
  print("✔ \(slug): \(saidas.count) recortes em escritorio/personagens/\(slug)/  (\(String(format: "%.1f", Date().timeIntervalSince(t0))) s)")
}
let enc = JSONEncoder(); enc.outputFormatting = [.prettyPrinted, .sortedKeys]
try! enc.encode(indice).write(to: URL(fileURLWithPath: caminhoIndice))
print("Índice salvo: escritorio/personagens/indice.json")
