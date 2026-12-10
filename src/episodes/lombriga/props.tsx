// Episódio "Lombriga — o ovo e a água sanitária": objetos 3D próprios do episódio.
// Tudo determinístico (geometria por fórmula/seed, animação por tempo `t` recebido do frame).
import React, {useMemo} from 'react';
import * as THREE from 'three';
import {RoundedBox} from '@react-three/drei';
import {Inked} from '../../components/scenery';
import {Glow} from '../../components/Lighting';
import {makeEmissiveMaterial, makePlainMaterial} from '../../style/materials';
import {mulberry32} from '../../style/random';
import {clamp, sr} from '../../style/easing';
import {PALETTE} from '../../style/constants';
import {SKIN} from '../../components/Character2D';
import {LPLettuce} from './lowpoly';

type G = Omit<React.ComponentProps<'group'>, 'children'>;

export const EGG_COLOR = '#C88A3A';
export const LEAF = '#5FAE3A';
export const LEAF_LIGHT = '#9BD45E';

/* ------------------------------------------------------------------ */
/* Ovo de Ascaris: casca externa rugosa (mamilonada), dourada          */
/* ------------------------------------------------------------------ */

/** Esfera deformada com calombos (determinístico). Raio 1, achatada depois via scale. */
const useBumpyGeometry = (amp = 0.07, freq = 7, seg = 56) =>
	useMemo(() => {
		const g = new THREE.SphereGeometry(1, seg, Math.round(seg * 0.7));
		const p = g.attributes.position as THREE.BufferAttribute;
		const v = new THREE.Vector3();
		for (let i = 0; i < p.count; i++) {
			v.fromBufferAttribute(p, i);
			const n = Math.sin(v.x * freq + 1.3) * Math.sin(v.y * freq * 1.1 + 0.7) * Math.sin(v.z * freq * 0.9 + 2.1);
			const m = Math.max(0, n) ** 0.6; // calombos arredondados
			v.multiplyScalar(1 + amp * m);
			p.setXYZ(i, v.x, v.y, v.z);
		}
		g.computeVertexNormals();
		return g;
	}, [amp, freq, seg]);

/** Ovo inteiro. `r` = meio-comprimento (eixo X). */
export const Egg: React.FC<{r?: number; color?: string; dim?: number; ink?: boolean} & G> = ({r = 0.12, color = EGG_COLOR, dim = 0, ink = true, ...g}) => {
	const geo = useBumpyGeometry();
	const c = useMemo(() => '#' + new THREE.Color(color).lerp(new THREE.Color('#5A4A3A'), clamp(dim)).getHexString(), [color, dim]);
	const body = (
		<mesh geometry={geo} scale={[r, r * 0.78, r * 0.78]} material={makePlainMaterial(c, 0.62)} castShadow receiveShadow />
	);
	return <group {...g}>{ink ? <Inked thickness={r * 0.06}>{body}</Inked> : body}</group>;
};

/**
 * Ovo em corte (metade da frente aberta): casca rugosa por fora, camada do meio clara,
 * camada de gordura amarela por dentro (que brilha quando `glowFat`), e o conteúdo (célula ou larva).
 */
