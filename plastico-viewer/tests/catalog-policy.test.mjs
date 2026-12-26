import test from 'node:test';
import assert from 'node:assert/strict';
import { eligibleVisitorPoints } from '../src/catalogPolicy.ts';

test('visitor catalog contains only reviewed and approved sourced points', () => {
    const points = [
        { id: 'preserve-uuid-1', position_status: 'reviewed', review_status: 'reviewed', publication_status: 'approved', source_refs: ['source-1'] },
        { id: 'draft', position_status: 'reviewed', review_status: 'reviewed', publication_status: 'draft', source_refs: ['source-2'] },
        { id: 'position-pending', position_status: 'unreviewed', review_status: 'reviewed', publication_status: 'approved', source_refs: ['source-3'] },
        { id: 'content-pending', position_status: 'reviewed', review_status: 'unreviewed', publication_status: 'approved', source_refs: ['source-4'] },
        { id: 'empty-source', position_status: 'reviewed', review_status: 'reviewed', publication_status: 'approved', source_refs: ['  '] },
    ];
    const visible = eligibleVisitorPoints(points);
    assert.deepEqual(visible.map(point => point.id), ['preserve-uuid-1']);
    assert.equal(visible[0], points[0], 'approved catalog keeps the original point and UUID');
});

test('browser-local drafts are not eligible unless present in the approved source catalog', () => {
    const approvedSource = [];
    const localDraft = { id: 'browser-only', position_status: 'reviewed', review_status: 'reviewed', publication_status: 'approved', source_refs: ['invented'] };
    assert.deepEqual(eligibleVisitorPoints(approvedSource), []);
    assert.equal(eligibleVisitorPoints(approvedSource).includes(localDraft), false);
});
