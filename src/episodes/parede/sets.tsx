// Episódio I007 "Não é a parede que segura o prédio" — peças 3D low-poly.
// Escala: personagem = 1,0 m (REF.character.height); andar = 1,6 (≈ 2,7 m reais).
// Tudo dirigido por props de tempo (determinístico).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {Character, Outfit, Pose, getPose} from '../../components/Character';
import {Tree} from '../../components/scenery/Tree';
import {Road} from '../../components/scenery/Road';
import {Ground} from '../../components/scenery/Ground';
import {PALETTE} from '../../style/constants';
import {clamp, easeOutBack, sr} from '../../style/easing';
import {hash1} from '../../style/random';
import {makePlainMaterial, makeToonMaterial, makeWallMaterial} from '../../style/materials';

/* ------------------------------------------------------------------ */
/* Medidas do prédio                                                   */
/* ------------------------------------------------------------------ */

export const FH = 1.6; // altura do andar
export const FLOORS = 4;
export const TOP = FH * FLOORS; // topo da laje da cobertura (6,4)
export const XS = [-2.2, 0, 2.2];
export const ZS = [-1.4, 1.4];
export const PIL = 0.24;
export const BEAM_H = 0.3;
export const BEAM_W = 0.2;
export const SLAB_T = 0.14;
export const FOOT_Y = -0.6; // topo da sapata
export const FOOT = {w: 0.9, h: 0.3};
const OUT_X = 2.2 + PIL / 2; // face externa dos pilares
const OUT_Z = 1.4 + PIL / 2;
const WALL_T = 0.12;

export const CONCRETE = '#B9BBBE';
const BEAM_C = '#AEB1B5';
const SLAB_C = '#CACCCE';
export const WALL_C = '#EBD3AA';
export const GREEN = '#2EAD4B';
export const BLUE = PALETTE.blue;
export const YELLOW = '#FFD23F';
export const STEEL = '#4F5A66';

const mix = (a: string, b: string, k: number) => '#' + new THREE.Color(a).lerp(new THREE.Color(b), Math.round(clamp(k) * 12) / 12).getHexString();

/* ------------------------------------------------------------------ */
/* Primitivas                                                          */
/* ------------------------------------------------------------------ */

type V3 = [number, number, number];

export const Box: React.FC<{p: V3; s: V3; c?: string; m?: THREE.Material; shadow?: boolean; r?: V3}> = ({p, s, c = CONCRETE, m, shadow = true, r}) => (
	<mesh position={p} rotation={r} material={m ?? makePlainMaterial(c, 0.85)} castShadow={shadow} receiveShadow>
		<boxGeometry args={s} />
	</mesh>
);

/** Material de "raio-X": concreto azulado translúcido. */
export const xrayMat = (opacity = 0.22) => {
	const key = Math.round(opacity * 20) / 20;
	return useXray(key);
};
const XRAY = new Map<number, THREE.Material>();
const useXray = (o: number) => {
	if (!XRAY.has(o)) XRAY.set(o, new THREE.MeshStandardMaterial({color: '#A9C6E0', transparent: true, opacity: o, depthWrite: false, roughness: 0.4}));
	return XRAY.get(o)!;
};

/** Seta 3D (tubo + ponta) que "cresce" de `from` até `to` conforme p (0..1). */
export const GrowArrow: React.FC<{from: V3; to: V3; p: number; r?: number; color?: string}> = ({from, to, p, r = 0.05, color = PALETTE.accent}) => {
	const k = clamp(p);
	if (k <= 0.001) return null;
	const a = new THREE.Vector3(...from);
	const b = new THREE.Vector3(...to);
	const dir = b.clone().sub(a);
	const len = dir.length() * k;
	dir.normalize();
	const head = Math.min(r * 4, len * 0.6);
	const shaft = Math.max(0.0001, len - head);
	const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
	const mat = makeToonMaterial(color);
	return (
		<group position={a} quaternion={q}>
			<mesh position={[0, shaft / 2, 0]} material={mat}>
				<cylinderGeometry args={[r, r, shaft, 10]} />
			</mesh>
			<mesh position={[0, shaft + head / 2, 0]} material={mat}>
				<coneGeometry args={[r * 2.3, head, 14]} />
			</mesh>
		</group>
	);
};