export const EggCut: React.FC<{r?: number; open?: number; glowFat?: number; larva?: number} & G> = ({r = 0.5, open = 1, glowFat = 0, larva = 0, ...g}) => {
	const outer = useBumpyGeometry(0.05, 7, 64);
	const half = (radius: number) => new THREE.SphereGeometry(radius, 48, 32, Math.PI, Math.PI); // metade de trás (aberta para a câmera +Z)
	const geos = useMemo(() => [half(1), half(0.86), half(0.74)], []);
	const k = clamp(open);
	const fatMat = useMemo(() => {
		const m = new THREE.MeshStandardMaterial({color: '#F2C84A', roughness: 0.35, side: THREE.DoubleSide, emissive: new THREE.Color('#FFB800'), emissiveIntensity: 0});
		return m;
	}, []);
	fatMat.emissiveIntensity = 0.9 * glowFat;
	const s = [r, r * 0.78, r * 0.78] as const;
	return (
		<group {...g}>
			{/* casca externa: metade de trás inteira + "tampa" da frente que se abre */}
			<mesh geometry={geos[0]} scale={s} material={useMemo(() => new THREE.MeshStandardMaterial({color: EGG_COLOR, roughness: 0.6, side: THREE.DoubleSide}), [])} receiveShadow />
			{k < 0.999 && (
				<group position={[0, 0, r * 0.2 * k]} rotation={[0, 0, 0]} scale={[1, 1, 1 - k]}>
					<mesh geometry={outer} scale={s} material={makePlainMaterial(EGG_COLOR, 0.62)} castShadow />
				</group>
			)}
			{/* borda grossa do corte (anel) mostrando as camadas */}
			{[
				[1.0, 0.86, '#B37A30'],
				[0.86, 0.74, '#E9E0C8'],
				[0.74, 0.66, '#F2C84A'],
			].map(([a, b, col], i) =>
				k > 0.5 ? (
					<mesh key={i} scale={[r, r * 0.78, 1]} position={[0, 0, 0.001 * (i + 1)]}>
						<ringGeometry args={[b as number, a as number, 64]} />
						<meshStandardMaterial color={col as string} roughness={0.5} side={THREE.DoubleSide} emissive={i === 2 ? '#FFB800' : '#000000'} emissiveIntensity={i === 2 ? 0.9 * glowFat : 0} />
					</mesh>
				) : null,
			)}
			{/* camadas internas (metades de trás) */}
			<mesh geometry={geos[1]} scale={s} material={useMemo(() => new THREE.MeshStandardMaterial({color: '#EFE7D2', roughness: 0.5, side: THREE.DoubleSide}), [])} />
			<mesh geometry={geos[2]} scale={s} material={fatMat} />
			{/* conteúdo: célula (esfera granulosa) que vira larva enrolada */}
			<group scale={r * 0.6}>
				{larva < 0.5 ? (
					<mesh scale={1 - larva}>
						<sphereGeometry args={[0.75, 32, 20]} />
						<meshStandardMaterial color="#E8D3A6" roughness={0.8} emissive="#5A4020" emissiveIntensity={0.25} />
					</mesh>
				) : null}
				{larva > 0.05 ? <LarvaCoil grow={sr(larva, 0.05, 1)} /> : null}
			</group>
		</group>
	);
};

/** Larva enrolada (tubo em espiral) que cresce de 0 a 1. */
const LarvaCoil: React.FC<{grow: number}> = ({grow}) => {
	const geo = useMemo(() => {
		const pts: THREE.Vector3[] = [];
		for (let i = 0; i <= 120; i++) {
			const a = (i / 120) * Math.PI * 3.2;
			const rr = 0.72 - (i / 120) * 0.38;
			pts.push(new THREE.Vector3(Math.cos(a) * rr * 1.25, Math.sin(a) * rr, (i / 120 - 0.5) * 0.25));
		}
		return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 160, 0.11, 12, false);
	}, []);
	const n = Math.max(3, Math.floor(geo.index!.count * grow / 6) * 6);
	geo.setDrawRange(0, n);
	return (
		<mesh geometry={geo} material={makePlainMaterial('#F3D7C2', 0.6)} castShadow />
	);
};

/* ------------------------------------------------------------------ */
/* Folha de alface (macro) e alface inteira                            */
/* ------------------------------------------------------------------ */

/** Superfície de folha em macro: plano ondulado verde com nervuras claras. Fica em y≈0. */
export const LeafSurface: React.FC<{w?: number; d?: number; wet?: number} & G> = ({w = 6, d = 6, wet = 0, ...g}) => {
	const geo = useMemo(() => {
		const pg = new THREE.PlaneGeometry(w, d, 120, 120);
		pg.rotateX(-Math.PI / 2);
		const p = pg.attributes.position as THREE.BufferAttribute;
		const colors: number[] = [];
		const base = new THREE.Color(LEAF);
		const vein = new THREE.Color(LEAF_LIGHT);
		const tmp = new THREE.Color();
		for (let i = 0; i < p.count; i++) {
			const x = p.getX(i);
			const z = p.getZ(i);
			const y = 0.05 * Math.sin(x * 1.7 + 0.4) * Math.cos(z * 1.3) + 0.03 * Math.sin(x * 4.1 + z * 3.3);
			p.setY(i, y);
			// nervura central (ao longo de z, em x≈-0.9) + secundárias diagonais
			const main = Math.exp(-((x + 0.9) ** 2) / 0.012);
			const sec = Math.max(0, Math.cos(((z - (x + 0.9) * 0.9) * Math.PI) / 0.9)) ** 18 * (x > -0.9 ? 1 : 0.6);
			const k = clamp(main + sec * 0.7);
			tmp.copy(base).lerp(vein, k);
			// variação suave de tom (sem tile)
			tmp.offsetHSL(0, 0, 0.03 * Math.sin(x * 2.3) * Math.cos(z * 1.9));
			colors.push(tmp.r, tmp.g, tmp.b);
			// a nervura fica levemente em relevo
			p.setY(i, y + 0.02 * main);
		}
		pg.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
		pg.computeVertexNormals();
		return pg;
	}, [w, d]);
	const mat = useMemo(() => new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.55, metalness: 0}), []);
	mat.roughness = 0.55 - 0.35 * wet;
	return <mesh geometry={geo} material={mat} receiveShadow {...g} />;
};

