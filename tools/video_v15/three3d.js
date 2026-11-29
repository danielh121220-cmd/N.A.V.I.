import * as THREE from 'three';
import { STLLoader } from './node_modules/three/examples/jsm/loaders/STLLoader.js';
import { RoomEnvironment } from './node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import { toCreasedNormals } from './node_modules/three/examples/jsm/utils/BufferGeometryUtils.js';

export { THREE };

const READER = ['cuerpo_delta_frontal', 'linea_naranja', 'banda_tpu', 'tapa_trasera_bisagra_panal', 'difusor_bayoneta', 'aro_de_color',
  'obturador_camara', 'marco_tft', 'guia_luz_roja', 'guia_luz_amarilla', 'guia_luz_verde', 'base_cuna_encajable'];
const STAND = ['base_horquilla', 'perilla_izquierda', 'perilla_derecha', 'placa_de_aula'];
const MASCS = ['arbol_de_mascotas_bayoneta', 'llavero_bloom', 'llavero_kuro', 'llavero_bean', 'llavero_nimbo', 'llavero_pebble'];
const FILES = [...READER, ...STAND, ...MASCS, 'llavero_delta'];
export const K = 0.6;
const CY = 89;
const NFC = [0, 44];
const SCREEN = { x: 0, y: 107.1, w: 31.4, h: 41.6, z: 2.2 };
const CAMP = [-0.4, 140.1, 0];
const SHUT = 11.8;
let GEO = null;
const PANT = { idle: [], hello: [] };
const READERS = [];

export function tick(T) {
  for (const r of READERS) r._draw(T);
}

export async function load(base = 'stl') {
  if (GEO) return GEO;
  const loader = new STLLoader();
  GEO = {};
  await Promise.all(FILES.map(f => new Promise((res, rej) => loader.load(`${base}/${f}.stl`, g => { GEO[f] = toCreasedNormals(g, Math.PI / 6); res(); }, undefined, rej))));
  const img = (f) => new Promise(r => { const i = new Image(); i.onload = () => r(i); i.onerror = () => r(i); i.src = f; });
  const pad = n => String(n).padStart(3, '0');
  PANT.idle = await Promise.all(Array.from({ length: 237 }, (_, k) => img(`assets/pantalla/i_${pad(k + 1)}.jpg`)));
  PANT.hello = await Promise.all(Array.from({ length: 108 }, (_, k) => img(`assets/pantalla/f_${pad(k + 1)}.jpg`)));
  return GEO;
}

const C = h => new THREE.Color(h);

function mat(n) {
  const P = (color, o = {}) => new THREE.MeshPhysicalMaterial({ color: C(color), roughness: 0.4, metalness: 0, side: THREE.DoubleSide, ...o });
  if (n === 'cuerpo_delta_frontal' || n === 'llavero_delta') return P('#1a58d6', { roughness: 0.32, clearcoat: 0.35, clearcoatRoughness: 0.35 });
  if (['linea_naranja', 'aro_de_color', 'obturador_camara', 'perilla_izquierda', 'perilla_derecha'].includes(n)) return P('#fa6a28', { roughness: 0.35, clearcoat: 0.2 });
  if (n === 'banda_tpu') return P('#1e2024', { roughness: 0.8 });
  if (n === 'tapa_trasera_bisagra_panal') return P('#262a32', { roughness: 0.45, clearcoat: 0.15 });
  if (n === 'difusor_bayoneta') return P('#eaf0ff', { roughness: 0.45, sheen: 0.2 });
  if (n.startsWith('guia_luz')) return P('#f2f6f2', { roughness: 0.22 });
  if (n === 'marco_tft') return P('#d0d3d8', { roughness: 0.22, metalness: 1 });
  if (['base_horquilla', 'base_cuna_encajable'].includes(n)) return P('#eceef0', { roughness: 0.42, clearcoat: 0.1 });
  if (n === 'placa_de_aula') return P('#262a32', { roughness: 0.5 });
  if (n === 'llavero_delta_ojos') return P('#eceef0', { roughness: 0.4 });
  if (n === 'llavero_bloom') return P('#eb6028', { roughness: 0.38, clearcoat: 0.2 });
  if (n === 'llavero_kuro') return P('#16161a', { roughness: 0.4, clearcoat: 0.2 });
  if (n === 'llavero_bean') return P('#784e34', { roughness: 0.45 });
  if (n === 'llavero_nimbo') return P('#eceef4', { roughness: 0.4 });
  if (n === 'llavero_pebble') return P('#96c496', { roughness: 0.42 });
  if (n === 'arbol_de_mascotas_bayoneta') return P('#787c84', { roughness: 0.3, metalness: 0.6 });
  return P('#888888');
}

function mesh(n) {
  const m = new THREE.Mesh(GEO[n], mat(n));
  m.castShadow = true;
  m.receiveShadow = true;
  return m;
}