/** Fluxo: chevrons (cones) correndo ao longo de um segmento, em loop. */
export const Flow: React.FC<{from: V3; to: V3; t: number; on: number; n?: number; speed?: number; r?: number; color?: string}> = ({from, to, t, on, n = 4, speed = 0.9, r = 0.07, color = PALETTE.accent}) => {
	if (on <= 0.01) return null;
	const a = new THREE.Vector3(...from);
	const b = new THREE.Vector3(...to);
	const dir = b.clone().sub(a).normalize();
	const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
	const mat = makeToonMaterial(color);
	return (
		<>
			{Array.from({length: n}, (_, i) => {
				const u = (((t * speed + i / n) % 1) + 1) % 1;
				const pos = a.clone().lerp(b, u);
				const s = on * Math.sin(Math.PI * u) ** 0.5;
				return (
					<mesh key={i} position={pos} quaternion={q} scale={s} material={mat}>
						<coneGeometry args={[r, r * 2.2, 12]} />
					</mesh>
				);
			})}
		</>
	);
};

/* ------------------------------------------------------------------ */
/* Esqueleto: pilares, vigas, lajes, sapatas                           */
/* ------------------------------------------------------------------ */

export type SkeletonProps = {
	/** 0..1 — pilares e vigas tendem ao amarelo (contorno "pulsando") */
	glow?: number;
	/** 0..1 — laje da cobertura tinge de vermelho (peso) */
	roofHot?: number;
	/** sapatas e trecho enterrado dos pilares */
	footings?: boolean;
	/** só a fileira da frente tem sapata (corte do terreno) */
	frontFootingsOnly?: boolean;
	/** afundamento (m) da laje de um andar — usado na alvenaria; aqui só para o vaso */
	balcony?: boolean;
	/** pilar em raio-X: abaixo de `cut` fica opaco, acima translúcido com a armação à mostra */
	xrayPillar?: {x: number; z: number; cut: number; steel?: string};
	/** esconde a laje da cobertura (vista de cima do último andar) */
	hideRoof?: boolean;
	/** caixa d'água */
	tank?: boolean;
};

export const Skeleton: React.FC<SkeletonProps> = ({glow = 0, roofHot = 0, footings = false, frontFootingsOnly = false, balcony = true, xrayPillar, hideRoof = false, tank = true}) => {
	const pc = mix(CONCRETE, YELLOW, glow);
	const bc = mix(BEAM_C, YELLOW, glow);
	return (
		<group>
			{/* base (contrapiso do térreo) */}
			<Box p={[0, 0.03, 0]} s={[OUT_X * 2 + 0.3, 0.06, OUT_Z * 2 + 0.3]} c={SLAB_C} />
			{XS.map((x) =>
				ZS.map((z) => {
					const buried = footings && (!frontFootingsOnly || z > 0);
					const y0 = buried ? FOOT_Y : 0;
					const xr = xrayPillar && xrayPillar.x === x && xrayPillar.z === z ? xrayPillar : null;
					const cut = xr ? clamp(xr.cut, y0, TOP) : TOP;
					return (
						<group key={`${x}${z}`}>
							{cut - y0 > 0.001 && <Box p={[x, (cut + y0) / 2, z]} s={[PIL, cut - y0, PIL]} c={pc} />}
							{xr && TOP - cut > 0.001 && (
								<>
									<Box p={[x, (TOP + cut) / 2, z]} s={[PIL + 0.004, TOP - cut, PIL + 0.004]} m={xrayMat(0.2)} shadow={false} />
									<group position={[x, 0, z]}>
										<PillarRebar h={TOP - y0} y0={y0} color={xr.steel} />
									</group>
								</>
							)}
							{buried && <Box p={[x, FOOT_Y - FOOT.h / 2, z]} s={[FOOT.w, FOOT.h, FOOT.w]} c={mix('#A7A9AC', YELLOW, glow)} />}
						</group>
					);
				}),
			)}
			{Array.from({length: FLOORS}, (_, i) => {
				const top = FH * (i + 1);
				const by = top - SLAB_T - BEAM_H / 2;
				const hot = i === FLOORS - 1 ? roofHot : 0;
				const roof = i === FLOORS - 1;
				return (
					<group key={i}>
						{!(roof && hideRoof) && <Box p={[0, top - SLAB_T / 2, 0]} s={[OUT_X * 2 + 0.26, SLAB_T, OUT_Z * 2 + 0.26]} c={mix(SLAB_C, PALETTE.accent, hot * 0.85)} />}
						{ZS.map((z) => (
							<Box key={`bx${z}`} p={[0, by, z]} s={[OUT_X * 2, BEAM_H, BEAM_W]} c={bc} />
						))}
						{XS.map((x) => (
							<Box key={`bz${x}`} p={[x, by, 0]} s={[BEAM_W, BEAM_H, OUT_Z * 2]} c={bc} />
						))}
					</group>
				);
			})}
			{balcony && <Balcony />}
			{tank && !hideRoof && <WaterTank />}
		</group>
	);
};

