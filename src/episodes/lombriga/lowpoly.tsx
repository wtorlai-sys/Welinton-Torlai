// Visual low-poly "explicador 3D" do episódio Lombriga (pedido do usuário: mesmo formato das referências).
// Sem contorno, luz suave, cores neutras e pessoas 3D low-poly. Tudo determinístico.
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {RoundedBox} from '@react-three/drei';
import {Chair, Counter, Fridge, Room, Table} from '../../components/scenery';
import {makePlainMaterial, makeTileMaterial} from '../../style/materials';
import {mulberry32} from '../../style/random';

type G = {position?: [number, number, number]; rotation?: [number, number, number]; scale?: number | [number, number, number]};
const deg = THREE.MathUtils.degToRad;

/* ------------------------------------------------------------------ */
/* Cozinha neutra (azulejo branco, armário cinza, mesa de madeira)     */
/* ------------------------------------------------------------------ */

export const LPKitchen: React.FC = () => (
	<group scale={0.6}>
		<Room width={4.4} depth={4} height={2.6} wallMaterial={makeTileMaterial('#EEF0EE', '#C8CDCB', 0.16)} floorColor="#C9C2B4" windows={[{wall: 'back', at: -1.2, y: 1.2, w: 0.9, h: 0.75}]} doors={[{wall: 'right', at: 0.4}]} />
		<Counter position={[-0.6, 0, -1.68]} length={2.6} color="#8E9AA2" door="#9AA6AE" top="#E4E2DC" upper="#D9DCDD" />
		<Fridge position={[1.55, 0, -1.62]} color="#E8EAEA" />
		<Table position={[0.1, 0, 0.1]} />
		<Chair position={[0.1, 0, -0.65]} color="#B9875A" />
		{/* vaso de planta no canto (como nas referências) */}
		<group position={[1.0, 0.92, -1.75]}>
			<mesh position={[0, 0.08, 0]} material={makePlainMaterial('#B5653A', 0.8)} castShadow>
				<cylinderGeometry args={[0.1, 0.08, 0.16, 8]} />
			</mesh>
			<LPBush position={[0, 0.22, 0]} s={0.16} seed={9} />
		</group>
	</group>
);

/* ------------------------------------------------------------------ */
/* Folhagem amassada low-poly (alface, arbusto)                        */
/* ------------------------------------------------------------------ */

const crumpled = (seed: number, detail = 2, amp = 0.28) => {
	const g = new THREE.IcosahedronGeometry(1, detail);
	const rnd = mulberry32(seed);
	const pos = g.attributes.position as THREE.BufferAttribute;
	// desloca vértices iguais pelo mesmo valor (chave = posição) para não rasgar a malha
	const map = new Map<string, number>();
	for (let i = 0; i < pos.count; i++) {
		const k = `${pos.getX(i).toFixed(3)},${pos.getY(i).toFixed(3)},${pos.getZ(i).toFixed(3)}`;
		if (!map.has(k)) map.set(k, 1 + (rnd() - 0.5) * 2 * amp);
		const f = map.get(k)!;
		pos.setXYZ(i, pos.getX(i) * f, pos.getY(i) * f, pos.getZ(i) * f);
	}
	g.computeVertexNormals();
	return g;
};

export const LPBush: React.FC<{s?: number; seed?: number; color?: string} & G> = ({s = 1, seed = 1, color = '#4E9A2E', ...g}) => {
	const geo = useMemo(() => crumpled(seed, 1, 0.25), [seed]);
	return (
		<group {...g} scale={s}>
			<mesh geometry={geo} castShadow receiveShadow>
				<meshStandardMaterial color={color} roughness={0.85} flatShading />
			</mesh>
		</group>
	);
};