function glowTexture(c1, c2) {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const c = cv.getContext('2d');
  const gr = c.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, c1); gr.addColorStop(0.3, c2); gr.addColorStop(1, 'rgba(0,0,0,0)');
  c.fillStyle = gr; c.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(cv); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function buildReader(opts = {}) {
  const stand = opts.stand !== false;
  const cad = new THREE.Group();
  const parts = {};
  for (const n of READER) { parts[n] = mesh(n); cad.add(parts[n]); }
  if (stand) for (const n of STAND) { parts[n] = mesh(n); cad.add(parts[n]); }
  if (opts.mascots && window.MASC) {
    for (const n of MASCS) {
      const m = mesh(n);
      const a = window.MASC[n];
      if (a) {
        m.matrixAutoUpdate = false;
        m.matrix.set(...a);
      }
      cad.add(m);
    }
  }
  const scrTex = new THREE.Texture(PANT.idle[0]);
  scrTex.colorSpace = THREE.SRGBColorSpace;
  scrTex.anisotropy = 8;
  scrTex.needsUpdate = true;
  const scrMat = new THREE.MeshBasicMaterial({ map: scrTex, toneMapped: false });
  const scr = new THREE.Mesh(new THREE.PlaneGeometry(SCREEN.w, SCREEN.h), scrMat);
  scr.position.set(SCREEN.x, SCREEN.y, SCREEN.z);
  scr.rotation.y = Math.PI;
  cad.add(scr);
  const glow = new THREE.Mesh(new THREE.PlaneGeometry(30, 30), new THREE.MeshBasicMaterial({ map: glowTexture('rgba(150,255,180,1)', 'rgba(52,199,89,0.55)'), transparent: true, opacity: 0, depthWrite: false, toneMapped: false }));
  glow.position.set(-52, 54, -1.5);
  glow.rotation.y = Math.PI;
  cad.add(glow);
  cad.position.set(0, -CY, 0);
  const scaled = new THREE.Group();
  scaled.add(cad);
  scaled.scale.setScalar(opts.scale || K);
  const inner = new THREE.Group();
  inner.add(scaled);
  inner.rotation.y = Math.PI;
  const green = parts.guia_luz_verde.material;
  const api = {
    group: inner, cad, parts, _k: null,
    _t0: null, _T: 0, _off: READERS.length * 2.3, _img: null,
    setOled(key) {
      const k = key === 'hello' ? 'hello' : 'idle';
      if (this._k === k) return;
      this._k = k;
      this._t0 = k === "hello" ? (window.__T != null ? window.__T - 0.4 : null) : null;
      this._draw(window.__T || 0);
    },
    _draw(T) {
      let im;
      if (this._k === 'hello') {
        if (this._t0 == null || T < this._t0) this._t0 = T - 1.0;
        const f = Math.floor((T - this._t0) * 30);
        const L = PANT.hello.length;
        im = f < L ? PANT.hello[Math.max(0, f)] : PANT.hello[30 + ((f - L) % (L - 30))];
      } else {
        const f = Math.floor((T + this._off) * 30) % PANT.idle.length;
        im = PANT.idle[f];
      }
      if (im && im !== this._img) { scrTex.image = im; scrTex.needsUpdate = true; this._img = im; }
    },
    setLed(on, amount = 1) {
      green.color.set(on ? '#7dffa2' : '#f2f6f2');
      green.emissive.set(on ? '#2bd162' : '#000000');
      green.emissiveIntensity = on ? 2.6 * amount : 0;
      glow.material.opacity = on ? 0.85 * amount : 0;
    },
    shutter(s) { parts.obturador_camara.position.x = s * SHUT; },
    cameraPoint() { inner.updateMatrixWorld(true); return cad.localToWorld(new THREE.Vector3(CAMP[0], CAMP[1], -2)); },
    nfcPoint() { inner.updateMatrixWorld(true); return cad.localToWorld(new THREE.Vector3(NFC[0], NFC[1], -2)); },
    explode() {}
  };
  api.setOled('idle');
  READERS.push(api);
  return api;
}

export function buildKey(style = 'icono', opts = {}) {
  const k = opts.scale || K;
  const g = new THREE.Group();
  const body = mesh('llavero_delta');
  const s = new THREE.Group();
  s.add(body);
  s.position.set(0, -9.6, 0);
  const sc = new THREE.Group();
  sc.add(s);
  sc.scale.setScalar(k);
  g.add(sc);
  const ring = new THREE.Group();
  ring.visible = false;
  g.add(ring);
  return { group: g, base: body, lid: body, ring, explode() {} };
}

export function buildPod() {
  const g = new THREE.Group();
  g.visible = false;
  return { group: g };
}

export function createView(canvas, { width, height, env = 0.9, shadow = true, fov = 30, antialias = true } = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias, alpha: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(width, height, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping;
  renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = shadow;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  const scene = new THREE.Scene();
  const pmrem = new THREE.PMREMGenerator(renderer);
  scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = env;
  const camera = new THREE.PerspectiveCamera(fov, width / height, 1, 5000);
  const key = new THREE.DirectionalLight('#ffffff', 1.6);
  key.position.set(-180, 260, 320);
  key.castShadow = shadow;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.left = -200; key.shadow.camera.right = 200; key.shadow.camera.top = 200; key.shadow.camera.bottom = -200;
  key.shadow.radius = 6;
  key.shadow.bias = -0.0005;
  scene.add(key);
  const fill = new THREE.DirectionalLight('#dfe9ff', 0.5);
  fill.position.set(250, -60, 200);
  scene.add(fill);
  return { renderer, scene, camera, key, fill, render() { renderer.render(scene, camera); } };
}

export function shadowPlane(size = 2000, opacity = 0.16) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.ShadowMaterial({ opacity }));
  m.receiveShadow = true;
  return m;
}