/** Alface (pé) estilizada: massas de folhas crespas low-poly sólidas. */
export const Lettuce: React.FC<{s?: number; seed?: number} & G> = ({s = 1, seed = 4, ...g}) => {
	const leaves = useMemo(() => {
		const rnd = mulberry32(seed);
		return Array.from({length: 11}, (_, i) => {
			const a = (i / 11) * Math.PI * 2 + rnd() * 0.4;
			const rr = i < 4 ? 0.02 : 0.06 + rnd() * 0.02;
			return {p: [Math.cos(a) * rr, 0.045 + rnd() * 0.03 + (i < 4 ? 0.03 : 0), Math.sin(a) * rr] as [number, number, number], sc: [0.07 + rnd() * 0.02, 0.05 + rnd() * 0.02, 0.06 + rnd() * 0.02] as [number, number, number], col: i % 3 === 0 ? LEAF_LIGHT : i % 3 === 1 ? LEAF : '#7CC34A', rot: rnd() * 3};
		});
	}, [seed]);
	return (
		<group scale={s} {...g}>
			<Inked thickness={0.006}>
				{leaves.map((l, i) => (
					<mesh key={i} position={l.p} scale={l.sc} rotation={[l.rot, l.rot * 0.7, 0]} material={makePlainMaterial(l.col, 0.6)} castShadow receiveShadow>
						<icosahedronGeometry args={[1, 1]} />
					</mesh>
				))}
			</Inked>
		</group>
	);
};

/** Folha solta (vista de cima), para segurar na torneira. */
export const LooseLeaf: React.FC<G> = (g) => (
	<group {...g}>
		<Inked thickness={0.004}>
			<mesh scale={[0.09, 0.012, 0.13]} material={makePlainMaterial('#7CC34A', 0.5)} castShadow>
				<sphereGeometry args={[1, 20, 12]} />
			</mesh>
		</Inked>
	</group>
);

/* ------------------------------------------------------------------ */
/* Tigela de vidro com água + alface de molho                          */
/* ------------------------------------------------------------------ */

export const SoakBowl: React.FC<{water?: string; bubbles?: number; t?: number} & G> = ({water = '#BFE8D6', bubbles = 0, t = 0, ...g}) => {
	const glass = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#E8F6FF', roughness: 0.08, transmission: 0, transparent: true, opacity: 0.32, side: THREE.DoubleSide}), []);
	const waterMat = useMemo(() => new THREE.MeshStandardMaterial({color: water, roughness: 0.1, transparent: true, opacity: 0.55}), [water]);
	return (
		<group {...g}>
			{/* vidro: meia esfera aberta */}
			<mesh material={glass} position={[0, 0.12, 0]} renderOrder={2}>
				<sphereGeometry args={[0.16, 40, 20, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2.2]} />
			</mesh>
			{/* aro */}
			<mesh position={[0, 0.12, 0]} rotation={[Math.PI / 2, 0, 0]}>
				<torusGeometry args={[0.16, 0.005, 8, 48]} />
				<meshStandardMaterial color="#CFE6F2" roughness={0.2} />
			</mesh>
			{/* água */}
			<mesh material={waterMat} position={[0, 0.095, 0]} rotation={[-Math.PI / 2, 0, 0]} renderOrder={1}>
				<circleGeometry args={[0.15, 40]} />
			</mesh>
			<LPLettuce position={[0, 0.03, 0]} s={1.3} />
			{bubbles > 0 &&
				Array.from({length: 8}, (_, i) => {
					const ph = (t * 0.6 + i / 8) % 1;
					return (
						<mesh key={i} position={[Math.cos(i * 2.1) * 0.1, 0.03 + ph * 0.07, Math.sin(i * 2.1) * 0.1]} scale={0.006 * bubbles}>
							<sphereGeometry args={[1, 8, 6]} />
							<meshStandardMaterial color="#FFFFFF" transparent opacity={0.6 * (1 - ph)} />
						</mesh>
					);
				})}
		</group>
	);
};