/** Sacada do 3º andar (frente) com o vaso — o vaso é o gag do plano 2. */
export const Balcony: React.FC = () => {
	const y = FH * 2;
	const z0 = OUT_Z + 0.13;
	return (
		<group>
			<Box p={[0, y - SLAB_T / 2, z0 + 0.32]} s={[1.3, SLAB_T, 0.64]} c={SLAB_C} />
			{/* guarda-corpo */}
			<Box p={[0, y + 0.42, z0 + 0.62]} s={[1.3, 0.04, 0.04]} c="#5A6068" />
			{[-0.62, -0.31, 0, 0.31, 0.62].map((x) => (
				<Box key={x} p={[x, y + 0.21, z0 + 0.62]} s={[0.025, 0.42, 0.025]} c="#5A6068" shadow={false} />
			))}
			<Plant position={[0.38, y, z0 + 0.34]} />
		</group>
	);
};

export const Plant: React.FC<{position: V3; s?: number}> = ({position, s = 1}) => (
	<group position={position} scale={s}>
		<mesh position={[0, 0.11, 0]} material={makePlainMaterial('#C46A3C', 0.8)} castShadow>
			<cylinderGeometry args={[0.11, 0.08, 0.22, 10]} />
		</mesh>
		<mesh position={[0, 0.34, 0]} material={makeToonMaterial(PALETTE.grass)} castShadow>
			<icosahedronGeometry args={[0.17, 0]} />
		</mesh>
		<mesh position={[0.07, 0.46, 0.03]} material={makeToonMaterial(PALETTE.grassLight)} castShadow>
			<icosahedronGeometry args={[0.1, 0]} />
		</mesh>
	</group>
);

export const WaterTank: React.FC = () => (
	<group position={[1.3, TOP, -0.6]}>
		<Box p={[0, 0.06, 0]} s={[0.8, 0.12, 0.8]} c="#9EA2A6" />
		<mesh position={[0, 0.42, 0]} material={makePlainMaterial('#3A8FD8', 0.5)} castShadow>
			<cylinderGeometry args={[0.36, 0.32, 0.6, 16]} />
		</mesh>
		<mesh position={[0, 0.76, 0]} material={makePlainMaterial('#2F78BC', 0.5)} castShadow>
			<cylinderGeometry args={[0.2, 0.37, 0.1, 16]} />
		</mesh>
	</group>
);

/* ------------------------------------------------------------------ */
/* Paredes de vedação                                                  */
/* ------------------------------------------------------------------ */

type Hole = {x: number; y: number; w: number; h: number; door?: boolean};

/** Painel ao longo de X local, origem no centro da base, espessura WALL_T. */
export const WallPanel: React.FC<{len: number; h: number; hole?: Hole; mat: THREE.Material}> = ({len, h, hole, mat}) => {
	if (!hole)
		return (
			<mesh position={[0, h / 2, 0]} material={mat} castShadow receiveShadow>
				<boxGeometry args={[len, h, WALL_T]} />
			</mesh>
		);
	const x0 = hole.x - hole.w / 2;
	const x1 = hole.x + hole.w / 2;
	const y0 = hole.y;
	const y1 = hole.y + hole.h;
	const pieces: [number, number, number, number][] = [
		[-len / 2, x0, 0, h],
		[x1, len / 2, 0, h],
		[x0, x1, y1, h],
	];
	if (y0 > 0.001) pieces.push([x0, x1, 0, y0]);
	return (
		<group>
			{pieces.map(([a, b, c, d], i) => (
				<mesh key={i} position={[(a + b) / 2, (c + d) / 2, 0]} material={mat} castShadow receiveShadow>
					<boxGeometry args={[b - a, d - c, WALL_T]} />
				</mesh>
			))}
			{/* vidro / porta recuados */}
			<mesh position={[hole.x, (y0 + y1) / 2, -0.02]} material={hole.door ? makePlainMaterial('#6B4A32', 0.6) : makePlainMaterial('#3E5A73', 0.15, 0.5)}>
				<boxGeometry args={[hole.w, hole.h, 0.02]} />
			</mesh>
			{!hole.door && (
				<>
					<mesh position={[hole.x, (y0 + y1) / 2, 0.0]} material={makePlainMaterial('#F4F1EA', 0.5)}>
						<boxGeometry args={[0.03, hole.h, 0.04]} />
					</mesh>
					<mesh position={[hole.x, y0 - 0.03, 0.05]} material={makePlainMaterial('#F4F1EA', 0.5)} castShadow>
						<boxGeometry args={[hole.w + 0.12, 0.05, 0.1]} />
					</mesh>
				</>
			)}
		</group>
	);
};

