// The stage: draws the pictures described by engine/export.py.
// three.js draws the world (ground, stands, crowd, boards, grass). The people, the ball, the goals and the words are ink on
// a 2D canvas above it, stroke for stroke the look of engine/stickball.py.
import * as THREE from 'three';
import { tall } from './tall.js';
import * as ex from './explain.js';

THREE.ColorManagement.enabled = false;
const INK = '#12121c', CREAM = '#fff2db', WHITE = '#ffffff', YELLOW = '#ffdb33', PI = Math.PI;
const GX = 52.5, GY = 4.4, GH = 3.0, GD = 2.4;
let W = 1920, H = 1080; // size of the picture; world.json may ask for another one: "size": [1080, 1920] is a tall phone screen
const css = (c, a = 1) => `rgba(${Math.round(c[0] * 255)},${Math.round(c[1] * 255)},${Math.round(c[2] * 255)},${a})`;
const lum = c => 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2];
const inkOn = c => (lum(c) > 0.55 ? INK : WHITE);
const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const ease = k => { k = clamp(k, 0, 1); return k * k * (3 - 2 * k); };
// order of the joints in the data, see engine/reel.py
const J = Object.fromEntries('pel nk hd shL shR hpL hpR elL elR haL haR knL knR anL anR toL toR'.split(' ').map((n, i) => [n, i]));

function rng(seed) { let s = seed >>> 0 || 1; return () => ((s = Math.imul(s ^ (s >>> 15), 2246822519) + 0x9e3779b9 | 0), ((s ^ (s >>> 13)) >>> 0) / 4294967296); }

// ---------- three.js: small materials without lights, colours exactly as given
const FLAT_V = `attribute vec4 col; attribute float bias; varying vec4 c; varying vec2 w;
void main(){ c=col; w=position.xy; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.0); gl_Position.z-=bias*gl_Position.w; }`;
const flat = (o = {}) => new THREE.ShaderMaterial({ vertexShader: FLAT_V, fragmentShader: 'varying vec4 c; void main(){ gl_FragColor=c; }', side: THREE.DoubleSide, ...o });
// fine blades (fading with the distance) and broad patches lie in one tile of 1024 x 1024: one look into the texture
const GRASS_F = `varying vec4 c; varying vec2 w; uniform sampler2D n;
void main(){ vec2 g=texture2D(n,w*(24.0/1024.0)).rg*2.0-1.0; float f=clamp(1.4-1.0/(gl_FragCoord.w*70.0),0.0,1.0);
  gl_FragColor=vec4(c.rgb*(1.0+g.r*0.15*f+g.g*0.135),c.a); }`;
const CROWD_V = `attribute vec3 at; attribute vec4 r; attribute vec2 h; uniform float T,energy; uniform vec3 R,U; uniform float F; uniform vec2 PX; uniform vec3 pal[8]; uniform float dim;
varying vec2 q; varying vec4 rr; varying vec3 shirt, sleeve, capc; varying float px; varying float hascap;
void main(){ vec2 p=position.xy; q=p; rr=r; float hop=0.32*energy*max(0.0,sin(r.y*6.28+T*(7.0+2.0*r.x)));
  vec3 o=at+(R*p.x+U*(p.y+hop))*1.15; gl_Position=projectionMatrix*viewMatrix*vec4(o,1.0); px=F*1.15/max(0.3,gl_Position.w);
  int b=h.x>0.5?0:4; int k=int(r.x*3.99); shirt=(k==0?pal[b]:k==1?pal[b+1]:k==2?pal[b+2]:pal[b+3])*dim; sleeve=pal[b]*dim*0.62; hascap=r.y<0.42?1.0:0.0; capc=(mod(h.y,2.0)<0.5?pal[b]:pal[b+1])*dim; }`;
const CROWD_F = `precision highp float; varying vec2 q; varying vec4 rr; varying vec3 shirt, sleeve, capc; varying float px; varying float hascap; uniform float energy, soft, dim;
float seg(vec2 p, vec2 a, vec2 b){ vec2 d=b-a; return distance(p,a+d*clamp(dot(p-a,d)/dot(d,d),0.0,1.0)); }
void main(){ vec3 c=shirt; float a=clamp((0.21-seg(q,vec2(0.0,0.28),vec2(0.0,-0.45)))*px+0.5,0.0,1.0);
  if(px>5.0){ vec2 m=vec2(abs(q.x),q.y); float d; float w=max(0.05+0.015*soft,0.4/px);
    if(rr.z<0.25+0.7*energy){ vec2 e=vec2(0.36+0.1*rr.x,0.62); d=min(seg(m,vec2(0.18,0.28),e),seg(m,e,vec2(0.25+0.25*rr.y,1.12))); }
    else d=min(seg(m,vec2(0.18,0.28),vec2(0.32,-0.05)),seg(m,vec2(0.32,-0.05),vec2(0.12,-0.2)));
    float s=clamp((w-d)*px+0.5,0.0,1.0); c=mix(c,sleeve,s); a=max(a,s); }
  float r=distance(q,vec2(0.0,0.66)), hr=0.23-0.02*soft; float o=(px>14.0&&soft<0.5)?0.0275:0.0; float s=clamp((hr+o-r)*px+0.5,0.0,1.0);
  vec3 skin=vec3(1.0,0.93,0.82)*dim; vec3 hc=o>0.0?mix(vec3(0.07,0.07,0.11),skin,clamp((hr-o-r)*px+0.5,0.0,1.0)):skin;
  if(px>20.0&&soft<0.5){ vec2 m=vec2(abs(q.x)-0.08,q.y-0.7); hc=mix(hc,vec3(0.07,0.07,0.11),clamp((0.025-length(m))*px+0.5,0.0,1.0)); float mr=0.05+0.05*energy; float mo=distance(q,vec2(0.0,0.6)); if(energy>0.5||q.y<0.6) hc=mix(hc,vec3(0.07,0.07,0.11),clamp((mr-mo)*px+0.5,0.0,1.0)); }
  c=mix(c,hc,s); a=max(a,s);
  if(hascap>0.5&&q.y>0.68){ s=clamp((0.24-distance(q,vec2(0.0,0.68)))*px+0.5,0.0,1.0); c=mix(c,capc,s); a=max(a,s); }
  if(a<0.35) discard; gl_FragColor=vec4(c,a); }`;

export class Stage {
  // world: world.json, crowd: Float32Array, cards: {name: image}, scale: 1 = Full HD
  constructor(world, crowd, cards, { scale = 1, aa = false, canvas, gs = 1 } = {}) { // gs: the 3D layer may be drawn smaller and stretched, a computer without a graphics card saves a third
    if (world.size) [W, H] = world.size;
    Object.assign(this, { w: world, cards, scale, gls: scale * gs });
    this.out = canvas || document.createElement('canvas');
    this.out.width = Math.round(W * scale); this.out.height = Math.round(H * scale);
    this.c = this.out.getContext('2d', { alpha: false, willReadFrequently: false });
    this.gl = new THREE.WebGLRenderer({ antialias: aa, preserveDrawingBuffer: true, alpha: false });
    this.gl.setPixelRatio(1); this.gl.setSize(Math.round(W * scale * gs), Math.round(H * scale * gs), false);
    this.gl.outputColorSpace = THREE.LinearSRGBColorSpace; this.gl.autoClear = false;
    this.shade = document.createElement('canvas'); this.shade.width = this.out.width; this.shade.height = this.out.height; this.sc = this.shade.getContext('2d');
    this.kits = world.kits.map(k => ({ ...k, sh_: css(k.sh), sh2_: css(k.sh2), so_: css(k.so), sk_: css(k.sk), trim_: css(k.trim), nu_: css(k.nu) }));
    this.build(crowd);
  }

