export interface FallbackElements {
    fallback: { hidden: boolean | string; textContent: string | null };
    status: { hidden: boolean | string; textContent: string | null };
    stats: { hidden: boolean | string };
    webglControls: { hidden: boolean | string };
    fullscreen: { hidden: boolean | string };
}

export function startAccessibleShell<TPoints, TRenderer>(
    mountPoints: () => TPoints,
    mountTimeline: (points: TPoints) => unknown,
    createRenderer: () => TRenderer,
    onRendererUnavailable: () => void,
) {
    const points = mountPoints();
    mountTimeline(points);
    try {
        return { points, renderer: createRenderer() };
    } catch {
        onRendererUnavailable();
        return { points, renderer: null };
    }
}

export function markWebglUnavailable(elements: FallbackElements) {
    elements.fallback.hidden = false;
    elements.fallback.textContent = 'La vista 3D richiede WebGL. L’elenco località e la timeline restano utilizzabili.';
    elements.status.hidden = true;
    elements.stats.hidden = true;
    elements.webglControls.hidden = true;
    elements.fullscreen.hidden = true;
}

export function markModelUnavailable(elements: FallbackElements, message: string) {
    elements.fallback.hidden = false;
    elements.fallback.textContent = message;
    elements.status.hidden = false;
    elements.status.textContent = 'Modello non disponibile';
    elements.stats.hidden = true;
    elements.webglControls.hidden = true;
    elements.fullscreen.hidden = true;
}

export function markModelReady(elements: FallbackElements) {
    elements.fallback.hidden = true;
    elements.webglControls.hidden = false;
    elements.fullscreen.hidden = false;
}
