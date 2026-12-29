export interface ActivationLatencySummary {
    firstMs: number | null;
    subsequentMedianMs: number | null;
    subsequentCount: number;
}

/** Measures checkbox-to-first-active-frame latency; it does not certify a release run. */
export class ActivationLatencyTracker {
    private pendingAt: number | null = null;
    private samples: number[] = [];

    begin(now: number) {
        this.pendingAt = Number.isFinite(now) ? now : null;
    }

    cancel() {
        this.pendingAt = null;
    }

    complete(now: number): number | null {
        if (this.pendingAt === null || !Number.isFinite(now) || now < this.pendingAt) return null;
        const sample = now - this.pendingAt;
        this.samples.push(sample);
        this.pendingAt = null;
        return sample;
    }

    summary(): ActivationLatencySummary {
        if (!this.samples.length) return { firstMs: null, subsequentMedianMs: null, subsequentCount: 0 };
        const subsequent = this.samples.slice(1).sort((a, b) => a - b);
        const middle = Math.floor(subsequent.length / 2);
        const median = subsequent.length === 0 ? null : subsequent.length % 2
            ? subsequent[middle]!
            : (subsequent[middle - 1]! + subsequent[middle]!) / 2;
        return { firstMs: this.samples[0]!, subsequentMedianMs: median, subsequentCount: subsequent.length };
    }
}
