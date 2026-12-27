export type HistoryMap = {
    id: string;
    title: string;
    kind: 'original' | 'detail-photo' | 'derived';
    mediaType: 'image' | 'pdf';
    original: { filename: string; sha256: string };
    localUrl: string;
    reviewStatus: 'unreviewed';
    registration: { status: 'registered' | 'unregistered'; method?: 'similarity'; derivedUrl?: string; derivedSha256?: string; legacyDerivedSha256?: string; provenance?: string };
};

export const historyMaps: HistoryMap[] = [
    { id: 'M01', title: 'Carta territoriale', kind: 'original', mediaType: 'image', original: { filename: 'M01-carta-territoriale.jpeg', sha256: '07d7f03105da2479a0a6f619091074d5b76836cc142580f3434f95b6af81cf06' }, localUrl: '/plastico/cartografia/M01-carta-territoriale.jpeg', reviewStatus: 'unreviewed', registration: { status: 'unregistered' } },
    { id: 'M02', title: 'Riepilogo manoscritto', kind: 'original', mediaType: 'image', original: { filename: 'M02-riepilogo-manoscritto.jpeg', sha256: '57c9e7cd5c247e97a29768036f0be44d34179b90adf144ae9a3d25ea9798eabb' }, localUrl: '/plastico/cartografia/M02-riepilogo-manoscritto.jpeg', reviewStatus: 'unreviewed', registration: { status: 'unregistered' } },
    { id: 'M03', title: 'Riepilogo — fotografia di dettaglio', kind: 'detail-photo', mediaType: 'image', original: { filename: 'M03-riepilogo-dettaglio.jpeg', sha256: '741b7026e64bbc99551b3cdb0107e7dc6588c33dc5f24a7e70ab93f9ebafa674' }, localUrl: '/plastico/cartografia/M03-riepilogo-dettaglio.jpeg', reviewStatus: 'unreviewed', registration: { status: 'unregistered' } },
    { id: 'M04', title: 'Valle Purocielo', kind: 'original', mediaType: 'image', original: { filename: 'M04-valle-purocielo.jpeg', sha256: '4574b148d665922bf4c43a2b47323137284c309cd21dce4911c78e77c57ab84f' }, localUrl: '/plastico/cartografia/M04-valle-purocielo.jpeg', reviewStatus: 'unreviewed', registration: { status: 'unregistered' } },
    { id: 'M05', title: 'Carta con 12 località', kind: 'original', mediaType: 'image', original: { filename: 'M05-carta-12-localita.jpeg', sha256: '4205ce254db97487d6ac5e4dce0ea66a2a8f640839e522c94724a64431dc608c' }, localUrl: '/plastico/cartografia/M05-carta-12-localita.jpeg', reviewStatus: 'unreviewed', registration: { status: 'registered', method: 'similarity', derivedUrl: '/plastico/census/map.webp', derivedSha256: '1f163e19a2e8208d4f5d417c2efccefeabe68dac57a2e16f1a69ae743ae30d54', legacyDerivedSha256: '1f163e19a2e8208d4f5d417c2efecfeabe68dac57a2e16f1a69ae743ae30d54', provenance: 'Derivata locale già usata dalla calibrazione V03e; corrisponde visivamente a M05, con orientamento e ritaglio adattati. L’originale resta intatto e consultabile.' } },
    { id: 'M06', title: 'Carta topografica annotata', kind: 'original', mediaType: 'image', original: { filename: 'M06-carta-topografica-annotata.jpeg', sha256: '666e2cb608c216b35dc80b49b0226ae9834df74b093e001483550dda061a0dec' }, localUrl: '/plastico/cartografia/M06-carta-topografica-annotata.jpeg', reviewStatus: 'unreviewed', registration: { status: 'unregistered' } },
    { id: 'M07', title: 'Purocielo — zona operazioni (PDF)', kind: 'original', mediaType: 'pdf', original: { filename: 'M07-purocielo-zona-operazioni.pdf', sha256: '1104d1d73def25faa780f6afea365475943ededb7ef310c6b15256ee0167597f' }, localUrl: '/plastico/cartografia/M07-purocielo-zona-operazioni.pdf', reviewStatus: 'unreviewed', registration: { status: 'unregistered' } },
];

export const historyMapCatalog = { schemaVersion: '1.0.0', catalogId: 'cdm-historical-maps', provenanceNamespace: 'urn:cdm:historical-map:', maps: historyMaps } as const;

export function acceptsMapImageHash(map: HistoryMap, hash: string): boolean {
    return hash === (map.registration.derivedSha256 ?? map.original.sha256)
        || (map.registration.legacyDerivedSha256 !== undefined && hash === map.registration.legacyDerivedSha256);
}