/** Frasco de água sanitária (branco, tampa azul, rótulo azul). */
export const BleachBottle: React.FC<G> = (g) => (
	<group {...g}>
		<Inked thickness={0.006}>
			<RoundedBox args={[0.09, 0.2, 0.06]} radius={0.02} smoothness={4} position={[0, 0.1, 0]} material={makePlainMaterial('#F4F4F2', 0.35)} castShadow receiveShadow />
			<mesh position={[0, 0.215, 0]} material={makePlainMaterial('#3A6FD8', 0.4)} castShadow>
				<cylinderGeometry args={[0.018, 0.02, 0.03, 16]} />
			</mesh>
		</Inked>
		{/* rótulo: faixa azul + gota branca */}
		<mesh position={[0, 0.1, 0.0305]}>
			<planeGeometry args={[0.07, 0.08]} />
			<meshStandardMaterial color="#3A6FD8" roughness={0.5} />
		</mesh>
		<mesh position={[0, 0.1, 0.031]} scale={[0.012, 0.016, 1]}>
			<circleGeometry args={[1, 20]} />
			<meshStandardMaterial color="#FFFFFF" roughness={0.5} />
		</mesh>
	</group>
);

/** Lupa: aro + cabo. O conteúdo ampliado é passado como `children` (fica dentro do aro). */
export const Magnifier: React.FC<{r?: number; children?: React.ReactNode} & G> = ({r = 0.12, children, ...g}) => {
	const lens = useMemo(() => new THREE.MeshPhysicalMaterial({color: '#DDF2FF', roughness: 0.05, transparent: true, opacity: 0.18}), []);
	return (
		<group {...g}>
			<Inked thickness={0.006}>
				<mesh>
					<torusGeometry args={[r, r * 0.09, 12, 64]} />
					<meshStandardMaterial color="#2B2B30" roughness={0.35} metalness={0.4} />
				</mesh>
				<mesh position={[r * 0.95, -r * 1.25, 0]} rotation={[0, 0, Math.PI / 5]}>
					<cylinderGeometry args={[r * 0.11, r * 0.13, r * 1.3, 16]} />
					<meshStandardMaterial color="#F2C230" roughness={0.5} />
				</mesh>
			</Inked>
			<mesh material={lens} position={[0, 0, 0.002]}>
				<circleGeometry args={[r, 48]} />
			</mesh>
			{/* fundo claro dentro da lente para o detalhe ampliado se destacar */}
			<mesh position={[0, 0, -0.004]}>
				<circleGeometry args={[r * 0.99, 48]} />
				<meshStandardMaterial color="#8ACB5A" roughness={0.6} />
			</mesh>
			<group position={[0, 0, 0.01]}>{children}</group>
		</group>
	);
};

/* ------------------------------------------------------------------ */
/* Macro: fio de cabelo, gotas de cloro, bactérias, dedo               */
/* ------------------------------------------------------------------ */

export const Hair: React.FC<{len?: number; r?: number} & G> = ({len = 6, r = 0.14, ...g}) => {
	const geo = useMemo(() => {
		const pts = [new THREE.Vector3(-len / 2, 0, 0.2), new THREE.Vector3(-len / 6, 0.05, -0.1), new THREE.Vector3(len / 6, 0.02, 0.15), new THREE.Vector3(len / 2, 0.06, -0.05)];
		return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 80, r, 20, false);
	}, [len, r]);
	return (
		<group {...g}>
			<Inked thickness={0.02}>
				<mesh geometry={geo} material={makePlainMaterial('#5A3A24', 0.45)} castShadow receiveShadow />
			</Inked>
		</group>
	);
};