export type PanelSpec = {key: string; floor: number; pos: V3; rotY: number; len: number; h: number; hole?: Hole; normal: V3; order: number};

/** Painéis de fachada (frente, fundos, laterais), andar a andar. */
export const PANELS: PanelSpec[] = (() => {
	const out: PanelSpec[] = [];
	for (let f = 0; f < FLOORS; f++) {
		const y = f * FH + (f === 0 ? 0.06 : 0);
		const h = FH - SLAB_T - (f === 0 ? 0.06 : 0);
		const win: Hole = {x: 0, y: 0.5, w: 0.9, h: 0.68};
		// frente (+Z) e fundos (-Z): 2 vãos
		[-1, 1].forEach((side, si) => {
			const cx = side * OUT_X * 0.5;
			const door = f === 0 && side === 1;
			out.push({key: `F${f}${si}`, floor: f, pos: [cx, y, OUT_Z + WALL_T / 2], rotY: 0, len: OUT_X, h, hole: door ? {x: 0, y: 0, w: 0.62, h: 1.1, door: true} : win, normal: [0, 0, 1], order: si});
			out.push({key: `B${f}${si}`, floor: f, pos: [cx, y, -OUT_Z - WALL_T / 2], rotY: Math.PI, len: OUT_X, h, hole: win, normal: [0, 0, -1], order: 2 + si});
		});
		// laterais (±X)
		[-1, 1].forEach((side, si) => {
			out.push({key: `S${f}${si}`, floor: f, pos: [side * (OUT_X + WALL_T / 2), y, 0], rotY: side * (Math.PI / 2), len: OUT_Z * 2 + WALL_T * 2, h, hole: {x: 0, y: 0.5, w: 1.0, h: 0.68}, normal: [side, 0, 0], order: 4 + si});
		});
	}
	return out;
})();

/**
 * Paredes de vedação. `gone(panel)` → 0 (no lugar) … 1 (sumiu). O painel "salta" para fora,
 * encolhe e cai (pop-out); com valor negativo é ignorado.
 */
export const Walls: React.FC<{gone?: (p: PanelSpec) => number; color?: string; mat?: THREE.Material}> = ({gone, color = WALL_C, mat}) => {
	const m = mat ?? makeWallMaterial(color);
	return (
		<group>
			{PANELS.map((p) => {
				const q = clamp(gone ? gone(p) : 0);
				if (q >= 0.999) return null;
				const push = q * 0.9;
				const s = 1 - q;
				const pos: V3 = [p.pos[0] + p.normal[0] * push, p.pos[1] - q * q * 1.2 + (p.h * (1 - s)) / 2, p.pos[2] + p.normal[2] * push];
				return (
					<group key={p.key} position={pos} rotation={[0, p.rotY, 0]} scale={[s, s, 1]}>
						<group rotation={[-q * 0.5, 0, 0]}>
							<WallPanel len={p.len} h={p.h} hole={p.hole} mat={m} />
						</group>
					</group>
				);
			})}
		</group>
	);
};

/* ------------------------------------------------------------------ */
/* Entorno                                                              */
/* ------------------------------------------------------------------ */

export const Surroundings: React.FC<{trees?: boolean; sway?: number}> = ({trees = true}) => (
	<group>
		<Ground roadHalfWidth={-100} />
		<Road x={-7.5} halfWidth={2.6} from={40} to={-260} />
		{/* calçada */}
		<Box p={[0, 0.015, 0.4]} s={[9, 0.03, 7.4]} c="#D3CEC4" shadow={false} />
		<Box p={[-4.75, 0.04, 0]} s={[0.25, 0.08, 60]} c="#C2BCB0" shadow={false} />
		{trees && (
			<>
				<Tree position={[-3.6, 0, 3.2]} height={3.4} seed={4} />
				<Tree position={[3.8, 0, 2.6]} height={3.0} seed={9} />
				<Tree position={[4.6, 0, -3.0]} height={3.8} seed={12} />
				<Tree position={[-3.2, 0, -4.2]} height={3.2} seed={21} />
				<Tree position={[-10.6, 0, -8]} height={4.2} seed={5} />
				<Tree position={[8.5, 0, -10]} height={4.6} seed={7} />
			</>
		)}
		{/* vizinhança distante (volumes simples) */}
		<Box p={[10, 1.6, -18]} s={[5, 3.2, 5]} c="#E3C9A0" />
		<Box p={[-14, 2.4, -22]} s={[6, 4.8, 6]} c="#D9DCE0" />
		<Box p={[3, 1.2, -26]} s={[6, 2.4, 5]} c="#E8B98A" />
	</group>
);