/** Pé de alface low-poly: vários "repolhos" amassados facetados em 2 verdes. */
export const LPLettuce: React.FC<{s?: number; seed?: number} & G> = ({s = 1, seed = 4, ...g}) => {
	const parts = useMemo(() => {
		const rnd = mulberry32(seed);
		return Array.from({length: 9}, (_, i) => {
			const a = (i / 9) * Math.PI * 2 + rnd() * 0.5;
			const rr = i < 3 ? 0.015 : 0.055 + rnd() * 0.015;
			return {
				p: [Math.cos(a) * rr, 0.05 + (i < 3 ? 0.035 : rnd() * 0.02), Math.sin(a) * rr] as [number, number, number],
				sc: [0.065 + rnd() * 0.02, 0.05 + rnd() * 0.015, 0.06 + rnd() * 0.02] as [number, number, number],
				col: i % 3 === 0 ? '#8ED04F' : i % 3 === 1 ? '#6DB53A' : '#5AA02F',
				geo: crumpled(seed * 31 + i, 2, 0.3),
				rot: rnd() * 3,
			};
		});
	}, [seed]);
	return (
		<group scale={s} {...g}>
			{parts.map((l, i) => (
				<mesh key={i} geometry={l.geo} position={l.p} scale={l.sc} rotation={[l.rot, l.rot * 0.7, 0]} castShadow receiveShadow>
					<meshStandardMaterial color={l.col} roughness={0.75} flatShading />
				</mesh>
			))}
		</group>
	);
};

/* ------------------------------------------------------------------ */
/* Pessoa 3D low-poly                                                  */
/* ------------------------------------------------------------------ */

export type Look = {skin: string; hair: string; shirt: string; pants: string; shoes: string; long?: boolean; height: number};
export const LOOKS: Record<'mae' | 'nina' | 'ze', Look> = {
	mae: {skin: '#7A4A30', hair: '#1E1612', shirt: '#7F8790', pants: '#1F2C44', shoes: '#E8E8E8', long: true, height: 1.65},
	nina: {skin: '#A86C46', hair: '#24180F', shirt: '#E8B83A', pants: '#3E5C8A', shoes: '#F2F2F2', long: true, height: 1.15},
	ze: {skin: '#6B4128', hair: '#151010', shirt: '#2F6FB8', pants: '#1E2433', shoes: '#ECECEC', height: 1.2},
};

/** Ângulos em graus. Ombro: [frente, abrir para fora]. Cotovelo: dobra. Quadril: [frente, abrir]. Joelho: dobra. */
export type P3 = {sL: [number, number]; sR: [number, number]; eL: number; eR: number; hL: [number, number]; hR: [number, number]; kL: number; kR: number; spine: number; headYaw: number; headPitch: number; rootY: number};
const BASE: P3 = {sL: [0, 8], sR: [0, 8], eL: 8, eR: 8, hL: [0, 2], hR: [0, 2], kL: 0, kR: 0, spine: 0, headYaw: 0, headPitch: 0, rootY: 0};
export const POSES3 = {
	stand: BASE,
	wash: {...BASE, sL: [25, 6], sR: [25, -2], eL: 38, eR: 38, spine: 14, headPitch: 22} as P3,
	point: {...BASE, sR: [80, 25], eR: 5, sL: [0, 8]} as P3,
	wave: {...BASE, sR: [10, 150], eR: 30} as P3,
	armsUp: {...BASE, sL: [20, 150], sR: [20, 150], eL: 10, eR: 10} as P3,
	sit: {...BASE, hL: [86, 14], hR: [86, 14], kL: 8, kR: 8, sL: [45, 14], sR: [60, 10], eL: 25, eR: 20, spine: 6, headPitch: 22, rootY: -0.86} as P3,
	handToMouth: {...BASE, hL: [86, 14], hR: [86, 14], kL: 8, kR: 8, sL: [45, 14], sR: [42, 4], eL: 25, eR: 140, spine: 4, headPitch: 4, rootY: -0.86} as P3,
	hands: {...BASE, sL: [30, 4], sR: [30, 4], eL: 40, eR: 40, spine: 10, headPitch: 22} as P3,
};
export const mixPose = (a: P3, b: P3, k: number): P3 => {
	const l = (x: number, y: number) => x + (y - x) * k;
	const l2 = (x: [number, number], y: [number, number]): [number, number] => [l(x[0], y[0]), l(x[1], y[1])];
	return {sL: l2(a.sL, b.sL), sR: l2(a.sR, b.sR), eL: l(a.eL, b.eL), eR: l(a.eR, b.eR), hL: l2(a.hL, b.hL), hR: l2(a.hR, b.hR), kL: l(a.kL, b.kL), kR: l(a.kR, b.kR), spine: l(a.spine, b.spine), headYaw: l(a.headYaw, b.headYaw), headPitch: l(a.headPitch, b.headPitch), rootY: l(a.rootY, b.rootY)};
};

