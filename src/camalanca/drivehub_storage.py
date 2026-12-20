"""Compare supplied hosting inventories. No filesystem or network access."""


def storage_comparison(before, after, *, complete_before=False, complete_after=False):
    """Each inventory maps a relative hosting path to its measured byte size."""
    def validate(inventory):
        if not isinstance(inventory, dict):
            raise ValueError("Inventario non valido.")
        for path, size in inventory.items():
            if (not isinstance(path, str) or not path or "\\" in path
                    or any(part in ("", ".", "..") for part in path.split("/"))
                    or type(size) is not int or size < 0):
                raise ValueError("Voce inventario non valida.")

    validate(before)
    validate(after)
    if type(complete_before) is not bool or type(complete_after) is not bool:
        raise ValueError("Completezza non valida.")
    initial, final = sum(before.values()), sum(after.values())
    return {"state": "measured_scope" if complete_before and complete_after else "partial",
            "before_bytes": initial, "after_bytes": final,
            "net_saved_bytes": initial - final if complete_before and complete_after else None,
            "observed_delta_bytes": initial - final,
            "added_files": len(after.keys() - before.keys()),
            "removed_files": len(before.keys() - after.keys())}
