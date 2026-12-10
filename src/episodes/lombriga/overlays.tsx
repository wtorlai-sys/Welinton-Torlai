// Camada 2D por cima do 3D (skill facebook-viral-02, ref. 06): título curto colorido + pílula escura,
// ícones de veredito ✓ ✗ ⚠, flash branco de ênfase. Tudo com pop-in de escala dirigido por frame.
import React from 'react';
import {AbsoluteFill} from 'remotion';
import {CAPTION_FONT} from '../../style/fonts';
import {PALETTE, SAFE} from '../../style/constants';
import {clamp, easeOutBack} from '../../style/easing';

/** Cores por função (ref. 06). Vermelho NÃO entra aqui: alerta usa salmão; vermelho é só o foco (PALETTE.accent). */
export const TITLE = {
	fato: '#FFD23F',
	alerta: '#FF8A5C',
	solucao: '#5FE07A',
	agua: '#5EC8FF',
	branco: '#FFFFFF',
} as const;
export type TitleColor = keyof typeof TITLE;

/** Pop-in 0 → 110 → 100 % em ~7 frames a partir de `since` (s). */
const pop = (t: number, since: number) => {
	if (since <= 0) return 1; // frame 0 já mostra o título (vira a capa)
	const k = clamp((t - since) / (7 / 30));
	return k <= 0 ? 0 : easeOutBack(k, 2.2);
};

const font = `'${CAPTION_FONT}', 'Arial Black', sans-serif`;

export type TopText = {title?: string; pill?: string; color?: TitleColor; at: number};

/** Título grande (CAIXA ALTA, contorno preto) + pílula escura abaixo. `t` = tempo global (s). */
export const TopLabel: React.FC<{t: number; label: TopText}> = ({t, label}) => {
	const s = pop(t, label.at);
	if (s <= 0) return null;
	const color = TITLE[label.color ?? 'fato'];
	return (
		<AbsoluteFill style={{pointerEvents: 'none'}}>
			<div style={{position: 'absolute', top: `${(SAFE.top + 0.015) * 100}%`, left: 0, width: `${(1 - SAFE.right) * 100}%`, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 18, transform: `scale(${s})`, transformOrigin: '50% 0%'}}>
				{label.title && (
					<div style={{fontFamily: font, fontWeight: 900, fontSize: label.title.length > 16 ? 70 : 84, lineHeight: 1.02, color, textAlign: 'center', WebkitTextStroke: '16px #111', paintOrder: 'stroke fill', textShadow: '0 5px 0 rgba(0,0,0,0.85)', padding: '0 40px', textTransform: 'uppercase'}}>
						{label.title}
					</div>
				)}
				{label.pill && (
					<div style={{fontFamily: font, fontWeight: 900, fontSize: 38, color: '#FFFFFF', background: 'rgba(20,22,30,0.88)', borderRadius: 999, padding: '12px 30px', border: '3px solid rgba(255,255,255,0.18)', textTransform: 'uppercase', letterSpacing: '0.01em', textAlign: 'center', maxWidth: 820}}>
						{label.pill}
					</div>
				)}
			</div>
		</AbsoluteFill>
	);
};

export type IconKind = 'check' | 'cross' | 'warn';
export type IconCue = {kind: IconKind; at: number; x: number; y: number; size?: number};

/** Ícone de veredito em posição de tela (frações). O ✗ usa o vermelho de foco — só 1 por cena. */
export const VerdictIcon: React.FC<{t: number; cue: IconCue}> = ({t, cue}) => {
	const s = pop(t, cue.at);
	if (s <= 0) return null;
	const size = cue.size ?? 170;
	const bg = cue.kind === 'check' ? '#2FBF55' : cue.kind === 'cross' ? PALETTE.accent : '#FFC21F';
	return (
		<div style={{position: 'absolute', left: cue.x * 1080 - size / 2, top: cue.y * 1920 - size / 2, width: size, height: size, transform: `scale(${s})`}}>
			<svg viewBox="0 0 100 100" width={size} height={size}>
				{cue.kind === 'warn' ? (
					<path d="M50 6 L95 88 L5 88 Z" fill={bg} stroke="#111" strokeWidth={7} strokeLinejoin="round" />
				) : (
					<circle cx={50} cy={50} r={44} fill={bg} stroke="#111" strokeWidth={7} />
				)}
				{cue.kind === 'check' && <path d="M28 52 L44 67 L73 35" fill="none" stroke="#FFF" strokeWidth={12} strokeLinecap="round" strokeLinejoin="round" />}
				{cue.kind === 'cross' && <path d="M33 33 L67 67 M67 33 L33 67" fill="none" stroke="#FFF" strokeWidth={12} strokeLinecap="round" />}
				{cue.kind === 'warn' && (
					<>
						<path d="M50 34 L50 60" stroke="#111" strokeWidth={10} strokeLinecap="round" />
						<circle cx={50} cy={74} r={6} fill="#111" />
					</>
				)}
			</svg>
		</div>
	);
};

/** Flash branco curto (3 frames) nas viradas. */
export const Flash: React.FC<{t: number; at: number[]}> = ({t, at}) => {
	const o = Math.max(0, ...at.map((a) => (t >= a && t < a + 0.1 ? 0.65 * (1 - (t - a) / 0.1) : 0)));
	return o > 0 ? <AbsoluteFill style={{backgroundColor: '#FFFFFF', opacity: o}} /> : null;
};

/** Contador/etiqueta de dado (ex.: "SEMANA 3", "ANOS") em posição de tela. */
export const DataPill: React.FC<{t: number; at: number; text: string; x: number; y: number; color?: string}> = ({t, at, text, x, y, color = '#FFFFFF'}) => {
	const s = pop(t, at);
	if (s <= 0) return null;
	return (
		<div style={{position: 'absolute', left: x * 1080, top: y * 1920, transform: `translate(-50%,-50%) scale(${s})`, fontFamily: font, fontWeight: 900, fontSize: 52, color, background: 'rgba(20,22,30,0.88)', borderRadius: 22, padding: '10px 26px', border: '3px solid rgba(255,255,255,0.2)', whiteSpace: 'nowrap'}}>{text}</div>
	);
};
