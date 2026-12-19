from backend.app.schemas.customer_schema import MemoryCreate
from backend.app.services import memory_service


def test_memories_remain_scoped_to_their_customer(isolated_database):
    memory = memory_service.create_memory(
        MemoryCreate(
            customer_id="RX-1042",
            category="Preference",
            title="Concise updates",
            content="Prefers concise updates before noon.",
        )
    )
    assert memory is not None
    assert memory_service.list_memories("RX-1042", "noon")
    assert memory_service.list_memories("RX-2087", "noon") == []
    assert memory_service.delete_memory(memory["memory_id"])
    assert not memory_service.delete_memory(memory["memory_id"])