/** Gotas de cloro caindo sobre o alvo (0,0,0) e escorrendo para os lados. `t` em s. */
export const ChlorineDrops: React.FC<{t: number; r?: number; count?: number}> = ({t, r = 0.5, count = 9}) => {
	const mat = useMemo(() => new THREE.MeshStandardMaterial({color: '#CFF5C8', roughness: 0.05, transparent: true, opacity: 0.75, emissive: '#9FE89A', emissiveIntensity: 0.2}), []);
	return (
		<>
			{Array.from({length: count}, (_, i) => {
				const rnd = mulberry32(31 + i);
				const t0 = i * 0.45 + rnd() * 0.2;
				const lt = t - t0;
				if (lt < 0 || lt > 1.6) return null;
				const ang = rnd() * Math.PI * 2;
				const x0 = Math.cos(ang) * r * 0.35;
				const z0 = Math.sin(ang) * r * 0.25 + r * 0.3;
				// queda até a casca (y = r*0.8), depois escorre para fora
				const fall = clamp(lt / 0.5);
				const slide = clamp((lt - 0.5) / 1.1);
				const y = lt < 0.5 ? r * 2.4 - fall * fall * r * 1.6 : r * 0.8 - slide * r * 0.9;
				const out = 1 + slide * 0.9;
				const sc = r * 0.12 * (lt < 0.5 ? 1 : 1 - slide * 0.6);
				return (
					<mesh key={i} position={[x0 * out, y, z0 * out]} scale={[sc, sc * (lt < 0.5 ? 1.35 : 0.7), sc]} material={mat}>
						<sphereGeometry args={[1, 16, 12]} />
					</mesh>
				);
			})}
		</>
	);
};

/** Bactérias (cápsulas verde-limão) espalhadas; somem com `kill` 0→1. */
export const Bacteria: React.FC<{kill?: number; area?: number; count?: number; seed?: number; y?: number}> = ({kill = 0, area = 0.2, count = 14, seed = 7, y = 0.1}) => {
	const items = useMemo(() => {
		const rnd = mulberry32(seed);
		return Array.from({length: count}, () => ({x: (rnd() - 0.5) * 2 * area, z: (rnd() - 0.5) * 2 * area, rot: rnd() * Math.PI, d: rnd() * 0.5}));
	}, [area, count, seed]);
	return (
		<>
			{items.map((b, i) => {
				const s = 1 - sr(kill, b.d * 0.6, b.d * 0.6 + 0.4);
				if (s <= 0.01) return null;
				return (
					<mesh key={i} position={[b.x, y, b.z]} rotation={[0, b.rot, Math.PI / 2]} scale={s * area * 0.2}>
						<capsuleGeometry args={[0.5, 1.2, 6, 10]} />
						<meshStandardMaterial color="#B26BFF" roughness={0.4} emissive="#4A1A90" emissiveIntensity={0.35} />
					</mesh>
				);
			})}
		</>
	);
};

/** Ponta de dedo estilizada (creme, contorno preto) — mesma "pele" do personagem 2D. */
export const Finger: React.FC<{r?: number} & G> = ({r = 0.45, ...g}) => (
	<group {...g}>
		<Inked thickness={0.03}>
			<mesh rotation={[0, 0, Math.PI / 2]} material={makePlainMaterial(SKIN, 0.6)} castShadow>
				<capsuleGeometry args={[r, r * 4, 10, 24]} />
			</mesh>
			{/* unha */}
			<mesh position={[-r * 2.6, r * 0.55, 0]} rotation={[0, 0, -0.2]} scale={[r * 0.8, r * 0.18, r * 0.75]} material={makePlainMaterial('#F7D9D0', 0.3)}>
				<sphereGeometry args={[1, 20, 12]} />
			</mesh>
		</Inked>
	</group>
);

/* ------------------------------------------------------------------ */
/* Torneira com água corrente                                          */
/* ------------------------------------------------------------------ */

