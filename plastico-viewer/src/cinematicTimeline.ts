export const cinematicTimeline = {
    durationSeconds: 25,
    fps: 30,
    frameCount: 750,
    width: 1920,
    height: 1080,
    segments: [
        { id: 'overview', start: 0, end: 4, camera: 'overview', caption: 'Ca’ di Malanca', subcaption: 'La memoria del territorio' },
        { id: 'orbit', start: 4, end: 8, camera: 'slow-orbit', caption: 'Un paesaggio da esplorare' },
        { id: 'map', start: 8, end: 14, camera: 'orbit-hold', projection: { map: 'M05', calibration: 'V03e', fade: [8, 10.6], opacity: 0.45 }, caption: 'La carta incontra il rilievo', subcaption: 'Carta M05 · calibrazione V03e' },
        { id: 'places-transition', start: 14, end: 21, camera: 'passaggio fra località', points: ['Cà di Malanca', 'Purocielo'], pointStatus: 'catalog positions unreviewed', browserCard: 'scheda reale del viewer' },
        { id: 'end-card', start: 21, end: 25, camera: 'hold', caption: 'Ca’ di Malanca', subcaption: 'Aiutaci a ricostruire la storia di questi luoghi', badge: 'ANTEPRIMA DEL PROGETTO' },
    ],
} as const;
