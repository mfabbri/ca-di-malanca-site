<?php
require_once __DIR__ . '/../wordpress/cdm-draft-promotions/writer-guard.php';

function process_guard(string $path): CDM_Promotion_Writer_Guard {
    $handle = null;
    return new CDM_Promotion_Writer_Guard('local-fixture',
        static fn($target) => $target === 'local-fixture',
        static function () use ($path, &$handle) {
            $handle = fopen($path, 'c');
            if (!$handle || !flock($handle, LOCK_EX | LOCK_NB)) {
                if ($handle) { fclose($handle); }
                $handle = null;
                return null;
            }
            return 'owned';
        },
        static function ($token) use (&$handle) { return $token === 'owned' && is_resource($handle); },
        static function ($token) use (&$handle) {
            if ($token !== 'owned' || !is_resource($handle)) { return false; }
            $ok = flock($handle, LOCK_UN);
            fclose($handle);
            $handle = null;
            return $ok;
        }
    );
}

if (($argv[1] ?? '') === 'child') {
    $guard = process_guard($argv[2]);
    try {
        $guard->run(static fn() => true);
        echo "unexpected\n";
    } catch (RuntimeException $e) {
        echo "blocked\n";
    }
    flush();
    if (trim((string) fgets(STDIN)) !== 'retry') { exit(1); }
    $guard->run(static fn() => true);
    echo "acquired\n";
    exit(0);
}

$path = tempnam(sys_get_temp_dir(), 'cdm-lock-');
if ($path === false) { throw new RuntimeException('Temporary file unavailable.'); }
$process = null;
$pipes = array();
try {
    $guard = process_guard($path);
    $guard->run(function () use ($path, &$process, &$pipes) {
        $process = proc_open(array(PHP_BINARY, __FILE__, 'child', $path),
            array(0 => array('pipe', 'r'), 1 => array('pipe', 'w'), 2 => array('pipe', 'w')), $pipes);
        if (!is_resource($process) || trim((string) fgets($pipes[1])) !== 'blocked') {
            throw new RuntimeException('Second process was not blocked.');
        }
    });
    fwrite($pipes[0], "retry\n");
    fclose($pipes[0]);
    unset($pipes[0]);
    if (trim((string) fgets($pipes[1])) !== 'acquired') {
        throw new RuntimeException('Second process did not acquire the released lock.');
    }
    foreach ($pipes as $pipe) { fclose($pipe); }
    $pipes = array();
    $exit = proc_close($process);
    $process = null;
    if ($exit !== 0) { throw new RuntimeException('Child process failed.'); }
    echo "Two-process guard test passed.\n";
} finally {
    foreach ($pipes as $pipe) { if (is_resource($pipe)) { fclose($pipe); } }
    if (is_resource($process)) { proc_terminate($process); proc_close($process); }
    if (is_file($path)) { unlink($path); }
}