export const Faucet: React.FC<{on?: number; t?: number; streamLen?: number} & G> = ({on = 1, t = 0, streamLen = 0.32, ...g}) => {
	const water = useMemo(() => new THREE.MeshStandardMaterial({color: '#BFE6FF', roughness: 0.05, transparent: true, opacity: 0.65, emissive: '#9FD4FF', emissiveIntensity: 0.15}), []);
	return (
		<group {...g}>
			<Inked thickness={0.006}>
				<mesh position={[0, 0.12, -0.08]} material={makePlainMaterial('#C9CED3', 0.2, 0.85)} castShadow>
					<cylinderGeometry args={[0.018, 0.022, 0.24, 16]} />
				</mesh>
				<mesh position={[0, 0.24, -0.04]} rotation={[Math.PI / 2, 0, 0]} material={makePlainMaterial('#C9CED3', 0.2, 0.85)} castShadow>
					<cylinderGeometry args={[0.016, 0.016, 0.1, 16]} />
				</mesh>
			</Inked>
			{on > 0.01 && (
				<mesh position={[0, 0.235 - streamLen / 2, 0.01]} scale={[on, 1, on]} material={water}>
					<cylinderGeometry args={[0.012, 0.016, streamLen, 12, 1, true]} />
				</mesh>
			)}
			{on > 0.01 &&
				Array.from({length: 6}, (_, i) => {
					const ph = (t * 2.2 + i / 6) % 1;
					return (
						<mesh key={i} position={[Math.cos(i * 1.9) * 0.05 * ph, 0.235 - streamLen + 0.01 + Math.sin(ph * Math.PI) * 0.04, 0.01 + Math.sin(i * 1.9) * 0.05 * ph]} scale={0.007 * on}>
							<sphereGeometry args={[1, 8, 6]} />
							<meshStandardMaterial color="#E6F6FF" transparent opacity={0.8 * (1 - ph)} />
						</mesh>
					);
				})}
		</group>
	);
};

/* ------------------------------------------------------------------ */
/* Panela fervendo (macro): água, bolhas, vapor                       */
/* ------------------------------------------------------------------ */

export const BoilingWater: React.FC<{t: number; w?: number; heat?: number} & G> = ({t, w = 3, heat = 1, ...g}) => {
	const water = useMemo(() => new THREE.MeshStandardMaterial({color: '#7EC8E8', roughness: 0.15, transparent: true, opacity: 0.85}), []);
	return (
		<group {...g}>
			<mesh rotation={[-Math.PI / 2, 0, 0]} material={water} receiveShadow>
				<circleGeometry args={[w, 64]} />
			</mesh>
			{/* parede da panela */}
			<mesh position={[0, -0.6, 0]}>
				<cylinderGeometry args={[w + 0.02, w + 0.02, 1.4, 64, 1, true]} />
				<meshStandardMaterial color="#9AA1A8" metalness={0.75} roughness={0.3} side={THREE.BackSide} />
			</mesh>
			{Array.from({length: 26}, (_, i) => {
				const rnd = mulberry32(100 + i);
				const ph = (t * (0.8 + rnd() * 0.6) + rnd()) % 1;
				const rr = Math.sqrt(rnd()) * w * 0.85;
				const a = rnd() * Math.PI * 2;
				return (
					<mesh key={i} position={[Math.cos(a) * rr, -0.5 + ph * 0.55, Math.sin(a) * rr]} scale={(0.05 + rnd() * 0.08) * heat * (0.6 + ph)}>
						<sphereGeometry args={[1, 12, 8]} />
						<meshStandardMaterial color="#F2FBFF" transparent opacity={0.7} roughness={0.1} />
					</mesh>
				);
			})}
			{/* vapor */}
			{Array.from({length: 10}, (_, i) => {
				const rnd = mulberry32(200 + i);
				const ph = (t * 0.35 + rnd()) % 1;
				return (
					<mesh key={'s' + i} position={[(rnd() - 0.5) * w * 1.4, 0.2 + ph * 2.2, (rnd() - 0.5) * w]} scale={0.35 + ph * 0.6}>
						<sphereGeometry args={[1, 12, 8]} />
						<meshStandardMaterial color="#FFFFFF" transparent opacity={0.22 * (1 - ph) * heat} depthWrite={false} />
					</mesh>
				);
			})}
		</group>
	);
};