const M = (c: string, r = 0.7) => makePlainMaterial(c, r);

const Limb: React.FC<{len: number; r0: number; r1: number; mat: THREE.Material}> = ({len, r0, r1, mat}) => (
	<mesh position={[0, -len / 2, 0]} material={mat} castShadow>
		<cylinderGeometry args={[r0, r1, len, 8]} />
	</mesh>
);

/** Pessoa low-poly em metros reais (raiz no chão). Envolva em escala do cenário. */
export const Person3D: React.FC<{look: Look; pose?: P3; mouth?: number; blink?: number; hold?: React.ReactNode} & G> = ({look, pose = BASE, mouth = 0, blink = 0, hold, ...g}) => {
	const k = look.height / 1.65; // proporção: criança tem cabeça relativamente maior
	const headR = 0.105 * (k < 0.8 ? 1.15 : 1);
	const legL = 0.82 * k;
	const torsoH = 0.56 * k;
	const armU = 0.29 * k;
	const armF = 0.26 * k;
	const hipY = legL + 0.04 * k;
	const sw = 0.19 * k; // meia largura do ombro
	const skin = M(look.skin, 0.6);
	const shirt = M(look.shirt, 0.75);
	const pants = M(look.pants, 0.8);
	const shoe = M(look.shoes, 0.5);
	const hair = M(look.hair, 0.85);
	const eyeW = M('#FFFFFF', 0.3);
	const eyeD = M('#1A1210', 0.3);

	const arm = (side: 1 | -1, s: [number, number], e: number, children?: React.ReactNode) => (
		<group position={[side * sw, torsoH - 0.05 * k, 0]} rotation={[-deg(s[0]), 0, side * deg(s[1])]}>
			<Limb len={armU} r0={0.052 * k} r1={0.045 * k} mat={shirt} />
			<group position={[0, -armU, 0]} rotation={[-deg(e), 0, 0]}>
				<Limb len={armF} r0={0.038 * k} r1={0.032 * k} mat={skin} />
				<mesh position={[0, -armF - 0.035 * k, 0]} scale={[0.048 * k, 0.07 * k, 0.034 * k]} material={skin} castShadow>
					<icosahedronGeometry args={[1, 1]} />
				</mesh>
				{children && <group position={[0, -armF - 0.07 * k, 0.02]}>{children}</group>}
			</group>
		</group>
	);
	const leg = (side: 1 | -1, h: [number, number], kn: number) => (
		<group position={[side * 0.09 * k, hipY, 0]} rotation={[-deg(h[0]), 0, side * deg(h[1])]}>
			<Limb len={legL * 0.5} r0={0.07 * k} r1={0.058 * k} mat={pants} />
			<group position={[0, -legL * 0.5, 0]} rotation={[deg(kn), 0, 0]}>
				<Limb len={legL * 0.46} r0={0.055 * k} r1={0.045 * k} mat={pants} />
				<RoundedBox args={[0.09 * k, 0.07 * k, 0.2 * k]} radius={0.025 * k} position={[0, -legL * 0.48, 0.04 * k]} material={shoe} castShadow />
			</group>
		</group>
	);
	return (
		<group {...g}>
			<group position={[0, pose.rootY * hipY, 0]}>
				{leg(1, pose.hL, pose.kL)}
				{leg(-1, pose.hR, pose.kR)}
				<group position={[0, hipY, 0]} rotation={[deg(pose.spine), 0, 0]}>
					{/* quadril + tronco (camiseta) */}
					<mesh position={[0, 0.03 * k, 0]} material={pants} castShadow>
						<cylinderGeometry args={[0.15 * k, 0.15 * k, 0.1 * k, 10]} />
					</mesh>
					<mesh position={[0, torsoH / 2 + 0.02 * k, 0]} scale={[1, 1, 0.68]} material={shirt} castShadow>
						<cylinderGeometry args={[0.19 * k, 0.155 * k, torsoH, 10]} />
					</mesh>
					{/* ombros arredondados */}
					{[1, -1].map((sd) => (
						<mesh key={sd} position={[sd * sw * 0.92, torsoH - 0.04 * k, 0]} material={shirt} castShadow>
							<sphereGeometry args={[0.062 * k, 10, 8]} />
						</mesh>
					))}
					{/* pescoço */}
					<mesh position={[0, torsoH + 0.05 * k, 0]} material={skin} castShadow>
						<cylinderGeometry args={[0.045 * k, 0.05 * k, 0.1 * k, 8]} />
					</mesh>
					{arm(1, pose.sL, pose.eL)}
					{arm(-1, pose.sR, pose.eR, hold)}
					{/* cabeça */}
					<group position={[0, torsoH + 0.1 * k + headR, 0]} rotation={[deg(pose.headPitch), deg(pose.headYaw), 0]}>
						<mesh scale={[0.92, 1.08, 1]} material={skin} castShadow>
							<sphereGeometry args={[headR, 14, 12]} />
						</mesh>
						{/* cabelo: calota + rabo/volume atrás quando longo */}
						<mesh position={[0, headR * 0.2, -headR * 0.08]} scale={[0.96, 1.0, 1.02]} rotation={[-0.35, 0, 0]} material={hair} castShadow>
							<sphereGeometry args={[headR * 1.04, 14, 10, 0, Math.PI * 2, 0, Math.PI * 0.5]} />
						</mesh>
						{look.long && (
							<mesh position={[0, -headR * 0.35, -headR * 0.55]} scale={[0.9, 1.25, 0.5]} material={hair} castShadow>
								<sphereGeometry args={[headR, 12, 10]} />
							</mesh>
						)}
						{/* orelhas */}
						{[1, -1].map((sd) => (
							<mesh key={sd} position={[sd * headR * 0.9, -headR * 0.05, 0]} scale={[0.4, 0.7, 0.5]} material={skin}>
								<sphereGeometry args={[headR * 0.3, 8, 6]} />
							</mesh>
						))}
						{/* olhos */}
						{[1, -1].map((sd) => (
							<group key={sd} position={[sd * headR * 0.36, headR * 0.08, headR * 0.88]}>
								<mesh scale={[1, Math.max(0.1, 1 - blink), 0.5]} material={eyeW}>
									<sphereGeometry args={[headR * 0.14, 10, 8]} />
								</mesh>
								<mesh position={[0, 0, headR * 0.07]} scale={[1, Math.max(0.1, 1 - blink), 0.5]} material={eyeD}>
									<sphereGeometry args={[headR * 0.09, 8, 6]} />
								</mesh>
							</group>
						))}
						{/* sobrancelhas */}
						{[1, -1].map((sd) => (
							<mesh key={sd} position={[sd * headR * 0.36, headR * 0.34, headR * 0.9]} rotation={[0, 0, sd * -0.12]} material={hair}>
								<boxGeometry args={[headR * 0.34, headR * 0.06, headR * 0.06]} />
							</mesh>
						))}
						{/* nariz */}
						<mesh position={[0, -headR * 0.1, headR * 0.98]} scale={[0.8, 1, 0.8]} material={skin}>
							<sphereGeometry args={[headR * 0.13, 8, 6]} />
						</mesh>
						{/* boca */}
						<mesh position={[0, -headR * 0.42, headR * 0.9]} scale={[1, 0.25 + mouth * 0.9, 0.4]} material={M('#4A1E1A', 0.6)}>
							<sphereGeometry args={[headR * 0.2, 10, 6]} />
						</mesh>
					</group>
				</group>
			</group>
			{/* sombra de contato */}
			<mesh position={[0, 0.003, 0]} rotation={[-Math.PI / 2, 0, 0]}>
				<circleGeometry args={[0.28 * k, 24]} />
				<meshBasicMaterial color="#000000" transparent opacity={0.18} depthWrite={false} />
			</mesh>
		</group>
	);
};
