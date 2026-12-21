<?php
require_once __DIR__ . '/../wordpress/cdm-draft-promotions/writer-guard.php';

function guard_check($condition, string $message): void {
    if (!$condition) { throw new RuntimeException($message); }
}
function guard_denied(callable $work): void {
    try { $work(); } catch (RuntimeException $expected) { return; }
    throw new RuntimeException('Expected denial.');
}

$state = (object) array('owner' => null, 'covered' => true, 'released' => 0);
$attest = static fn($target) => $target === 'https://www.example.test' && $state->covered;
$acquire = static function () use ($state) {
    if ($state->owner !== null) { return null; }
    return $state->owner = 'connection-1';
};
$owns = static fn($token) => $state->owner === $token;
$release = static function ($token) use ($state) {
    if ($state->owner !== $token) { return false; }
    $state->owner = null;
    $state->released++;
    return true;
};
$make = static fn() => new CDM_Promotion_Writer_Guard(
    'https://www.example.test', $attest, $acquire, $owns, $release
);
$first = $make();
$second = $make();
guard_check($first->run(function () use ($first, $second) {
    $first->assert_held();
    guard_denied(fn() => $second->run(fn() => 'unexpected'));
    return 'created';
}) === 'created', 'Exclusive work.');
guard_check($state->owner === null && $state->released === 1, 'Lock released.');
guard_denied(fn() => $first->assert_held());
guard_denied(fn() => $first->run(static function () { throw new RuntimeException('failure'); }));
guard_check($state->owner === null && $state->released === 2, 'Release after exception.');
$state->covered = false;
guard_denied(fn() => $first->run(fn() => 'unexpected'));
guard_check($state->released === 2, 'Unverified coverage never acquires.');
$state->covered = true;
guard_denied(fn() => $first->run(function () use ($first, $state) {
    $state->covered = false;
    $first->assert_held();
}));
guard_check($state->owner === null, 'Revoked coverage releases lock.');
$state->covered = true;
$first->run(function () use ($first) {
    guard_denied(fn() => $first->run(fn() => 'unexpected'));
    $first->assert_held();
});
guard_check($state->owner === null, 'Reentrant attempt leaves lock released.');
guard_denied(fn() => $first->run(function () use ($first, $state) {
    $state->owner = 'another-connection';
    $first->assert_held();
}));
$state->owner = null;
guard_denied(fn() => $first->assert_held());
guard_check(cdm_promotion_writer_lock_name('db', 'wp_posts') ===
            cdm_promotion_writer_lock_name('db', 'wp_posts'), 'Shared lock name.');
guard_check(cdm_promotion_writer_lock_name('db', 'wp_posts') !==
            cdm_promotion_writer_lock_name('db', 'stage_posts'), 'Site scope.');

final class FakeLockDb {
    public $server;
    public $connection;
    public function __construct($server, $connection) {
        $this->server = $server;
        $this->connection = $connection;
    }
    public function prepare($sql, $name) { return array($sql, $name); }
    public function get_var($request) {
        [$sql, $name] = $request;
        $owner = $this->server->locks[$name] ?? null;
        if (str_contains($sql, 'GET_LOCK')) {
            if ($owner !== null) { return '0'; }
            $this->server->locks[$name] = $this->connection;
            return '1';
        }
        if (str_contains($sql, 'IS_USED_LOCK')) {
            return $owner === $this->connection ? '1' : '0';
        }
        if (str_contains($sql, 'RELEASE_LOCK') && $owner === $this->connection) {
            unset($this->server->locks[$name]);
            return '1';
        }
        return '0';
    }
}
$server = (object) array('locks' => array());
$lock1 = new CDM_Promotion_Mysql_Lock(new FakeLockDb($server, 1), 'db', 'wp_posts');
$lock2 = new CDM_Promotion_Mysql_Lock(new FakeLockDb($server, 2), 'db', 'wp_posts');
guard_check(cdm_promotion_with_writer_lock($lock1, function () use ($lock2) {
    guard_denied(fn() => cdm_promotion_with_writer_lock($lock2, fn() => 'unexpected'));
    return 'saved';
}) === 'saved', 'Shared database lock.');
guard_check(cdm_promotion_with_writer_lock($lock2, fn() => 'saved') === 'saved', 'Next writer proceeds.');
guard_denied(fn() => cdm_promotion_with_writer_lock($lock1, function () {
    throw new RuntimeException('failed write');
}));
guard_check(!$server->locks, 'Database lock released after failure.');
echo "Writer guard tests passed.\n";
