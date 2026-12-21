import {Config} from '@remotion/cli/config';

// Mesmo setup de render do projeto "o-custo-de-cada-clique".
Config.setChromiumOpenGlRenderer('swangle'); // troque para 'angle' numa máquina com GPU
Config.setBrowserExecutable('/opt/pw-browsers/chromium');
// Com swangle (WebGL em CPU), várias abas em paralelo capturam frames corrompidos (mosaico) de vez em quando,
// o que aparece como "piscadas" no vídeo. Uma aba só = frames sempre completos.
Config.setConcurrency(1);

// STYLE_GUIDE §1: H.264, CRF 16-18.
Config.setCodec('h264');
Config.setCrf(17);
Config.setPixelFormat('yuv420p');
Config.setVideoImageFormat('png');

// Frames com set inteiro + sombras em CPU (swangle) podem passar de 28 s.
Config.setDelayRenderTimeoutInMilliseconds(180000);
