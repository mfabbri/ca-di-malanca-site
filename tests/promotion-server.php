<?php
require_once __DIR__ . '/../wordpress/cdm-draft-promotions/promotion-core.php';
require_once __DIR__ . '/../wordpress/cdm-draft-promotions/promotion-policy.php';

function check_test($condition, string $message): void {
    if (!$condition) {
        throw new RuntimeException($message);
    }
}

function expect_failure(callable $work): void {
    try {
        $work();
    } catch (RuntimeException | InvalidArgumentException $expected) {
        return;
    }
    throw new RuntimeException('Expected failure.');
}

final class FakePromotionStore implements CDM_Promotion_Store {
    public $receipts = array();
    public $drafts = array();
    public $allow = true;
    public $revoke_in_lock = false;
    public $fail_receipt = false;
    public $collision = false;
    public $hash;

    public function __construct() { $this->hash = str_repeat('a', 64); }
    public function exclusive(callable $work) {
        $before = array($this->receipts, $this->drafts);
        if ($this->revoke_in_lock) { $this->allow = false; }
        try {
            return $work();
        } catch (Throwable $e) {
            [$this->receipts, $this->drafts] = $before;
            throw $e;
        }
    }
    public function receipt(string $operation): ?array { return $this->receipts[$operation] ?? null; }
    public function authorized(array $p, int $actor): bool { return $this->allow && $actor === 7; }
    public function snapshot(array $p): ?string { return $this->hash; }
    public function conflicts(array $p): bool { return $this->collision; }
    public function create(array $p): int { $this->drafts[] = $p; return count($this->drafts) + 10; }
    public function save_receipt(string $operation, array $receipt): void {
        if ($this->fail_receipt) { throw new RuntimeException('Simulated failure.'); }
        $this->receipts[$operation] = $receipt;
    }
}

$p = array('target' => 'https://www.example.test', 'source_id' => 'exhibit', 'slug' => 'mostra',
           'status' => 'draft', 'parent' => 0, 'title' => 'Mostra', 'content' => '<p>Test</p>',
           'operation' => str_repeat('b', 32), 'expected_snapshot_sha256' => str_repeat('a', 64));
$store = new FakePromotionStore();
$first = cdm_promotion_run($p, 7, $store);
check_test($first['id'] === 11 && count($store->drafts) === 1, 'Create one draft.');
check_test(cdm_promotion_run($p, 7, $store) === $first && count($store->drafts) === 1, 'Replay is idempotent.');
expect_failure(fn() => cdm_promotion_run(array_merge($p, array('title' => 'Changed')), 7, $store));
expect_failure(fn() => cdm_promotion_run($p, 8, $store));
expect_failure(fn() => cdm_promotion_run(array_merge($p, array('status' => 'publish')), 7, $store));
expect_failure(fn() => cdm_promotion_run(array_merge($p, array('parent' => 1.0)), 7, $store));

$store = new FakePromotionStore();
$store->collision = true;
check_test(cdm_promotion_run($p, 7, $store)['state'] === 'not_applied' && !$store->drafts, 'Conflict blocked.');
$store = new FakePromotionStore();
$store->hash = str_repeat('c', 64);
check_test(cdm_promotion_run($p, 7, $store)['state'] === 'not_applied' && !$store->drafts, 'Drift blocked.');
$store = new FakePromotionStore();
$store->fail_receipt = true;
expect_failure(fn() => cdm_promotion_run($p, 7, $store));
check_test(!$store->drafts && !$store->receipts, 'Rollback on receipt failure.');
$store = new FakePromotionStore();
$store->revoke_in_lock = true;
expect_failure(fn() => cdm_promotion_run($p, 7, $store));
check_test(!$store->drafts, 'Revocation under lock.');

$approval = array('actor' => 7, 'expires' => 1000, 'target' => $p['target'], 'source_id' => $p['source_id'],
                  'slug' => $p['slug'], 'title' => $p['title'], 'parent' => 0, 'featured_media' => 0,
                  'content_sha256' => hash('sha256', $p['content']),
                  'snapshot_sha256' => $p['expected_snapshot_sha256']);
$policy = array('approvals' => array('exhibit' => $approval));
check_test(cdm_promotion_policy_authorizes($policy, $p, 7, 999), 'Policy match.');
check_test(!cdm_promotion_policy_authorizes($policy, $p, 7, 1000), 'Expiry.');
check_test(!cdm_promotion_policy_authorizes($policy, array_merge($p, array('content' => 'Other')), 7, 999), 'Content binding.');
check_test(cdm_promotion_canonical(array('b' => 2, 'a' => array('z' => 1, 'x' => 2))) ===
           '{"a":{"x":2,"z":1},"b":2}', 'Canonical JSON.');
$inventory = array('target' => 'https://www.example.test',
                   'pages' => array(array('source_id' => 'visit', 'id' => 12, 'slug' => 'visit', 'status' => 'publish')),
                   'media' => array());
check_test(hash('sha256', cdm_promotion_canonical($inventory)) ===
           'c2d158120607cc25fa53b931c3fecb2ed51f295fe8cac3d48e43db7c198ddae9', 'Python digest compatibility.');
echo "Promotion server contract tests passed.\n";
