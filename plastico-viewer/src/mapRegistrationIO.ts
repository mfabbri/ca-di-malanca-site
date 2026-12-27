import { composeCrop, type Transform } from './calibration.ts';
import { validMaskPolygon } from './mapMask.ts';

export type RegistrationReference = {
  id: string;
  label: string;
  u: number;
  v: number;
  x: number;
  z: number;
  targetId: string;
  targetKind: 'place' | 'spatial';
  sourceClass: 'independent' | 'derived';
  sourceNote: string;
};

export type SavedMapRegistration = {
  mapId: string;
  version: 2;
  status: 'saved_unreviewed' | 'reviewed';
  method: 'similarity' | 'affine' | 'manual';
  transform: Transform;
  references: RegistrationReference[];
  crop: [number, number, number, number];
  mask: [number, number][];
  opacity: number;
  errorMm?: number;
  looMm?: number;
  uncertainty: string;
  imageHash: string;
  originalHash: string;
  updatedAt: string;
  controls?: Record<string, number>;
};

export type MapRegistrationIdentity = {
  id: string;
  originalHash: string;
  imageHash: string;
  legacyImageHashes?: string[];
};

export type SavedMapMask = {
  mapId: string;
  originalHash: string;
  imageHash: string;
  crop: [number, number, number, number];
  points: [number, number][];
  updatedAt: string;
};

type OldRegistration = {
  method: 'similarity' | 'affine' | 'manual';
  transform: number[];
  controls?: Record<string, number>;
  opacity: number;
  crop?: [number, number, number, number];
  errorMm?: number;
  uncertainty?: string;
  updatedAt?: string;
};

export type RegistrationBundle = {
  schemaVersion: '2.0.0';
  catalogId: string;
  registrations: Record<string, SavedMapRegistration>;
  masks?: Record<string, SavedMapMask>;
};

type StoragePort = Pick<Storage, 'getItem' | 'setItem'>;

const methods = new Set(['manual', 'similarity', 'affine']);
const emptyCrop: [number, number, number, number] = [0, 0, 1, 1];

function finiteTuple(value: unknown, length: number): value is number[] {
  return Array.isArray(value) && value.length === length && value.every((item) => typeof item === 'number' && Number.isFinite(item));
}

function parseRegistration(id: string, raw: any, identity: MapRegistrationIdentity, schemaVersion: string, allowReviewed = false): SavedMapRegistration {
  if (!raw || raw.mapId !== id || !methods.has(raw.method)) throw new Error(`identità/metodo non valido: ${id}`);
  if (raw.originalHash && raw.originalHash !== identity.originalHash) throw new Error(`hash originale non corrispondente: ${id}`);
  if (raw.imageHash && raw.imageHash !== identity.imageHash && !(identity.legacyImageHashes ?? []).includes(raw.imageHash)) {
    throw new Error(`hash immagine registrata non corrispondente: ${id}`);
  }
  if (!finiteTuple(raw.transform, 6)) throw new Error(`trasformazione non valida: ${id}`);
  const transform = raw.transform as Transform;
  const crop = raw.crop ?? emptyCrop;
  if (!finiteTuple(crop, 4)) throw new Error(`ritaglio non valido: ${id}`);
  composeCrop(transform, crop as [number, number, number, number]);
  const mask = raw.mask ?? [];
  if (!Array.isArray(mask) || (mask.length > 0 && (mask.length < 3 || mask.some((point: unknown) => !finiteTuple(point, 2) || point.some((n) => n < 0 || n > 1)) || !validMaskPolygon(mask)))) {
    throw new Error(`maschera non valida: ${id}`);
  }
  const refs = raw.references ?? [];
  if (!Array.isArray(refs) || refs.some((reference: any) => !reference || ![reference.u, reference.v, reference.x, reference.z].every(Number.isFinite)
    || reference.u < 0 || reference.u > 1 || reference.v < 0 || reference.v > 1
    || !reference.targetId || !['place', 'spatial'].includes(reference.targetKind)
    || !['independent', 'derived'].includes(reference.sourceClass) || !reference.sourceNote)) {
    throw new Error(`riferimenti non validi: ${id}`);
  }
  const opacity = raw.opacity ?? 0.45;
  if (typeof opacity !== 'number' || !Number.isFinite(opacity) || opacity < 0 || opacity > 1) throw new Error(`opacità non valida: ${id}`);
  return {
    mapId: id,
    version: 2,
    status: allowReviewed && schemaVersion === '2.0.0' && raw.status === 'reviewed' ? 'reviewed' : 'saved_unreviewed',
    method: raw.method,
    transform,
    references: refs,
    crop: crop as [number, number, number, number],
    mask,
    opacity,
    errorMm: Number.isFinite(raw.errorMm) ? raw.errorMm : undefined,
    looMm: Number.isFinite(raw.looMm) ? raw.looMm : undefined,
    uncertainty: typeof raw.uncertainty === 'string' ? raw.uncertainty : 'Importata; revisione richiesta',
    imageHash: identity.imageHash,
    originalHash: identity.originalHash,
    updatedAt: typeof raw.updatedAt === 'string' ? raw.updatedAt : new Date(0).toISOString(),
    controls: raw.controls,
  };
}