/** Bloco de terra em corte (plano 7): ocupa z < 1,4, com a face de corte passando pelos pilares da frente. */
export const SoilCut: React.FC = () => (
	<group>
		<Box p={[0, -0.03, -18]} s={[60, 0.06, 39]} c={PALETTE.grass} shadow={false} />
		<Box p={[0, -0.45, -18]} s={[60, 0.8, 39]} c="#8C6A46" shadow={false} />
		<Box p={[0, -1.25, -18]} s={[60, 0.8, 39]} c="#7A5A3B" shadow={false} />
		<Box p={[0, -2.2, -18]} s={[60, 1.1, 39]} c="#6A4D33" shadow={false} />
		{/* pedrinhas na face de corte */}
		{Array.from({length: 26}, (_, i) => (
			<mesh key={i} position={[(hash1(i) - 0.5) * 9, -0.3 - hash1(i + 40) * 2.2, 1.41]} material={makePlainMaterial('#9A8A76', 0.9)}>
				<icosahedronGeometry args={[0.04 + hash1(i + 9) * 0.05, 0]} />
			</mesh>
		))}
	</group>
);

/* ------------------------------------------------------------------ */
/* Armação de aço                                                      */
/* ------------------------------------------------------------------ */

/** Armação de um pilar: 4 barras + estribos. `reveal` 0..1 varre de cima para baixo. */
export const PillarRebar: React.FC<{h: number; y0: number; color?: string}> = ({h, y0, color = STEEL}) => {
	const m = makePlainMaterial(color, 0.4, 0.6);
	const d = PIL / 2 - 0.035;
	const n = Math.floor(h / 0.16);
	return (
		<group>
			{[-1, 1].map((sx) =>
				[-1, 1].map((sz) => (
					<mesh key={`${sx}${sz}`} position={[sx * d, y0 + h / 2, sz * d]} material={m}>
						<cylinderGeometry args={[0.014, 0.014, h, 6]} />
					</mesh>
				)),
			)}
			{Array.from({length: n}, (_, i) => (
				<group key={i} position={[0, y0 + 0.08 + i * 0.16, 0]}>
					<mesh position={[0, 0, d]} material={m}>
						<boxGeometry args={[d * 2, 0.008, 0.008]} />
					</mesh>
					<mesh position={[0, 0, -d]} material={m}>
						<boxGeometry args={[d * 2, 0.008, 0.008]} />
					</mesh>
					<mesh position={[d, 0, 0]} material={m}>
						<boxGeometry args={[0.008, 0.008, d * 2]} />
					</mesh>
					<mesh position={[-d, 0, 0]} material={m}>
						<boxGeometry args={[0.008, 0.008, d * 2]} />
					</mesh>
				</group>
			))}
		</group>
	);
};

/* ------------------------------------------------------------------ */
/* Viga isolada (planos 10–11)                                          */
/* ------------------------------------------------------------------ */

const SEG = 28;
export const BEAM_LEN = 3.2;

/**
 * Viga biapoiada feita de fatias que seguem a deformada (parábola). Metade de cima
 * comprime (azul), metade de baixo estica (vermelho) conforme `stress`.
 */