  // ---------- the world, once
  mesh(polys, mat, step = 0) {
    const P = [], C = [], B = []; let i = 0;
    for (const [q, col] of polys) {
      const n = q.length / 3;
      for (let j = 1; j < n - 1; j++) for (const k of [0, j, j + 1]) { P.push(q[k * 3], q[k * 3 + 1], q[k * 3 + 2]); C.push(...col); B.push(i * step); }
      i++;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('col', new THREE.Float32BufferAttribute(C, 4)); g.setAttribute('bias', new THREE.Float32BufferAttribute(B, 1));
    return new THREE.Mesh(g, mat);
  }

  build(crowd) {
    const w = this.w, S = this.back = new THREE.Scene(), night = w.mode === 'night';
    this.cam3 = new THREE.PerspectiveCamera(30, W / H, 0.5, 6000); this.cam3.up.set(0, 0, 1);
    const mix = { transparent: false, blending: THREE.CustomBlending, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor }; // blended, but in the order given
    const bg = flat({ depthTest: false, depthWrite: false, ...mix });
    const far = this.mesh(w.far, bg); far.renderOrder = -2e4; far.frustumCulled = false;
    const gr = this.mesh(w.ground, bg); gr.renderOrder = -1e4; gr.frustumCulled = false; S.add(far, gr);
    const pal = []; for (const k of [0, 1]) for (const c of w.kits[k].crowd) pal.push(new THREE.Vector3(...c));
    this.cu = { T: { value: 0 }, energy: { value: 0.3 }, soft: { value: 0 }, dim: { value: night ? 0.8 : 1 }, R: { value: new THREE.Vector3() }, U: { value: new THREE.Vector3() }, F: { value: 1000 }, PX: { value: new THREE.Vector2() }, pal: { value: pal } };
    const fan = new THREE.ShaderMaterial({ vertexShader: CROWD_V, fragmentShader: CROWD_F, uniforms: this.cu, ...mix });
    const solid = flat(mix);
    this.panels = w.panels.map(p => {
      const g = new THREE.Group(), m = this.mesh(p.q, solid, 2.5e-5); m.frustumCulled = false; g.add(m);
      let f = null;
      if (p.n) {
        const q = new THREE.InstancedBufferGeometry(), at = new Float32Array(p.n * 3), r = new Float32Array(p.n * 4), h = new Float32Array(p.n * 2);
        for (let i = 0; i < p.n; i++) { // back rows first
          const s = (p.a + p.n - 1 - i) * 8; at.set(crowd.subarray(s, s + 3), i * 3); r[i * 4] = crowd[s + 5]; r[i * 4 + 1] = crowd[s + 6]; r[i * 4 + 2] = crowd[s + 7]; h[i * 2] = crowd[s + 4]; h[i * 2 + 1] = crowd[s + 3];
        }
        q.setAttribute('position', new THREE.Float32BufferAttribute([-0.56, -0.68, 0, 0.56, -0.68, 0, 0.56, 1.2, 0, -0.56, 1.2, 0], 3)); q.setIndex([0, 1, 2, 0, 2, 3]);
        q.setAttribute('at', new THREE.InstancedBufferAttribute(at, 3)); q.setAttribute('r', new THREE.InstancedBufferAttribute(r, 4)); q.setAttribute('h', new THREE.InstancedBufferAttribute(h, 2)); q.instanceCount = p.n;
        const box = new THREE.Box3(); const v = new THREE.Vector3(); for (let i = 0; i < p.n; i += 7) box.expandByPoint(v.fromArray(at, i * 3)); q.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); q.boundingSphere.radius += 3;
        f = new THREE.Mesh(q, fan); g.add(f);
      }
      S.add(g); return { g, m, f, c: p.c, o: p.o };
    });
    // boards round the pitch
    const cv = document.createElement('canvas'); cv.width = 1152; cv.height = 640; const x = cv.getContext('2d');
    const colr = ['#1a1a2b', '#db3329', '#f2f2eb', '#1a5c4d'];
    w.ads.forEach((t, i) => { x.fillStyle = colr[i]; x.fillRect(0, i * 160, 1152, 160); x.fillStyle = i === 2 ? INK : WHITE; x.font = `${Math.round(0.86 * 128)}px Anton`; x.textAlign = 'center'; x.fillText(t, 576, i * 160 + 160 - 0.26 * 128); });
    const tx = new THREE.CanvasTexture(cv); tx.colorSpace = THREE.NoColorSpace; tx.anisotropy = 4;
    const L = [], near = [];
    for (let a = -63; a < 55; a += 9) L.push([[a, 38.6], [a + 9, 38.6]]);
    for (let y = 36; y > -28; y -= 9) L.push([[57, y], [57, y - 9]]);
    for (let y = -36; y < 28; y += 9) L.push([[-57, y], [-57, y + 9]]);
    for (let a = 63; a > -55; a -= 9) near.push([[a, -38.6], [a - 9, -38.6]]);
    const bm = new THREE.MeshBasicMaterial({ map: tx, side: THREE.DoubleSide });
    const strip = (L, k) => { const P = [], V = []; L.forEach(([a, b], j) => { const i = (j + k) % 4, y0 = 1 - (i + 1) / 4, y1 = 1 - i / 4; const q = [[...a, 0, 0, y0], [...b, 0, 1, y0], [...b, 1.25, 1, y1], [...a, 1.25, 0, y1]]; for (const n of [0, 1, 2, 0, 2, 3]) { P.push(...q[n].slice(0, 3)); V.push(q[n][3], q[n][4]); } });
      const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(V, 2)); const m = new THREE.Mesh(g, bm); m.frustumCulled = false; return m; };
    this.boards = strip(L, 0); this.nearBoards = strip(near, L.length); this.boards.renderOrder = this.nearBoards.renderOrder = 3e4;
    // flags in the stands
    this.fl = w.flags.map(f => ({ f, side: Math.abs(f[0]) < w.panels.reduce((a, p) => Math.max(a, Math.abs(p.c[0])), 0) * 0.7 }));
    const n = this.fl.length * 13 * 2, fg = this.flagGeo = new THREE.BufferGeometry(), idx = [], fc = new Float32Array(n * 4);
    this.fl.forEach(({ f }, j) => { for (let i = 0; i < 13; i++) for (const k of [0, 1]) fc.set(f[3].map(v => v * (night ? 0.88 : 1)).concat(1), (j * 26 + i * 2 + k) * 4); for (let i = 0; i < 12; i++) { const a = j * 26 + i * 2; idx.push(a, a + 1, a + 2, a + 1, a + 3, a + 2); } });
    fg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); fg.setAttribute('col', new THREE.BufferAttribute(fc, 4)); fg.setAttribute('bias', new THREE.BufferAttribute(new Float32Array(n), 1)); fg.setIndex(idx);
    const fm = new THREE.Mesh(fg, solid); fm.frustumCulled = false; fm.renderOrder = 2e4; S.add(fm);
    // floodlights
    const gc = document.createElement('canvas'); gc.width = gc.height = 128; const gx = gc.getContext('2d'), gg = gx.createRadialGradient(64, 64, 0, 64, 64, 64);
    gg.addColorStop(0, 'rgba(255,250,230,.95)'); gg.addColorStop(0.16, 'rgba(255,242,204,.45)'); gg.addColorStop(1, 'rgba(255,230,178,0)'); gx.fillStyle = gg; gx.fillRect(0, 0, 128, 128);
    const gt = new THREE.CanvasTexture(gc); gt.colorSpace = THREE.NoColorSpace;
    for (const [a, b, z, R] of w.lamps) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: gt, transparent: true, depthWrite: false, depthTest: true })); s.position.set(a, b, z); s.scale.setScalar(R * 2); s.renderOrder = 2.5e4; S.add(s); }
    // the pitch: drawn last, over the foot of the stands
    this.front = new THREE.Scene();
    const N = 1024, r = rng(3), A = new Float32Array(N * N); for (let i = 0; i < N * N; i++) A[i] = r();
    const blur = (src, s) => { const k = Math.ceil(s * 3), G = []; let t = 0; for (let i = -k; i <= k; i++) { const v = Math.exp(-i * i / (2 * s * s)); G.push(v); t += v; } let a = src; for (const d of [1, N]) { const o = new Float32Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let v = 0; for (let i = -k; i <= k; i++) v += G[i + k] * (d === 1 ? a[y * N + ((x + i) & 1023)] : a[((y + i) & 1023) * N + x]); o[y * N + x] = v / t; } a = o; } let m = 0, q = 0; for (const v of a) m += v; m /= N * N; for (const v of a) q += (v - m) ** 2; q = Math.sqrt(q / N / N); return a.map(v => (v - m) / q); };
    const f1 = blur(A, 1.0), f2 = blur(A, 22), D = new Uint8Array(N * N * 4); for (let i = 0; i < N * N; i++) { D[i * 4] = clamp(128 + f1[i] * 42.5, 0, 255); D[i * 4 + 1] = clamp(128 + f2[i] * 42.5, 0, 255); D[i * 4 + 3] = 255; }
    const nt = new THREE.DataTexture(D, N, N); nt.wrapS = nt.wrapT = THREE.RepeatWrapping; nt.magFilter = THREE.LinearFilter; nt.minFilter = THREE.LinearMipmapNearestFilter; nt.generateMipmaps = true; nt.needsUpdate = true;
    this.gu = { n: { value: nt } };
    const isLine = c => c[0] > 0.85 && c[1] > 0.85 && c[2] > 0.85; this.chalk = w.pitch.filter(p => isLine(p[1])); // the white lines are drawn on the canvas: smooth edges for free
    const pm = this.mesh(w.pitch.filter(p => !isLine(p[1])), new THREE.ShaderMaterial({ vertexShader: FLAT_V, fragmentShader: GRASS_F, uniforms: this.gu, side: THREE.DoubleSide, ...mix, depthTest: false, depthWrite: false })); pm.renderOrder = -1; pm.frustumCulled = false; this.front.add(pm);
    // things that are not always there: the dugout, the stage of the winners
    const bx = (x0, x1, y0, y1, z0, z1, c) => { const f = (q, k) => [q.flat(), [c[0] * k, c[1] * k, c[2] * k, c[3] ?? 1]]; return [f([[x0, y1, z0], [x1, y1, z0], [x1, y1, z1], [x0, y1, z1]], 0.8), f([[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]], 1.05), f([[x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1]], 0.95)]; };
    const dug = []; for (const x of [-6.5, 6.5]) dug.push(...bx(x - 3.4, x + 1.6, 38.0, 38.15, 0, 2.5, [0.55, 0.6, 0.68]), ...bx(x - 3.4, x + 1.6, 37.1, 38.0, 0, 0.5, [0.2, 0.22, 0.3]), ...bx(x - 3.5, x + 1.7, 36.6, 38.15, 2.5, 2.62, [0.85, 0.88, 0.92]));
    this.dugout = this.mesh(dug, solid, 1e-6); this.dugout.renderOrder = 4e4; this.dugout.frustumCulled = false;
    const wc = document.createElement('canvas'); wc.width = 1600; wc.height = 400; this.wall = wc; this.wallTex = new THREE.CanvasTexture(wc); this.wallTex.colorSpace = THREE.NoColorSpace;
    this.stageWall = new THREE.Mesh(new THREE.PlaneGeometry(17, 4.6), new THREE.MeshBasicMaterial({ map: this.wallTex })); this.stageWall.rotation.x = PI / 2; this.stageWall.position.set(0, 4.2, 2.3); this.stageWall.renderOrder = 4e4; this.stageWall.frustumCulled = false;
    // blur for a soft background
    const o = { type: THREE.UnsignedByteType, depthBuffer: true, colorSpace: THREE.NoColorSpace }; const hw = this.gl.domElement.width >> 1, hh = this.gl.domElement.height >> 1;
    this.rt = [new THREE.WebGLRenderTarget(hw, hh, o), new THREE.WebGLRenderTarget(hw, hh, { ...o, depthBuffer: false })];
    this.bu = { t: { value: null }, d: { value: new THREE.Vector2() } };
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: this.bu, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'varying vec2 u; uniform sampler2D t; uniform vec2 d; void main(){ vec3 c=texture2D(t,u).rgb*0.375; if(d.x+d.y>0.0){ c+=(texture2D(t,u+d).rgb+texture2D(t,u-d).rgb)*0.25+(texture2D(t,u+d*2.0).rgb+texture2D(t,u-d*2.0).rgb)*0.0625; gl_FragColor=vec4(c,1.);} else gl_FragColor=vec4(c/0.375,1.); }' }));
    this.quad.frustumCulled = false; this.qs = new THREE.Scene(); this.qs.add(this.quad); this.qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    // sky
    const sk = w.rain && night ? [[0, [0.05, 0.06, 0.13]], [0.62, [0.24, 0.26, 0.36]]] : w.rain ? [[0, [0.46, 0.51, 0.57]], [0.62, [0.76, 0.79, 0.81]]] : night ? [[0, [0.05, 0.07, 0.2]], [0.341, [0.2, 0.18, 0.42]], [0.62, [0.86, 0.44, 0.35]]] : [[0, [0.2, 0.55, 0.9]], [0.62, [0.8, 0.93, 1]]];
    const sc = document.createElement('canvas'); sc.width = 4; sc.height = 512; const s2 = sc.getContext('2d'), sg = s2.createLinearGradient(0, 0, 0, 512); sk.forEach(([a, c]) => sg.addColorStop(a, css(c))); s2.fillStyle = sg; s2.fillRect(0, 0, 4, 512);
    const st = new THREE.CanvasTexture(sc); st.colorSpace = THREE.NoColorSpace; S.background = st;
  }

  // ---------- the camera of the data: place, target, focal length in pixels of a 1920 wide picture
  look(c) {
    const p = c.slice(0, 3), g = c.slice(3, 6), f = c[6]; let d = g.map((v, i) => v - p[i]); let n = Math.hypot(...d); d = d.map(v => v / n);
    let r = [d[1], -d[0], 0]; n = Math.hypot(...r); r = r.map(v => v / n); const u = [r[1] * d[2] - r[2] * d[1], r[2] * d[0] - r[0] * d[2], r[0] * d[1] - r[1] * d[0]];
    Object.assign(this, { p, d, r, u, f });
    this.cam3.fov = 2 * Math.atan(H / 2 / f) * 180 / PI; this.cam3.position.set(...p); this.cam3.lookAt(...g); this.cam3.updateProjectionMatrix(); this.cam3.updateMatrixWorld();
    this.cu.R.value.set(...r); this.cu.U.value.set(...u);
  }

  P(x, y, z) { const a = x - this.p[0], b = y - this.p[1], c = z - this.p[2], D = a * this.d[0] + b * this.d[1] + c * this.d[2], k = this.f / Math.max(D, 0.05); return [W / 2 + (a * this.r[0] + b * this.r[1] + c * this.r[2]) * k, H / 2 - (a * this.u[0] + b * this.u[1] + c * this.u[2]) * k, D]; }
  depth(x, y, z) { return (x - this.p[0]) * this.d[0] + (y - this.p[1]) * this.d[1] + (z - this.p[2]) * this.d[2]; }

  world(q) {
    const [px, py] = this.p, soft = q.c[7] > 0, G = this.gl;
    this.cu.T.value = q.t; this.cu.energy.value = q.e; this.cu.soft.value = soft ? 1 : 0; this.cu.F.value = this.f * this.gls * (soft ? 0.5 : 1);
    for (const s of this.panels) {
      const v = s.g.visible = (px - s.c[0]) * s.o[0] + (py - s.c[1]) * s.o[1] < 0; if (!v) continue;
      const k = -Math.hypot(px - s.c[0], py - s.c[1]) * 4; s.m.renderOrder = k; if (s.f) s.f.renderOrder = k + 1;
    }
    const a = this.flagGeo.attributes.position.array; let i = 0;
    for (const { f, side } of this.fl) { const hide = Math.hypot(f[0] - px, f[1] - py, f[2] - this.p[2]) < 14; for (let j = 0; j < 13; j++) { const k = j / 12 * 4.2, w = 0.35 * Math.sin(k * 1.7 + f[4] * 2 - q.t * 6) * (j / 12), x = f[0] + (side ? k : 0), y = f[1] - (side ? 0 : k), z = f[2] + 4.4 + w; for (const d of [0, -2.5]) { a[i++] = x; a[i++] = y; a[i++] = hide ? -50 : z + d; } } }
    this.flagGeo.attributes.position.needsUpdate = true;
    const near = py > -38;
    if (near) this.back.add(this.nearBoards); else this.back.remove(this.nearBoards), this.front.remove(this.nearBoards);
    this.front.remove(this.dugout, this.stageWall); if (q.g === 2) this.front.add(this.dugout); if (q.g === 1) { this.paintWall(q); this.front.add(this.stageWall); }
    if (soft) {
      this.back.add(this.boards); this.front.remove(this.boards); if (near) this.back.add(this.nearBoards);
      const [A, B] = this.rt, s = q.c[7] * this.gls * 0.42; // steps for a blur of this many pixels, at half size
      G.setRenderTarget(A); G.clear(); G.render(this.back, this.cam3);
      this.bu.t.value = A.texture; this.bu.d.value.set(s / A.width, 0); G.setRenderTarget(B); G.render(this.qs, this.qc);
      this.bu.t.value = B.texture; this.bu.d.value.set(0, s / A.height); G.setRenderTarget(null); G.clear(); G.render(this.qs, this.qc);
      G.clearDepth();
    } else {
      this.back.remove(this.boards, this.nearBoards); G.setRenderTarget(null); G.clear(); G.render(this.back, this.cam3); G.clearDepth();
      this.front.add(this.boards); if (near) this.front.add(this.nearBoards);
    }
    G.render(this.front, this.cam3);
  }

  paintWall(q) {
    const k = this.kits[(q.o.confetti || [0])[0]], id = 'w' + (q.o.confetti || [0])[0]; if (this.wallId === id) return; this.wallId = id;
    const x = this.wall.getContext('2d'); x.fillStyle = INK; x.fillRect(0, 0, 1600, 400); x.fillStyle = k.sh_; x.fillRect(0, 0, 1600, 26); x.fillRect(0, 374, 1600, 26); if (k.pat !== 'solid') { x.fillStyle = k.sh2_; for (let i = 0; i < 40; i += 2) { x.fillRect(i * 40, 0, 40, 26); x.fillRect(i * 40, 374, 40, 26); } }
    x.fillStyle = WHITE; x.font = '150px Anton'; x.textAlign = 'center'; x.letterSpacing = '14px'; const wall = this.w.banner || 'CHAMPIONS', wide = x.measureText(wall).width; if (wide > 1440) x.font = `${Math.floor(150 * 1440 / wide)}px Anton`; x.fillText(wall, 800, 180); this.wallTex.needsUpdate = true;
  }

  // ---------- ink
  line(a, b, w, col, c = this.c) { c.lineWidth = w; c.strokeStyle = col; c.beginPath(); c.moveTo(a[0], a[1]); c.lineTo(b[0], b[1]); c.stroke(); }
  poly(L, col) { const c = this.c, q = L.map(v => this.P(...v)); if (q.some(v => v[2] < 0.3)) return; c.fillStyle = col; c.beginPath(); q.forEach((v, i) => (i ? c.lineTo(v[0], v[1]) : c.moveTo(v[0], v[1]))); c.closePath(); c.fill(); }
  lines() { // the white lines, cut at the lens
    const c = this.c, near = 0.4; let col = null; c.beginPath();
    for (const [q, k] of this.chalk) {
      const v = []; for (let i = 0; i < q.length; i += 3) v.push([q[i], q[i + 1], q[i + 2], this.depth(q[i], q[i + 1], q[i + 2])]); if (v.every(p => p[3] < near)) continue;
      const o = []; v.forEach((a, i) => { const b = v[(i + 1) % v.length]; if (a[3] >= near) o.push(a); if ((a[3] >= near) !== (b[3] >= near)) { const t = (near - a[3]) / (b[3] - a[3]); o.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t]); } });
      if (o.length < 3) continue; const s = css(k, k[3]); if (s !== col) { if (col) { c.fillStyle = col; c.fill(); c.beginPath(); } col = s; }
      const P = o.map(p => this.P(p[0], p[1], p[2])); let A = 0; P.forEach((p, i) => { const n = P[(i + 1) % P.length]; A += p[0] * n[1] - n[0] * p[1]; }); if (A < 0) P.reverse(); P.forEach((p, i) => (i ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); c.closePath();
    }
    if (col) { c.fillStyle = col; c.fill(); }
  }
  disc(x, y, r, col, c = this.c) { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, 2 * PI); c.fill(); }
  text(t, x, y, size, col, { al = 0, font = 'Barlow Condensed', bold = true, max = 0 } = {}) { const c = this.c; const set = s => (c.font = font === 'Anton' ? `${s}px Anton` : `${bold ? 700 : 600} ${s}px "Barlow Condensed"`); set(size); let w = c.measureText(t).width; if (max && w > max) { set(size * max / w); w = max; } c.fillStyle = col; c.textAlign = 'left'; c.fillText(t, x - w * al, y); return w; }

  men(q) {
    return q.m.map(m => {
      const j = [], s = []; let ok = true;
      for (let i = 0; i < 17; i++) { const x = m[8 + i * 3] / 1000, y = m[9 + i * 3] / 1000, z = m[10 + i * 3] / 1000; j.push([x, y, z]); const p = this.P(x, y, z); s.push(p); if (p[2] < 0.35) ok = false; }
      return { team: m[0], n: m[1], hair: m[2], cap: m[3], emo: this.w.faces[m[4]], prop: this.w.props[m[5]], h: m[6] / 1000, look: m[7] / 1000, j, s, ok, d: s[0][2] };
    });
  }

  shadows(M) {
    const night = this.w.mode === 'night', c = this.sc, F = this.scale;
    const pairs = [['nk', 'pel'], ['nk', 'hd'], ...['L', 'R'].flatMap(k => [['sh', 'el'], ['el', 'ha'], ['hp', 'kn'], ['kn', 'an'], ['an', 'to']].map(([a, b]) => [a + k, b + k]))].map(([a, b]) => [J[a], J[b]]);
    for (const [dx, dy, al] of night ? [[0.32, 0.42, 0.3], [-0.36, 0.3, 0.22]] : [[0.75, 0.5, 0.42]]) {
      c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, this.shade.width, this.shade.height); c.setTransform(F, 0, 0, F, 0, 0); c.lineCap = 'round'; c.strokeStyle = c.fillStyle = 'rgb(0,20,10)';
      for (const m of M) {
        const g = m.j.map(p => this.P(p[0] + dx * p[2], p[1] + dy * p[2], 0)); if (g.some(p => p[2] < 0.3)) continue;
        c.lineWidth = this.f / g[0][2] * 0.13; c.beginPath(); for (const [a, b] of pairs) { c.moveTo(g[a][0], g[a][1]); c.lineTo(g[b][0], g[b][1]); } c.stroke();
        const p = g[J.hd]; c.beginPath(); c.ellipse(p[0], p[1], this.f / p[2] * 0.26, this.f / p[2] * 0.117, 0, 0, 2 * PI); c.fill();
      }
      const t = this.c; t.save(); t.setTransform(1, 0, 0, 1, 0, 0); t.globalAlpha = al; t.drawImage(this.shade, 0, 0); t.restore();
    }
  }

  hull(pts, r) { // round body: everything within r of the convex outline of these points
    const q = [...pts].sort((a, b) => a[0] - b[0] || a[1] - b[1]), x = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]), h = [];
    for (const L of [q, [...q].reverse()]) { const s = h.length; for (const p of L) { while (h.length >= s + 2 && x(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); } h.pop(); }
    const P = new Path2D(), n = h.length; if (n < 2) { P.arc(q[0][0], q[0][1], r, 0, 2 * PI); return P; }
    for (let i = 0; i < n; i++) { const a = h[(i + n - 1) % n], b = h[i], c = h[(i + 1) % n], t0 = Math.atan2(b[1] - a[1], b[0] - a[0]) - PI / 2, t1 = Math.atan2(c[1] - b[1], c[0] - b[0]) - PI / 2; P.arc(b[0], b[1], r, t0, t1); }
    P.closePath(); return P;
  }

  player(m, T) {
    if (!m.ok) return;
    const c = this.c, k = this.kits[m.team], s = m.s, u = n => s[J[n]], era = this.w.year, gk = m.team === 2 || m.team === 3 || k.gk, ref = m.team === 4 || k.ref, suit = m.team === 5 || m.team === 6 || k.suit; // teams from 7 on: kits of the explainer films
    const M = this.f / Math.max(s[0][2], 0.3), o = M * 0.035;
    if (s[0][0] < -M * 3 || s[0][0] > W + M * 3) return;
    const mid = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t];
    const seg = (a, b, w, col, out = true, f0 = 0, f1 = 1) => { const p = mid(u(a), u(b), f0), q = mid(u(a), u(b), f1); if (out) this.line(p, q, w * M + 2 * o, INK); this.line(p, q, w * M, col); };
    const boot = suit ? '#1c1c26' : era < 1994 || ref ? (era >= 1970 || ref ? '#291f1f' : '#5c3824') : ['#fafafa', '#f23359', '#59e68c'][m.hair % 3];
    const leg = d => {
      if (suit) { seg('hp' + d, 'kn' + d, 0.2, k.so_); seg('kn' + d, 'an' + d, 0.17, k.so_); seg('an' + d, 'to' + d, 0.14, boot); return; }
      seg('hp' + d, 'kn' + d, 0.115, INK, false); seg('kn' + d, 'an' + d, 0.105, INK, false); seg('kn' + d, 'an' + d, 0.13, k.sk_, true, 0.42, 0.95); seg('an' + d, 'to' + d, 0.15, boot); seg('hp' + d, 'kn' + d, 0.235, k.so_, true, 0.02, 0.5);
    };
    const arm = d => {
      seg('sh' + d, 'el' + d, 0.1, INK, false); seg('el' + d, 'ha' + d, 0.095, INK, false);
      const a = u('ha' + d); c.beginPath(); c.arc(a[0], a[1], M * (gk ? 0.125 : 0.075), 0, 2 * PI); c.fillStyle = gk ? WHITE : suit ? CREAM : INK; c.fill(); c.lineWidth = o; c.strokeStyle = INK; c.stroke();
      seg('sh' + d, 'el' + d, 0.17, k.sh_, true, 0, suit ? 1 : 0.55); if (suit) seg('el' + d, 'ha' + d, 0.15, k.sh_, true, 0, 0.8);
      if (m.cap && d === 'L') { const a = mid(u('shL'), u('elL'), 0.3), b = mid(u('shL'), u('elL'), 0.42), L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, n = [-(b[1] - a[1]) / L, (b[0] - a[0]) / L], w = 0.085 * M; const col = lum(k.sh) > 0.75 || (k.sh[0] > 0.85 && k.sh[1] > 0.7) ? '#d4212e' : '#ffd91f'; c.fillStyle = col; c.beginPath(); c.moveTo(a[0] + n[0] * w, a[1] + n[1] * w); c.lineTo(b[0] + n[0] * w, b[1] + n[1] * w); c.lineTo(b[0] - n[0] * w, b[1] - n[1] * w); c.lineTo(a[0] - n[0] * w, a[1] - n[1] * w); c.closePath(); c.fill(); }
    };
    const torso = () => {
      const ext = (h, p) => [h[0] + (h[0] - p[0]) * 0.35, h[1] + (h[1] - p[1]) * 0.35], q = [u('shL'), u('shR'), ext(u('hpR'), u('pel')), ext(u('hpL'), u('pel'))];
      c.fillStyle = INK; c.fill(this.hull(q, 0.1 * M + o)); const body = this.hull(q, 0.1 * M); c.fillStyle = k.sh_; c.fill(body);
      let a = u('shL'), b = u('shR'); const nk = u('nk'), pel = u('pel');
      if (k.pat !== 'solid' && k.pat !== 'suit') {
        c.save(); c.clip(body); const ax = [b[0] - a[0], b[1] - a[1]], wd = Math.hypot(...ax), dn = [pel[0] - nk[0], pel[1] - nk[1]], L = Math.hypot(...dn) || 1, up = [dn[0] / L, dn[1] / L], kk = clamp(wd / (M * 0.38), 0.35, 1), ex = wd > M * 0.05 ? [ax[0] / wd, ax[1] / wd] : [-up[1], up[0]], n = k.pat === 'stripes' ? 3 : 4, cell = M * (n === 3 ? 0.125 : 0.13);
        c.fillStyle = k.sh2_; c.beginPath(); if (k.pat === 'hoops' || k.pat === 'band' || k.pat === 'halves') { const g = M * 0.125, R = k.pat === 'hoops' ? [0, 2, 4, 6].map(j => [-4, 4, j * g * 0.95 - g * 0.3, (j + 1) * g * 0.95 - g * 0.3]) : [[k.pat === 'halves' ? 0 : -0.85, k.pat === 'halves' ? 4 : 0.85, -M * 0.3, M]]; R.forEach(([h0, h1, t0, t1]) => { [[h0, t0], [h1, t0], [h1, t1], [h0, t1]].forEach(([h, t], r) => { const v = [nk[0] + ex[0] * kk * cell * h + up[0] * t, nk[1] + ex[1] * kk * cell * h + up[1] * t]; r ? c.lineTo(...v) : c.moveTo(...v); }); c.closePath(); }); } else for (let i = -n; i <= n; i++) for (let j = k.pat === 'checks' ? -3 : 0; j < (k.pat === 'checks' ? 10 : 1); j++) { if ((i + j) % 2) continue; const t0 = k.pat === 'checks' ? j * cell : -M * 0.3, t1 = k.pat === 'checks' ? (j + 1) * cell : M; const pt = (h, t) => [nk[0] + ex[0] * kk * cell * h + up[0] * t, nk[1] + ex[1] * kk * cell * h + up[1] * t]; const Q = [pt(i - 0.5, t0), pt(i + 0.5, t0), pt(i + 0.5, t1), pt(i - 0.5, t1)]; Q.forEach((v, r) => (r ? c.lineTo(...v) : c.moveTo(...v))); c.closePath(); } c.fill(); c.restore();
      }
      const fwd = Math.cos(m.h) * this.d[0] + Math.sin(m.h) * this.d[1], away = fwd > 0.1;
      if (suit && !away) { const a1 = mid(a, b, 0.3), b1 = mid(a, b, 0.7), p = mid(nk, pel, 0.62); c.fillStyle = WHITE; c.beginPath(); c.moveTo(...a1); c.lineTo(...b1); c.lineTo(p[0], p[1]); c.closePath(); c.fill(); this.line(mid(nk, pel, 0.08), mid(nk, pel, 0.5), 0.07 * M, k.trim_); }
      else this.line(mid(a, b, 0.38), mid(a, b, 0.62), M * 0.1, k.trim_);
      if (a[0] > b[0]) [a, b] = [b, a]; const wd = Math.hypot(b[0] - a[0], b[1] - a[1]);
      if (m.n && k.show_no && M > 26 && wd > M * 0.2 && (era >= 1994 || away)) {
        let ex = [(b[0] - a[0]) / wd, (b[1] - a[1]) / wd]; let dn = [pel[0] - nk[0], pel[1] - nk[1]]; const L = Math.hypot(...dn); dn = [dn[0] / L, dn[1] / L]; if (ex[0] * dn[1] - ex[1] * dn[0] < 0) ex = [-ex[0], -ex[1]];
        c.save(); const kk = Math.min(1, wd / (M * 0.42)); c.transform(ex[0] * kk, ex[1] * kk, dn[0], dn[1], nk[0] + dn[0] * L * 0.68, nk[1] + dn[1] * L * 0.68); c.font = `${M * 0.4}px Anton`; c.textAlign = 'center'; const t = String(m.n);
        if (k.pat !== 'solid') { c.lineWidth = M * 0.09; c.strokeStyle = lum(k.nu) < 0.5 ? WHITE : INK; c.strokeText(t, 0, 0); } c.fillStyle = k.nu_; c.fillText(t, 0, 0); c.restore();
      }
    };
    const head = () => {
      const nk = u('nk'), hd = u('hd'); if (m.hair > 3) this.tail(m, nk, hd, M * 0.235, T, 0); this.line(nk, hd, M * 0.1, INK); const R = M * 0.235; c.beginPath(); c.arc(hd[0], hd[1], R, 0, 2 * PI); c.fillStyle = CREAM; c.fill(); c.lineWidth = M * 0.06; c.strokeStyle = INK; c.stroke();
      let up = [hd[0] - nk[0], hd[1] - nk[1]]; const L = Math.hypot(...up) || 1; up = [up[0] / L, up[1] / L]; let rt = [-up[1], up[0]]; const f = [Math.cos(m.look), Math.sin(m.look)], fr = f[0] * this.r[0] + f[1] * this.r[1], toward = -(f[0] * this.d[0] + f[1] * this.d[1]); if (rt[0] < 0) rt = [-rt[0], -rt[1]];
      const back = toward < -0.62, st = m.hair > 3 ? [3, 2, 3, 2][m.hair % 4] : m.hair % 4; c.save(); c.transform(rt[0], rt[1], -up[0], -up[1], hd[0], hd[1]); c.fillStyle = c.strokeStyle = INK;
      if (back) { c.beginPath(); c.arc(0, 0, R * 0.98, PI - 0.62, 2 * PI + 0.62); c.closePath(); c.fill(); }
      else if (st === 1) { c.beginPath(); for (let i = 0; i < 5; i++) { const a = -PI / 2 + (i - 2) * 0.24; c.moveTo(R * Math.cos(a - 0.13), R * Math.sin(a - 0.13)); c.lineTo(R * 1.55 * Math.cos(a - fr * 0.1), R * 1.55 * Math.sin(a - fr * 0.1)); c.lineTo(R * Math.cos(a + 0.13), R * Math.sin(a + 0.13)); } c.fill(); }
      else if (st === 2) { c.beginPath(); c.arc(0, 0, R * 1.02, PI * 1.13, PI * 1.87); c.closePath(); c.fill(); }
      else if (st === 3) { c.beginPath(); c.arc(0, 0, R * 1.02, PI * 1.05, PI * 1.95); c.bezierCurveTo(R * 0.5, -R * 0.55, -R * 0.3, -R * 0.2, -R, -R * 0.16); c.fill(); }
      if (M > 30 && !back) this.face(m.emo, fr * R * 0.45, R, T);
      c.restore(); if (m.hair > 3) this.tail(m, nk, hd, R, T, 1);
    };
    const dl = s[J.shL][2] > s[J.shR][2], [a, b] = dl ? ['L', 'R'] : ['R', 'L'];
    if (m.prop === 'cup' || m.prop === 'board') { arm(a); leg(a); leg(b); torso(); head(); arm(b); this.prop(m, M, T); return; }
    arm(a); leg(a); leg(b); torso(); head(); arm(b); if (m.prop) this.prop(m, M, T);
  }

  // long hair (film option "hair: long"): hair 4, 7 a ponytail, 5 a bun, 6 down to the chin; part 0 is behind the head, part 1 in front (seen from behind)
  tail(m, nk, hd, R, T, part) {
    const c = this.c; let up = [hd[0] - nk[0], hd[1] - nk[1]]; const L = Math.hypot(...up) || 1; up = [up[0] / L, up[1] / L]; let rt = [-up[1], up[0]]; if (rt[0] < 0) rt = [-rt[0], -rt[1]];
    const f = [Math.cos(m.look), Math.sin(m.look)], fr = f[0] * this.r[0] + f[1] * this.r[1], back = f[0] * this.d[0] + f[1] * this.d[1] > 0.62; if (!!part !== back) return;
    const k = m.hair % 4, sw = Math.sin(T * 3.1 + m.n) * 0.1, sd = back ? 0 : Math.abs(fr) < 0.3 ? (m.n % 2 ? 1 : -1) : -Math.sign(fr), x = back ? 0 : Math.abs(fr) < 0.3 ? sd * 0.62 : -fr * 0.92;
    c.save(); c.transform(rt[0], rt[1], -up[0], -up[1], hd[0], hd[1]); c.fillStyle = INK; c.beginPath();
    if (k === 1) { c.arc(R * x * 0.75, -R * (back ? 0.25 : 1.0), R * 0.42, 0, 2 * Math.PI); c.fill(); }
    else if (k === 2) { const w = back ? 1.04 : 1.16, d = back ? 0 : -fr * 0.22; c.moveTo(R * (d - w), -R * 0.25); c.quadraticCurveTo(R * (d - w * 1.12), R * 0.9, R * (d - w * 0.72), R * 1.12); c.lineTo(R * (d + w * 0.72), R * 1.12); c.quadraticCurveTo(R * (d + w * 1.12), R * 0.9, R * (d + w), -R * 0.25); c.quadraticCurveTo(R * d, -R * 1.5, R * (d - w), -R * 0.25); c.fill(); }
    else { const o = sd * 0.95 + sw; c.moveTo(R * (x - 0.26), -R * 0.62); c.bezierCurveTo(R * (x + o * 0.9 - 0.2), -R * 0.95, R * (x + o - 0.42), R * 0.5, R * (x + o * 0.75), R * 1.72); c.bezierCurveTo(R * (x + o + 0.42), R * 0.7, R * (x + o * 0.9 + 0.36), -R * 0.7, R * (x + 0.26), -R * 0.35); c.closePath(); c.fill(); }
    c.restore();
  }

  face(e, cx, R, T) {
    const c = this.c, br = { focus: 0.1, calm: 0, smile: -0.04, joy: -0.02, fear: -0.14, sad: -0.16, cry: -0.16, angry: 0.17, pain: 0.12, shout: 0.08 }[e]; c.lineCap = 'round';
    for (const sd of [-1, 1]) {
      const ex = cx + sd * R * 0.3; c.lineWidth = R * 0.1;
      if (e === 'pain' || e === 'cry') { c.beginPath(); c.moveTo(ex - R * 0.14, R * 0.02); c.lineTo(ex, R * (e === 'cry' ? 0.08 : -0.05)); c.lineTo(ex + R * 0.14, R * 0.02); c.stroke(); } else this.disc(ex, 0, R * 0.085, INK);
      c.beginPath(); c.moveTo(ex - sd * R * 0.17, -R * 0.24 + R * br); c.lineTo(ex + sd * R * 0.17, -R * 0.3 - R * br * 0.6); c.stroke();
      if (e === 'cry') this.disc(ex + sd * R * 0.06, R * (0.24 + 0.22 * ((T * 1.3 + sd * 0.25 + 1) % 1)), R * 0.075, '#4d9ef2');
    }
    c.fillStyle = INK; c.beginPath();
    if (e === 'joy') { c.arc(cx, R * 0.28, R * 0.34, 0, PI); c.closePath(); c.fill(); }
    else if (e === 'fear') { c.arc(cx, R * 0.48, R * 0.16, 0, 2 * PI); c.fill(); }
    else if (e === 'shout') { c.ellipse(cx, R * 0.5, R * 0.22, R * 0.275, 0, 0, 2 * PI); c.fill(); }
    else if (e === 'sad' || e === 'cry') { c.arc(cx, R * 0.66, R * 0.22, PI * 1.15, PI * 1.85); c.stroke(); }
    else if (e === 'angry' || e === 'pain') { c.rect(cx - R * 0.25, R * 0.36, R * 0.5, R * 0.22); c.fillStyle = WHITE; c.fill(); c.lineWidth = R * 0.07; c.stroke(); c.lineWidth = R * 0.045; c.beginPath(); for (const i of [-1, 0, 1]) { c.moveTo(cx + i * R * 0.125, R * 0.36); c.lineTo(cx + i * R * 0.125, R * 0.58); } c.stroke(); }
    else if (e === 'smile') { c.arc(cx, R * 0.24, R * 0.26, PI * 0.15, PI * 0.85); c.stroke(); }
    else { c.moveTo(cx - R * 0.17, R * 0.47); c.lineTo(cx + R * 0.17, R * 0.45); c.stroke(); }
  }

  prop(m, M, T) {
    const c = this.c, s = m.s, h = s[J.haR], k = m.prop, l = s[J.haL], mid = [(h[0] + l[0]) / 2, (h[1] + l[1]) / 2];
    if (k === 'cup') return this.cup(mid[0], mid[1] - M * 0.04, M * 0.95, T);
    if (k === 'board') { // numbers go up on the touchline
      const w = 1.05 * M, g = 0.52 * M, x = mid[0] - w / 2, y = mid[1] - g * 0.75, q = this.cur.o.sub || []; c.fillStyle = INK; c.beginPath(); c.roundRect(x - 0.04 * M, y - 0.04 * M, w + 0.08 * M, g + 0.08 * M, 0.06 * M); c.fill(); c.fillStyle = '#262638'; c.fillRect(x, y, w, g);
      c.font = `${0.42 * M}px Anton`; c.textAlign = 'center'; c.fillStyle = '#ff5347'; c.fillText(q[3] || '', x + w * 0.27, y + g * 0.83); c.fillStyle = '#4ee37a'; c.fillText(q[1] || '', x + w * 0.74, y + g * 0.83); this.disc(x + w * 0.5, y + g * 0.5, 0.02 * M, WHITE); return; }
    if (k === 'screen') { const a = m.j[J.haL], b = m.j[J.haR], g = a.map((v, i) => (v + b[i]) / 2), w = a.map((v, i) => (v - b[i]) / 2), q = [[-1, 2.32], [1, 2.32], [1, 1.6], [-1, 1.6]].map(([i, z]) => this.P(g[0] + w[0] * i, g[1] + w[1] * i, z)); c.save(); c.strokeStyle = 'rgba(255,255,255,.95)'; c.lineWidth = 0.05 * M; c.setLineDash([0.12 * M, 0.09 * M]); c.beginPath(); q.forEach((v, i) => (i ? c.lineTo(v[0], v[1]) : c.moveTo(v[0], v[1]))); c.closePath(); c.stroke(); c.restore(); return; }
    if (k === 'flag') {
      const a = m.j[J.haR], e = m.j[J.elR]; let d = a.map((v, i) => v - e[i]); const n = Math.hypot(...d); d = d.map(v => v / n); const p = this.P(...a.map((v, i) => v - d[i] * 0.1)), q = this.P(...a.map((v, i) => v + d[i] * 0.75)); this.line(p, q, 0.05 * M, INK);
      const L0 = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, u = [(q[0] - p[0]) / L0, (q[1] - p[1]) / L0]; let v = [-u[1], u[0]]; if (!(v[1] > 0 || Math.abs(v[1]) < 0.2)) v = [-v[0], -v[1]]; const L = 0.42 * M, w = 0.06 * M * Math.sin(T * 7), Q = [[q[0], q[1]], [q[0] - u[0] * L, q[1] - u[1] * L], [q[0] - u[0] * L + v[0] * L * 0.95 + u[0] * w, q[1] - u[1] * L + v[1] * L * 0.95 + u[1] * w], [q[0] + v[0] * L * 0.95 + u[0] * w, q[1] + v[1] * L * 0.95 + u[1] * w]], g = [0, 1].map(i => (Q[0][i] + Q[1][i] + Q[2][i] + Q[3][i]) / 4), md = (a, b) => [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2], F = (P, col) => { c.fillStyle = col; c.beginPath(); P.forEach((v, i) => (i ? c.lineTo(...v) : c.moveTo(...v))); c.closePath(); c.fill(); };
      F(Q, YELLOW); F([Q[0], md(Q[0], Q[1]), g, md(Q[0], Q[3])], '#db1f24'); F([Q[2], md(Q[2], Q[3]), g, md(Q[2], Q[1])], '#db1f24'); c.lineWidth = 0.022 * M; c.strokeStyle = INK; c.beginPath(); Q.forEach((v, i) => (i ? c.lineTo(...v) : c.moveTo(...v))); c.closePath(); c.stroke(); return; }
    const nb = k === 'notebook', kw = nb ? 0.13 : 0.15, kh = nb ? 0.19 : 0.23; c.beginPath(); c.rect(h[0] - kw * M, h[1] - kh * M * (nb ? 1 : 1.75), 2 * kw * M, 1.6 * kh * M); c.fillStyle = { yellow: YELLOW, red: '#e01a1f', notebook: WHITE }[k]; c.fill(); c.lineWidth = 0.035 * M; c.strokeStyle = INK; c.stroke();
  }

  // our own cup: two big handles, a star, a dark foot. Not the shape of any real trophy
  cup(x, y, s, T) {
    const c = this.c; c.save(); c.translate(x, y); c.rotate(0.06 * Math.sin(T * 2)); c.lineJoin = 'round';
    const g = c.createLinearGradient(-0.3 * s, 0, 0.3 * s, 0); g.addColorStop(0, '#d9971c'); g.addColorStop(0.35, '#ffe680'); g.addColorStop(0.6, '#f7bd2e'); g.addColorStop(1, '#b8770f');
    const go = (f, col = g) => { c.beginPath(); f(); c.fillStyle = col; c.fill(); c.lineWidth = 0.035 * s; c.strokeStyle = INK; c.stroke(); };
    for (const k of [-1, 1]) { for (const [w, col] of [[0.1, INK], [0.05, '#f7bd2e']]) { c.lineWidth = w * s; c.strokeStyle = col; c.beginPath(); c.moveTo(k * 0.25 * s, -0.68 * s); c.bezierCurveTo(k * 0.56 * s, -0.72 * s, k * 0.5 * s, -0.3 * s, k * 0.15 * s, -0.3 * s); c.stroke(); } }
    go(() => { c.moveTo(-0.29 * s, -0.8 * s); c.lineTo(0.29 * s, -0.8 * s); c.bezierCurveTo(0.29 * s, -0.4 * s, 0.12 * s, -0.26 * s, 0.055 * s, -0.22 * s); c.lineTo(-0.055 * s, -0.22 * s); c.bezierCurveTo(-0.12 * s, -0.26 * s, -0.29 * s, -0.4 * s, -0.29 * s, -0.8 * s); });
    go(() => c.ellipse(0, -0.8 * s, 0.29 * s, 0.06 * s, 0, 0, 2 * PI), '#b8770f'); go(() => { c.moveTo(-0.05 * s, -0.23 * s); c.lineTo(0.05 * s, -0.23 * s); c.lineTo(0.1 * s, -0.08 * s); c.lineTo(-0.1 * s, -0.08 * s); c.closePath(); }); go(() => c.rect(-0.17 * s, -0.08 * s, 0.34 * s, 0.12 * s), '#2b2b3d');
    c.beginPath(); for (let i = 0; i < 10; i++) { const r = (i % 2 ? 0.05 : 0.115) * s, a = -PI / 2 + i * PI / 5; c[i ? 'lineTo' : 'moveTo'](r * Math.cos(a), -0.55 * s + r * Math.sin(a)); } c.closePath(); c.fillStyle = WHITE; c.fill(); c.lineWidth = 0.02 * s; c.stroke();
    const a = 0.5 + 0.5 * Math.sin(T * 3.1); c.globalAlpha = a; c.strokeStyle = WHITE; c.lineWidth = 0.025 * s; for (let i = 0; i < 4; i++) { const t = i * PI / 4; c.beginPath(); c.moveTo(-0.2 * s - 0.11 * s * Math.cos(t), -0.72 * s - 0.11 * s * Math.sin(t)); c.lineTo(-0.2 * s + 0.11 * s * Math.cos(t), -0.72 * s + 0.11 * s * Math.sin(t)); c.stroke(); } c.restore();
  }

  goal(end, front, hit, amp) {
    const c = this.c, x = GX * end, b = (GX + GD) * end, ny = this.p[1] < 0 ? -GY : GY; if (hit && Math.sign(hit[0]) !== end) hit = null; if (this.depth(x, 0, 1) < 0.5) return;
    const pr = (X, Y, Z) => { if (hit && amp) { const d = Math.hypot(X - hit[0], Y - hit[1], Z - hit[2]), k = amp * Math.exp(-d * d); X += 1.1 * end * k; Y += 0.1 * k; Z += 0.15 * k; } return this.P(X, Y, Z); };
    const net = (a, q, e, nu, nv) => { const G = []; let z0 = 1e9; for (let i = 0; i <= nu; i++) { const r = []; for (let j = 0; j <= nv; j++) { const p = pr(...[0, 1, 2].map(n => a[n] + (q[n] - a[n]) * i / nu + (e[n] - a[n]) * j / nv)); z0 = Math.min(z0, p[2]); r.push(p); } G.push(r); } if (z0 < 0.4) return; c.lineWidth = Math.max(0.8, this.f / G[0][0][2] * 0.022); c.strokeStyle = 'rgba(255,255,255,.62)'; c.beginPath(); for (let i = 0; i <= nu; i++) G[i].forEach((p, j) => (j ? c.lineTo(p[0], p[1]) : c.moveTo(p[0], p[1]))); for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) i ? c.lineTo(G[i][j][0], G[i][j][1]) : c.moveTo(G[i][j][0], G[i][j][1]); c.stroke(); };
    const post = (p, q) => { const u = this.P(...p), v = this.P(...q); if (Math.min(u[2], v[2]) < 0.4) return; const w = this.f / u[2] * 0.17; this.line(u, v, w * 1.25, '#404759'); this.line(u, v, w, WHITE); };
    if (!front) { net([b, -GY, 0], [b, GY, 0], [b, -GY, GH * 0.8], 44, 13); net([x, -GY, GH], [x, GY, GH], [b, -GY, GH * 0.8], 44, 10); net([x, -ny, 0], [b, -ny, 0], [x, -ny, GH * 0.95], 11, 14); post([x, -ny, 0], [x, -ny, GH]); post([x, -GY, GH], [x, GY, GH]); }
    else { net([x, ny, 0], [b, ny, 0], [x, ny, GH * 0.95], 11, 14); post([x, ny, 0], [x, ny, GH]); post([x, -GY, GH], [x, GY, GH]); }
  }

  ball(b, trail, T) {
    const c = this.c, [base, ink2, kind] = this.w.ball; if (trail) for (let i = 0; i + 5 < trail.length; i += 3) { const n = trail.length / 3, k = (i / 3 + 1) / n, p = this.P(trail[i], trail[i + 1], trail[i + 2]), q = this.P(trail[i + 3], trail[i + 4], trail[i + 5]); if (p[2] > 0.4 && q[2] > 0.4) this.line(p, q, this.f / p[2] * 0.3 * k, `rgba(255,255,230,${0.5 * k})`); }
    let q = this.P(b[0], b[1], 0); if (q[2] < 0.4) return; let R = this.f / q[2] * 0.2; c.fillStyle = 'rgba(0,20,10,.4)'; c.beginPath(); c.ellipse(q[0], q[1], R * 1.1, R * 0.385, 0, 0, 2 * PI); c.fill();
    q = this.P(...b); R = this.f / q[2] * 0.2; const spin = this.spin; c.save(); c.beginPath(); c.arc(q[0], q[1], R, 0, 2 * PI); c.fillStyle = css(base); c.fill(); c.clip(); c.fillStyle = c.strokeStyle = css(ink2);
    if (kind === 'leather' || kind === 'orange') { c.lineWidth = Math.max(1, R * 0.1); c.beginPath(); for (const k of [-0.55, 0, 0.55]) for (const g of [0, PI / 2]) { const a = spin + g, d = [Math.cos(a), Math.sin(a)], n = [-d[1], d[0]], l = R * (g ? 0.3 : 1); c.moveTo(q[0] + n[0] * k * R - d[0] * l, q[1] + n[1] * k * R - d[1] * l); c.lineTo(q[0] + n[0] * k * R + d[0] * l, q[1] + n[1] * k * R + d[1] * l); } c.stroke(); }
    else { c.beginPath(); for (let i = 0; i < 6; i++) { const a = spin + (i - 1) * 2 * PI / 5, r = i ? R * 0.95 : 0; for (let j = 0; j < 5; j++) { const t = a + j * 2 * PI / 5; c[j ? 'lineTo' : 'moveTo'](q[0] + r * Math.cos(a) + R * 0.36 * Math.cos(t), q[1] + r * Math.sin(a) + R * 0.36 * Math.sin(t)); } c.closePath(); } c.fill(); }
    c.restore(); c.beginPath(); c.arc(q[0], q[1], R, 0, 2 * PI); c.lineWidth = Math.max(1.4, R * 0.13); c.strokeStyle = INK; c.stroke();
  }

  corner(x, y) { const q = [[x, y, 0], [x, y, 1.9], [x - 0.8, y, 1.65], [x, y, 1.35]].map(v => this.P(...v)); if (q.some(v => v[2] < 0.5)) return; const w = this.f / q[0][2]; this.line(q[0], q[1], w * 0.08, INK); this.line(q[0], q[1], w * 0.045, '#ffe64d'); this.c.fillStyle = '#e63326'; this.c.beginPath(); this.c.moveTo(q[1][0], q[1][1]); this.c.lineTo(q[2][0], q[2][1]); this.c.lineTo(q[3][0], q[3][1]); this.c.fill(); }

  // ---------- words and boards
  words(o, T) {
    if (o.v) return tall(this, o.v, T, { W, H, INK, WHITE, YELLOW, inkOn, ease });
    if (o.x || o.n) ex.over(this, o.x && this.w.specs[o.x[0]], o.x ? o.x[1] : 0, T, o);
    const c = this.c, K = this.kits, N = this.w.names;
    if (o.tags) for (const [x, y, name, n, t] of o.tags) { const p = this.P(x / 1000, y / 1000, 0); if (p[2] < 1) continue; const s = 34; c.font = `700 ${s}px "Barlow Condensed"`; const nn = n ? n + '  ' : '', w = c.measureText(nn + name).width + 28, X = p[0] - w / 2, Y = p[1] + 22; c.fillStyle = 'rgba(13,13,23,.88)'; c.fillRect(X, Y, w, 46); c.fillStyle = K[t].sh_; c.fillRect(X, Y + 46, w, 6); c.textAlign = 'left'; c.fillStyle = YELLOW; c.fillText(nn, X + 14, Y + 34); const a = c.measureText(nn).width; c.fillStyle = WHITE; c.fillText(name, X + 14 + a, Y + 34); }
    if (o.confetti) this.confetti(...o.confetti);
    if (o.hud) this.score(...o.hud);
    if (o.label) { c.font = '700 44px "Barlow Condensed"'; const w = c.measureText(o.label).width + 60; c.fillStyle = YELLOW; c.fillRect(W - 64 - w, 54, w, 62); this.text(o.label, W - 64 - w / 2, 100, 44, INK, { al: 0.5 }); }
    if (o.strap) this.strap(...o.strap);
    if (o.sub) this.sub(...o.sub);
    if (o.board) this.board(...o.board);
    if (o.pens) this.pens(o.pens);
    if (o.end) this.end(...o.end);
    if (o.big) { const [t, k] = o.big, s = 250, pop = Math.max(0.05, Math.min(1, k / 0.12)) * (1 + 0.6 * Math.exp(-9 * k) * Math.cos(16 * k)); c.save(); c.translate(1470, 270); c.rotate(-0.06 + 0.02 * Math.sin(k * 8)); c.scale(pop, pop); c.font = `italic ${s}px Anton`; c.textAlign = 'center'; c.lineJoin = 'round'; c.lineWidth = s * 0.13; c.strokeStyle = INK; c.strokeText(t, 0, s * 0.36); c.fillStyle = '#ffdb26'; c.fillText(t, 0, s * 0.36); c.restore(); }
    if (o.cap) this.caption(o.cap);
    if (o.thumb) this.thumb(...o.thumb);
  }

  thumb(text, year) { // big words, the two countries, the year; nothing about how it ends
    const c = this.c, K = this.kits, w = text.toUpperCase().split(' '); let L = [w.join(' ')]; c.font = '230px Anton';
    if (c.measureText(L[0]).width > 1500) { let b = null; for (let i = 1; i < w.length; i++) { const p = [w.slice(0, i).join(' '), w.slice(i).join(' ')], m = Math.max(...p.map(q => c.measureText(q).width)); if (!b || m < b[0]) b = [m, p]; } if (b) L = b[1]; }
    const s = Math.min(L.length > 1 ? 180 : 270, 230 * 1760 / Math.max(...L.map(q => c.measureText(q).width))); c.font = `${s}px Anton`; c.lineJoin = 'round'; c.textAlign = 'center';
    L.forEach((q, i) => { const y = H - 58 - (L.length - 1 - i) * s * 1.12; c.lineWidth = s * 0.17; c.strokeStyle = INK; c.strokeText(q, W / 2, y); c.fillStyle = i % 2 || L.length === 1 ? YELLOW : WHITE; c.fillText(q, W / 2, y); });
    c.font = '700 74px "Barlow Condensed"'; const n = this.w.names, m = n.map(t => c.measureText(t).width + 64), Y = 210, x0 = (W - m[0] - m[1] - Y) / 2; c.fillStyle = INK; c.fillRect(x0 - 9, 0, m[0] + m[1] + Y + 18, 117);
    [0, 1].forEach(i => { const x = i ? x0 + m[0] + Y : x0; c.fillStyle = K[i].sh_; c.fillRect(x, 0, m[i], 108); this.swatch(K[i], x, 94, m[i], 14); this.text(n[i], x + m[i] / 2, 80, 74, inkOn(K[i].sh), { al: 0.5 }); }); this.text(String(year), x0 + m[0] + Y / 2, 88, 88, YELLOW, { al: 0.5, font: 'Anton' });
  }

  swatch(k, x, y, w, h) { if (k.pat !== 'solid' && k.pat !== 'suit') { this.c.fillStyle = k.sh2_; for (let i = 0; i < 5; i += 2) this.c.fillRect(x + i * w / 5, y, w / 5, h); } }
  score(a, b, clock) {
    const c = this.c; let x = 64; const y = 54, h = 62, box = (w, col) => { c.fillStyle = col; c.fillRect(x, y, w, h); };
    const cw = clock.length > 5 ? 150 : 130; box(cw, INK); this.text(clock, x + cw / 2, y + 46, 44, YELLOW, { al: 0.5 }); x += cw;
    [0, 1].forEach(i => { const k = this.kits[i]; if (i) { box(136, INK); this.text(`${a} - ${b}`, x + 68, y + 47, 48, WHITE, { al: 0.5 }); x += 136; } c.font = '700 42px "Barlow Condensed"'; const w = Math.max(120, c.measureText(this.w.names[i]).width + 44); box(w, k.sh_); this.swatch(k, x, y + h - 9, w, 9); this.text(this.w.names[i], x + w / 2, y + 44, 42, inkOn(k.sh), { al: 0.5 }); x += w; });
    if (this.w.agg) { const t = `ON AGGREGATE   ${this.w.agg[0] + a} - ${this.w.agg[1] + b}`; c.font = '700 32px "Barlow Condensed"'; const w = c.measureText(t).width + 36; c.fillStyle = 'rgba(13,13,23,.9)'; c.fillRect(64, y + h + 6, w, 44); this.text(t, 82, y + h + 39, 32, YELLOW); }
  }
  caption(t, up = 0) {
    const c = this.c, s = 50; c.font = `700 ${s}px "Barlow Condensed"`; let L = [t]; if (c.measureText(t).width > 1250) { const w = t.split(' '); let best = null; for (let i = 1; i < w.length; i++) { const a = w.slice(0, i).join(' '), b = w.slice(i).join(' '), m = Math.max(c.measureText(a).width, c.measureText(b).width) + (/[.!?,]$/.test(a) ? -60 : 0); if (!best || m < best[0]) best = [m, [a, b]]; } L = best[1]; }
    const w = Math.max(...L.map(q => c.measureText(q).width)), x = (W - w) / 2, y = H - 78 - up - (L.length - 1) * 58; c.fillStyle = 'rgba(13,13,23,.86)'; c.fillRect(x - 30, y - 54, w + 60, 76 + (L.length - 1) * 58); c.fillStyle = YELLOW; c.fillRect(x - 30, y - 54, 9, 76 + (L.length - 1) * 58); c.fillStyle = WHITE; c.textAlign = 'center'; L.forEach((q, i) => c.fillText(q, W / 2, y + i * 58));
  }
  strap(name, note, t, n) { // who is that?
    const c = this.c, k = this.kits[t > 1 ? 4 : t], y = H - 300, x = 64; const card = /CARD|SENT OFF/.test(note); c.font = '50px Anton'; const w = Math.max(c.measureText(name.toUpperCase()).width, 150) + (card ? 104 : 60), nw = n ? 96 : 14; c.fillStyle = k.sh_; c.fillRect(x, y, nw, 104); if (n) { this.swatch(k, x, y + 92, nw, 12); this.text(String(n), x + nw / 2, y + 70, 56, inkOn(k.sh), { al: 0.5, font: 'Anton' }); } c.fillStyle = 'rgba(13,13,23,.9)'; c.fillRect(x + nw, y, w, 104); this.text(name.toUpperCase(), x + nw + 26, y + 56, 50, WHITE, { font: 'Anton' }); this.text(note, x + nw + 26, y + 90, 30, note === 'SENT OFF' ? '#ff5347' : YELLOW); if (card) { c.fillStyle = note === 'SENT OFF' ? '#e01a1f' : YELLOW; c.fillRect(x + nw + w - 44, y + 20, 26, 38); }
  }
  sub(on, a, off, b, t) {
    const c = this.c, y = H - 330, x = 64, k = this.kits[t], w = 460; c.fillStyle = k.sh_; c.fillRect(x, y, 14, 132); this.c.fillStyle = 'rgba(13,13,23,.9)'; c.fillRect(x + 14, y, w, 132);
    [[on, a, '#4ee37a', 1], [off, b, '#ff5347', -1]].forEach(([n, q, col, d], i) => { const Y = y + 34 + i * 62; c.fillStyle = col; c.beginPath(); c.moveTo(x + 46, Y - 15 * d); c.lineTo(x + 64, Y + 11 * d); c.lineTo(x + 28, Y + 11 * d); c.fill(); if (q) this.text(String(q), x + 118, Y + 16, 44, YELLOW, { al: 1 }); this.text(n, x + 136, Y + 16, 44, i ? '#c8cbd4' : WHITE, { max: 320 }); });
  }
  board(title, a, b) {
    const c = this.c, y = 190, K = this.kits, N = this.w.names; c.fillStyle = 'rgba(13,13,23,.93)'; c.fillRect(360, y, 1200, 250); [0, 1].forEach(i => { c.fillStyle = K[i].sh_; c.fillRect(360 + i * 600, y, 600, 14); this.swatch(K[i], 360 + i * 600, y, 600, 14); }); this.text(title, 960, y + 66, 44, YELLOW, { al: 0.5 }); this.text(N[0], 590, y + 184, 78, WHITE, { al: 0.5, max: 400 }); this.text(N[1], 1330, y + 184, 78, WHITE, { al: 0.5, max: 400 }); this.text(`${a} - ${b}`, 960, y + 200, 118, WHITE, { al: 0.5, font: 'Anton' });
  }
  pens(K) { // the shoot-out, kick by kick
    const c = this.c, n = Math.max(5, K[0].length, K[1].length), w = 300 + n * 50, x = 64; [0, 1].forEach(i => { const y = 54 + i * 62, k = this.kits[i]; c.fillStyle = 'rgba(13,13,23,.92)'; c.fillRect(x, y, w + 70, 60); c.fillStyle = k.sh_; c.fillRect(x, y, 270, 60); this.swatch(k, x, y + 51, 270, 9); this.text(this.w.names[i], x + 135, y + 43, 40, inkOn(k.sh), { al: 0.5, max: 250 }); for (let j = 0; j < n; j++) { const X = x + 305 + j * 50, v = K[i][j]; if (v === undefined) { c.lineWidth = 4; c.strokeStyle = '#7a7d8c'; c.beginPath(); c.arc(X, y + 30, 15, 0, 2 * PI); c.stroke(); } else { this.disc(X, y + 30, 17, v ? '#3fd06b' : '#e8362c'); if (!v) { this.line([X - 7, y + 23], [X + 7, y + 37], 4, WHITE); this.line([X + 7, y + 23], [X - 7, y + 37], 4, WHITE); } } } this.text(String(K[i].reduce((a, b) => a + b, 0)), x + w + 40, y + 47, 48, YELLOW, { al: 0.5 }); });
  }
  end(a, b, P, G, t) {
    const X = [P && `${P[0]} - ${P[1]} on penalties`, this.w.agg && `${this.w.agg[0] + a} - ${this.w.agg[1] + b} on aggregate`, this.w.through && `${this.w.through} go through`, this.w.note].filter(Boolean), c = this.c, k = ease(t / 0.6), y = 96 - 50 * (1 - k), n = Math.max(G[0].length, G[1].length, 1), h = 270 + n * 46 + X.length * 44; c.save(); c.globalAlpha = k; c.fillStyle = 'rgba(13,13,23,.93)'; c.fillRect(310, y, 1300, h); [0, 1].forEach(i => { c.fillStyle = this.kits[i].sh_; c.fillRect(310 + i * 650, y, 650, 16); this.swatch(this.kits[i], 310 + i * 650, y, 650, 16); });
    this.text('FINAL SCORE', 960, y + 70, 44, YELLOW, { al: 0.5 }); this.text(this.w.names[0], 560, y + 176, 82, WHITE, { al: 0.5, max: 430 }); this.text(this.w.names[1], 1360, y + 176, 82, WHITE, { al: 0.5, max: 430 }); this.text(`${a} - ${b}`, 960, y + 196, 128, WHITE, { al: 0.5, font: 'Anton' }); X.forEach((q, r) => this.text(q, 960, y + 244 + r * 44, 40, YELLOW, { al: 0.5 })); const y0 = y + (X.length ? 240 + X.length * 44 : 250); [0, 1].forEach(i => G[i].forEach((q, j) => this.text(q, i ? 1360 : 560, y0 + j * 46, 36, '#d5d8e0', { al: 0.5, max: 560 }))); c.restore();
  }
  confetti(side, t) {
    if (!this.cf) { const r = rng(5); this.cf = Array.from({ length: 190 }, () => [r() * W, r() * 1250 - 1100, 300 + r() * 230, 5 + r() * 9, r() * 6]); } const c = this.c, col = [this.kits[side].sh_, WHITE, YELLOW]; const fall = t > 6 ? (t % 6) : t;
    this.cf.forEach(([x, y0, v, k, ph], i) => { let y = y0 + v * fall + (t > 6 ? 0 : 500); if (t > 6) y = ((y0 + 1100 + v * t * 0.8) % (H + 200)) - 100; if (y < -20 || y > H) return; c.save(); c.translate(x + 40 * Math.sin(ph + t * 3), y); c.rotate(ph + t * 2.5); const s = Math.cos(ph + t * 7); c.fillStyle = col[i % 3]; c.fillRect(-k, -k * 0.4 * s, 2 * k, k * 0.8 * s); c.restore(); });
  }

  // ---------- one picture
  draw(q) {
    this.cur = q; const c = this.c, o = q.o, T = q.t, F = this.scale; c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1;
    const card = o.png && this.cards[o.png];
    if (card) { const z = o.zoom || 1, w = this.out.width * z, h = this.out.height * z; c.imageSmoothingQuality = 'high'; c.drawImage(card, (this.out.width - w) / 2, (this.out.height - h) / 2, w, h); c.setTransform(F, 0, 0, F, 0, 0); if (o.cap && o.png !== 'teams') this.caption(o.cap, o.png === 'ground' ? 190 : 0); return this.out; }
    if (o.x && this.w.specs[o.x[0]].bg) { // a board of an explainer film: no ground, people of ink in front of a drawing
      const x = this.w.specs[o.x[0]]; c.setTransform(F, 0, 0, F, 0, 0); c.lineCap = c.lineJoin = 'round'; ex.back(this, x, o.x[1], T);
      if (q.m.length) { this.look(q.c); const M = this.men(q); for (const m of M) { const p = m.s[J.pel], k = this.f / p[2], y = this.P(m.j[0][0], m.j[0][1], Math.min(...m.j.map(v => v[2])) - 0.05); c.fillStyle = 'rgba(10,10,25,.28)'; c.beginPath(); c.ellipse(y[0], y[1] + k * 0.05, k * 0.5, k * 0.1, 0, 0, 2 * PI); c.fill(); } M.sort((a, b) => b.d - a.d).forEach(m => this.player(m, T)); if (q.b) this.ball(q.b.map(v => v / 1000), null, T); }
      ex.front(this, x, o.x[1], T, o); return this.out;
    }
    this.look(q.c); this.world(q); c.drawImage(this.gl.domElement, 0, 0, this.out.width, this.out.height); c.setTransform(F, 0, 0, F, 0, 0); c.lineCap = c.lineJoin = 'round';
    this.lines(); if (o.g) ex.grass(this, o.g); const M = this.men(q), b = q.b && q.b.map(v => v / 1000), hit = q.h && q.h.map(v => v / 1000);
    if (!q.g) { this.goal(1, false, hit, q.n || 0); this.goal(-1, false, hit, q.n || 0); }
    this.shadows(M);
    if (b) { const l = this.lb || b; this.spin = (this.spin || 0) + Math.min(0.9, Math.hypot(b[0] - l[0], b[1] - l[1]) * 2.2) * Math.sign(b[0] - l[0] || 1); this.lb = b; }
    const L = M.map(m => [m.d, () => this.player(m, T)]); if (b) L.push([this.depth(...b), () => this.ball(b, q.r && q.r.map(v => v / 1000), T)]);
    if (!q.g) { const ny = this.p[1] < 0 ? -GY : GY; for (const e of [1, -1]) L.push([this.depth(GX * e, ny, 1), () => this.goal(e, true, hit, q.n || 0)]); if (!(o.v && o.v.noflag)) for (const x of [-52.5, 52.5]) for (const y of [-34, 34]) L.push([this.depth(x, y, 1), () => this.corner(x, y)]); }
    L.sort((a, b) => b[0] - a[0]); for (const [d, f] of L) if (d > 0.6) f();
    if (this.w.rain) { const r = this.rn || (this.rn = Array.from({ length: 420 }, (() => { const g = rng(1); return () => [g() * W, g() * H, 1300 + g() * 500]; })())); c.strokeStyle = 'rgba(255,255,255,.34)'; c.lineWidth = 1.2; c.beginPath(); for (const [x, y0, v] of r) { const y = (y0 + v * T) % H; c.moveTo(x, y); c.lineTo(x - 5, y + 24); } c.stroke(); }
    this.words(o, T); return this.out;
  }
}

export async function fonts(base) {
  const F = [['Anton', 'Anton-Regular.ttf', '400'], ['Barlow Condensed', 'BarlowCondensed-Bold.ttf', '700'], ['Barlow Condensed', 'BarlowCondensed-SemiBold.ttf', '600']];
  await Promise.all(F.map(async ([n, f, w]) => { const q = new FontFace(n, `url(${base}${f})`, { weight: w }); await q.load(); document.fonts.add(q); }));
}