export function parseRegistrationExport(json: string, identities: readonly MapRegistrationIdentity[], expectedCatalogId?: string): Record<string, SavedMapRegistration> {
  const data = JSON.parse(json);
  if (!data || !['1.0.0', '2.0.0'].includes(data.schemaVersion) || !data.registrations || typeof data.registrations !== 'object' || Array.isArray(data.registrations)) {
    throw new Error('schema non supportato');
  }
  if (expectedCatalogId && data.schemaVersion === '2.0.0' && data.catalogId !== expectedCatalogId) throw new Error('catalogo non corrispondente');
  const known = new Map(identities.map((identity) => [identity.id, identity]));
  const result: Record<string, SavedMapRegistration> = {};
  for (const [id, raw] of Object.entries(data.registrations)) {
    const identity = known.get(id);
    if (!identity) throw new Error(`carta sconosciuta: ${id}`);
    if (data.schemaVersion === '2.0.0' && ((raw as any)?.originalHash !== identity.originalHash || ((raw as any)?.imageHash !== identity.imageHash && !(identity.legacyImageHashes ?? []).includes((raw as any)?.imageHash)))) throw new Error(`hash immagine non corrispondente: ${id}`);
    if (data.schemaVersion === '1.0.0' && (((raw as any)?.originalHash && (raw as any).originalHash !== identity.originalHash) || ((raw as any)?.imageHash && (raw as any).imageHash !== identity.imageHash && !(identity.legacyImageHashes ?? []).includes((raw as any)?.imageHash)))) throw new Error(`hash immagine non corrispondente: ${id}`);
    result[id] = parseRegistration(id, raw, identity, data.schemaVersion);
  }
  return result;
}

export function parseMapDataExport(json: string, identities: readonly MapRegistrationIdentity[], expectedCatalogId?: string): { registrations: Record<string, SavedMapRegistration>; masks: Record<string, SavedMapMask> } {
  const data = JSON.parse(json);
  const registrations = parseRegistrationExport(json, identities, expectedCatalogId);
  const masks: Record<string, SavedMapMask> = {};
  if (data.masks !== undefined) {
    if (!data.masks || typeof data.masks !== 'object' || Array.isArray(data.masks)) throw new Error('maschere non valide');
    const known = new Map(identities.map((identity) => [identity.id, identity]));
    for (const [id, raw] of Object.entries(data.masks) as [string, any][]) {
      const identity = known.get(id);
      if (!identity || raw?.mapId !== id) throw new Error(`identità maschera non valida: ${id}`);
      if (raw.originalHash !== identity.originalHash || (raw.imageHash !== identity.imageHash && !(identity.legacyImageHashes ?? []).includes(raw.imageHash))) throw new Error(`hash maschera non corrispondente: ${id}`);
      if (!finiteTuple(raw.crop, 4)) throw new Error(`ritaglio maschera non valido: ${id}`);
      composeCrop([1, 0, 0, 0, 1, 0], raw.crop as [number, number, number, number]);
      if (!Array.isArray(raw.points) || (raw.points.length > 0 && (raw.points.length < 3 || raw.points.some((point: unknown) => !finiteTuple(point, 2) || point.some((n) => n < 0 || n > 1)) || !validMaskPolygon(raw.points)))) throw new Error(`maschera non valida: ${id}`);
      masks[id] = { mapId: id, originalHash: identity.originalHash, imageHash: identity.imageHash, crop: raw.crop as [number, number, number, number], points: raw.points, updatedAt: typeof raw.updatedAt === 'string' ? raw.updatedAt : new Date(0).toISOString() };
    }
  }
  return { registrations, masks };
}