export const BendingBeam: React.FC<{sag: number; stress: number; xray?: number; bars?: number; cracks?: number}> = ({sag, stress, xray = 0, bars = 0, cracks = 0}) => {
	const H = 0.42;
	const W = 0.3;
	const segL = BEAM_LEN / SEG;
	const topC = mix('#B9BBBE', BLUE, stress);
	const botC = mix('#B9BBBE', PALETTE.accent, stress);
	const yAt = (x: number) => -sag * (1 - (2 * x / BEAM_LEN) ** 2);
	const slope = (x: number) => sag * (8 * x) / (BEAM_LEN * BEAM_LEN);
	const solid = xray < 0.5;
	return (
		<group>
			{Array.from({length: SEG}, (_, i) => {
				const x = -BEAM_LEN / 2 + segL * (i + 0.5);
				const y = yAt(x);
				const a = Math.atan(slope(x));
				return (
					<group key={i} position={[x, y, 0]} rotation={[0, 0, a]}>
						<mesh position={[0, H / 4, 0]} material={solid ? makePlainMaterial(topC, 0.8) : xrayMat(0.35)} castShadow={solid}>
							<boxGeometry args={[segL * 1.02, H / 2, W]} />
						</mesh>
						<mesh position={[0, -H / 4, 0]} material={solid ? makePlainMaterial(botC, 0.8) : xrayMat(0.35)} castShadow={solid}>
							<boxGeometry args={[segL * 1.02, H / 2, W]} />
						</mesh>
						{bars > 0 &&
							[-0.09, 0, 0.09].map((z) => (
								<mesh key={z} position={[0, -H / 2 + 0.06, z]} material={makeToonMaterial(mix(STEEL, YELLOW, bars))}>
									<boxGeometry args={[segL * 1.03, 0.04, 0.04]} />
								</mesh>
							))}
					</group>
				);
			})}
			{/* trincas na face de baixo, perto do meio */}
			{cracks > 0.01 &&
				[-0.5, -0.25, 0, 0.22, 0.48].map((x, i) => {
					const len = (0.12 + hash1(i + 3) * 0.1) * cracks;
					return (
						<mesh key={x} position={[x, yAt(x) - H / 2 + len / 2, W / 2 + 0.004]} rotation={[0, 0, (hash1(i) - 0.5) * 0.5]} material={makePlainMaterial('#1A1414', 0.9)}>
							<boxGeometry args={[0.018, len, 0.006]} />
						</mesh>
					);
				})}
			{/* apoios */}
			{[-1, 1].map((s) => (
				<mesh key={s} position={[s * (BEAM_LEN / 2 - 0.12), -H / 2 - 0.22, 0]} material={makePlainMaterial('#8F9398', 0.85)} castShadow receiveShadow>
					<boxGeometry args={[0.3, 0.44, 0.5]} />
				</mesh>
			))}
		</group>
	);
};

/* ------------------------------------------------------------------ */
/* Alvenaria estrutural (planos 14–16)                                  */
/* ------------------------------------------------------------------ */

/** Textura de blocos de concreto (canvas, gerada uma vez). */
const blockTexture = (() => {
	let tex: THREE.CanvasTexture | null = null;
	return () => {
		if (tex) return tex;
		const c = document.createElement('canvas');
		c.width = 256;
		c.height = 256;
		const g = c.getContext('2d')!;
		g.fillStyle = '#8E9196';
		g.fillRect(0, 0, 256, 256);
		for (let r = 0; r < 8; r++) {
			for (let k = -1; k < 5; k++) {
				const x = k * 64 + (r % 2 ? 32 : 0);
				const shade = 168 + Math.floor(hash1(r * 9 + k) * 22);
				g.fillStyle = `rgb(${shade},${shade + 2},${shade + 6})`;
				g.fillRect(x + 2, r * 32 + 2, 60, 28);
			}
		}
		tex = new THREE.CanvasTexture(c);
		tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
		tex.colorSpace = THREE.SRGBColorSpace;
		return tex;
	};
})();

const blockMats = new Map<string, THREE.Material>();
const blockMat = (rx: number, ry: number) => {
	const k = `${rx}-${ry}`;
	if (!blockMats.has(k)) {
		const t = blockTexture().clone();
		t.needsUpdate = true;
		t.repeat.set(rx, ry);
		blockMats.set(k, new THREE.MeshStandardMaterial({map: t, roughness: 0.9}));
	}
	return blockMats.get(k)!;
};

export const MW = 4.6; // largura do prédio de alvenaria
export const MD = 3.2;
export const M_FLOORS = 3;

/**
 * Prédio de alvenaria estrutural: paredes portantes de bloco, sem pilares.
 * `xray` deixa as paredes translúcidas e mostra graute + aço nos furos.
 * `plaster` = 1 → rebocado igual ao prédio de concreto (plano 16).
 * `removed` 0..1: some com a parede central da frente do térreo (plano 15);
 * `sag` afunda as lajes acima dela; `cracks` 0..1 espalha trincas.
 */
