<?php
// Pure promotion contract. Storage and authorization are provided by the caller.
interface CDM_Promotion_Store {
    public function exclusive(callable $work);
    public function receipt(string $operation): ?array;
    public function authorized(array $payload, int $actor): bool;
    public function snapshot(array $payload): ?string;
    public function conflicts(array $payload): bool;
    public function create(array $payload): int;
    public function save_receipt(string $operation, array $receipt): void;
}

function cdm_promotion_validate(array $p): void {
    $keys = array('target', 'source_id', 'slug', 'status', 'parent', 'content', 'title',
                  'operation', 'expected_snapshot_sha256');
    $actual = array_keys($p);
    if (array_key_exists('featured_media', $p)) {
        $keys[] = 'featured_media';
    }
    sort($keys);
    sort($actual);
    if ($keys !== $actual || !is_string($p['target']) || !str_starts_with($p['target'], 'https://')
        || !is_string($p['source_id']) || !preg_match('/^[a-z0-9][a-z0-9._-]{0,79}$/D', $p['source_id'])
        || !is_string($p['slug']) || strlen($p['slug']) > 80 || !preg_match('/^[a-z0-9]+(?:-[a-z0-9]+)*$/D', $p['slug'])
        || $p['status'] !== 'draft' || !is_int($p['parent']) || $p['parent'] < 0
        || !is_string($p['title']) || trim($p['title']) === '' || strlen($p['title']) > 2000
        || preg_match('/[\r\n\x00]/', $p['title'])
        || !is_string($p['content']) || strlen($p['content']) > 1000000
        || !is_string($p['operation']) || !preg_match('/^[0-9a-f]{32}$/D', $p['operation'])
        || !is_string($p['expected_snapshot_sha256']) || !preg_match('/^[0-9a-f]{64}$/D', $p['expected_snapshot_sha256'])
        || (isset($p['featured_media']) && (!is_int($p['featured_media']) || $p['featured_media'] < 0))
        || (array_key_exists('featured_media', $p) && $p['featured_media'] === null)) {
        throw new InvalidArgumentException('Invalid draft request.');
    }
}

function cdm_promotion_run(array $payload, int $actor, CDM_Promotion_Store $store): array {
    cdm_promotion_validate($payload);
    if ($actor < 1 || !$store->authorized($payload, $actor)) {
        throw new RuntimeException('Draft authorization required.');
    }
    $sorted = $payload;
    ksort($sorted);
    $fingerprint = hash('sha256', json_encode($sorted, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR));
    return $store->exclusive(function () use ($payload, $actor, $store, $fingerprint) {
        if (!$store->authorized($payload, $actor)) {
            throw new RuntimeException('Draft authorization expired.');
        }
        $operation = $payload['operation'];
        $existing = $store->receipt($operation);
        if ($existing !== null) {
            if (($existing['fingerprint'] ?? null) !== $fingerprint || ($existing['actor'] ?? null) !== $actor) {
                throw new RuntimeException('Operation conflict.');
            }
            return cdm_promotion_public_receipt($existing);
        }
        $snapshot = $store->snapshot($payload);
        $receipt = array('operation' => $operation, 'source_id' => $payload['source_id'],
                         'fingerprint' => $fingerprint, 'actor' => $actor, 'state' => 'not_applied',
                         'timestamp' => gmdate('c'));
        if (!is_string($snapshot) || !hash_equals($payload['expected_snapshot_sha256'], $snapshot)
            || $store->conflicts($payload)) {
            $store->save_receipt($operation, $receipt);
            return cdm_promotion_public_receipt($receipt);
        }
        $id = $store->create($payload);
        if ($id < 1) {
            throw new RuntimeException('Draft creation failed.');
        }
        $receipt['id'] = $id;
        $receipt['state'] = 'created';
        $store->save_receipt($operation, $receipt);
        return cdm_promotion_public_receipt($receipt);
    });
}

function cdm_promotion_public_receipt(array $receipt): array {
    $result = array('operation' => $receipt['operation'], 'source_id' => $receipt['source_id']);
    if ($receipt['state'] === 'created') {
        $result['id'] = $receipt['id'];
    } elseif ($receipt['state'] === 'not_applied') {
        $result['state'] = 'not_applied';
    } else {
        throw new RuntimeException('Unknown operation state.');
    }
    return $result;
}
