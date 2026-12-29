export interface PendingMapInteraction {
    pendingPointEdit: boolean;
    registrationBackup: boolean;
    pendingReferences: number;
    pendingTransform: boolean;
    selectedPoint: boolean;
    drawingMask: boolean;
    pendingMaskVertices: number;
}

export function canChangeHistoryMap(currentId: string, nextId: string, pending: PendingMapInteraction): boolean {
    if (currentId === nextId) return true;
    return !pending.pendingPointEdit && !pending.registrationBackup && pending.pendingReferences === 0 && !pending.pendingTransform &&
        !pending.selectedPoint && !pending.drawingMask && pending.pendingMaskVertices === 0;
}