/** Chama estilizada (ícone 3D emissivo) para "ponto fraco: calor". */
export const Flame: React.FC<{s?: number} & G> = ({s = 1, ...g}) =>
	s <= 0.01 ? null : (
		<group scale={s} {...g}>
			<Glow>
				<mesh scale={[0.25, 0.42, 0.25]} position={[0, 0.3, 0]} material={makeEmissiveMaterial('#FF9A2E', 3)}>
					<sphereGeometry args={[1, 20, 14]} />
				</mesh>
				<mesh scale={[0.13, 0.24, 0.13]} position={[0, 0.24, 0.12]} material={makeEmissiveMaterial('#FFE27A', 4)}>
					<sphereGeometry args={[1, 16, 12]} />
				</mesh>
			</Glow>
		</group>
	);

/* ------------------------------------------------------------------ */
/* Solo em corte (terra úmida) com céu/grama por cima                  */
/* ------------------------------------------------------------------ */

export const SoilBlock: React.FC<{w?: number; h?: number; d?: number; moist?: number} & G> = ({w = 6, h = 3, d = 4, moist = 0.5, ...g}) => {
	const geo = useMemo(() => {
		const bg = new THREE.BoxGeometry(w, h, d, 60, 30, 4);
		const p = bg.attributes.position as THREE.BufferAttribute;
		const cols: number[] = [];
		const a = new THREE.Color('#7A5232');
		const b = new THREE.Color('#5C3D25');
		const tmp = new THREE.Color();
		for (let i = 0; i < p.count; i++) {
			const x = p.getX(i);
			const y = p.getY(i);
			const n = 0.5 + 0.5 * Math.sin(x * 3.1 + y * 1.7) * Math.cos(y * 4.3 - x * 0.7);
			tmp.copy(a).lerp(b, n * 0.7 + (0.5 - y / h) * 0.3);
			cols.push(tmp.r, tmp.g, tmp.b);
		}
		bg.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
		return bg;
	}, [w, h, d]);
	const mat = useMemo(() => new THREE.MeshStandardMaterial({vertexColors: true, roughness: 0.9}), []);
	mat.roughness = 0.95 - 0.35 * moist;
	const pebbles = useMemo(() => {
		const rnd = mulberry32(51);
		return Array.from({length: 26}, () => ({x: (rnd() - 0.5) * w * 0.95, y: -rnd() * h * 0.9, s: 0.05 + rnd() * 0.12, c: rnd() > 0.5 ? '#9A8B78' : '#6E6253'}));
	}, [w, h]);
	return (
		<group {...g}>
			<mesh geometry={geo} material={mat} position={[0, -h / 2, 0]} receiveShadow castShadow />
			{/* grama no topo */}
			<mesh position={[0, 0.03, 0]} receiveShadow>
				<boxGeometry args={[w, 0.06, d]} />
				<meshStandardMaterial color={PALETTE.grass} roughness={0.9} />
			</mesh>
			{Array.from({length: 60}, (_, i) => {
				const rnd = mulberry32(300 + i);
				return (
					<mesh key={i} position={[(rnd() - 0.5) * w, 0.12, (rnd() - 0.2) * d * 0.5]} rotation={[0, rnd() * 3, (rnd() - 0.5) * 0.4]} castShadow>
						<coneGeometry args={[0.04, 0.22 + rnd() * 0.12, 4]} />
						<meshStandardMaterial color={i % 2 ? PALETTE.grassLight : PALETTE.grass} roughness={0.9} flatShading />
					</mesh>
				);
			})}
			{/* pedrinhas na face de corte */}
			{pebbles.map((p, i) => (
				<mesh key={'p' + i} position={[p.x, p.y, d / 2 + 0.01]} scale={[p.s, p.s * 0.7, 0.04]}>
					<sphereGeometry args={[1, 10, 8]} />
					<meshStandardMaterial color={p.c} roughness={0.9} />
				</mesh>
			))}
		</group>
	);
};

/** Anel de destaque (o único vermelho da cena = foco). */
export const FocusRing: React.FC<{r?: number; s?: number} & G> = ({r = 0.05, s = 1, ...g}) =>
	s <= 0.01 ? null : (
		<group scale={s} {...g}>
			<mesh>
				<torusGeometry args={[r, r * 0.12, 10, 48]} />
				<meshBasicMaterial color={PALETTE.accent} />
			</mesh>
		</group>
	);
