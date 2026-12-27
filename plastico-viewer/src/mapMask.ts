export type MapUV = [number, number];

export function validMaskPolygon(points: MapUV[]): boolean {
  const distinct = points.filter((p, i) => points.findIndex(q => Math.hypot(p[0] - q[0], p[1] - q[1]) < 1e-6) === i);
  if (distinct.length < 3) return false;
  const area = points.reduce((sum, p, i) => {
    const q = points[(i + 1) % points.length]!;
    return sum + p[0] * q[1] - q[0] * p[1];
  }, 0) / 2;
  if (Math.abs(area) < 1e-6) return false;
  const orient = (a: MapUV, b: MapUV, c: MapUV) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
  const intersects = (a: MapUV, b: MapUV, c: MapUV, d: MapUV) => {
    const ab1 = orient(a, b, c), ab2 = orient(a, b, d), cd1 = orient(c, d, a), cd2 = orient(c, d, b);
    const onSegment = (p: MapUV, q: MapUV, r: MapUV) => q[0] >= Math.min(p[0], r[0]) - 1e-6 && q[0] <= Math.max(p[0], r[0]) + 1e-6 && q[1] >= Math.min(p[1], r[1]) - 1e-6 && q[1] <= Math.max(p[1], r[1]) + 1e-6;
    if (ab1 * ab2 < -1e-12 && cd1 * cd2 < -1e-12) return true;
    return (Math.abs(ab1) < 1e-6 && onSegment(a, c, b)) || (Math.abs(ab2) < 1e-6 && onSegment(a, d, b)) || (Math.abs(cd1) < 1e-6 && onSegment(c, a, d)) || (Math.abs(cd2) < 1e-6 && onSegment(c, b, d));
  };
  for (let i = 0; i < points.length; i++) {
    const a = points[i]!, b = points[(i + 1) % points.length]!;
    for (let j = i + 1; j < points.length; j++) {
      if (j === i || j === (i + 1) % points.length || i === (j + 1) % points.length) continue;
      if (intersects(a, b, points[j]!, points[(j + 1) % points.length]!)) return false;
    }
  }
  return true;
}

export function createMaskDrawingInteraction(onChange: (drawing: boolean, points: MapUV[]) => void) {
  let drawing = false;
  let draft: MapUV[] = [];
  return {
    get drawing() { return drawing; },
    get points() { return draft.map(p => [...p] as MapUV); },
    start() { drawing = true; draft = []; onChange(drawing, this.points); },
    click(point: MapUV) {
      if (!drawing) return false;
      if (point[0] < 0 || point[0] > 1 || point[1] < 0 || point[1] > 1) return true;
      if (!draft.some(p => Math.hypot(p[0] - point[0], p[1] - point[1]) < 1e-6)) draft.push([...point]);
      onChange(drawing, this.points);
      return true;
    },
    confirm() {
      if (!drawing || !validMaskPolygon(draft)) return null;
      const saved = this.points;
      drawing = false;
      draft = [];
      onChange(drawing, saved);
      return saved;
    },
    cancel() {
      drawing = false;
      draft = [];
      onChange(drawing, []);
    },
  };
}
