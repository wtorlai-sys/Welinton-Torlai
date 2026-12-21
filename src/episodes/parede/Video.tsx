// Episódio I007 "Não é a parede que segura esse prédio" — 60,5 s, cronometrado pela narração.
// Cada plano = <Sequence> com set + luz + câmera; rótulos (pílulas/títulos) em HTML ancorados em
// pontos 3D; legenda e áudio globais. Tudo dirigido por frame (determinístico).
import React, {useEffect, useState} from 'react';
import {AbsoluteFill, Audio, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {getPose, Pose} from '../../components/Character';
import {Lighting} from '../../components/Lighting';
import {cameraAt, CameraRig, Shake, Shot} from '../../components/CameraRig';
import {Captions} from '../../components/Captions';
import {Room} from '../../components/scenery/Room';
import {parseTimestamps, Word} from '../../lib/timestamps';
import {PALETTE} from '../../style/constants';
import {CAPTION_FONT} from '../../style/fonts';
import {clamp, easeOutBack, sr} from '../../style/easing';
import {hash1} from '../../style/random';
import {makePlainMaterial, makeToonMaterial, makeWallMaterial} from '../../style/materials';
import {
	BEAM_LEN,
	BendingBeam,
	BLUE,
	Box,
	Clipboard,
	ENGENHEIRA,
	Flow,
	FH,
	FOOT_Y,
	GREEN,
	GrowArrow,
	MasonryBuilding,
	MORADOR,
	PanelSpec,
	Person,
	Plant,
	Skeleton,
	Sledge,
	SoilCut,
	Surroundings,
	TOP,
	VIZINHOS,
	Walls,
	WALL_C,
	Weight,
	xrayMat,
	YELLOW,
} from './sets';

export const PAREDE_NARRATION = {audio: 'audio/parede-nao-segura.mp3', timestamps: 'timestamps/parede-nao-segura.json', seconds: 60.5};
export const PAREDE_FPS = 30;
export const PAREDE_FRAMES = Math.round(PAREDE_NARRATION.seconds * PAREDE_FPS); // 1815

type V3 = [number, number, number];
type Proj = (p: V3) => [number, number];
type SceneProps = {t: number; T: number};

type Plan = {
	start: number;
	end: number;
	cam: Omit<Shot, 'from' | 'durationInFrames'>;
	focus?: V3;
	shadowExtent?: number;
	interior?: boolean;
	shakes?: {at: number; intensity?: number}[];
	captionY: number;
	/** congela cena e câmera a partir deste instante global */
	freezeAt?: number;
	Scene: React.FC<SceneProps>;
	Overlay?: React.FC<SceneProps & {proj: Proj}>;
};

/* ------------------------------------------------------------------ */
/* HUD (HTML)                                                          */
/* ------------------------------------------------------------------ */

const popK = (T: number, at: number, d = 0.28) => (T < at ? 0 : easeOutBack(clamp((T - at) / d), 2.2));

const Pill: React.FC<{T: number; at: number; text: string; color: string; x: number; y: number; size?: number; until?: number; tail?: boolean}> = ({T, at, text, color, x, y, size = 64, until, tail = true}) => {
	const k = popK(T, at);
	const out = until !== undefined ? 1 - clamp((T - until) / 0.15) : 1;
	if (k <= 0 || out <= 0) return null;
	// mantém a pílula dentro da área segura (8% topo, 12% base, 10% direita)
	const w = [...text].length * size * 0.74 + size * 0.84 + 12;
	const hgt = size * 1.36 + 12 + (tail ? size * 0.42 : 0);
	const cx = clamp(x, w / 2 + 24, 1080 * 0.9 - w / 2);
	const cy = clamp(y, 1920 * 0.08 + hgt + 10, 1920 * 0.88);
	return (
		<div style={{position: 'absolute', left: cx, top: cy, transform: `translate(-50%, -100%) scale(${k * out})`, transformOrigin: '50% 100%', display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
			<div
				style={{
					background: color,
					color: color === YELLOW || color === '#FFFFFF' ? '#111' : '#fff',
					fontFamily: `'${CAPTION_FONT}', 'Arial Black', sans-serif`,
					fontWeight: 900,
					fontSize: size,
					padding: `${size * 0.18}px ${size * 0.42}px`,
					borderRadius: size * 0.6,
					border: '6px solid #111',
					boxShadow: '0 8px 0 rgba(0,0,0,0.55)',
					whiteSpace: 'nowrap',
					letterSpacing: '0.01em',
				}}
			>
				{text}
			</div>
			{tail && <div style={{width: 0, height: 0, borderLeft: `${size * 0.32}px solid transparent`, borderRight: `${size * 0.32}px solid transparent`, borderTop: `${size * 0.42}px solid #111`, marginTop: -2}} />}
		</div>
	);
};

const Title: React.FC<{T: number; at: number; text: string; y?: number; size?: number; color?: string; until?: number}> = ({T, at, text, y = 0.2, size = 150, color = YELLOW, until}) => {
	const {height, width} = useVideoConfig();
	const k = popK(T, at, 0.3);
	const out = until !== undefined ? 1 - clamp((T - until) / 0.15) : 1;
	if (k <= 0 || out <= 0) return null;
	return (
		<div style={{position: 'absolute', left: 0, width: width * 0.9, top: y * height, display: 'flex', justifyContent: 'center', transform: `translateY(-50%) scale(${k * out})`}}>
			<span
				style={{
					fontFamily: `'${CAPTION_FONT}', 'Arial Black', sans-serif`,
					fontWeight: 900,
					fontSize: size,
					color,
					lineHeight: 1.0,
					textAlign: 'center',
					WebkitTextStroke: '22px #000',
					paintOrder: 'stroke fill',
					textShadow: '0 10px 0 rgba(0,0,0,0.85)',
					whiteSpace: 'pre-line',
				}}
			>
				{text}
			</span>
		</div>
	);
};

const Flash: React.FC<{T: number; at: number; d?: number}> = ({T, at, d = 0.2}) => {
	const k = T < at ? 0 : 1 - clamp((T - at) / d);
	return k > 0 ? <AbsoluteFill style={{background: '#fff', opacity: k * 0.9}} /> : null;
};

/* ------------------------------------------------------------------ */
/* Tempos-chave da narração (s)                                         */
/* ------------------------------------------------------------------ */

const W = {
	parede: 0.58,
	todas: 3.58,
	pe: 5.12,
	esqueleto: 7.12,
	peso: 8.42,
	laje: 10.02,
	empurra: 11.3,
	vigas: 12.28,
	passam: 13.56,
	pilares: 14.04,
	descem: 15.5,
	fundacao: 16.58,
	sapata: 17.52,
	espalha: 18.38,
	chao: 19.2,
	dentro: 20.1,
	aco: 22.34,
	esmagado: 24.3,
	racha: 25.36,
	esticado: 26.14,
	viga2: 27.32,
	entorta: 27.46,
	estica: 28.92,
	barras: 30.34,
	aco2: 30.8,
	embaixo: 31.88,
	fechar: 34.68,
	separa: 35.62,
	comodos: 36.22,
	vento: 37.24,
	barulho: 37.86,
	naoPredio: 38.46,
	derrubar: 40.18,
	qualquer: 40.62,
	nao: 41.9,
	parede2: 44.26,
	estrutura: 45.2,
	alvenaria: 46.44,
	tira: 48.24,
	tudo: 49.36,
	abaixo: 50.12,
	iguais: 52.5,
	parecem: 52.0,
	quebrar: 54.24,
	parede3: 54.98,
	engenheiro: 55.88,
	comenta: 58.3,
	aqui: 58.9,
};

/* ------------------------------------------------------------------ */
/* Peças de cena                                                        */
/* ------------------------------------------------------------------ */

/** Paredes somem andar por andar, de cima para baixo (plano 2). */
const goneTopDown = (T: number) => (p: PanelSpec) => {
	const start = 3.0 + (3 - p.floor) * 0.34 + p.order * 0.035;
	return sr(T, start, start + 0.42);
};
/** Paredes voltam de baixo para cima (plano 12). */
const backBottomUp = (T: number) => (p: PanelSpec) => {
	const start = 33.05 + p.floor * 0.3 + p.order * 0.03;
	return 1 - sr(T, start, start + 0.35);
};

const BULB_MAT = new THREE.MeshBasicMaterial({color: PALETTE.accent, transparent: true, opacity: 0.18, depthWrite: false});

const FULL_BUILDING_CAM = {position: [7.4, 6.2, 10.6] as V3, target: [0, 3.0, 0] as V3, fov: 50};

const RoofCrowd: React.FC<{T: number}> = ({T}) => (
	<>
		<Person outfit={VIZINHOS[0]} pose={getPose('wave', T)} t={T} position={[-1.2, TOP, 0.4]} rotation={[0, 0.4, 0]} expression="feliz" />
		<Person outfit={VIZINHOS[1]} t={T} position={[-0.2, TOP, 0.9]} rotation={[0, 0.2, 0]} expression="neutro" />
		<Person outfit={VIZINHOS[2]} pose={getPose('crossArms', T)} t={T} position={[0.3, TOP, -0.7]} rotation={[0, 0.5, 0]} expression="deboche" />
		{/* sofá e mesa (peso visível) */}
		<Box p={[-1.6, TOP + 0.18, -0.9]} s={[0.9, 0.36, 0.4]} c={PALETTE.purple} />
		<Box p={[-1.6, TOP + 0.4, -1.08]} s={[0.9, 0.3, 0.1]} c={PALETTE.purple} />
		<Box p={[0.9, TOP + 0.22, 0.7]} s={[0.5, 0.04, 0.5]} c={PALETTE.wood} />
	</>
);

const WEIGHTS: {p: V3; at: number}[] = [
	{p: [1.6, TOP, 0.9], at: 8.42},
	{p: [-0.9, TOP, -0.1], at: 8.7},
	{p: [1.0, TOP, -1.35], at: 8.98},
	{p: [-2.0, TOP, 0.9], at: 9.26},
];

/** Interior do apartamento (planos 13 e 17). Parede-alvo = direita (x = +1.6). */
const Apartment: React.FC = () => (
	<>
		<Room width={3.2} depth={2.6} height={1.5} wallColor="#E9DCC3" floorColor="#C2814A" windows={[{wall: 'back', at: 0.2, y: 0.55, w: 0.8, h: 0.6}]} ceiling={false} />
		<Box p={[1.0, 0.2, -0.95]} s={[0.9, 0.4, 0.45]} c={PALETTE.purple} />
		<Box p={[1.0, 0.46, -1.15]} s={[0.9, 0.3, 0.1]} c={PALETTE.purple} />
		<Plant position={[1.45, 0, 0.5]} s={1.2} />
		{/* quadro na parede-alvo (esquerda) */}
		<Box p={[-1.59, 0.95, -0.2]} s={[0.03, 0.34, 0.46]} c="#2F4F8A" shadow={false} />
	</>
);

/** Rajadas de vento (plano 12c): traços brancos que batem na fachada e somem. */
const Wind: React.FC<{T: number; on: number}> = ({T, on}) => {
	if (on <= 0) return null;
	const mat = makePlainMaterial('#FFFFFF', 0.4);
	return (
		<>
			{Array.from({length: 12}, (_, i) => {
				const ph = ((T * 1.4 + hash1(i) ) % 1 + 1) % 1;
				const z = 5.2 - ph * 3.4;
				const y = 0.6 + hash1(i + 20) * 4.6;
				const x = -1.8 + hash1(i + 40) * 3.6;
				const s = on * Math.sin(Math.PI * ph);
				return (
					<mesh key={i} position={[x, y, z]} scale={[s, s, s]} material={mat}>
						<boxGeometry args={[0.04, 0.04, 0.9]} />
					</mesh>
				);
			})}
		</>
	);
};

/** Ondas de som barradas pela parede (plano 12c). */
const SoundWaves: React.FC<{T: number; on: number}> = ({T, on}) => {
	if (on <= 0) return null;
	return (
		<>
			{[0, 1, 2].map((i) => {
				const ph = ((T * 1.2 + i / 3) % 1 + 1) % 1;
				const r = 0.3 + ph * 1.6;
				return (
					<mesh key={i} position={[1.1, 1.0, 4.4 - ph * 2.6]} scale={on} material={makeToonMaterial('#FFFFFF')}>
						<torusGeometry args={[r * 0.5, 0.035, 6, 32]} />
					</mesh>
				);
			})}
			{/* carro buzinando (bloco) */}
			<Box p={[1.1, 0.35, 5.2]} s={[1.3, 0.5, 0.7]} c={PALETTE.blue} />
			<Box p={[1.1, 0.72, 5.2]} s={[0.8, 0.3, 0.6]} c="#3E5A73" />
		</>
	);
};

/** Divisórias internas + móveis do último andar (vista de cima, plano 12b). */
const FloorPlan: React.FC<{T: number}> = ({T}) => {
	const y = FH * 3;
	const k = sr(T, W.separa - 0.1, W.separa + 0.4);
	const h = (FH - 0.14) * k;
	const m = makeWallMaterial(WALL_C);
	return (
		<group>
			{h > 0.01 && (
				<>
					<mesh position={[0, y + h / 2, 0.15]} material={m} castShadow>
						<boxGeometry args={[4.6, h, 0.1]} />
					</mesh>
					<mesh position={[0.9, y + h / 2, -0.75]} material={m} castShadow>
						<boxGeometry args={[0.1, h, 1.8]} />
					</mesh>
					<mesh position={[-1.1, y + h / 2, 0.85]} material={m} castShadow>
						<boxGeometry args={[0.1, h, 1.3]} />
					</mesh>
				</>
			)}
			{/* cama, sofá, mesa, banheiro */}
			<Box p={[-1.4, y + 0.15, -0.8]} s={[0.9, 0.3, 1.2]} c="#E07A3A" />
			<Box p={[-1.4, y + 0.32, -1.25]} s={[0.8, 0.12, 0.25]} c="#FFFFFF" />
			<Box p={[1.6, y + 0.18, -0.8]} s={[0.6, 0.36, 1.1]} c={PALETTE.purple} />
			<Box p={[0.6, y + 0.3, 0.9]} s={[0.7, 0.05, 0.5]} c={PALETTE.wood} />
			<Box p={[-1.7, y + 0.2, 0.9]} s={[0.4, 0.4, 0.4]} c="#F4F4F4" />
		</group>
	);
};

/* ------------------------------------------------------------------ */
/* Poses                                                                */
/* ------------------------------------------------------------------ */

const BASEP = getPose('stand');
/** Marreta erguida (mão direita acima da cabeça). */
const raise = (k: number): Pose => ({...BASEP, rShoulder: [20 + 140 * k, 10 + 20 * k], rElbow: 20 + 30 * k, lShoulder: [30 + 120 * k, 8], lElbow: 30 + 30 * k, spine: -6 * k, headPitch: -8 * k});
const pointAt: Pose = {...BASEP, rShoulder: [80, 25], rElbow: 0, lShoulder: [55, -5], lElbow: 95};
const hideBehind: Pose = {...BASEP, rShoulder: [-35, 8], rElbow: 40, headTilt: 10, lShoulder: [0, 14]};

/* ------------------------------------------------------------------ */
/* Roteiro de planos                                                    */
/* ------------------------------------------------------------------ */

const PLANS: Plan[] = [
	// 1 — "Não é a parede que segura esse prédio." : prédio pronto
	{
		start: 0,
		end: 2.24,
		cam: {...FULL_BUILDING_CAM, move: 'orbit', amount: 8},
		focus: [0, 2, 0],
		shadowExtent: 9,
		captionY: 0.8,
		Scene: ({T}) => (
			<>
				<Surroundings />
				<Skeleton />
				<Walls />
			</>
		),
		Overlay: ({T, proj}) => {
			const [x, y] = proj([-1.15, 3.2, 1.6]);
			return <Pill T={T} at={W.parede} text="PAREDE?" color={PALETTE.accent} x={x} y={y} />;
		},
	},
	// 2 — "Olha só: dá pra tirar todas… e ele continua de pé." : paredes somem; vaso fica
	{
		start: 2.24,
		end: 6.1,
		cam: {position: [6.6, 5.8, 9.6], target: [0, 3.1, 0], fov: 50, move: 'pushIn', amount: 0.08},
		focus: [0, 2, 0],
		shadowExtent: 9,
		shakes: [{at: 4.5, intensity: 0.025}],
		captionY: 0.8,
		Scene: ({T}) => (
			<>
				<Surroundings />
				<Skeleton />
				<Walls gone={goneTopDown(T)} />
			</>
		),
		Overlay: ({T, proj}) => {
			const [x, y] = proj([0, TOP + 1.0, 0]);
			const [vx, vy] = proj([0.38, FH * 2 + 0.6, 1.86]);
			return (
				<>
					<Pill T={T} at={W.pe} text="CONTINUA DE PÉ" color={GREEN} x={x} y={y} />
					<Pill T={T} at={4.6} until={W.pe - 0.05} text="E O VASO?!" color={BLUE} x={vx} y={vy} size={46} />
				</>
			);
		},
	},
	// 3 — "Quem segura é o esqueleto." : contorno amarelo pulsa
	{
		start: 6.1,
		end: 8.04,
		cam: {position: [8.6, 5.4, 11.4], target: [0, 3.2, 0], fov: 50, move: 'pullOut', amount: 0.14},
		focus: [0, 2, 0],
		shadowExtent: 9,
		captionY: 0.82,
		Scene: ({T}) => (
			<>
				<Surroundings />
				<Skeleton glow={sr(T, 6.3, 6.9) * (0.65 + 0.35 * Math.sin((T - 6.3) * 9))} />
			</>
		),
		Overlay: ({T}) => <Title T={T} at={W.esqueleto} text="O ESQUELETO" y={0.17} />,
	},
	// 4 — "Todo o peso começa lá em cima, na laje." : pesos na cobertura
	{
		start: 8.04,
		end: 10.82,
		cam: {position: [4.2, 11.6, 6.4], target: [0, 6.2, 0], fov: 50, move: 'crane', amount: 0.7},
		focus: [0, TOP, 0],
		shadowExtent: 6,
		captionY: 0.82,
		Scene: ({T}) => (
			<>
				<Surroundings />
				<Skeleton roofHot={sr(T, W.laje - 0.1, W.laje + 0.4) * (0.75 + 0.25 * Math.sin((T - W.laje) * 8))} />
				<RoofCrowd T={T} />
				{WEIGHTS.map((w, i) => (
					<Weight key={i} position={w.p} drop={(T - w.at) / 0.35} />
				))}
			</>
		),
		shakes: WEIGHTS.map((w) => ({at: w.at + 0.35, intensity: 0.02})),
		Overlay: ({T, proj}) => {
			const [x, y] = proj([2.5, TOP + 0.1, 1.75]);
			return <Pill T={T} at={W.laje} text="LAJE" color={BLUE} x={x} y={y} />;
		},
	},
	// 5 — "A laje empurra o peso pras vigas." : setas laje → vigas
	{
		start: 10.82,
		end: 12.96,
		cam: {position: [3.8, 8.6, 5.4], target: [0.4, 5.9, 0.6], fov: 50, move: 'pushIn', amount: 0.08},
		focus: [0, TOP, 0],
		shadowExtent: 6,
		captionY: 0.82,
		Scene: ({T}) => {
			const p = sr(T, W.empurra - 0.1, W.empurra + 0.6);
			const y = TOP + 0.08;
			return (
				<>
					<Surroundings />
					<Skeleton roofHot={0.45} />
					{WEIGHTS.map((w, i) => (
						<Weight key={i} position={w.p} drop={1} />
					))}
					<GrowArrow from={[0.5, y, 0]} to={[0.5, y, 1.3]} p={p} r={0.06} />
					<GrowArrow from={[0.5, y, -0.1]} to={[0.5, y, -1.3]} p={p} r={0.06} />
					<GrowArrow from={[0.7, y, 0.3]} to={[2.1, y, 0.3]} p={p} r={0.06} />
					<GrowArrow from={[-0.3, y, 0.3]} to={[-2.1, y, 0.3]} p={p} r={0.06} />
					{/* carga entrando nas vigas */}
					<Flow from={[1.1, TOP + 0.6, 1.62]} to={[1.1, TOP - 0.4, 1.62]} t={T} on={sr(T, W.vigas - 0.3, W.vigas)} n={3} />
					<Flow from={[2.42, TOP + 0.6, 0.3]} to={[2.42, TOP - 0.4, 0.3]} t={T} on={sr(T, W.vigas - 0.3, W.vigas)} n={3} />
				</>
			);
		},
		Overlay: ({T, proj}) => {
			const [x, y] = proj([1.1, TOP - 0.5, 1.6]);
			return <Pill T={T} at={W.vigas} text="VIGA" color={BLUE} x={x} y={y + 160} tail={false} />;
		},
	},
	// 6 — "As vigas passam pros pilares." : junção viga-pilar
	{
		start: 12.96,
		end: 14.94,
		cam: {position: [4.3, 6.2, 4.6], target: [2.0, 5.3, 1.4], fov: 48, move: 'crane', amount: -1.1},
		focus: [2.2, 5, 1.4],
		shadowExtent: 5,
		captionY: 0.82,
		Scene: ({T}) => {
			const on = sr(T, W.passam - 0.3, W.passam + 0.1);
			const z = 1.4 + 0.18;
			return (
				<>
					<Surroundings />
					<Skeleton roofHot={0.3} />
					<Flow from={[0.3, TOP - 0.3, z]} to={[2.0, TOP - 0.3, z]} t={T} on={on} n={4} speed={1.1} />
					<Flow from={[2.2, TOP - 0.55, z]} to={[2.2, FH * 2, z]} t={T} on={sr(T, W.pilares - 0.3, W.pilares)} n={4} speed={1.2} />
				</>
			);
		},
		Overlay: ({T, proj}) => {
			const [x, y] = proj([2.7, FH * 3 - 0.2, 1.5]);
			return <Pill T={T} at={W.pilares} text="PILAR" color={BLUE} x={x} y={y} />;
		},
	},
	// 7 — "Os pilares descem tudo até a fundação, a sapata, que espalha o peso no chão." : corte do terreno
	{
		start: 14.94,
		end: 19.74,
		cam: {position: [1.3, 2.6, 5.2], target: [0, -0.7, 1.4], fov: 50, move: 'crane', amount: -3.1, ease: (x) => sr(x, 0, 0.72)},
		focus: [0, 0, 1.4],
		shadowExtent: 6,
		captionY: 0.3,
		Scene: ({T}) => {
			const z = 1.4 + 0.15;
			const fan = sr(T, W.espalha - 0.1, W.espalha + 0.6);
			const fy = FOOT_Y - 0.3;
			return (
				<>
					<SoilCut />
					<Skeleton footings frontFootingsOnly roofHot={0.2} />
					<Flow from={[0, FH * 1.6, z]} to={[0, FOOT_Y + 0.05, z]} t={T} on={sr(T, W.descem - 0.3, W.descem)} n={5} speed={1.0} r={0.06} />
					{/* sapata pulsa no "sapata" */}
					{T > W.sapata && T < W.sapata + 0.6 && (
						<mesh position={[0, FOOT_Y - 0.15, 1.4]} scale={1 + 0.06 * Math.sin((T - W.sapata) * 20)} material={makeToonMaterial(YELLOW)}>
							<boxGeometry args={[0.92, 0.31, 0.92]} />
						</mesh>
					)}
					{/* leque de carga espalhando no solo */}
					{[-55, -28, 0, 28, 55].map((a, i) => {
						const r = (a * Math.PI) / 180;
						return <GrowArrow key={i} from={[Math.sin(r) * 0.25, fy, 1.86]} to={[Math.sin(r) * 0.95, fy - Math.cos(r) * 0.6, 1.86]} p={fan} r={0.03} />;
					})}
					{fan > 0 && (
						<mesh position={[0, fy - 0.25, 1.43]} scale={[1.6 * fan, 0.9 * fan, 1]} material={BULB_MAT}>
							<circleGeometry args={[1, 32]} />
						</mesh>
					)}
				</>
			);
		},
		Overlay: ({T, proj}) => {
			const [x, y] = proj([0.75, FOOT_Y + 0.05, 1.86]);
			return (
				<>
					<Pill T={T} at={W.sapata} until={W.espalha} text="SAPATA" color={BLUE} x={x} y={y} />
					<Pill T={T} at={W.espalha} text="ESPALHA O PESO" color={GREEN} x={x - 60} y={y} />
				</>
			);
		},
	},
	// 8 — "E por dentro desse concreto tem um segredo: aço." : raio-X do pilar
	{
		start: 19.74,
		end: 23.16,
		cam: {position: [0.95, 0.95, 3.1], target: [0, 0.8, 1.4], fov: 40, move: 'orbit', amount: 15},
		focus: [0, 0.8, 1.4],
		shadowExtent: 4,
		captionY: 0.8,
		Scene: ({T}) => {
			const cut = 1.7 - sr(T, W.dentro + 0.2, 21.7) * 1.75;
			return (
				<>
					<Surroundings trees={false} />
					<Skeleton xrayPillar={{x: 0, z: 1.4, cut: T < W.dentro + 0.2 ? TOP : cut, steel: T >= W.aco ? YELLOW : undefined}} balcony={false} />
				</>
			);
		},
		Overlay: ({T}) => <Title T={T} at={W.aco} text="AÇO" y={0.2} size={200} />,
	},
	// 9 — "O concreto aguenta ser esmagado, mas racha quando é esticado." : esmagar ✓ / esticar ✗
	{
		start: 23.16,
		end: 27.0,
		cam: {position: [0, 0.9, 4.5], target: [0, 0.4, 0], fov: 42},
		focus: [0, 0.3, 0],
		shadowExtent: 3,
		captionY: 0.78,
		Scene: ({T}) => {
			const press = sr(T, 23.4, W.esmagado + 0.1);
			const plateY = 1.5 - press * (1.5 - 0.32 - 0.05);
			const pull = sr(T, W.esmagado + 0.5, W.racha);
			const split = sr(T, W.racha, W.racha + 0.35) * 0.16;
			const C = 0.32;
			const xr = 0.42;
			return (
				<>
					<Box p={[0, -0.05, 0]} s={[14, 0.1, 10]} c="#D8D4CC" shadow={false} />
					<Box p={[0, 1.6, -3]} s={[14, 3.4, 0.1]} c="#C9D7E6" shadow={false} />
					{/* esquerda: prensa */}
					<Box p={[-xr, C / 2, 0]} s={[C, C * (1 - 0.03 * press), C]} />
					<Box p={[-xr, plateY + 0.05, 0]} s={[0.5, 0.1, 0.5]} c="#3B3F46" />
					<Box p={[-xr, plateY + 0.8, 0]} s={[0.12, 1.4, 0.12]} c="#5A6068" />
					{/* direita: garras puxando */}
					<Box p={[xr - C / 4 - split / 2 - pull * 0.02, C / 2, 0]} s={[C / 2, C, C]} />
					<Box p={[xr + C / 4 + split / 2 + pull * 0.02, C / 2, 0]} s={[C / 2, C, C]} />
					<Box p={[xr - C / 2 - 0.06 - split / 2 - pull * 0.03, C / 2, 0]} s={[0.1, 0.3, 0.3]} c="#3B3F46" />
					<Box p={[xr + C / 2 + 0.06 + split / 2 + pull * 0.03, C / 2, 0]} s={[0.1, 0.3, 0.3]} c="#3B3F46" />
					{T > W.racha - 0.05 && split < 0.02 && <Box p={[xr, C / 2, C / 2 + 0.004]} s={[0.012, C, 0.006]} c="#1A1414" shadow={false} />}
					{pull > 0 && <GrowArrow from={[xr + 0.26, C + 0.08, 0.1]} to={[xr + 0.48, C + 0.08, 0.1]} p={pull} r={0.025} />}
					{pull > 0 && <GrowArrow from={[xr - 0.26, C + 0.08, 0.1]} to={[xr - 0.48, C + 0.08, 0.1]} p={pull} r={0.025} />}
				</>
			);
		},
		Overlay: ({T, proj}) => {
			const [lx, ly] = proj([-0.42, 1.0, 0]);
			const [rx, ry] = proj([0.42, 0.75, 0]);
			return (
				<>
					<Pill T={T} at={W.esmagado} text="ESMAGAR ✓" color={GREEN} x={lx} y={ly} size={54} />
					<Pill T={T} at={W.racha} text="ESTICAR ✗" color={PALETTE.accent} x={rx} y={ry} size={54} />
				</>
			);
		},
	},
	// 10 — "Quando a viga entorta, a parte de baixo estica." : viga deformada
	{
		start: 27.0,
		end: 29.46,
		cam: {position: [1.3, 0.5, 6.6], target: [0, -0.1, 0], fov: 42, move: 'pushIn', amount: 0.06},
		focus: [0, 0, 0],
		shadowExtent: 3,
		captionY: 0.76,
		Scene: ({T}) => {
			const sag = sr(T, W.entorta - 0.1, W.entorta + 0.7) * 0.2;
			return (
				<>
					<Box p={[0, -0.95, 0]} s={[14, 0.1, 10]} c="#D8D4CC" shadow={false} />
					<Box p={[0, 1, -3]} s={[14, 5, 0.1]} c="#C9D7E6" shadow={false} />
					<group scale={0.78}>
						<BendingBeam sag={sag} stress={sr(T, 28.1, 28.7)} cracks={sr(T, W.estica, W.estica + 0.3)} />
						<Weight position={[0, 0.21 - sag, 0]} drop={(T - 27.1) / 0.3} s={1.3} />
						<GrowArrow from={[0.1, -sag - 0.4, 0.2]} to={[0.9, -sag * 0.6 - 0.4, 0.2]} p={sr(T, W.estica - 0.1, W.estica + 0.3)} r={0.035} />
						<GrowArrow from={[-0.1, -sag - 0.4, 0.2]} to={[-0.9, -sag * 0.6 - 0.4, 0.2]} p={sr(T, W.estica - 0.1, W.estica + 0.3)} r={0.035} />
					</group>
				</>
			);
		},
		Overlay: ({T, proj}) => {
			const [x, y] = proj([0, -0.65, 0]);
			const [tx, ty] = proj([0, 0.55, 0]);
			return (
				<>
					<Pill T={T} at={28.1} text="COMPRIME" color={BLUE} x={tx - 230} y={ty} size={46} tail={false} />
					<Pill T={T} at={W.estica} text="ESTICA" color={PALETTE.accent} x={x} y={y + 150} tail={false} />
				</>
			);
		},
	},
	// 11 — "Por isso as barras de aço ficam justamente embaixo." : aço embaixo; viga volta
	{
		start: 29.46,
		end: 32.92,
		cam: {position: [0.8, 0.3, 6.6], target: [0, -0.15, 0], fov: 42, move: 'pushIn', amount: 0.1},
		focus: [0, 0, 0],
		shadowExtent: 3,
		captionY: 0.76,
		Scene: ({T}) => {
			const fix = sr(T, 31.2, W.embaixo + 0.2);
			const sag = 0.2 * (1 - fix) + 0.02 * fix;
			return (
				<>
					<Box p={[0, -0.95, 0]} s={[14, 0.1, 10]} c="#D8D4CC" shadow={false} />
					<Box p={[0, 1, -3]} s={[14, 5, 0.1]} c="#C9D7E6" shadow={false} />
					<group scale={0.78}>
						<BendingBeam sag={sag} stress={1 - fix} xray={T > W.barras ? 1 : 0} bars={T > W.barras ? sr(T, W.aco2, W.aco2 + 0.3) : 0} cracks={1 - fix} />
						<Weight position={[0, 0.21 - sag, 0]} drop={1} s={1.3} />
					</group>
				</>
			);
		},
		Overlay: ({T, proj}) => {
			const [x, y] = proj([0, -0.6, 0]);
			return (
				<>
					<Pill T={T} at={W.embaixo} text="AÇO EMBAIXO" color={GREEN} x={x} y={y + 160} tail={false} />
					<Flash T={T} at={32.72} />
				</>
			);
		},
	},
	// 12a — "Então pra que serve a parede? Pra fechar." : paredes voltam
	{
		start: 32.92,
		end: 35.44,
		cam: {position: [7.8, 4.8, 9.4], target: [0, 2.9, 0], fov: 50, move: 'orbit', amount: 8},
		focus: [0, 2, 0],
		shadowExtent: 9,
		captionY: 0.8,
		Scene: ({T}) => (
			<>
				<Surroundings />
				<Skeleton />
				<Walls gone={backBottomUp(T)} />
			</>
		),
		Overlay: ({T, proj}) => {
			const [x, y] = proj([0, TOP + 0.9, 0]);
			return <Pill T={T} at={W.fechar} text="FECHAR" color={BLUE} x={x} y={y} />;
		},
	},
	// 12b — "Ela separa os cômodos," : vista de cima do último andar
	{
		start: 35.44,
		end: 36.92,
		cam: {position: [0.2, 13.5, 1.3], target: [0, FH * 3, 0], fov: 40, move: 'pushIn', amount: 0.06},
		focus: [0, FH * 3, 0],
		shadowExtent: 5,
		captionY: 0.8,
		Scene: ({T}) => (
			<>
				<Surroundings />
				<Skeleton hideRoof balcony={false} />
				<Walls />
				<FloorPlan T={T} />
			</>
		),
		Overlay: ({T, proj}) => {
			const [x, y] = proj([0, FH * 4 + 0.4, -1.6]);
			return <Pill T={T} at={W.comodos} text="CÔMODOS" color={BLUE} x={x} y={y} tail={false} />;
		},
	},
	// 12c — "segura o vento e o barulho." : vento e som batem na fachada
	{
		start: 36.92,
		end: 38.46,
		cam: {position: [6.4, 2.5, 6.2], target: [0, 2.4, 1.4], fov: 50, move: 'truck', amount: 0.6},
		focus: [0, 2, 1.5],
		shadowExtent: 8,
		captionY: 0.82,
		Scene: ({T}) => (
			<>
				<Surroundings />
				<Skeleton />
				<Walls />
				<Wind T={T} on={sr(T, W.vento - 0.2, W.vento + 0.1) * (1 - sr(T, W.barulho - 0.1, W.barulho + 0.1))} />
				<SoundWaves T={T} on={sr(T, W.barulho - 0.15, W.barulho + 0.1)} />
			</>
		),
		Overlay: ({T, proj}) => {
			const [x, y] = proj([0.2, 5.4, 2.2]);
			return (
				<>
					<Pill T={T} at={W.vento} until={W.barulho - 0.05} text="VENTO" color={BLUE} x={x} y={y} />
					<Pill T={T} at={W.barulho} text="BARULHO" color={BLUE} x={x} y={y} />
				</>
			);
		},
	},
	// 12d — "Não o prédio." : paredes em raio-X, esqueleto acende
	{
		start: 38.46,
		end: 39.54,
		cam: {...FULL_BUILDING_CAM, move: 'pushIn', amount: 0.06},
		focus: [0, 2, 0],
		shadowExtent: 9,
		captionY: 0.8,
		Scene: ({T}) => (
			<>
				<Surroundings />
				<Skeleton glow={sr(T, 38.5, 38.8)} />
				<Walls mat={xrayMat(0.3)} />
			</>
		),
	},
	// 13 — "Então eu posso derrubar qualquer parede? Não." : morador com marreta, congela
	{
		start: 39.54,
		end: 42.56,
		cam: {position: [0.9, 0.85, 2.8], target: [-0.45, 0.62, 0], fov: 46, move: 'pushIn', amount: 0.08},
		focus: [-0.4, 0, 0],
		shadowExtent: 3,
		interior: true,
		freezeAt: W.nao,
		captionY: 0.82,
		Scene: ({T}) => {
			const k = sr(T, W.derrubar - 0.2, W.derrubar + 0.5);
			return (
				<>
					<Apartment />
					<Person outfit={MORADOR} pose={raise(k)} t={T} position={[-0.6, 0, 0.2]} rotation={[0, -0.6, 0]} expression={k > 0.5 ? 'deboche' : 'neutro'} rightHand={<Sledge />} />
				</>
			);
		},
		Overlay: ({T, proj}) => {
			const [x, y] = proj([-0.6, 1.4, 0.2]);
			return (
				<>
					<Pill T={T} at={W.qualquer} until={W.nao - 0.02} text="QUALQUER PAREDE?" color={BLUE} x={x} y={y} size={52} />
					<Title T={T} at={W.nao} text="NÃO" y={0.32} size={300} color={PALETTE.accent} />
				</>
			);
		},
	},
	// 14a — "Em muitas casas e prédios, a parede é a própria estrutura." : prédio de blocos
	{
		start: 42.56,
		end: 45.2,
		cam: {position: [7.6, 4.6, 8.8], target: [0, 2.0, 0], fov: 48, move: 'orbit', amount: 12},
		focus: [0, 1.5, 0],
		shadowExtent: 8,
		captionY: 0.8,
		Scene: ({T}) => (
			<>
				<Surroundings trees={false} />
				<MasonryBuilding loads={sr(T, W.parede2 - 0.2, W.parede2 + 0.2)} t={T} />
			</>
		),
		Overlay: ({T, proj}) => {
			const [x, y] = proj([0, FH * 3 + 1.0, 0]);
			return <Pill T={T} at={W.parede2} text="SEM PILAR" color={BLUE} x={x} y={y} />;
		},
	},
	// 14b — "Se chama alvenaria estrutural." : raio-X dos blocos
	{
		start: 45.2,
		end: 48.24,
		cam: {position: [5.8, 3.2, 6.6], target: [0, 1.9, 0.6], fov: 48, move: 'orbit', amount: 10},
		focus: [0, 1.5, 0],
		shadowExtent: 7,
		captionY: 0.82,
		Scene: ({T}) => (
			<>
				<Surroundings trees={false} />
				<MasonryBuilding xray={1} loads={1} t={T} />
			</>
		),
		Overlay: ({T}) => <Title T={T} at={46.02} text={'ALVENARIA\nESTRUTURAL'} y={0.16} size={130} />,
	},
	// 15 — "Tira uma dessas… e tudo pode vir abaixo." : trincas, shake, rebobina
	{
		start: 48.24,
		end: 50.9,
		cam: {position: [3.6, 1.5, 6.0], target: [1.0, 1.15, 1.6], fov: 48},
		focus: [1, 1, 1.6],
		shadowExtent: 5,
		shakes: [{at: 49.4, intensity: 0.05}],
		captionY: 0.8,
		Scene: ({T}) => {
			const R0 = 50.25;
			const tt = T < R0 ? Math.min(T, 49.95) : 49.95 - (T - R0) * 2.8;
			return (
				<>
					<Surroundings trees={false} />
					<MasonryBuilding removed={sr(tt, 48.5, 48.85)} cracks={sr(tt, 49.0, 49.6)} sag={sr(tt, 49.25, 49.8) * 0.09} />
				</>
			);
		},
		Overlay: ({T, proj}) => {
			const [x, y] = proj([1.15, FH * 2 - 0.1, 1.6]);
			const rw = T > 50.25 ? 1 : 0;
			return (
				<>
					<Pill T={T} at={W.tudo} until={50.2} text="PERIGO" color={PALETTE.accent} x={x} y={y} />
					{rw > 0 && (
						<AbsoluteFill style={{background: 'rgba(40,60,120,0.18)'}}>
							<div style={{position: 'absolute', left: 70, top: 200, fontSize: 150, color: '#fff', fontFamily: `'${CAPTION_FONT}', sans-serif`, WebkitTextStroke: '14px #000', paintOrder: 'stroke fill'}}>⏪</div>
						</AbsoluteFill>
					)}
				</>
			);
		},
	},
	// 16 — "Por fora, as duas parecem iguais." : dois prédios idênticos
	{
		start: 50.9,
		end: 53.2,
		cam: {position: [0, 3.0, 15.5], target: [0, 2.4, 0], fov: 42, move: 'pushIn', amount: 0.05},
		focus: [0, 2, 0],
		shadowExtent: 9,
		captionY: 0.8,
		Scene: () => (
			<>
				<Surroundings trees={false} />
				{[-2.1, 2.1].map((x) => (
					<group key={x} position={[x, 0, 0]} scale={0.66}>
						<Skeleton />
						<Walls />
					</group>
				))}
			</>
		),
		Overlay: ({T, proj}) => {
			const [lx, ly] = proj([-2.1, TOP * 0.66 + 0.9, 0]);
			const [rx, ry] = proj([2.1, TOP * 0.66 + 0.9, 0]);
			const [, cy] = proj([0, 2.2, 0]);
			return (
				<>
					<Pill T={T} at={51.2} text="?" color={BLUE} x={lx} y={ly} size={80} />
					<Pill T={T} at={51.45} text="?" color={BLUE} x={rx} y={ry} size={80} />
					<Title T={T} at={W.iguais} text="=" y={cy / 1920} size={260} color="#FFFFFF" />
				</>
			);
		},
	},
	// 17 — "Por isso, antes de quebrar qualquer parede, chama um engenheiro." : engenheira
	{
		start: 53.2,
		end: 56.96,
		cam: {position: [0.4, 0.9, 3.7], target: [0.05, 0.55, 0], fov: 50, move: 'pushIn', amount: 0.05},
		focus: [0, 0, 0],
		shadowExtent: 3,
		interior: true,
		captionY: 0.82,
		Scene: ({t, T}) => {
			const walkK = sr(T, 53.3, 54.4);
			const walking = T < 54.4;
			return (
				<>
					<Apartment />
					{/* marreta largada no chão */}
					<group position={[0.75, 0.03, 0.95]} rotation={[0, 0.5, Math.PI / 2]}>
						<Sledge />
					</group>
					<Person outfit={MORADOR} pose={hideBehind} t={T} position={[0.5, 0, 0.45]} rotation={[0, -0.45, 0]} expression="susto" />
					<Person
						outfit={ENGENHEIRA}
						pose={walking ? getPose('walk', t) : T > W.parede3 - 0.2 ? pointAt : getPose('stand', T)}
						t={T}
						position={[1.5 - walkK * 1.9, 0, -0.1]}
						rotation={[0, walking ? -1.45 : -0.75, 0]}
						expression="feliz"
						leftHand={<Clipboard />}
					/>
				</>
			);
		},
		Overlay: ({T, proj}) => {
			const [x, y] = proj([-0.4, 1.45, -0.1]);
			return <Pill T={T} at={W.engenheiro} text="CHAMA UM ENGENHEIRO" color={GREEN} x={x} y={y} size={50} />;
		},
	},
	// 18 — "Você já reformou alguma casa? Comenta aqui!" : volta ao plano 1 (loop)
	{
		start: 56.96,
		end: PAREDE_NARRATION.seconds + 0.01,
		cam: {...FULL_BUILDING_CAM, move: 'orbit', amount: 8},
		focus: [0, 2, 0],
		shadowExtent: 9,
		captionY: 0.8,
		Scene: ({T}) => (
			<>
				<Surroundings />
				<Skeleton />
				<Walls />
				<Person outfit={VIZINHOS[0]} pose={getPose('wave', T)} t={T} position={[-0.25, FH * 2, 1.95]} expression="feliz" />
			</>
		),
		Overlay: ({T}) => (
			<>
				<Pill T={T} at={W.comenta} text="💬 COMENTA AQUI" color="#FFFFFF" x={470} y={560} size={70} />
				<Pill T={T} at={W.aqui + 0.2} text="+ SEGUIR" color={PALETTE.accent} x={470} y={1340} size={64} tail={false} />
			</>
		),
	},
];

/* ------------------------------------------------------------------ */
/* Composição                                                           */
/* ------------------------------------------------------------------ */

const makeProj = (shots: Shot[], frame: number, width: number, height: number): Proj => {
	const st = cameraAt(shots, frame);
	const cam = new THREE.PerspectiveCamera(st.fov, width / height, 0.05, 2000);
	cam.position.copy(st.position);
	cam.lookAt(st.target);
	cam.updateMatrixWorld();
	cam.updateProjectionMatrix();
	return (p) => {
		const v = new THREE.Vector3(...p).project(cam);
		return [((v.x + 1) / 2) * width, ((1 - v.y) / 2) * height];
	};
};

const PlanView: React.FC<{plan: Plan}> = ({plan}) => {
	const frame = useCurrentFrame();
	const {fps, width, height} = useVideoConfig();
	const freezeF = plan.freezeAt !== undefined ? Math.round((plan.freezeAt - plan.start) * fps) : Infinity;
	const f = Math.min(frame, freezeF);
	const t = f / fps;
	const T = plan.start + t;
	const Treal = plan.start + frame / fps;
	const dur = Math.round((plan.end - plan.start) * fps);
	const shots: Shot[] = [{from: 0, durationInFrames: Math.min(dur, freezeF === Infinity ? dur : dur), ...plan.cam} as Shot];
	const shakes: Shake[] = (plan.shakes ?? []).map((s, i) => ({frame: Math.round((s.at - plan.start) * fps), duration: 8, intensity: s.intensity ?? 0.03, seed: i + 3}));
	const frozen = frame >= freezeF;
	const proj = makeProj(shots, f, width, height);
	return (
		<AbsoluteFill style={{backgroundColor: PALETTE.skyHorizon}}>
			<AbsoluteFill style={{filter: frozen ? 'saturate(0.35) brightness(0.85)' : undefined}}>
				<ThreeCanvas width={width} height={height} shadows={{enabled: true, type: THREE.PCFShadowMap}} dpr={1} gl={{antialias: false}}>
					<FrameClamp frame={f}>
						<CameraRig shots={shots} shakes={shakes} />
					</FrameClamp>
					<Lighting preset="dia" focus={plan.focus ?? [0, 0, 0]} shadowExtent={plan.shadowExtent ?? 8} interior={plan.interior} />
					<plan.Scene t={t} T={T} />
				</ThreeCanvas>
			</AbsoluteFill>
			{plan.Overlay && <plan.Overlay t={t} T={Treal} proj={proj} />}
		</AbsoluteFill>
	);
};

/** Congela a câmera (CameraRig lê useCurrentFrame): re-sequencia o frame por um <Sequence> negativo. */
const FrameClamp: React.FC<{frame: number; children: React.ReactNode}> = ({frame, children}) => {
	const real = useCurrentFrame();
	const diff = real - frame;
	if (diff <= 0) return <>{children}</>;
	return (
		<Sequence from={diff} layout="none">
			{children}
		</Sequence>
	);
};

export const ParedeVideo: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const T = frame / fps;
	const [words, setWords] = useState<Word[] | null>(null);
	const [handle] = useState(() => delayRender('timestamps'));
	useEffect(() => {
		fetch(staticFile(PAREDE_NARRATION.timestamps))
			.then((r) => r.json())
			.then((j) => setWords(parseTimestamps(j)))
			.finally(() => continueRender(handle));
	}, [handle]);
	const plan = PLANS.find((p) => T >= p.start && T < p.end) ?? PLANS[PLANS.length - 1];
	if (!words) return null;
	const hideCaption = T >= W.nao - 0.02 && T < 42.56;
	return (
		<AbsoluteFill style={{backgroundColor: '#000'}}>
			{PLANS.map((p, i) => {
				const from = Math.round(p.start * fps);
				const to = Math.round(p.end * fps);
				return (
					<Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} name={`Plano ${i + 1}`}>
						<PlanView plan={p} />
					</Sequence>
				);
			})}
			{!hideCaption && <Captions words={words} captionY={plan.captionY} highlight={HIGHLIGHT} />}
			<Audio src={staticFile(PAREDE_NARRATION.audio)} />
		</AbsoluteFill>
	);
};

const HIGHLIGHT = ['parede', 'esqueleto', 'peso', 'laje', 'vigas', 'pilares', 'sapata', 'aço', 'esmagado', 'esticado', 'estica', 'embaixo', 'fechar', 'vento', 'barulho', 'alvenaria', 'estrutural', 'iguais', 'engenheiro', 'comenta'];

export const PAREDE_PLANS = PLANS;
export {BEAM_LEN};