export const MasonryBuilding: React.FC<{xray?: number; plaster?: number; removed?: number; sag?: number; cracks?: number; loads?: number; t?: number} & Omit<React.ComponentProps<'group'>, 'children'>> = ({
	xray = 0,
	plaster = 0,
	removed = 0,
	sag = 0,
	cracks = 0,
	loads = 0,
	t = 0,
	...g
}) => {
	const wallM = plaster > 0.5 ? makeWallMaterial(WALL_C) : xray > 0.5 ? xrayMat(0.3) : null;
	const hW = FH - SLAB_T;
	const walls: {p: V3; rot: number; len: number; front?: boolean; mid?: boolean}[] = [];
	for (let f = 0; f < M_FLOORS; f++) {
		const y = f * FH;
		walls.push({p: [-MW / 4, y, MD / 2], rot: 0, len: MW / 2, front: true});
		walls.push({p: [MW / 4, y, MD / 2], rot: 0, len: MW / 2, front: true, mid: f === 0});
		walls.push({p: [0, y, -MD / 2], rot: Math.PI, len: MW});
		walls.push({p: [-MW / 2, y, 0], rot: -Math.PI / 2, len: MD});
		walls.push({p: [MW / 2, y, 0], rot: Math.PI / 2, len: MD});
		walls.push({p: [0, y, 0], rot: Math.PI / 2, len: MD - 0.1}); // parede interna portante
	}
	const sagAt = (f: number) => (f >= 1 ? sag * (1 - (f - 1) * 0.15) : 0);
	return (
		<group {...g}>
			<Box p={[0, 0.03, 0]} s={[MW + 0.4, 0.06, MD + 0.4]} c={SLAB_C} />
			{walls.map((w, i) => {
				const isRemoved = w.mid && removed > 0;
				if (isRemoved && removed >= 0.999) return null;
				const s = isRemoved ? 1 - removed : 1;
				const f = Math.round(w.p[1] / FH);
				const m = wallM ?? blockMat(Math.max(1, Math.round(w.len / 0.8)), 2);
				return (
					<group key={i} position={[w.p[0], w.p[1] - (f >= 1 ? sagAt(f) * (w.p[0] > 0 ? 1 : 0.35) : 0), w.p[2]]} rotation={[0, w.rot, 0]} scale={[s, s, s]}>
						<WallPanel len={w.len} h={hW} hole={w.front && !w.mid ? {x: 0, y: 0.5, w: 0.8, h: 0.68} : w.front ? {x: 0, y: 0.5, w: 0.8, h: 0.68} : undefined} mat={m} />
						{xray > 0.5 &&
							Array.from({length: Math.max(2, Math.round(w.len / 0.8))}, (_, k) => {
								const n = Math.max(2, Math.round(w.len / 0.8));
								const x = -w.len / 2 + (w.len / n) * (k + 0.5);
								if (w.front && Math.abs(x) < 0.5) return null;
								return (
									<group key={k} position={[x, hW / 2, 0]}>
										<mesh material={makePlainMaterial('#9A9DA2', 0.9)}>
											<boxGeometry args={[0.09, hW, 0.07]} />
										</mesh>
										<mesh material={makeToonMaterial(YELLOW)}>
											<cylinderGeometry args={[0.014, 0.014, hW + 0.02, 6]} />
										</mesh>
									</group>
								);
							})}
					</group>
				);
			})}
			{Array.from({length: M_FLOORS}, (_, f) => (
				<group key={f} position={[0, -sagAt(f + 1), 0]} rotation={[0, 0, f + 1 >= 1 ? -sagAt(f + 1) * 0.25 : 0]}>
					<Box p={[0, FH * (f + 1) - SLAB_T / 2, 0]} s={[MW + 0.26, SLAB_T, MD + 0.26]} c={SLAB_C} />
				</group>
			))}
			{/* trincas na fachada/laje acima da parede removida */}
			{cracks > 0.01 &&
				Array.from({length: 9}, (_, i) => {
					const a = (i / 9) * Math.PI - Math.PI;
					const len = (0.25 + hash1(i + 5) * 0.35) * cracks;
					const x0 = MW / 4 + Math.cos(a) * 0.15;
					return (
						<mesh key={i} position={[x0 + (Math.cos(a) * len) / 2, FH * 1 + 0.25 - sagAt(1) + (Math.sin(-a) * len) / 2 * 0.6, MD / 2 + 0.075]} rotation={[0, 0, -a * 0.6]} material={makePlainMaterial('#1A1414', 0.9)}>
							<boxGeometry args={[len, 0.02, 0.01]} />
						</mesh>
					);
				})}
			{/* setas de carga descendo pelas próprias paredes */}
			{loads > 0.01 &&
				[-MW / 4, MW / 4].map((x) =>
					Array.from({length: M_FLOORS}, (_, f) => (
						<Flow key={`${x}${f}`} from={[x * 1.6, FH * (f + 1) - 0.2, MD / 2 + 0.2]} to={[x * 1.6, FH * f + 0.2, MD / 2 + 0.2]} t={t} on={loads} n={2} speed={1.1} r={0.09} />
					)),
				)}
			<WaterTankSmall />
		</group>
	);
};

