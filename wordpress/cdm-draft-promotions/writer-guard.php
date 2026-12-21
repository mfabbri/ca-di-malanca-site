<?php
// A site integration must make every relevant writer use the same lock.
final class CDM_Promotion_Writer_Guard {
    private $target;
    private $attest;
    private $acquire;
    private $owns;
    private $release;
    private $token = null;

    public function __construct(string $target, callable $attest, callable $acquire,
                                callable $owns, callable $release) {
        $this->target = $target;
        $this->attest = $attest;
        $this->acquire = $acquire;
        $this->owns = $owns;
        $this->release = $release;
    }

    public function assert_held(): void {
        if ($this->token === null || ($this->owns)($this->token) !== true
            || ($this->attest)($this->target) !== true) {
            throw new RuntimeException('Writer coordination unavailable.');
        }
    }

    public function run(callable $work) {
        if ($this->token !== null || ($this->attest)($this->target) !== true) {
            throw new RuntimeException('Writer coverage not verified.');
        }
        $token = ($this->acquire)();
        if (!is_string($token) || $token === '') {
            throw new RuntimeException('Writer lock unavailable.');
        }
        $this->token = $token;
        try {
            $this->assert_held();
            $result = $work();
            $this->assert_held();
            return $result;
        } finally {
            $this->token = null;
            if (($this->release)($token) !== true) {
                throw new RuntimeException('Writer lock release uncertain.');
            }
        }
    }
}

function cdm_promotion_writer_lock_name(string $database, string $table): string {
    return 'cdm_writers_' . substr(hash('sha256', $database . ':' . $table), 0, 48);
}

final class CDM_Promotion_Mysql_Lock {
    private $db;
    private $name;

    public function __construct($db, string $database, string $table) {
        $this->db = $db;
        $this->name = cdm_promotion_writer_lock_name($database, $table);
    }

    public function acquire(): ?string {
        $result = $this->db->get_var($this->db->prepare('SELECT GET_LOCK(%s, 5)', $this->name));
        return (string) $result === '1' ? $this->name : null;
    }

    public function owns(string $token): bool {
        return $token === $this->name && (string) $this->db->get_var($this->db->prepare(
            'SELECT IS_USED_LOCK(%s) = CONNECTION_ID()', $token
        )) === '1';
    }

    public function release(string $token): bool {
        return $token === $this->name && (string) $this->db->get_var($this->db->prepare(
            'SELECT RELEASE_LOCK(%s)', $token
        )) === '1';
    }
}

// For site integrations that already control the complete write operation.
function cdm_promotion_with_writer_lock(CDM_Promotion_Mysql_Lock $lock, callable $work) {
    $token = $lock->acquire();
    if ($token === null) {
        throw new RuntimeException('Writer lock unavailable.');
    }
    try {
        if (!$lock->owns($token)) {
            throw new RuntimeException('Writer lock lost.');
        }
        $result = $work();
        if (!$lock->owns($token)) {
            throw new RuntimeException('Writer lock lost.');
        }
        return $result;
    } finally {
        if (!$lock->release($token)) {
            throw new RuntimeException('Writer lock release uncertain.');
        }
    }
}