export function parseRegistrationSnapshot(json: string | null, identities: readonly MapRegistrationIdentity[]): Record<string, SavedMapRegistration> {
  if (!json) return {};
  const data = JSON.parse(json);
  if (!data || !['1.0.0', '2.0.0'].includes(data.schemaVersion) || !data.registrations || typeof data.registrations !== 'object' || Array.isArray(data.registrations)) return {};
  const known = new Map(identities.map((identity) => [identity.id, identity]));
  const result: Record<string, SavedMapRegistration> = {};
  for (const [id, raw] of Object.entries(data.registrations)) {
    const identity = known.get(id);
    if (!identity) continue;
    if (data.schemaVersion === '1.0.0') {
      const old = raw as OldRegistration;
      result[id] = parseRegistration(id, {
        mapId: id,
        version: 1,
        status: 'saved_unreviewed',
        method: old.method,
        transform: finiteTuple(old.transform, 6) ? old.transform : [1, 0, 0, 0, 1, 0],
        references: [],
        crop: old.crop ?? emptyCrop,
        mask: [],
        opacity: old.opacity,
        errorMm: old.errorMm,
        uncertainty: old.uncertainty,
        updatedAt: old.updatedAt,
        controls: old.controls,
      }, identity, '1.0.0');
    } else {
      result[id] = parseRegistration(id, raw, identity, '2.0.0', true);
    }
  }
  return result;
}

export function makeRegistrationBundle(catalogId: string, registrations: Record<string, SavedMapRegistration>, masks: Record<string, SavedMapMask> = {}): RegistrationBundle {
  return { schemaVersion: '2.0.0', catalogId, registrations, masks };
}

export function persistRegistrationSnapshot(storage: StoragePort, key: string, catalogId: string, registrations: Record<string, SavedMapRegistration>): void {
  storage.setItem(key, JSON.stringify(makeRegistrationBundle(catalogId, registrations)));
}

export function loadRegistrationSnapshot(storage: StoragePort, key: string, identities: readonly MapRegistrationIdentity[]): Record<string, SavedMapRegistration> {
  return parseRegistrationSnapshot(storage.getItem(key), identities);
}

export function persistMapMasks(storage: StoragePort, key: string, catalogId: string, masks: Record<string, SavedMapMask>): void {
  storage.setItem(key, JSON.stringify(makeRegistrationBundle(catalogId, {}, masks)));
}

export function loadMapMasks(storage: StoragePort, key: string, identities: readonly MapRegistrationIdentity[]): Record<string, SavedMapMask> {
  const json = storage.getItem(key);
  return json ? parseMapDataExport(json, identities).masks : {};
}

export function mergeImportedRegistrations(existing: Record<string, SavedMapRegistration>, incoming: Record<string, SavedMapRegistration>, protectedIds: readonly string[] = ['M05']): Record<string, SavedMapRegistration> {
  const result = { ...existing };
  for (const [id, registration] of Object.entries(incoming)) if (!protectedIds.includes(id)) result[id] = registration;
  return result;
}