const WaterTankSmall: React.FC = () => (
	<group position={[-1.2, FH * M_FLOORS, -0.6]}>
		<mesh position={[0, 0.3, 0]} material={makePlainMaterial('#3A8FD8', 0.5)} castShadow>
			<cylinderGeometry args={[0.3, 0.27, 0.5, 16]} />
		</mesh>
	</group>
);

/* ------------------------------------------------------------------ */
/* Personagens e objetos de mão                                         */
/* ------------------------------------------------------------------ */

export const MORADOR: Outfit = {body: PALETTE.turquoise, hat: 'bone', hatColor: '#2F4F8A'};
export const ENGENHEIRA: Outfit = {body: '#3A6FD8', hat: 'capacete', hatColor: PALETTE.yellow, vest: true};
export const VIZINHOS: Outfit[] = [
	{body: PALETTE.purple, hat: 'none'},
	{body: PALETTE.yellow, hat: 'gorro', hatColor: PALETTE.turquoise},
	{body: '#E07A3A', hat: 'none'},
];

/** Marreta: cabo ao longo de -Y local (sai da mão pelo antebraço). */
export const Sledge: React.FC<{len?: number}> = ({len = 0.5}) => (
	<group>
		<mesh position={[0, -len / 2, 0]} material={makePlainMaterial('#9A6A3E', 0.7)} castShadow>
			<cylinderGeometry args={[0.018, 0.02, len, 8]} />
		</mesh>
		<mesh position={[0, -len, 0]} material={makePlainMaterial('#4A4F57', 0.4, 0.6)} castShadow>
			<boxGeometry args={[0.2, 0.1, 0.1]} />
		</mesh>
	</group>
);

export const Clipboard: React.FC = () => (
	<group position={[0, -0.06, 0.04]} rotation={[0.3, 0, 0]}>
		<mesh material={makePlainMaterial('#9A6A3E', 0.7)} castShadow>
			<boxGeometry args={[0.16, 0.22, 0.012]} />
		</mesh>
		<mesh position={[0, -0.01, 0.008]} material={makePlainMaterial('#F7F5EF', 0.8)}>
			<boxGeometry args={[0.13, 0.17, 0.004]} />
		</mesh>
	</group>
);

export const Person: React.FC<{outfit: Outfit; pose?: Pose; t?: number; blink?: number; mouthOpen?: number; expression?: React.ComponentProps<typeof Character>['expression']; leftHand?: React.ReactNode; rightHand?: React.ReactNode} & Omit<React.ComponentProps<'group'>, 'children'>> = ({outfit, pose, t = 0, ...p}) => (
	<Character outfit={outfit} pose={pose ?? getPose('stand', t)} t={t} {...p} />
);

/** Peso "kg" (bloco trapezoidal) que cai sobre a laje. */
export const Weight: React.FC<{position: V3; s?: number; drop: number}> = ({position, s = 1, drop}) => {
	const geo = useMemo(() => new THREE.CylinderGeometry(0.16, 0.24, 0.26, 4, 1).rotateY(Math.PI / 4), []);
	const k = clamp(drop);
	if (k <= 0) return null;
	const y = position[1] + (1 - k) ** 2 * 3.5;
	return (
		<group position={[position[0], y, position[2]]} scale={s}>
			<mesh position={[0, 0.13, 0]} geometry={geo} material={makePlainMaterial('#3B3F46', 0.55, 0.3)} castShadow />
			<mesh position={[0, 0.3, 0]} material={makePlainMaterial('#3B3F46', 0.55, 0.3)} castShadow>
				<torusGeometry args={[0.07, 0.022, 6, 12]} />
			</mesh>
		</group>
	);
};

/** Pop com overshoot para objetos que surgem. */
export const pop = (t: number, at: number, d = 0.3) => (t < at ? 0 : easeOutBack(clamp((t - at) / d)));
export {sr};
