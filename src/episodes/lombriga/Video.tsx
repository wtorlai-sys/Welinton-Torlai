// Episódio "Lombriga — o ovo e a água sanitária" (skill facebook-viral-02, estrutura B).
// 70,7 s cronometrados pela narração (ElevenLabs, voz Jonas). Cada plano = <Sequence> com set + luz +
// câmera; título/pílula/ícones/legenda/áudio são camadas globais. Tudo dirigido por frame.
import React, {createContext, useContext, useEffect, useState} from 'react';
import {AbsoluteFill, Audio, Sequence, continueRender, delayRender, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import * as THREE from 'three';
import {Lighting, LightingPreset} from '../../components/Lighting';
import {CameraRig, Shake, Shot} from '../../components/CameraRig';
import {Captions} from '../../components/Captions';
import {InkContext, Tree} from '../../components/scenery';
import {parseTimestamps, Word} from '../../lib/timestamps';
import {PALETTE} from '../../style/constants';
import {clamp, sr} from '../../style/easing';
import {hash1} from '../../style/random';
import {makePlainMaterial} from '../../style/materials';
import {Street2} from '../dormir/sets';
import {LOOKS, LPKitchen, mixPose, Person3D, POSES3} from './lowpoly';
import {BleachBottle, Bacteria, BoilingWater, ChlorineDrops, Egg, EggCut, Faucet, Finger, Flame, FocusRing, Hair, LeafSurface, LooseLeaf, Magnifier, SoakBowl, SoilBlock} from './props';
import {DataPill, Flash, IconCue, TopLabel, TopText, VerdictIcon} from './overlays';

export const LOMBRIGA = {audio: 'audio/lombriga-ovo.mp3', timestamps: 'timestamps/lombriga-ovo.json', seconds: 70.7};
export const LOMBRIGA_FPS = 30;
export const LOMBRIGA_FRAMES = Math.ceil(LOMBRIGA.seconds * LOMBRIGA_FPS);

/** Palavras-chave em amarelo na legenda (ref. 06 da skill). */
const HIGHLIGHT = ['alface', 'sanitária', 'ovo', 'lombriga', 'vivo', 'explicação', 'cabelo', 'camadas', 'gordura', 'capa', 'passa', 'rugosa', 'grudenta', 'folha', 'produto', 'mão', 'corrente', 'lados', 'molho', 'bactérias', 'estranho', 'semanas', 'terra', 'sombra', 'anos', 'calor', 'fervendo', 'cozida', 'matam', 'criança', 'cuidado', 'unha', 'boca', 'curta', 'salada', 'serviço', 'comenta'];

/* ------------------------------------------------------------------ */
/* Fala e piscada                                                      */
/* ------------------------------------------------------------------ */

const WordsCtx = createContext<Word[]>([]);
const useTalk = () => {
	const words = useContext(WordsCtx);
	return (T: number, from: number, to: number) => {
		if (T < from || T > to) return 0;
		const w = words.find((x) => T >= x.start && T <= x.end + 0.04);
		return w ? 0.35 + 0.65 * Math.abs(Math.sin((T - w.start) * 17)) : 0;
	};
};
const blinkAt = (T: number, seed: number) => {
	const period = 2.8 + hash1(seed) * 1.6;
	const ph = (T + hash1(seed + 7) * period) % period;
	return ph < 0.1 ? 1 - Math.abs(ph - 0.05) / 0.05 : 0;
};

type SceneProps = {t: number; T: number};
type Plan = {
	start: number;
	end: number;
	light: LightingPreset;
	sun?: {az: number; el: number};
	interior?: boolean;
	bloom?: boolean;
	focus?: [number, number, number];
	shadowExtent?: number;
	cam: Omit<Shot, 'from' | 'durationInFrames'>;
	shakes?: {at: number; intensity?: number}[];
	captionY: number;
	labels?: TopText[];
	icons?: IconCue[];
	Scene: React.FC<SceneProps>;
};

/* ------------------------------------------------------------------ */
/* Sets do episódio                                                    */
/* ------------------------------------------------------------------ */

const KIT_SUN = {az: 200, el: 40};
const TABLE_Y = 0.468;
const BOWL: [number, number, number] = [0.0, TABLE_Y, 0.14];
const SINK_X = -0.62;
const COUNTER_Y = 0.54;

/** Cozinha com tigela de molho, frasco de água sanitária e pia com torneira. */
const KitchenSet: React.FC<{t: number; bacteria?: number; faucet?: number; bowl?: boolean}> = ({t, bacteria = -1, faucet = 0, bowl = true}) => (
	<>
		<LPKitchen />
		{bowl && (
			<>
				<SoakBowl position={BOWL} t={t} bubbles={1} />
				<BleachBottle position={[0.2, TABLE_Y, 0.02]} rotation={[0, -0.4, 0]} />
				{bacteria >= 0 && <Bacteria kill={bacteria} area={0.11} count={16} y={0.1} seed={3} />}
			</>
		)}
		{/* cuba da pia + torneira */}
		<mesh position={[SINK_X, COUNTER_Y + 0.004, -0.98]} material={makePlainMaterial('#8E959C', 0.25, 0.7)}>
			<boxGeometry args={[0.36, 0.012, 0.28]} />
		</mesh>
		<Faucet position={[SINK_X, COUNTER_Y, -1.02]} on={faucet} t={t} streamLen={0.22} />
	</>
);

/** Bancada "macro": superfície de folha gigante. */
const MacroLeaf: React.FC<{wet?: number}> = ({wet = 0}) => <LeafSurface w={12} d={12} wet={wet} />;

/** Ovos espalhados na folha que o dedo varre. */
const SweptEggs: React.FC<{t: number}> = ({t}) => {
	const eggs = [
		[-0.5, 0.25, 0],
		[0.05, -0.15, 1],
		[0.45, 0.3, 2],
		[-0.15, 0.55, 3],
	];
	// o dedo passa da direita (x=1.8) para a esquerda entre t=1.6 e 3.4
	const fx = 1.8 - 3.6 * sr(t, 1.6, 3.4);
	return (
		<>
			{eggs.map(([x, z, i]) => {
				const push = Math.max(0, x + 0.25 - fx);
				const nx = x - push * 1.4;
				return <Egg key={i} r={0.12} position={[nx, 0.1, z]} rotation={[0, i * 0.9, push * 6]} />;
			})}
			<Finger r={0.2} position={[fx + 0.95, 0.22, 0.2]} rotation={[0, 0.25, 0.08]} />
		</>
	);
};

const MACRO_SUN = {az: 150, el: 50};
const SOIL_SUN = {az: 35, el: 40};

/* ------------------------------------------------------------------ */
/* Roteiro de planos (tempos = narração real)                          */
/* ------------------------------------------------------------------ */

const PLANS: Plan[] = [
	// 1 — "Você deixa a alface de molho na água sanitária, mas o ovo da lombriga pode sair dali vivo"
	{
		start: 0,
		end: 5.4,
		light: 'dia',
		sun: KIT_SUN,
		interior: true,
		focus: [0, 0.4, 0.1],
		shadowExtent: 2,
		cam: {position: [0.1, 0.86, 1.12], target: [0.05, 0.52, 0.12], fov: 44, move: 'pushIn', amount: 0.12},
		captionY: 0.78,
		labels: [{title: 'Sobrevive à água sanitária?', pill: 'O ovo da lombriga', color: 'fato', at: 0}],
		Scene: ({t}) => (
			<>
				<KitchenSet t={t} />
				<Magnifier r={0.085} position={[-0.03, 0.62, 0.36]} rotation={[-0.32, 0.05, 0]}>
					<Egg r={0.042} position={[0, 0, 0.02]} rotation={[0.5, 0.3, 0.2 + Math.sin(t * 1.5) * 0.05]} ink />
				</Magnifier>
			</>
		),
	},
	// 2 — "e isso tem explicação."
	{
		start: 5.4,
		end: 7.4,
		light: 'dia',
		sun: KIT_SUN,
		interior: true,
		focus: [0, 0.4, 0.1],
		shadowExtent: 2,
		cam: {position: [-0.02, 0.7, 0.62], target: [-0.03, 0.6, 0.36], fov: 40, move: 'pushIn', amount: 0.12},
		captionY: 0.76,
		labels: [{title: 'Tem explicação', color: 'fato', at: 5.45}],
		Scene: ({t}) => (
			<>
				<KitchenSet t={t + 5.4} />
				<Magnifier r={0.085} position={[-0.03, 0.62, 0.36]} rotation={[-0.32, 0.05, 0]}>
					<Egg r={0.042} position={[0, 0, 0.02]} rotation={[0.5, 0.3, 0.2]} ink />
				</Magnifier>
			</>
		),
	},
	// 3a — "Esse ovo é menor que a espessura de um fio de cabelo,"
	{
		start: 7.4,
		end: 10.7,
		light: 'dia',
		sun: MACRO_SUN,
		focus: [0, 0, 0],
		shadowExtent: 2.5,
		cam: {position: [0.15, 1.55, 1.65], target: [0, 0.1, 0], fov: 42, move: 'pushIn', amount: 0.08},
		captionY: 0.78,
		labels: [{title: 'Menor que um fio de cabelo', color: 'fato', at: 8.3}],
		Scene: () => (
			<>
				<MacroLeaf />
				<Hair len={7} r={0.17} position={[0, 0.17, -0.45]} rotation={[0, 0.12, 0]} />
				<Egg r={0.13} position={[0.05, 0.11, 0.35]} rotation={[0, 0.4, 0.1]} />
			</>
		),
	},
	// 3b — "e tem uma casca de várias camadas."
	{
		start: 10.7,
		end: 13.1,
		light: 'dia',
		sun: MACRO_SUN,
		focus: [0, 0, 0],
		shadowExtent: 2,
		cam: {position: [0.0, 0.75, 1.55], target: [0, 0.3, 0], fov: 40, move: 'pushIn', amount: 0.1},
		captionY: 0.8,
		labels: [{title: 'Várias camadas', color: 'fato', at: 11.6}],
		Scene: ({T}) => (
			<>
				<MacroLeaf />
				<EggCut r={0.42} position={[0, 0.33, 0]} open={sr(T, 11.2, 12.3)} />
			</>
		),
	},
	// 4 — "Por dentro, uma camada de gordura funciona como uma capa, e a água sanitária quase não passa."
	{
		start: 13.1,
		end: 18.8,
		light: 'dia',
		sun: MACRO_SUN,
		focus: [0, 0, 0],
		shadowExtent: 2,
		cam: {position: [0.05, 0.85, 1.7], target: [0, 0.38, 0], fov: 40, move: 'pullOut', amount: 0.06},
		captionY: 0.8,
		labels: [
			{title: 'Capa de gordura', color: 'fato', at: 14.5},
			{title: 'O cloro quase não passa', color: 'alerta', at: 17.0},
		],
		icons: [{kind: 'cross', at: 18.15, x: 0.78, y: 0.4}],
		Scene: ({T}) => (
			<>
				<MacroLeaf />
				<EggCut r={0.42} position={[0, 0.33, 0]} open={1} glowFat={sr(T, 14.4, 15.2)} />
				<group position={[0, 0.33, 0]}>
					<ChlorineDrops t={T - 16.6} r={0.42} />
				</group>
			</>
		),
	},
	// 5 — "Por fora, a casca é rugosa e grudenta, e prende o ovo na folha."
	{
		start: 18.8,
		end: 23.35,
		light: 'dia',
		sun: MACRO_SUN,
		focus: [0, 0, 0],
		shadowExtent: 2,
		cam: {position: [0.75, 0.7, 1.75], target: [0, 0.2, 0], fov: 40, move: 'orbit', amount: -12},
		captionY: 0.8,
		labels: [{title: 'Rugosa e grudenta', pill: 'Gruda na folha', color: 'alerta', at: 19.9}],
		Scene: ({T}) => (
			<>
				<MacroLeaf wet={0.4} />
				{/* o ovo "assenta" e achata um pouco na folha ao grudar */}
				<Egg r={0.34} position={[0, 0.24 - 0.03 * sr(T, 21.8, 22.6), 0]} rotation={[0, 0.6, 0.08]} scale={[1, 1 - 0.08 * sr(T, 21.8, 22.6), 1]} />
			</>
		),
	},
	// 6 — "Por isso, quem tira o ovo não é o produto. É a sua mão."
	{
		start: 23.35,
		end: 27.2,
		light: 'dia',
		sun: MACRO_SUN,
		focus: [0, 0, 0],
		shadowExtent: 2.5,
		cam: {position: [0.1, 1.5, 1.75], target: [0, 0.1, 0.1], fov: 42},
		captionY: 0.82,
		labels: [{title: 'Quem tira é a mão', color: 'solucao', at: 25.4}],
		icons: [{kind: 'check', at: 26.6, x: 0.5, y: 0.3}],
		Scene: ({t}) => (
			<>
				<MacroLeaf wet={0.6} />
				<SweptEggs t={t} />
			</>
		),
	},
	// 7 — "Lave folha por folha, em água corrente, esfregando os dois lados."
	{
		start: 27.2,
		end: 31.65,
		light: 'dia',
		sun: KIT_SUN,
		interior: true,
		focus: [SINK_X, 0.4, -0.8],
		shadowExtent: 2,
		cam: {position: [-1.15, 0.95, 0.85], target: [SINK_X + 0.2, 0.62, -0.8], fov: 44, move: 'pushIn', amount: 0.08},
		captionY: 0.82,
		labels: [{title: 'Folha por folha', pill: 'Água corrente, os dois lados', color: 'solucao', at: 27.5}],
		Scene: ({t, T}) => {
			const flip = Math.sin(T * 4) * 1.2;
			return (
				<>
					<KitchenSet t={T} faucet={1} />
					<Person3D look={LOOKS.mae} pose={{...POSES3.wash, sL: [25 + Math.sin(T * 8) * 6, 6], sR: [25 - Math.sin(T * 8) * 6, -2]}} position={[SINK_X + 0.24, 0, -0.66]} rotation={[0, -1.7, 0]} scale={0.6} blink={blinkAt(T, 5)} />
					<LooseLeaf position={[SINK_X + 0.04, COUNTER_Y + 0.08, -0.92]} rotation={[flip, 0.3, 0.2]} />
				</>
			);
		},
	},
	// 8 — "Só depois deixe de molho, que é pras bactérias."
	{
		start: 31.65,
		end: 34.75,
		light: 'dia',
		sun: KIT_SUN,
		interior: true,
		focus: [0, 0.4, 0.1],
		shadowExtent: 2,
		cam: {position: [0.08, 0.86, 0.98], target: [0.0, 0.54, 0.14], fov: 40, move: 'pushIn', amount: 0.1},
		captionY: 0.78,
		labels: [{title: 'Molho = bactérias', pill: 'Só depois de lavar', color: 'agua', at: 32.0}],
		icons: [{kind: 'check', at: 33.9, x: 0.72, y: 0.36}],
		Scene: ({T}) => (
			<>
				<KitchenSet t={T} bowl />
				<group position={BOWL}>
					<Bacteria kill={sr(T, 32.6, 34.2)} area={0.12} count={14} y={0.23} seed={3} />
				</group>
			</>
		),
	},
	// 9 — "Agora, o mais estranho."
	{
		start: 34.75,
		end: 36.85,
		light: 'dia',
		sun: SOIL_SUN,
		focus: [0, 0, 0],
		shadowExtent: 2,
		cam: {position: [0.0, 0.55, 1.35], target: [0, 0.12, 0], fov: 42, move: 'pushIn', amount: 0.18},
		captionY: 0.8,
		labels: [{title: 'O mais estranho', color: 'fato', at: 34.8}],
		Scene: () => (
			<>
				<SoilBlock w={8} h={2} d={6} position={[0, 0, -1]} />
				<Egg r={0.16} position={[0, 0.17, 0.4]} rotation={[0.2, 0.5, 0]} />
			</>
		),
	},
	// 10 — "Esse ovo não fica pronto na hora. Ele precisa passar semanas na terra."
	{
		start: 36.85,
		end: 41.7,
		light: 'dia',
		sun: SOIL_SUN,
		focus: [0, -0.8, 1],
		shadowExtent: 3,
		cam: {position: [0, -0.55, 3.4], target: [0, -0.75, 1.0], fov: 42, move: 'pushIn', amount: 0.08},
		captionY: 0.82,
		labels: [{title: 'Semanas na terra', color: 'fato', at: 39.9}],
		Scene: ({T}) => (
			<>
				<SoilBlock w={8} h={2.4} d={2} position={[0, 0, 0]} moist={0.5} />
				<EggCut r={0.42} position={[0, -0.85, 1.02]} open={1} larva={sr(T, 39.6, 41.5)} />
			</>
		),
	},
	// 11 — "E depois, na terra úmida e na sombra, pode continuar vivo por anos."
	{
		start: 41.7,
		end: 46.2,
		light: 'dia',
		sun: SOIL_SUN,
		focus: [0, -0.5, 1],
		shadowExtent: 4,
		cam: {position: [0.4, 0.35, 4.6], target: [0, -0.55, 0.9], fov: 46, move: 'pullOut', amount: 0.1},
		captionY: 0.84,
		labels: [{title: 'Vivo por anos', pill: 'Terra úmida e na sombra', color: 'alerta', at: 44.6}],
		Scene: () => (
			<>
				<SoilBlock w={10} h={2.4} d={2} position={[0, 0, 0]} moist={1} />
				<EggCut r={0.42} position={[0, -0.85, 1.02]} open={1} larva={1} />
				<Tree position={[-1.6, 0, -0.4]} height={3.2} seed={4} />
			</>
		),
	},
	// 12 — "Mas ele tem um ponto fraco: calor."
	{
		start: 46.2,
		end: 49.05,
		light: 'dia',
		sun: SOIL_SUN,
		bloom: true,
		focus: [0, 0, 0],
		shadowExtent: 2,
		cam: {position: [0.0, 0.5, 1.4], target: [0, 0.2, 0], fov: 42, move: 'pushIn', amount: 0.1},
		captionY: 0.8,
		labels: [{title: 'Ponto fraco: calor', color: 'solucao', at: 47.4}],
		Scene: ({T}) => (
			<>
				<SoilBlock w={8} h={2} d={6} position={[0, 0, -1]} />
				<Egg r={0.16} position={[-0.12, 0.17, 0.4]} rotation={[0.2, 0.5, 0]} />
				<Flame position={[0.3, 0.05, 0.45]} s={sr(T, 48.2, 48.5) * 0.9 * (1 + 0.06 * Math.sin(T * 20))} />
			</>
		),
	},
	// 13 — "Água fervendo e comida bem cozida matam o ovo."
	{
		start: 49.05,
		end: 52.7,
		light: 'dia',
		sun: MACRO_SUN,
		focus: [0, 0, 0],
		shadowExtent: 3,
		cam: {position: [0, 2.3, 2.1], target: [0, 0, 0], fov: 42, move: 'pushIn', amount: 0.1},
		captionY: 0.82,
		labels: [{title: 'Fervura e cozimento', pill: 'Matam o ovo', color: 'solucao', at: 49.4}],
		icons: [{kind: 'cross', at: 51.5, x: 0.66, y: 0.42}],
		Scene: ({t, T}) => {
			const die = sr(T, 50.6, 52.3);
			return (
				<>
					<BoilingWater t={t} w={2.4} />
					{[
						[-0.35, 0.1],
						[0.3, -0.2],
						[0.1, 0.35],
					].map(([x, z], i) => (
						<Egg key={i} r={0.2 * (1 - 0.25 * die)} dim={die} position={[x + Math.sin(t * 3 + i) * 0.04, 0.06 + Math.sin(t * 5 + i * 2) * 0.03, z]} rotation={[t * 0.8 + i, i, 0.3]} />
					))}
				</>
			);
		},
	},
	// 14 — "Se tem criança brincando na terra, cuidado."
	{
		start: 52.7,
		end: 55.0,
		light: 'dia',
		focus: [0.4, 0, 1.6],
		shadowExtent: 4,
		cam: {position: [0.55, 0.75, 3.6], target: [0.4, 0.35, 1.6], fov: 50, move: 'pushIn', amount: 0.06},
		captionY: 0.8,
		labels: [{title: 'Cuidado', pill: 'Criança brincando na terra', color: 'alerta', at: 54.75}],
		icons: [{kind: 'warn', at: 54.8, x: 0.5, y: 0.52}],
		Scene: ({t, T}) => (
			<>
				<Street2 />
				{/* canteiro de terra */}
				<mesh position={[0.4, 0.012, 1.7]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
					<circleGeometry args={[0.55, 40]} />
					<meshStandardMaterial color="#7A5232" roughness={1} />
				</mesh>
				<Person3D look={LOOKS.nina} pose={{...POSES3.sit, sR: [60 + Math.sin(t * 6) * 12, 10], sL: [55 - Math.sin(t * 6) * 10, 14]}} position={[0.4, 0, 1.6]} rotation={[0, 0.2, 0]} scale={0.6} blink={blinkAt(T, 4)} />
			</>
		),
	},
	// 15 — "O ovo gruda embaixo da unha e vai direto pra boca."
	{
		start: 55.0,
		end: 58.8,
		light: 'dia',
		focus: [0.4, 0, 1.6],
		shadowExtent: 3,
		cam: {position: [0.48, 0.34, 2.5], target: [0.46, 0.26, 1.7], fov: 42, move: 'pushIn', amount: 0.08},
		captionY: 0.82,
		labels: [{title: 'Embaixo da unha', pill: 'E direto pra boca', color: 'alerta', at: 56.4}],
		Scene: ({T}) => {
			const up = sr(T, 57.1, 57.9);
			return (
				<>
					<Street2 />
					<mesh position={[0.4, 0.012, 1.7]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
						<circleGeometry args={[0.55, 40]} />
						<meshStandardMaterial color="#7A5232" roughness={1} />
					</mesh>
					<Person3D
						look={LOOKS.nina}
						pose={mixPose(POSES3.sit, POSES3.handToMouth, up)}
						position={[0.4, 0, 1.6]}
						rotation={[0, 0.2, 0]}
						scale={0.6}
						blink={blinkAt(T, 4)}
						hold={
							<group position={[0, 0, 0.03]}>
								<Egg r={0.022} ink={false} />
								<FocusRing r={0.055} s={sr(T, 55.9, 56.2)} />
							</group>
						}
					/>
				</>
			);
		},
	},
	// 16a — "Então: mão lavada,"
	{
		start: 58.8,
		end: 60.5,
		light: 'dia',
		sun: KIT_SUN,
		interior: true,
		focus: [SINK_X, 0.4, -0.8],
		shadowExtent: 2,
		cam: {position: [-1.1, 0.85, 0.75], target: [SINK_X + 0.2, 0.55, -0.8], fov: 44, move: 'pushIn', amount: 0.06},
		captionY: 0.82,
		labels: [{title: 'Mão lavada', color: 'solucao', at: 59.6}],
		icons: [{kind: 'check', at: 59.7, x: 0.72, y: 0.3}],
		Scene: ({T}) => (
			<>
				<KitchenSet t={T} faucet={1} />
				<mesh position={[SINK_X + 0.22, 0.075, -0.68]} material={makePlainMaterial('#B9875A', 0.6)} castShadow receiveShadow>
					<boxGeometry args={[0.2, 0.15, 0.16]} />
				</mesh>
				<Person3D look={LOOKS.nina} pose={{...POSES3.hands, sL: [30, 4 + Math.sin(T * 10) * 6], sR: [30, 4 - Math.sin(T * 10 + 1) * 6]}} position={[SINK_X + 0.22, 0.15, -0.68]} rotation={[0, -1.7, 0]} scale={0.6} blink={blinkAt(T, 4)} />
			</>
		),
	},
	// 16b — "unha curta,"
	{
		start: 60.5,
		end: 61.7,
		light: 'dia',
		sun: KIT_SUN,
		interior: true,
		focus: [0, 0.4, 0.3],
		shadowExtent: 2,
		cam: {position: [0.05, 0.5, 1.8], target: [0.0, 0.42, 0.5], fov: 42},
		captionY: 0.82,
		labels: [{title: 'Unha curta', color: 'solucao', at: 60.7}],
		icons: [{kind: 'check', at: 60.85, x: 0.72, y: 0.3}],
		Scene: ({T}) => (
			<>
				<KitchenSet t={T} />
				<Person3D look={LOOKS.nina} pose={POSES3.armsUp} position={[0.0, 0, 0.55]} scale={0.6} blink={blinkAt(T, 4)} />
			</>
		),
	},
	// 16c — "e salada lavada folha por folha."
	{
		start: 61.7,
		end: 64.0,
		light: 'dia',
		sun: KIT_SUN,
		interior: true,
		focus: [SINK_X, 0.4, -0.8],
		shadowExtent: 2,
		cam: {position: [-1.15, 0.95, 0.85], target: [SINK_X + 0.2, 0.62, -0.8], fov: 44, move: 'pushIn', amount: 0.06},
		captionY: 0.82,
		labels: [{title: 'Folha por folha', color: 'solucao', at: 61.85}],
		icons: [{kind: 'check', at: 63.2, x: 0.72, y: 0.3}],
		Scene: ({T}) => (
			<>
				<KitchenSet t={T} faucet={1} />
				<Person3D look={LOOKS.mae} pose={{...POSES3.wash, sL: [25 + Math.sin(T * 8) * 6, 6], sR: [25 - Math.sin(T * 8) * 6, -2]}} position={[SINK_X + 0.24, 0, -0.66]} rotation={[0, -1.7, 0]} scale={0.6} blink={blinkAt(T, 5)} />
				<LooseLeaf position={[SINK_X + 0.04, COUNTER_Y + 0.08, -0.92]} rotation={[Math.sin(T * 4) * 1.2, 0.3, 0.2]} />
			</>
		),
	},
	// 17 — "Aí sim, a água sanitária termina o serviço." (callback do plano 1)
	{
		start: 64.0,
		end: 67.0,
		light: 'dia',
		sun: KIT_SUN,
		interior: true,
		focus: [0, 0.4, 0.1],
		shadowExtent: 2,
		cam: {position: [0.1, 0.86, 1.12], target: [0.05, 0.52, 0.12], fov: 44, move: 'pushIn', amount: 0.12},
		captionY: 0.78,
		labels: [{title: 'Agora sim', pill: 'A água sanitária termina o serviço', color: 'solucao', at: 64.2}],
		icons: [{kind: 'check', at: 66.2, x: 0.5, y: 0.5}],
		Scene: ({t}) => (
			<>
				<KitchenSet t={t} />
				<Magnifier r={0.085} position={[-0.03, 0.62, 0.36]} rotation={[-0.32, 0.05, 0]} />
			</>
		),
	},
	// 18 — "Você lava folha por folha? Comenta aqui."
	{
		start: 67.0,
		end: LOMBRIGA.seconds + 0.01,
		light: 'dia',
		sun: KIT_SUN,
		interior: true,
		focus: [0, 0.4, 0.3],
		shadowExtent: 2,
		cam: {position: [0.1, 0.62, 2.0], target: [0.12, 0.48, 0.3], fov: 46, move: 'pushIn', amount: 0.05},
		captionY: 0.8,
		labels: [
			{title: 'Você lava folha por folha?', color: 'fato', at: 67.1},
			{title: 'Comenta aqui 👇', color: 'branco', at: 68.85},
		],
		Scene: ({t, T}) => {
			const talk = useTalk();
			return (
				<>
					<KitchenSet t={T} />
					<Person3D look={LOOKS.ze} pose={T < 68.8 ? POSES3.point : {...POSES3.wave, sR: [10, 150 + Math.sin(t * 9) * 12]}} position={[0.3, 0, 0.55]} rotation={[0, -0.3, 0]} scale={0.6} mouth={talk(T, 67.0, 69.5)} blink={blinkAt(T, 3)} />
				</>
			);
		},
	},
];

/* ------------------------------------------------------------------ */
/* Composição                                                          */
/* ------------------------------------------------------------------ */

const PlanView: React.FC<{plan: Plan}> = ({plan}) => {
	const frame = useCurrentFrame();
	const {fps, width, height} = useVideoConfig();
	const t = frame / fps;
	const T = plan.start + t;
	const dur = Math.round((plan.end - plan.start) * fps);
	const shots: Shot[] = [{from: 0, durationInFrames: dur, ...plan.cam} as Shot];
	const shakes: Shake[] = (plan.shakes ?? []).map((s, i) => ({frame: Math.round((s.at - plan.start) * fps), duration: 8, intensity: s.intensity ?? 0.03, seed: i + 3}));
	return (
		<AbsoluteFill style={{backgroundColor: PALETTE.skyHorizon}}>
			<ThreeCanvas width={width} height={height} shadows={{enabled: true, type: THREE.PCFShadowMap}} dpr={1} gl={{antialias: false}}>
				<CameraRig shots={shots} shakes={shakes} />
				<Lighting preset={plan.light} focus={plan.focus ?? [0, 0, 0]} shadowExtent={plan.shadowExtent ?? 6} sunAzimuth={plan.sun?.az} sunElevation={plan.sun?.el} interior={!!plan.interior} bloom={plan.bloom} />
				<InkContext.Provider value={false}>
					<plan.Scene t={t} T={T} />
				</InkContext.Provider>
			</ThreeCanvas>
		</AbsoluteFill>
	);
};

export const LombrigaVideo: React.FC = () => {
	const frame = useCurrentFrame();
	const {fps} = useVideoConfig();
	const T = frame / fps;
	const [words, setWords] = useState<Word[] | null>(null);
	const [handle] = useState(() => delayRender('timestamps'));
	useEffect(() => {
		fetch(staticFile(LOMBRIGA.timestamps))
			.then((r) => r.json())
			.then((j) => setWords(parseTimestamps(j)))
			.finally(() => continueRender(handle));
	}, [handle]);
	const plan = PLANS.find((p) => T >= p.start && T < p.end) ?? PLANS[PLANS.length - 1];
	// rótulo vigente: o último cujo `at` já passou, dentro do plano atual
	const label = [...(plan.labels ?? [])].reverse().find((l) => T >= l.at);
	if (!words) return null;
	return (
		<WordsCtx.Provider value={words}>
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
				{label && <TopLabel key={label.at} t={T} label={label} />}
				<AbsoluteFill style={{pointerEvents: 'none'}}>
					{(plan.icons ?? []).map((c, i) => (
						<VerdictIcon key={i} t={T} cue={c} />
					))}
					{plan.start >= 36.85 && plan.end <= 41.71 && <DataPill t={T} at={37.9} text={T < 39.2 ? 'SEMANA 1' : T < 40.4 ? 'SEMANA 2' : 'SEMANA 3'} x={0.5} y={0.34} />}
					{plan.start >= 41.7 && plan.end <= 46.21 && <DataPill t={T} at={45.3} text="ANOS" x={0.5} y={0.4} color="#FFD23F" />}
				</AbsoluteFill>
				<Captions words={words} captionY={plan.captionY} highlight={HIGHLIGHT} />
				<Flash t={T} at={[5.4, 34.75]} />
				<Audio src={staticFile(LOMBRIGA.audio)} />
			</AbsoluteFill>
		</WordsCtx.Provider>
	);
};

export const LOMBRIGA_PLANS = PLANS;
/** Meio de cada plano (frame), para stills de QC. */
export const LOMBRIGA_QC_FRAMES = PLANS.map((p) => Math.round(((p.start + p.end) / 2) * LOMBRIGA_FPS));
